# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
store.py — the evidence store.

What this gives you, and why each one exists:

  Encryption at rest       Every record encrypted under its own key (AES-256-GCM).
                           Per-record keys make cryptographic erasure possible:
                           destroy the key and the ciphertext is unrecoverable,
                           including in backups.

  Tamper-evident chain     Each entry hashes the previous one. Altering or
                           removing any record breaks the chain and `verify()`
                           reports exactly where. This is what makes a record
                           evidence rather than a file someone could have edited.

  Append-only              Records are never modified. Corrections are appended
                           as new entries that reference the original.

  Tombstones               Deletion destroys content but permanently retains
                           proof that a record existed, when it was deleted, by
                           whom, and under what policy. Without this, a delete
                           feature is a way to sanitize an audit trail.

  Legal hold               Blocks deletion when litigation is anticipated.
                           Overrides retention schedules.

  Retention                Per-record expiry. Nothing auto-deletes under hold.

  Access log               Every read, export and delete is itself chained and
                           tamper-evident. Answers "who looked at this?"

Honest scope: this is a single-node, file-backed store. It is not multi-tenant,
not SOC 2, not penetration tested, and no one outside this project has reviewed
its key handling. The master key arrives through a provider: `disk` (clear, in
the store directory), `computer` (kept by the Mac's Keychain or by Windows, where
a person gave it to them: computer_key.py), `env` (injected, never written),
`passphrase` (wrapped under scrypt) or `kms` (wrapped by the customer's own key
manager, through a backend object passed in code). A re-key ceremony retires a
key and moves every record under its successor. Specifically:

  - The chain is tamper-EVIDENT, not tamper-PROOF. An attacker with write
    access can rewrite the whole file from genesis, recomputing every hash,
    and verify() passes. The defence is anchoring: record anchor()'s tip hash
    somewhere this process cannot write (a ticket, an email, object-lock
    storage) and pass it to verify(expected_tip=...). Without an external
    anchor the chain only defends against naive edits.
  - Under the default `disk` provider the master key lives in the same
    directory as the ciphertext, which defeats encryption at rest against
    anyone who can read that directory. Use `computer` on a person's own Mac or
    Windows, `passphrase`, or `kms` with the customer's key manager, or `env`
    from a real secret manager.
  - A re-key protects the store as it is now. Anyone holding both the old key
    and an old copy of the ciphertext can still read that copy.
  - "Cryptographic erasure including backups" holds for backups of the BLOBS.
    A backup of keys.json taken before a delete still contains the wrapped
    DEK — erasure is only as complete as the key registry's backup rotation.
  - Writes are guarded by an advisory file lock, which serializes writers on
    one host. It does nothing across hosts or on filesystems without flock.

See README.
"""

from __future__ import annotations
import util
import contextlib, json, os, hashlib, base64, datetime, pathlib, getpass, secrets, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

UTC = datetime.timezone.utc

# THE CHAIN LIVES IN ITS OWN MODULE NOW, and these names are re-exported
# so every caller in this tree keeps working. It moved because the chain
# check needs no key material — which is why a phone can run it — while
# this file imports AESGCM on line 66, so importing the verifier imported
# the whole cryptography library. On iOS that library is 3.4.8, from 2021,
# because nothing newer builds there. A SHA-256 should not need it. See
# D50.
from chain import GENESIS, _sha, _canonical, after_torn, is_entry, read_entries, verify_chain, verify_lines    # noqa: F401

# What a record declares itself to be, evidence-wise. Imported rather than
# spelled out here so the vocabulary lives in one file and a rename is one
# edit — the value goes inside the sealed content, so it is not a word to
# scatter as a literal. See D69.
import evidence_grade

CEREMONY_KIND = "key_ceremony"
CEREMONY_SCHEMA_VERSION = 1


def _oversight_recorded(record: dict) -> bool:
    """Whether the record carries the oversight settings it ran under.

    Checked here rather than by calling oversight.recorded(), because that
    module reads the live configuration and imports the gate: a store that
    only seals records should not drag the process's configuration machinery
    in behind it. The shape is the contract, and oversight.py's own test
    holds the two in step.
    """
    ov = record.get("oversight")
    return isinstance(ov, dict) and "enforcement" in ov


def _classification(record: dict) -> str:
    """What the record declares itself to be. Declared, never inferred: a
    store that guessed "this looks confidential" would be discriminating by
    resemblance, and a wrong guess in either direction is a fault — one
    leaks, the other blocks a read nobody meant to block."""
    v = record.get("classification")
    return v.strip().lower() if isinstance(v, str) and v.strip() \
        else "unclassified"


def _checks_states(record: dict):
    """The record's check declaration, reduced to states for the index.

    `ran`, `failed`, `not_run` — never the prose reason, which stays in the
    record where the evidence lives. None when the record carries no
    declaration, which is not the same as every pass having run: it is a
    record whose finding count nothing stands behind. Records sealed before
    the declaration existed read None, and that is how they are found.
    """
    checks = record.get("checks")
    if not isinstance(checks, dict) or not checks:
        return None
    out = {}
    for name, state in checks.items():
        s = str(state).strip().lower()
        if s.startswith("not run"):
            out[str(name)] = "not_run"
        elif s in ("ran", "failed"):
            out[str(name)] = s
        else:
            out[str(name)] = "unrecognised"
    return out


def _gate_counts(record: dict) -> dict:
    """Integer counts of the interlock's decisions in one record.

    Two sources, because two mechanisms hold calls. The in-process gate
    writes decision steps named gate_hold:, gate_override: and gate_pass:
    into the trace. The recording proxy records each hold as a signed
    intervention of kind "interlock", one per held tool, and has no override
    path; it does not record calls it passes, so for a proxy-sealed record
    "passes" is None — not recorded — rather than a zero it cannot vouch for.
    """
    holds = overrides = passes = 0
    for st in record.get("trace") or []:
        if not isinstance(st, dict) or st.get("kind") != "decision":
            continue
        name = str(st.get("name") or "")
        if name.startswith("gate_hold:"):
            holds += 1
        elif name.startswith("gate_override:"):
            overrides += 1
        elif name.startswith("gate_pass:"):
            passes += 1
    for iv in record.get("interventions") or []:
        if isinstance(iv, dict) and iv.get("kind") == "interlock":
            holds += max(1, len(iv.get("held_tools") or []))
    return {"holds": holds, "overrides": overrides,
            "passes": None if "proxy" in record else passes}


def _model_recorded(record: dict) -> dict:
    """Which kinds of model evidence one record carries, as flags only.

    Two claims, never merged: the model string the provider's own response
    reported, and the model the integrator declared. Nothing here is ever
    inferred from how the output reads.
    """
    return {"provider_reported": bool(record.get("model_provider_reported")),
            "integrator_declared": bool(record.get("model_integrator_declared"))}


def access_signature_summary(rows, problems=None) -> dict:
    """Check every signed access-log entry. Counts, by what can be shown:

      verified      the Ed25519 signature over the entry hash checks against
                    the public key recorded in the entry, and that key's id
                    matches the actor_key_id the entry names;
      invalid       a signature is present and does not check — a problem;
      unverifiable  signed before public keys were recorded in entries, so
                    nothing in the log can check it. Never counted as signed.

    A verified signature shows the holder of that key wrote the entry. Who
    holds the key is a matter of enrolment, which the log cannot show."""
    import hashlib as _hl
    from attest import _unb64
    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PublicKey)
    from cryptography.exceptions import InvalidSignature
    out = {"verified": 0, "invalid": 0, "unverifiable": 0}
    for e in rows:
        if not isinstance(e, dict) or not e.get("actor_sig"):
            continue
        pub_b64 = e.get("actor_pub")
        if not pub_b64:
            out["unverifiable"] += 1
            continue
        try:
            # attest._b64 is URL-safe base64 without padding
            raw = _unb64(pub_b64)
            if _hl.sha256(raw).hexdigest()[:12] != e.get("actor_key_id"):
                raise ValueError("key id does not match the recorded key")
            Ed25519PublicKey.from_public_bytes(raw).verify(
                _unb64(e["actor_sig"]), str(e.get("entry_hash")).encode())
            out["verified"] += 1
        except (InvalidSignature, ValueError, TypeError, AttributeError):
            out["invalid"] += 1
            if problems is not None:
                problems.append(
                    f"access-log entry {str(e.get('entry_hash'))[:12]} carries "
                    f"a signature that does not verify")
    return out


def key_id(key: bytes) -> str:
    """A fingerprint that names a key without being any part of it. Used to
    DECLARE which key wraps what, so nothing is ever identified by trying
    keys against ciphertext to see which one works."""
    return hashlib.sha256(b"aissay-key-id:v1\x00" + key).hexdigest()[:16]


def _now():
    return datetime.datetime.now(UTC).isoformat()


def store_path(argv=None) -> str:
    """Which store a command should read.

    Order: an explicit --store on the command line, then AISSAY_STORE, then
    the default. Three separate commands used to hardcode the default, so an
    operator with a store anywhere else could not point them at it — the
    workaround was to write Python by hand, which is not an interface.
    """
    import os as _os, sys as _sys
    argv = _sys.argv if argv is None else argv
    if "--store" in argv:
        i = argv.index("--store")
        if i + 1 < len(argv):
            return argv[i + 1]
    return _os.environ.get("AISSAY_STORE", "evidence")


def lock_backend() -> str | None:
    """Which mechanism will serialise writes here: 'fcntl', 'msvcrt', None.

    Named rather than boolean because the two behave differently and a
    reader debugging a stuck write needs to know which one they are
    looking at. `fcntl.flock` waits indefinitely for the lock;
    `msvcrt.locking(LK_LOCK, ...)` retries for about ten seconds and then
    raises. Those are not the same promise, and pretending otherwise is
    how a platform difference becomes a mystery.
    """
    try:
        import fcntl                                         # noqa: F401
        return "fcntl"
    except ImportError:
        pass
    try:
        import msvcrt                                        # noqa: F401
        return "msvcrt"
    except ImportError:
        return None


def lock_mechanism_available() -> bool:
    """Whether a write lock can be taken on this platform.

    Asked BEFORE a store is opened, so a platform that cannot serialise
    writes never gets as far as generating a master key. The first version
    checked at write time, which was correct and still left key material
    on disk after refusing — a store that cannot be used, with a secret in
    it, is residue nobody asked for.
    """
    return lock_backend() is not None


class LockUnavailable(RuntimeError):
    """Raised when a write cannot be serialised, so it is not attempted.

    Its own type rather than a bare RuntimeError, because a caller that
    wants to distinguish "this store is busy or unsupported" from "this
    record is malformed" has to be able to, and catching RuntimeError
    would swallow both.
    """


# THE HOSTED SERVER CHOOSES A STORE'S KEY BY ITS PATH, IN CODE.
#
# On the hosted server every store belongs to one person and is wrapped by
# that person's key (hosted.py). Passing the right backend at each of the
# dozen places a store is opened would be a dozen chances to pass the wrong
# one, or none — and a store opened with none falls through to the disk
# provider and mints a clear key beside a person's records. So the hosted
# server installs ONE resolver here, and every SecureStore asks it first.
#
# Set in code by hosted.enable(), never from the environment (kms.py: a
# variable that could reroute keys is a spoofable control). The resolver
# may refuse — a path outside the tenants, or another tenant's path while
# serving this one — and the refusal happens before anything is created.
# With no resolver installed, which is every single-operator mode, nothing
# here changes.
_KEY_RESOLVER = None


def set_key_resolver(fn) -> None:
    """Install (or, with None, remove) the per-path key resolver:
    fn(path) -> (kms backend, key_ref), or raise to refuse the store."""
    global _KEY_RESOLVER
    _KEY_RESOLVER = fn


class SecureStore:
    def __init__(self, path="evidence", master_key: bytes | None = None,
                 actor: str | None = None, create: bool | None = None,
                 identity_key: str | None = None,
                 attribution: str | None = None,
                 kms=None, kms_key_ref: str | None = None,
                 kms_bind_context: bool = True,
                 require_signed_reads: str | None = None):
        # BEFORE ANYTHING IS CREATED. Refusing here rather than at the
        # first write means a platform without the mechanism leaves no
        # directory, no key file and no secret behind.
        if not lock_mechanism_available():
            raise LockUnavailable(
                f"refusing to open {path}: no working write lock on this "
                f"platform (fcntl is unavailable, and no substitute is "
                f"wired up yet). Two uncoordinated writers would fork the "
                f"chain, and every entry after the fork would fail "
                f"verification through nobody's fault. Nothing has been "
                f"created.")
        self.dir = pathlib.Path(path)
        # Asked even when a key is passed in: the resolver is also where the
        # hosted server refuses a path that is not the caller's to open.
        if _KEY_RESOLVER is not None:
            _resolved = _KEY_RESOLVER(self.dir)
            if kms is None and master_key is None:
                kms, kms_key_ref = _resolved
        # A KMS backend is an object passed in code, never a name read from
        # the environment: an environment variable that could swap the store
        # onto a stub backend is a spoofable control (see kms.py).
        self._kms = kms
        self._kms_key_ref = kms_key_ref
        self._kms_bind = bool(kms_bind_context)
        self._next_master = None
        self._fault = None
        # Creating a store is a deliberate act, not something that happens
        # because a path was mistyped or a folder was not copied yet. Reading
        # commands pass create=False; a silently-invented empty store is how a
        # later `cp -R evidence .` lands INSIDE the wrong directory, and how a
        # missing store looks identical to an empty one. Both have happened.
        if create is False and not self.dir.exists():
            raise FileNotFoundError(
                f"no store at {self.dir}. Nothing was created — a command that "
                f"reads records should not invent an empty store, because the "
                f"next copy lands inside it. If this is a new store, make it "
                f"explicitly:  python3 -c \"from store import SecureStore; "
                f"SecureStore('{self.dir}', create=True)\"")
        # A NEW STORE IS ITS OWNER'S ALONE (20.13.0). The keys always were.
        # The chain and the access log held no content and were readable by
        # anybody with an account on the computer: when things happened, and
        # the reasons people gave for reading. An existing store is left as
        # its operator set it.
        self.dir.mkdir(mode=0o700, exist_ok=True)
        self.chain_path = self.dir / "chain.jsonl"
        self.access_path = self.dir / "access.jsonl"
        self.keys_path = self.dir / "keys.json"
        self.blobs = self.dir / "blobs"
        self.blobs.mkdir(mode=0o700, exist_ok=True)
        self.actor = actor or getpass.getuser()
        # The actor is whatever the caller typed, or the OS username. That is
        # a claim about who is reading, not proof of it — and in a store whose
        # entire premise is that an account is not evidence, an access log
        # that takes the reader's word for their own name is the same failure
        # one level down. It cannot be fixed by asking harder: the fix is a
        # signature. When an identity key is supplied, each access entry is
        # signed with it and attribution becomes checkable; without one, every
        # entry is marked self-asserted so a reader is never misled about
        # which kind of claim they are holding.
        # Attribution is ON by default. The access log's whole purpose is to
        # say who read what, and a default that records a typed name makes
        # the weaker claim the normal one — which is how an evidence layer
        # ends up mostly holding assertions. If an identity key is
        # configured, reads are signed; if none is configured, the operator
        # must decline attribution EXPLICITLY, and that declining is itself
        # logged. An unattributed read is then a recorded choice rather than
        # a silent default.
        self._identity_key = None
        self._identity_id = None
        self._attribution = (attribution
                             or os.environ.get("AISSAY_ATTRIBUTION")
                             or "default")
        if not identity_key and self._attribution != "none":
            env_key = os.environ.get("AISSAY_IDENTITY_KEY")
            if env_key:
                identity_key = env_key
            else:
                guess = pathlib.Path(self.dir) / "identity.key"
                if guess.exists():
                    identity_key = str(guess)
        if identity_key:
            try:
                from cryptography.hazmat.primitives.asymmetric.ed25519 import (
                    Ed25519PrivateKey)
                import hashlib as _hl
                # THE LONG SPELLING, ON EVERY BUILD. `public_bytes_raw`
                # arrived in cryptography 38; an iPhone carries 3.4.8 and
                # will, because the library has needed Rust since 35.0.
                # This line was where the product stopped working there —
                # not the tests that reported it. Same bytes, same
                # identity id, checked against the short form wherever
                # the short form exists. See rawkey.py and D59.
                from rawkey import public_raw as _pubraw
                raw = pathlib.Path(identity_key).read_bytes()
                self._identity_key = Ed25519PrivateKey.from_private_bytes(raw)
                self._identity_id = _hl.sha256(
                    _pubraw(self._identity_key.public_key())
                ).hexdigest()[:12]
            except Exception as e:                       # noqa: BLE001
                raise ValueError(
                    f"identity_key was supplied but could not be loaded "
                    f"({type(e).__name__}). Refusing to fall back to an "
                    f"unsigned actor: a caller who asked for attributable "
                    f"access should not silently get the unattributable "
                    f"kind.") from e
        self._declined_logged = False
        self._explicit_master = master_key is not None
        self.master = master_key or self._load_master()
        self._check_key_declaration()
        # cached tips: appending was O(chain length) per write because the
        # whole file was re-read to find the previous hash. Invalidated by
        # the lock on write; refreshed lazily.
        self._chain_tip_cache = None
        self._access_tip_cache = None
        # DECLARED AT CREATION, not at first write. Declaring at first write
        # left a window: create a store, copy another store's key file over
        # it before anything is written, and the first write blessed the
        # foreign key as this store's own. An empty, undeclared store opened
        # through its provider is declared now, so a key swapped in later is
        # refused like any other undeclared key.
        if (not self._explicit_master and self.key_state() is None
                and not self._keys()):
            self._ensure_declared()
        # An uncommitted ceremony resumes on open. The sweep is idempotent
        # because every record declares the key it is wrapped under.
        if self._ceremony() is not None:
            self._resume_ceremony()
        if require_signed_reads is not None:
            self._declare_read_policy(require_signed_reads)

    @contextlib.contextmanager
    def _lock(self):
        """Advisory write lock. Two uncoordinated writers both computing a
        prev_hash from the same tip fork the chain — every entry after the
        fork fails verify() through no one's malice. Single-host only.

        NO LOCK MEANS NO WRITE.

        This used to import fcntl and, on ImportError, do nothing — the
        comment said "non-POSIX: best effort". That is D13's shape: an
        integrity property switched off while every surface reports fine.
        A store on a platform without the mechanism would take concurrent
        writes, fork its own chain, and only say so later, at verify, in a
        way that looks like tampering rather than like us.

        Integrity over availability. A write that cannot be serialised is
        refused, and the refusal names what is missing. "Best effort" is
        not a phrase that belongs within a mile of an evidence chain.
        """
        # REENTRANT WITHIN ONE STORE OBJECT. `put()` now holds this across
        # the whole write, and the things it calls — `_ensure_declared`,
        # `_append` — take it too. flock is per open file description, so a
        # second acquire on a second handle in the same process does not
        # pass: it waits, forever, on a lock this process already holds.
        # The depth counter is what makes the outer hold possible at all.
        # PER THREAD, NOT PER OBJECT. Cupel serves from ThreadingHTTPServer, so
        # two requests share one store object. The depth counter alone let a
        # second THREAD, arriving while the first held the lock, see depth > 0
        # and take itself for the holder; when the first left, the depth fell
        # to 0 under the second and `_save_keys` refused — a raw RuntimeError
        # on the Notes page (19.9.74). An RLock serialises threads in this
        # process and is re-entrant for the thread that holds it, so the
        # depth counter below only ever sees one thread at a time; flock
        # still serialises processes.
        if not hasattr(self, "_thread_lock"):
            import threading
            self._thread_lock = threading.RLock()
        with self._thread_lock:
            if getattr(self, "_lock_depth", 0):
                self._lock_depth += 1
                try:
                    yield
                finally:
                    self._lock_depth -= 1
                return
            backend = None
            lf = (self.dir / ".lock").open("a", encoding="utf-8")
            try:
                backend = lock_backend()
                if backend == "fcntl":
                    import fcntl
                    fcntl.flock(lf, fcntl.LOCK_EX)
                elif backend == "msvcrt":
                    # WINDOWS, AND NOT THE SAME PROMISE AS flock.
                    #
                    # `msvcrt.locking` locks a BYTE RANGE from the current
                    # file position, so the position is set explicitly rather
                    # than inherited from the "a" mode's append semantics —
                    # locking a different byte in each process locks nothing.
                    #
                    # LK_LOCK retries for about ten seconds and then raises,
                    # where flock waits. A bounded wait is a different
                    # contract and it is written down here rather than
                    # discovered by someone watching a write fail under load.
                    # The raise becomes a refusal, never a silent write.
                    #
                    # UNPROVEN UNTIL THE ACCEPTANCE RUN. This branch has never
                    # executed: there is no Windows machine in this project.
                    # `windows_acceptance.py` keeps the chain-lock row at "not
                    # yet run" until a two-process contention test says
                    # otherwise, because a lock proven on Linux proves the
                    # Linux branch.
                    import msvcrt
                    lf.seek(0)
                    try:
                        msvcrt.locking(lf.fileno(), msvcrt.LK_LOCK, 1)
                    except OSError as e:
                        raise LockUnavailable(
                            f"refusing to write: could not take the write lock "
                            f"within the time msvcrt allows ({e}). Another "
                            f"writer is holding it, or a stale handle is. Two "
                            f"uncoordinated writers would fork the chain, so "
                            f"the record is not written."
                        ) from e
                else:
                    raise LockUnavailable(
                        "refusing to write: no working write lock on this "
                        "platform (neither fcntl nor msvcrt is available). "
                        "Two uncoordinated writers would fork the chain, and "
                        "every entry after the fork would fail verification "
                        "through nobody's fault. A record that cannot be "
                        "written safely is not written.")
                # drop a cache only if the file grew under someone else's pen —
                # unconditional invalidation would re-read the whole chain per
                # append, which is the O(n²) this cache exists to remove
                if self._fsize(self.chain_path) != getattr(self, "_chain_size", -1):
                    self._chain_tip_cache = None
                if self._fsize(self.access_path) != getattr(self, "_access_size", -1):
                    self._access_tip_cache = None
                self._lock_depth = 1
                yield
            finally:
                self._lock_depth = 0
                # flock is released by the close. A byte-range lock is
                # released explicitly first: leaving it to the close works on
                # CPython today and is not something the documentation
                # promises, and an evidence chain is the wrong place to find
                # out.
                if backend == "msvcrt":
                    try:
                        import msvcrt
                        lf.seek(0)
                        msvcrt.locking(lf.fileno(), msvcrt.LK_UNLCK, 1)
                    except OSError:
                        pass                  # the close below still releases
                lf.close()

        # -- master key -------------------------------------------------------
        # -- key providers ----------------------------------------------------
        #
        # The master key arrives through a provider rather than from a hardcoded
        # file read. This is a SEAM, not an integration: `disk` is the default
        # and behaves exactly as before, and `env` exists to prove the seam
        # carries a key that never touches this filesystem. NO CLOUD KMS
        # INTEGRATION EXISTS. The seam means one could be added without
        # rewriting the store; it does not mean one is written, and a pilot
        # sentence like "we support your KMS" is true about the architecture and
        # false about the feature until someone writes the provider.
        #
        # Providers are named in AISSAY_KEY_PROVIDER — except `kms`, whose
        # backend is an object passed in code and is never selected by name from
        # the environment (see kms.py). An unknown name is refused
        # rather than silently falling back to disk: a deployment that believes
        # it is using an external key manager and is quietly using a local file
        # is worse off than one that fails to start.

    def _provider_disk(self) -> bytes:
        kf = self.dir / "master.key"
        if kf.exists():
            return base64.urlsafe_b64decode(kf.read_bytes())
        # Never invent a key beside a store that already has one. Opening a
        # passphrase or kms store without naming its provider used to fall
        # through to here and write a fresh clear master.key next to the
        # real one — a second key that decrypts nothing, in the clear.
        for other, how in (("master.key.os", "AISSAY_KEY_PROVIDER=computer, or "
                            "with that variable left alone"),
                           ("master.key.wrapped", "AISSAY_KEY_PROVIDER="
                            "passphrase"),
                           ("master.key.kms", "the kms provider, in code: "
                            "SecureStore(path, kms=<backend>, kms_key_ref=...)")):
            if (self.dir / other).exists():
                raise ValueError(
                    f"{self.dir} is sealed by another provider ({other} "
                    f"exists). Open it with {how}. Refusing to create a "
                    f"second, clear key beside it.")
        if self._keys():
            raise ValueError(
                f"{self.dir} holds records but no master.key. Refusing to "
                f"generate a new key over them: it would decrypt nothing. "
                f"Restore the key, or open the store with its provider.")
        key = AESGCM.generate_key(bit_length=256)
        util.write_whole(kf, base64.urlsafe_b64encode(key))      # the owner's alone from the moment it exists, and on the disk
        util.protect_file(kf)
        print(f"[store] generated master key at {kf} — back this up, losing it loses everything")
        return key

    def _provider_env(self) -> bytes:
        """A key injected by the surrounding environment, never written here.

        This is the shape any external key manager takes from the store's
        point of view: something else holds the key, hands it over at start,
        and no copy is persisted locally. It generates nothing — a provider
        that invents a key when the environment forgot to supply one would
        turn a configuration error into a new, empty store.
        """
        env = os.environ.get("AISSAY_MASTER_KEY")
        if not env:
            raise ValueError(
                "AISSAY_KEY_PROVIDER=env but AISSAY_MASTER_KEY is unset. "
                "Refusing to fall back to a local key: a store that silently "
                "generates its own key when an external one was expected is "
                "a store nobody can decrypt afterwards.")
        return base64.urlsafe_b64decode(env)

    def _log_unlock(self, ok: bool, channel=None):
        """Who tried to open this store, and when — in the clear, on purpose.

        A refused passphrase currently vanishes into an exit code, which
        means an attacker guessing at an evidence store leaves no evidence.
        The access log cannot hold this: reading it needs the key the attempt
        failed to produce. So the attempts live beside the store in
        plaintext, hash-chained so entries cannot be removed without breaking
        the chain.

        Nothing secret goes in: no passphrase, no derived material, not even
        a hash of one — a hash of a low-entropy secret is a crackable secret.
        What is recorded is that an attempt happened, whether it succeeded,
        through which channel, and by which operating-system user.
        """
        import getpass as _gp, socket
        p = self.dir / "unlock_attempts.jsonl"
        try:
            prev = ""
            if p.exists():
                lines = [l for l in p.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]
                if lines:
                    prev = hashlib.sha256(lines[-1].encode()).hexdigest()
            entry = {
                "at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "unlocked": bool(ok),
                "channel": channel or "unknown",
                "os_user": _gp.getuser(),
                "host": socket.gethostname(),
                "prev": prev,
                "note": ("recorded in the clear because reading the sealed "
                         "log requires the key this attempt was trying to "
                         "obtain. No passphrase or derivative of one is "
                         "stored here."),
            }
            util.add_line(p, json.dumps(entry, sort_keys=True))
            util.protect_file(p)
        except Exception as e:                           # noqa: BLE001
            # Logging must never block a legitimate unlock — but it must not
            # fail silently either. A bare `pass` here hid a NameError for
            # exactly one write, so every attempt after the first vanished
            # while the file looked like it was working.
            print(f"[store] could not record the unlock attempt "
                  f"({type(e).__name__}: {e}). The unlock itself is "
                  f"unaffected; the record of it is missing and this line is "
                  f"the only trace.")

    def _provider_passphrase(self) -> bytes:
        """A master key wrapped under an operator passphrase.

        This is the provider that changes what can honestly be said about
        access control. Under `disk`, the key sits beside the records, so a
        login on the review tools would be theatre — anyone with the
        directory reads the store without one. Under this provider the key on
        disk is ciphertext: possession of the folder is not possession of the
        data, and a credential is genuinely required.

        Scrypt for the derivation, because the threat is an offline attack on
        a stolen folder and memory-hardness is what makes that expensive.
        AES-GCM for the wrapping, so a wrong passphrase fails authentication
        rather than silently producing a wrong key and a store full of
        undecryptable records.

        WHAT THIS IS NOT. It is not a cloud key manager, and it does not give
        you per-user access control or revocation — one passphrase, one
        store, held by whoever operates it. It removes exactly one honest
        limitation, that the key was readable from the directory alone, and
        it should be described as no more than that. For per-user access
        and revocation, the kms provider hands the key to the customer's own
        key manager instead.
        """
        import getpass
        from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
        kf = self.dir / "master.key.wrapped"

        # HOW THE PASSPHRASE ARRIVES IS PART OF THE PROTECTION. An
        # environment variable is readable from /proc/PID/environ by the same
        # user, appears in crash dumps, survives in shell history the moment
        # somebody exports it once, and is inherited by every child process.
        # Preferring that channel would undo most of what wrapping the key
        # buys, so a terminal is asked first and the variable is a fallback
        # for automation that says out loud what it costs.
        # An explicitly set variable wins. Prompting over it would mean a
        # test suite, a cron job or a container that deliberately supplied a
        # passphrase gets an interactive prompt instead and hangs — which is
        # what a first version of this did, on a real terminal, mid-suite.
        # The concern that motivated the prompt was PREFERRING the variable
        # when nobody chose; it was never that a deliberate choice should be
        # overridden.
        pw, how = os.environ.get("AISSAY_PASSPHRASE"), "environment"
        if pw and sys.stdin.isatty() and not SecureStore._warned_env_pass:
            # Once per process. A warning repeated on every store open is a
            # warning people learn to scroll past, which is the same as not
            # having one.
            SecureStore._warned_env_pass = True
            print("[store] using AISSAY_PASSPHRASE. That variable is readable "
                  "from this\n         process's environment by anyone "
                  "running as this user, and lands in\n         crash dumps. "
                  "For an attended session, unset it and be prompted.")
        if not pw and sys.stdin.isatty():
            pw, how = getpass.getpass("AiSSAY store passphrase: "), "prompt"
        if not pw:
            raise ValueError(
                "the passphrase provider found no passphrase: no terminal to "
                "ask on and AISSAY_PASSPHRASE is unset. Refusing to "
                "continue — an unattended process that cannot get the "
                "passphrase must stop rather than quietly fall back to an "
                "unwrapped key.\n"
                "  For automation, AISSAY_PASSPHRASE works and is the weaker "
                "channel: it is\n  readable from the process environment and "
                "appears in crash dumps. Prefer a\n  secret injected at "
                "runtime by the platform over one exported in a shell "
                "profile.")
        self.passphrase_channel = how
        if not pw:
            raise ValueError("an empty passphrase wraps nothing")

        def _derive(salt):
            return Scrypt(salt=salt, length=32, n=2 ** 15, r=8, p=1).derive(
                pw.encode())

        # Kept for the life of this object only, so a re-key ceremony can
        # wrap the successor key under the same passphrase. Never written.
        self._passphrase = pw

        if kf.exists():
            blob = base64.urlsafe_b64decode(kf.read_bytes())
            salt, nonce, ct = blob[:16], blob[16:28], blob[28:]
            try:
                key = AESGCM(_derive(salt)).decrypt(nonce, ct, b"aissay-mk")
            except Exception as e:                       # noqa: BLE001
                self._log_unlock(False, how)
                raise ValueError(
                    "the passphrase did not unwrap the master key. This is "
                    "an authentication failure, not a corrupt store: the "
                    "wrapping is authenticated, so a wrong passphrase is "
                    "refused rather than producing a key that would decrypt "
                    "nothing correctly.\n"
                    f"  The attempt is recorded in "
                    f"{self.dir}/unlock_attempts.jsonl.") from e
            # Logged before returning: an `else` on a try whose body returns
            # never runs, which silently meant only failures were recorded —
            # a log of attempts that omits the successful ones tells half a
            # story, and the half it omits is who actually got in.
            self._log_unlock(True, how)
            return key

        if (self.dir / "master.key").exists():
            raise ValueError(
                f"{self.dir}/master.key exists in the clear. Wrap it before "
                f"switching providers, or this would create a second, "
                f"different key and orphan every existing record:\n"
                f"    python3 store.py --wrap-key --store {self.dir}")
        key = AESGCM.generate_key(bit_length=256)
        salt, nonce = os.urandom(16), os.urandom(12)
        ct = AESGCM(_derive(salt)).encrypt(nonce, key, b"aissay-mk")
        util.write_whole(kf, base64.urlsafe_b64encode(salt + nonce + ct))
        util.protect_file(kf)
        print(f"[store] generated a master key wrapped under your passphrase "
              f"at {kf}.\n         Losing the passphrase loses the store; "
              f"there is no recovery path and that is deliberate.")
        return key

    def _provider_computer(self) -> bytes:
        """The master key kept by the computer: the Mac's Keychain, or
        Windows, for the person's own account (computer_key.py). What is in
        the folder says so, and that is what selects this: no setting does,
        and none can put a store back on a clear key. It makes no key and
        falls back to nothing. Where the key does not come, the try is
        written down beside the store, as for a passphrase."""
        import computer_key
        if not (self.dir / computer_key.FILE).exists():
            raise ValueError(f"the key to {self.dir} is not kept by a computer: there is no {computer_key.FILE} in it")
        self.kms_backend_kind = computer_key.kept_by(self.dir)
        try:
            key = computer_key.key_of(self.dir)
        except computer_key.Kept:
            self._log_unlock(False, "computer")
            raise
        computer_key.opened(self.dir, key)
        return key

    def _kms_context(self, store_id: str) -> dict:
        return {"aissay": "store-master-key", "store_id": store_id}

    def _kms_doc(self, path: pathlib.Path) -> dict:
        doc = json.loads(path.read_text(encoding="utf-8"))
        if doc.get("kind") != "kms_wrapped_key":
            raise ValueError(f"{path.name} does not declare kind "
                             f"'kms_wrapped_key'; refusing to read it")
        return doc

    def _kms_unwrap_doc(self, doc: dict) -> bytes:
        from kms import KMSError, ref_label
        label = ref_label(self._kms_key_ref)
        if doc.get("ref_label") != label:
            raise ValueError(
                f"this store's key was wrapped under {doc.get('ref_label')}; "
                f"the reference supplied is {label}. Refusing to try it.")
        if bool(doc.get("context_bound")) != self._kms_bind:
            raise ValueError(
                f"this store declares context_bound="
                f"{bool(doc.get('context_bound'))}; it was opened with "
                f"kms_bind_context={self._kms_bind}. A binding is declared "
                f"once, at creation, and never inferred afterwards.")
        ctx = self._kms_context(doc["store_id"]) if self._kms_bind else None
        try:
            return self._kms.unwrap(self._kms_key_ref,
                                    base64.b64decode(doc["ciphertext"]), ctx)
        except KMSError as e:
            self._log_unlock(False, f"kms:{e.failure}")
            raise

    def _kms_wrap_doc(self, key: bytes, store_id: str) -> dict:
        from kms import ref_label
        ctx = self._kms_context(store_id) if self._kms_bind else None
        ct = self._kms.wrap(self._kms_key_ref, key, ctx)
        doc = {"kind": "kms_wrapped_key", "schema_version": 1,
               "store_id": store_id, "ref_label": ref_label(self._kms_key_ref),
               "backend_kind": self._kms.kind,
               "context_bound": self._kms_bind,
               "ciphertext": base64.b64encode(ct).decode()}
        # Where the key manager was reached, when the backend declares it.
        # Recorded at creation; the declaration records it for each opening.
        if hasattr(self._kms, "endpoint"):
            doc["endpoint"] = self._kms.endpoint
            doc["endpoint_default"] = getattr(self._kms, "endpoint_default",
                                              None)
        # Read it back before trusting it: a wrap that cannot be unwrapped
        # looks done and locks the store.
        if self._kms_unwrap_doc(doc) != key:
            raise ValueError("the key manager's wrap did not read back as "
                             "the original key; nothing was written")
        return doc

    def _provider_kms(self) -> bytes:
        """The master key wrapped by the customer's own key manager.

        Every failure raises and none falls back: a store that believes it
        is protected by the customer's key manager and quietly opens without
        it is worse off than one that does not open.
        """
        from kms import check_backend
        check_backend(self._kms)
        if not self._kms_key_ref:
            raise ValueError("the kms provider needs kms_key_ref: which key "
                             "in your key manager wraps this store")
        self.kms_backend_kind = self._kms.kind
        self.kms_context_bound = self._kms_bind
        self.kms_endpoint = getattr(self._kms, "endpoint", None)
        self.kms_endpoint_default = getattr(self._kms, "endpoint_default",
                                            None)
        kf = self.dir / "master.key.kms"
        if kf.exists():
            key = self._kms_unwrap_doc(self._kms_doc(kf))
            self._log_unlock(True, "kms")
            return key
        for other in ("master.key", "master.key.wrapped"):
            if (self.dir / other).exists():
                raise ValueError(
                    f"{self.dir}/{other} exists. This store is sealed under "
                    f"another provider; opening it with kms would create a "
                    f"second key and orphan every record. Migration to kms "
                    f"is not built.")
        if self._keys():
            raise ValueError("this store holds records but no key file for "
                             "the kms provider; refusing to create a new key "
                             "over them")
        key = AESGCM.generate_key(bit_length=256)
        doc = self._kms_wrap_doc(key, secrets.token_hex(16))
        util.write_whole(kf, json.dumps(doc, indent=2))
        util.protect_file(kf)
        self._log_unlock(True, "kms:created")
        return key

    PROVIDERS = {"disk": "_provider_disk", "env": "_provider_env",
                 "passphrase": "_provider_passphrase", "kms": "_provider_kms",
                 "computer": "_provider_computer"}
    _warned_env_pass = False

    @staticmethod
    def wrap_existing_key(store_dir, passphrase=None) -> dict:
        """Wrap a store's existing clear key under a passphrase, in place.

        Switching providers on a populated store without this would generate
        a NEW key and orphan every record already sealed — unrecoverably, and
        silently until the first read failed. So the migration exists, it
        keeps the same key, and it verifies the wrap before removing the
        clear copy. The old key is renamed rather than deleted, because a
        migration that cannot be undone in the first five minutes is a
        migration nobody should run.
        """
        import getpass as _gp
        from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
        d = pathlib.Path(store_dir)
        clear, wrapped = d / "master.key", d / "master.key.wrapped"
        if wrapped.exists():
            raise ValueError(f"{wrapped} already exists — this store is "
                             f"already wrapped")
        if not clear.exists():
            raise ValueError(f"no {clear} to wrap")
        pw = passphrase or os.environ.get("AISSAY_PASSPHRASE") or \
            _gp.getpass("new store passphrase: ")
        if not pw:
            raise ValueError("an empty passphrase wraps nothing")
        key = base64.urlsafe_b64decode(clear.read_bytes())
        salt, nonce = os.urandom(16), os.urandom(12)
        dk = Scrypt(salt=salt, length=32, n=2 ** 15, r=8, p=1).derive(
            pw.encode())
        blob = salt + nonce + AESGCM(dk).encrypt(nonce, key, b"aissay-mk")
        util.write_whole(wrapped, base64.urlsafe_b64encode(blob))
        util.protect_file(wrapped)
        # Verify before touching the original. A wrap that cannot be read
        # back is worse than no wrap: it looks done and locks the store.
        check = base64.urlsafe_b64decode(wrapped.read_bytes())
        s2, n2, ct2 = check[:16], check[16:28], check[28:]
        dk2 = Scrypt(salt=s2, length=32, n=2 ** 15, r=8, p=1).derive(
            pw.encode())
        if AESGCM(dk2).decrypt(n2, ct2, b"aissay-mk") != key:
            wrapped.unlink(missing_ok=True)
            raise ValueError("the wrapped key did not read back as the "
                             "original; nothing was changed")
        backup = d / "master.key.pre-wrap"
        clear.rename(backup)
        return {"wrapped": str(wrapped), "old_key_moved_to": str(backup),
                "note": "the same key was kept, so every existing record "
                        "still decrypts. Set AISSAY_KEY_PROVIDER=passphrase. "
                        "Delete the pre-wrap copy once you have confirmed a "
                        "read — until then it is your way back."}

    def _load_master(self) -> bytes:
        # An explicitly supplied AISSAY_MASTER_KEY has always taken
        # precedence; that behaviour is preserved so existing deployments do
        # not change meaning under them.
        name = os.environ.get("AISSAY_KEY_PROVIDER")
        if self._kms is not None:
            if name and name != "kms":
                raise ValueError(
                    f"a KMS backend was passed in code and "
                    f"AISSAY_KEY_PROVIDER={name!r} names a different provider. "
                    f"Refusing to choose between them.")
            name = "kms"
        elif name == "kms":
            raise ValueError(
                "AISSAY_KEY_PROVIDER=kms, but no backend was passed. The kms "
                "provider is never selected from the environment: pass "
                "kms=<backend> and kms_key_ref=... to SecureStore in code. An "
                "environment switch that could select a stub backend would be "
                "a spoofable control.")
        if not name:
            # THE FOLDER SAYS WHO KEEPS ITS KEY (20.17.0). A person gives the key to their computer once, and every program
            # that opens the log has to know it without being told. Where both are there a move was stopped in the middle,
            # and the file opens it as it always did.
            moved = False
            if (self.dir / "master.key.os").exists():
                import computer_key
                moved = computer_key.kept_by(self.dir) != "folder"
            name = "env" if os.environ.get("AISSAY_MASTER_KEY") else "computer" if moved else "disk"
        if name not in self.PROVIDERS:
            raise ValueError(
                f"unknown key provider {name!r}. Known: "
                f"{', '.join(sorted(self.PROVIDERS))}. Refusing to guess — a "
                f"deployment that believes it uses an external key manager "
                f"and quietly uses a local file is worse off than one that "
                f"does not start.")
        self.key_provider = name
        return getattr(self, self.PROVIDERS[name])()

    # -- key registry (per-record keys, wrapped by master) ----------------
    def _keys(self) -> dict:
        key = self._fkey(self.keys_path)
        cached = getattr(self, "_keys_cache", None)
        if cached is not None and cached[0] == key and key is not None:
            return cached[1]
        k = json.loads(self.keys_path.read_text(encoding="utf-8")) if self.keys_path.exists() else {}
        self._keys_cache = (key, k)
        return k

    def _save_keys(self, k):
        # THE WRITE LOCK IS REQUIRED HERE, and this is the class mechanism
        # rather than a note. Writing this file is a read-modify-write of
        # the whole registry: two writers both read, both write, and one
        # key is gone — the record sealed, its content unrecoverable.
        #
        # `put` was fixed first and that covered ONE caller. `rekey_stage`,
        # `rekey_sweep`, `rekey_quarantine` and `delete` all rewrite this
        # file too, and a re-key rewrites EVERY record's key, so the same
        # race there loses keys wholesale. Refusing here is what makes a
        # missed caller a loud failure instead of a silent loss. See D75.
        if not getattr(self, "_lock_depth", 0):
            raise RuntimeError(
                "refusing to write the key registry without the write "
                "lock. This file is read, modified and written whole, so "
                "an unserialised writer silently drops another writer's "
                "key and the record it belongs to can never be decrypted "
                "again. Wrap the caller in `with self._lock():`.")
        # Atomic replace. A crash mid-rewrite of this file previously lost the
        # wrapped DEK for EVERY record at once — total, unrecoverable data loss
        # from one badly-timed interruption of the smallest write in the system.
        # ONE TEMP FILE PER WRITER. This used a single fixed name, so two
        # processes writing at once both created `keys.json.tmp`, one
        # renamed it into place, and the other's `os.replace` raised
        # FileNotFoundError on a file that had just been moved out from
        # under it. Reproduced with three concurrent writers. See D75.
        # AND ON THE DISK BEFORE IT IS MOVED (20.13.0). A process that is
        # stopped was provided for; a computer whose power goes was not. The
        # move can reach the disk before what was moved does, and then every
        # record's key is an empty file.
        util.write_whole(self.keys_path, json.dumps(k, indent=2))
        util.protect_file(self.keys_path)
        # the registry this process just wrote is the registry it will read
        # next; another process's write changes the file key and re-reads
        self._keys_cache = (self._fkey(self.keys_path), dict(k))

    def _wrap(self, dek: bytes, master: bytes | None = None) -> str:
        n = secrets.token_bytes(12)
        return base64.b64encode(
            n + AESGCM(master or self.master).encrypt(n, dek, None)).decode()

    def _unwrap(self, wrapped: str, master: bytes | None = None) -> bytes:
        raw = base64.b64decode(wrapped)
        return AESGCM(master or self.master).decrypt(raw[:12], raw[12:], None)

    @staticmethod
    def _norm_entry(run_id, e) -> dict:
        """A registry entry, in its declared form. Stores written before
        declarations hold a bare string; that is read as 'wrapped under the
        key in force before any ceremony', which is the only thing it can
        mean, and a ceremony's first act is to write that down."""
        if isinstance(e, str):
            return {"wrapped": e, "key_id": None, "blob": f"{run_id}.bin"}
        # (the registry names files in one folder, and only there)
        return {"wrapped": e["wrapped"], "key_id": e.get("key_id"),
                "blob": util.as_name(e.get("blob") or f"{run_id}.bin", "the file of a record in this store", 260)}

    def _master_for(self, declared: str | None) -> bytes:
        """The key a record DECLARES it is wrapped under. Never a guess."""
        mine = key_id(self.master)
        if declared is None or declared == mine:
            return self.master
        if self._next_master is not None and declared == key_id(
                self._next_master):
            return self._next_master
        raise ValueError(
            f"this record declares it is wrapped under key {declared}; this "
            f"process holds {mine}"
            + (f" and {key_id(self._next_master)}" if self._next_master
               else "") + ". Refusing to try keys against it.")

    # -- which key, and which provider, sealed this store -------------------
    @property
    def _state_path(self) -> pathlib.Path:
        return self.dir / "key_state.json"

    def _provider_declaration(self) -> dict:
        name = ("explicit" if self._explicit_master
                else getattr(self, "key_provider", "unknown"))
        return {"name": name,
                "backend_kind": getattr(self, "kms_backend_kind", None),
                "context_bound": getattr(self, "kms_context_bound", None),
                "endpoint": getattr(self, "kms_endpoint", None),
                "endpoint_default": getattr(self, "kms_endpoint_default",
                                            None)}

    def key_state(self) -> dict | None:
        p = self._state_path
        if not p.exists():
            return None
        st = json.loads(p.read_text(encoding="utf-8"))
        if st.get("kind") != "key_state":
            raise ValueError("key_state.json does not declare kind "
                             "'key_state'; refusing to read it")
        return st

    def _write_state(self, st: dict) -> None:
        util.write_whole(self._state_path, json.dumps(st, indent=2))
        util.protect_file(self._state_path, quiet=True)

    def _check_key_declaration(self) -> None:
        """Refuse a key this store does not declare. A retired key — from a
        grant, a custody share, an old environment variable or a backup —
        opens nothing after a re-key, and says why."""
        st = self.key_state()
        if st is None:
            return
        mine = key_id(self.master)
        allowed = {st["current_key_id"]}
        cer = self._ceremony()
        if cer is not None:
            allowed.add(cer["new_key"]["key_id"])
        if mine not in allowed:
            raise ValueError(
                f"this key does not open this store. The store is sealed "
                f"under key {st['current_key_id']}; the key supplied is "
                f"{mine}. If the store has been re-keyed, the key you hold "
                f"was retired at that ceremony and opens nothing now.")

    def _ensure_declared(self) -> None:
        """Written once, at the first write under this code: which key and
        which provider sealed the store, in the chain, so a reviewer asking
        'prove the key manager was used' reads a declaration rather than an
        inference."""
        if self.key_state() is not None:
            return
        # A store that predates declarations and already holds records is
        # declared only under a key that PROVABLY opens them: one that
        # unwraps an existing record key. Otherwise a foreign key would be
        # written down as this store's own at its next write.
        keys = self._keys()
        if keys:
            rid, e = next(iter(keys.items()))
            try:
                self._unwrap(self._norm_entry(rid, e)["wrapped"])
            except Exception as ex:                          # noqa: BLE001
                raise ValueError(
                    f"refusing to declare this key for {self.dir}: it does "
                    f"not open the records already in the store (tried "
                    f"{rid}). A foreign key must never be written down as "
                    f"the store's own.") from ex
        decl = self._provider_declaration()
        kid = key_id(self.master)
        self._append({"type": "key_declaration", "kind": "key_declaration",
                      "schema_version": 1, "at": _now(), "actor": self.actor,
                      "key_id": kid, "provider": decl})
        self._write_state({"kind": "key_state", "schema_version": 1,
                           "current_key_id": kid, "provider": decl,
                           "declared_at": _now()})

    # -- re-key ceremony ----------------------------------------------------
    #
    # Revoke = re-key. A departed holder, a leaked backup or a compromised
    # key is only answered by moving every record under a new key and
    # retiring the old one. Three states and no others:
    #
    #   stage    the successor key is generated, sealed through the same
    #            provider, and declared in the chain. Nothing else happens.
    #   sweep    record by record: write the new blob beside the old one,
    #            atomically; then swap the registry entry, atomically; then
    #            remove the old blob. A crash leaves each record whole-old or
    #            whole-new, never torn, and every entry DECLARES its key, so a
    #            half-done sweep is found by reading, never by trying keys.
    #   commit   only when no record remains under the old key and every
    #            record reads back under the new one. Then, and only then,
    #            the old key is destroyed.
    #
    # Writes are refused while a ceremony is open. Reads are not: each record
    # names the key it is under, and both keys are held until commit.
    #
    # WHAT THIS DOES NOT DO. Anyone who copied the old key AND a copy of the
    # old ciphertext before the ceremony can still read that copy. Re-keying
    # protects the store as it is now, not every backup ever taken of it.

    @property
    def _ceremony_path(self) -> pathlib.Path:
        return self.dir / "rekey.json"

    def _ceremony(self) -> dict | None:
        p = self.dir / "rekey.json"
        if not p.exists():
            return None
        c = json.loads(p.read_text(encoding="utf-8"))
        if c.get("kind") != CEREMONY_KIND:
            raise ValueError("rekey.json does not declare kind "
                             f"{CEREMONY_KIND!r}; refusing to act on it")
        if c.get("schema_version") != CEREMONY_SCHEMA_VERSION:
            raise ValueError(f"rekey.json is schema_version "
                             f"{c.get('schema_version')}; this code reads "
                             f"{CEREMONY_SCHEMA_VERSION}")
        return c

    def _refuse_during_ceremony(self, what: str) -> None:
        c = self._ceremony()
        if c is not None:
            raise PermissionError(
                f"{what} refused: re-key ceremony {c['ceremony_id']} is "
                f"open ({c['state']}). Writes resume when it commits.")

    def _fault_point(self, name: str) -> None:
        if self._fault is not None:
            self._fault(name)

    def _next_key_path(self) -> pathlib.Path | None:
        name = getattr(self, "key_provider", None)
        return {"disk": self.dir / "master.key.next",
                "passphrase": self.dir / "master.key.wrapped.next",
                "kms": self.dir / "master.key.kms.next"}.get(name)

    def _current_key_path(self) -> pathlib.Path | None:
        name = getattr(self, "key_provider", None)
        return {"disk": self.dir / "master.key",
                "passphrase": self.dir / "master.key.wrapped",
                "kms": self.dir / "master.key.kms"}.get(name)

    def _seal_next_key(self, key: bytes) -> None:
        """Persist the successor through the SAME provider as the current
        key. A re-key that parked the new key in the clear beside a store
        whose old key was wrapped would be a downgrade dressed as a
        ceremony."""
        name = self.key_provider
        p = self._next_key_path()
        if name == "disk":
            util.write_whole(p, base64.urlsafe_b64encode(key))
        elif name == "passphrase":
            from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
            salt, nonce = os.urandom(16), os.urandom(12)
            dk = Scrypt(salt=salt, length=32, n=2 ** 15, r=8, p=1).derive(
                self._passphrase.encode())
            util.write_whole(p, base64.urlsafe_b64encode(
                salt + nonce + AESGCM(dk).encrypt(nonce, key, b"aissay-mk")))
        elif name == "kms":
            cur = self._kms_doc(self._current_key_path())
            util.write_whole(p, json.dumps(
                self._kms_wrap_doc(key, cur["store_id"]), indent=2))
        else:
            return                        # env: never written here
        util.protect_file(p, quiet=True)

    def _load_next_key(self, cer: dict) -> bytes:
        name = self.key_provider
        want = cer["new_key"]["key_id"]
        if name == "env":
            env = os.environ.get("AISSAY_MASTER_KEY_NEXT")
            if not env:
                raise ValueError(
                    f"re-key ceremony {cer['ceremony_id']} is open and the "
                    f"env provider holds the successor key outside this "
                    f"store. Supply it as AISSAY_MASTER_KEY_NEXT to resume.")
            key = base64.urlsafe_b64decode(env)
        else:
            p = self._next_key_path()
            if not p.exists():
                raise ValueError(f"re-key ceremony {cer['ceremony_id']} is "
                                 f"open but {p.name} is missing; the "
                                 f"successor key cannot be loaded")
            if name == "disk":
                key = base64.urlsafe_b64decode(p.read_bytes())
            elif name == "passphrase":
                from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
                blob = base64.urlsafe_b64decode(p.read_bytes())
                dk = Scrypt(salt=blob[:16], length=32, n=2 ** 15, r=8,
                            p=1).derive(self._passphrase.encode())
                key = AESGCM(dk).decrypt(blob[16:28], blob[28:], b"aissay-mk")
            else:
                key = self._kms_unwrap_doc(self._kms_doc(p))
        if key_id(key) != want:
            raise ValueError(f"the successor key loaded is {key_id(key)}; "
                             f"the ceremony declares {want}. Refusing.")
        return key

    def rekey_stage(self, reason: str, authorised_by: list,
                    new_key: bytes | None = None) -> dict:
        """Generate and seal the successor key, and declare the ceremony.
        Touches no record."""
        with self._lock():
            if self._explicit_master:
                raise ValueError("re-key needs the store opened through its "
                                 "provider, not with a key passed in by hand")
            if self._ceremony() is not None:
                raise ValueError("a re-key ceremony is already open; resume or "
                                 "commit it")
            if self.key_provider == "computer":
                raise ValueError("this store's key is kept by the computer, and the "
                                 "recovery key a person holds is for that key. Put it "
                                 "back first (python3 computer_key.py DIR --unlock), "
                                 "re-key, and lock it again: that makes a new "
                                 "recovery key")
            reason = str(reason or "").strip()
            names = [str(n).strip() for n in (authorised_by or []) if str(n).strip()]
            if not reason or not names:
                raise ValueError("a ceremony needs a reason and at least one "
                                 "named authoriser — an unattributed re-key is "
                                 "the anonymity this codebase exists to end")
            if self.key_provider == "env":
                if new_key is None:
                    raise ValueError("the env provider holds keys outside this "
                                     "store: pass the successor as new_key, and "
                                     "supply it as AISSAY_MASTER_KEY_NEXT on any "
                                     "resume")
            elif new_key is not None:
                raise ValueError("the successor key is generated here for this "
                                 "provider; a key passed in by hand would skip "
                                 "the provider that seals it")
            self._ensure_declared()
            nk = new_key or AESGCM.generate_key(bit_length=256)
            old_id, new_id = key_id(self.master), key_id(nk)
            if old_id == new_id:
                raise ValueError("the successor key is the current key")
            self._seal_next_key(nk)
            # Write down what the bare-string entries always meant, before any
            # of them moves: from here on every record declares its key.
            keys = self._keys()
            if any(isinstance(v, str) for v in keys.values()):
                self._save_keys({r: {**self._norm_entry(r, v), "key_id": old_id}
                                 if isinstance(v, str) else v
                                 for r, v in keys.items()})
            cer = {"kind": CEREMONY_KIND, "schema_version": CEREMONY_SCHEMA_VERSION,
                   "ceremony": "rekey", "ceremony_id": secrets.token_hex(8),
                   "state": "staged", "at": _now(), "actor": self.actor,
                   "authorised_by": names, "reason": reason[:500],
                   "provider": self._provider_declaration(),
                   "old_key": {"key_id": old_id,
                               "composition": {"scheme": "single"}},
                   "new_key": {"key_id": new_id,
                               "composition": {"scheme": "single"}}}
            util.write_whole(self._ceremony_path, json.dumps(cer, indent=2))
            self._append({"type": "key_ceremony", **cer})
            self._next_master = nk
            return cer

    def rekey_sweep(self) -> dict:
        """Move every record still under the old key. Idempotent: run it
        again after any crash and it finishes what is left."""
        with self._lock():
            cer = self._ceremony()
            if cer is None:
                raise ValueError("no re-key ceremony is open")
            if self._next_master is None:
                self._next_master = self._load_next_key(cer)
            old_id, new_id = cer["old_key"]["key_id"], cer["new_key"]["key_id"]
            old_master = self._master_for(old_id)
            # debris from an interrupted blob write: never a record
            for t in self.blobs.glob("*.tmp"):
                t.unlink()
            status = self._status_map()
            moved = 0
            for run_id, raw_entry in list(self._keys().items()):
                ke = self._norm_entry(run_id, raw_entry)
                if ke["key_id"] == new_id:
                    legacy = self.blobs / f"{run_id}.bin"
                    if ke["blob"] != legacy.name and legacy.exists():
                        legacy.unlink()      # the swap landed; the unlink did not
                    continue
                if ke["key_id"] != old_id:
                    raise ValueError(f"{run_id} declares key {ke['key_id']}, "
                                     f"which is neither side of this ceremony")
                src = self.blobs / ke["blob"]
                raw = src.read_bytes()
                try:
                    dek = self._unwrap(ke["wrapped"], old_master)
                    plaintext = AESGCM(dek).decrypt(raw[:12], raw[12:],
                                                    run_id.encode())
                except Exception as e:                       # noqa: BLE001
                    raise ValueError(
                        f"{run_id}: the record does not authenticate under the "
                        f"key it declares. It stays where it is, and the "
                        f"ceremony cannot commit until this is resolved.") from e
                ch = (status.get(run_id) or {}).get("content_hash")
                if ch is None or _sha(plaintext) != ch:
                    raise ValueError(f"{run_id}: content does not match its "
                                     f"chain hash; refusing to re-seal it")
                new_dek = AESGCM.generate_key(bit_length=256)
                nonce = secrets.token_bytes(12)
                dst = self.blobs / f"{run_id}.{new_id}.bin"
                tmp = dst.with_name(dst.name + ".tmp")
                with tmp.open("wb") as f:
                    f.write(nonce + AESGCM(new_dek).encrypt(nonce, plaintext,
                                                            run_id.encode()))
                    f.flush()
                    os.fsync(f.fileno())
                self._fault_point("before_blob_rename")
                os.replace(tmp, dst)
                self._fault_point("after_blob_rename")
                keys = self._keys()
                keys[run_id] = {"wrapped": self._wrap(new_dek, self._next_master),
                                "key_id": new_id, "blob": dst.name}
                self._save_keys(keys)
                self._fault_point("after_registry_swap")
                if src != dst and src.exists():
                    src.unlink()
                moved += 1
            left = self._under_key(old_id)
            return {"moved_now": moved, "remaining_under_old_key": left}

    def rekey_quarantine(self, run_id: str, reason: str, authorised_by: list,
                         acknowledge_unrecoverable: bool = False) -> dict:
        """The named exit for a record that will never authenticate again.

        Without this, one unrestorable record leaves the store write-refused
        forever. With it, the record is taken out of the ceremony by a
        recorded decision, not an improvisation:

          - only while a ceremony is open, and only for a record the store
            itself proves does not authenticate under the key it declares
            (a readable record is refused: the sweep will move it);
          - never for a record under legal hold. Quarantine ends any chance
            of decrypting a backup copy once the old key is destroyed, and a
            held record is exactly the one that chance exists for. Restore
            it from a backup instead;
          - a reason, named authorisers, and an explicit acknowledgement that
            the record becomes unrecoverable at commit;
          - the damaged bytes are MOVED to quarantine/, never deleted — they
            are the evidence that something altered the record;
          - a tombstone in the chain carries the content hash, so the record
            is still proven to have existed, and names the ceremony.
        """
        with self._lock():
            cer = self._ceremony()
            if cer is None:
                raise ValueError("quarantine is part of an open re-key ceremony; "
                                 "none is open")
            reason = str(reason or "").strip()
            names = [str(n).strip() for n in (authorised_by or []) if str(n).strip()]
            if not reason or not names:
                raise ValueError("quarantine needs a reason and at least one named "
                                 "authoriser")
            if not acknowledge_unrecoverable:
                raise ValueError(
                    "quarantine makes this record unrecoverable once the ceremony "
                    "commits: the old key is destroyed, so even a backup copy of "
                    "its blob can never be read again. Pass "
                    "acknowledge_unrecoverable=True to proceed.")
            status = self._status_map()
            entry = status.get(run_id)
            if entry is None or entry.get("deleted"):
                raise KeyError(f"{run_id}: no live record to quarantine")
            if entry.get("legal_hold"):
                raise PermissionError(
                    f"{run_id} is under legal hold. Quarantine would end any "
                    f"chance of reading a backup copy after commit. Restore the "
                    f"record from a backup and re-run the sweep instead.")
            raw_entry = self._keys().get(run_id)
            if raw_entry is None:
                raise ValueError(f"{run_id} has no registry entry")
            ke = self._norm_entry(run_id, raw_entry)
            blob = self.blobs / ke["blob"]
            try:
                dek = self._unwrap(ke["wrapped"], self._master_for(ke["key_id"]))
                raw = blob.read_bytes()
                pt = AESGCM(dek).decrypt(raw[:12], raw[12:], run_id.encode())
                readable = _sha(pt) == entry["content_hash"]
            except Exception:                                    # noqa: BLE001
                readable = False
            if readable:
                raise ValueError(f"{run_id} reads correctly under the key it "
                                 f"declares; the sweep will move it. Quarantine "
                                 f"is only for a record that cannot be read.")
            qdir = self.dir / "quarantine"
            qdir.mkdir(exist_ok=True)
            dest = qdir / f"{run_id}.{ke['key_id']}.bin"
            if blob.exists():
                os.replace(blob, dest)
            keys = self._keys()
            keys.pop(run_id, None)
            self._save_keys(keys)
            tomb = self._append({
                "type": "tombstone", "kind": "record_quarantine",
                "schema_version": 1, "run_id": run_id, "at": _now(),
                "actor": self.actor, "reason": reason[:500],
                "policy": "quarantined_unrecoverable",
                "ceremony_id": cer["ceremony_id"], "authorised_by": names,
                "content_hash": entry["content_hash"],
                "originally_written": entry["at"],
                "declared_key_id": ke["key_id"],
                "quarantined_to": f"quarantine/{dest.name}",
                "note": ("the record did not authenticate under the key it "
                         "declared. Its bytes are kept as evidence; they become "
                         "permanently unreadable when this ceremony commits and "
                         "the old key is destroyed.")})
            self._log_access("quarantine", run_id, reason[:200])
            return tomb

    def _under_key(self, kid: str) -> int:
        return sum(1 for r, v in self._keys().items()
                   if self._norm_entry(r, v)["key_id"] in (kid, None))

    def _retire_old_key(self, cer: dict) -> None:
        """The only place the old key is destroyed, and it refuses to run
        while any record still needs it."""
        if self._under_key(cer["old_key"]["key_id"]):
            raise PermissionError(
                "refusing to destroy the old key: records are still wrapped "
                "under it. Destroying it now would be data loss.")
        nxt, cur = self._next_key_path(), self._current_key_path()
        if nxt is not None and nxt.exists():
            os.replace(nxt, cur)          # the old key file is gone here

    def rekey_commit(self) -> dict:
        cer = self._ceremony()
        if cer is None:
            raise ValueError("no re-key ceremony is open")
        if self._next_master is None:
            self._next_master = self._load_next_key(cer)
        old_id, new_id = cer["old_key"]["key_id"], cer["new_key"]["key_id"]
        left = self._under_key(old_id)
        if left:
            raise PermissionError(f"{left} record(s) are still under the old "
                                  f"key. Run the sweep; commit only when none "
                                  f"remain.")
        committed = [e for e in self._entries()
                     if e.get("type") == "key_ceremony"
                     and e.get("ceremony_id") == cer["ceremony_id"]
                     and e.get("state") == "committed"]
        if not committed:
            # Every live record must read back under the new key before the
            # old one can go: a sweep that wrote something unreadable would
            # otherwise become permanent here.
            status = self._status_map()
            total = 0
            for run_id, raw_entry in self._keys().items():
                ke = self._norm_entry(run_id, raw_entry)
                raw = (self.blobs / ke["blob"]).read_bytes()
                dek = self._unwrap(ke["wrapped"], self._next_master)
                pt = AESGCM(dek).decrypt(raw[:12], raw[12:], run_id.encode())
                if _sha(pt) != (status.get(run_id) or {}).get("content_hash"):
                    raise ValueError(f"{run_id} does not read back under the "
                                     f"new key; refusing to commit")
                total += 1
            gdir = self.dir / "grants"
            voided = {"grants": sorted(p.stem for p in gdir.glob("*.wrap"))
                      if gdir.exists() else [],
                      "custody_shares": (
                "any custody shares made before this ceremony reconstruct "
                "only the retired key"), "files": []}
            quarantined = sorted(
                e["run_id"] for e in self._entries()
                if e.get("type") == "tombstone"
                and e.get("policy") == "quarantined_unrecoverable"
                and e.get("ceremony_id") == cer["ceremony_id"])
            done = {**cer, "state": "committed", "at": _now(),
                    "actor": self.actor,
                    "records": {"total": total, "moved": total,
                                "quarantined": quarantined},
                    "voided": voided}
            self._append({"type": "key_ceremony", **done})
        self._fault_point("after_commit_entry")
        self._retire_old_key(cer)
        self._fault_point("after_retire")
        return self._finish_commit(cer)

    def _finish_commit(self, cer: dict) -> dict:
        new_id = cer["new_key"]["key_id"]
        st = self.key_state() or {"kind": "key_state", "schema_version": 1}
        st.update(current_key_id=new_id, provider=cer["provider"],
                  last_ceremony=cer["ceremony_id"], rekeyed_at=_now())
        self._write_state(st)
        self.master, self._next_master = self._next_master, None
        voided = []
        pre = self.dir / "master.key.pre-wrap"
        if pre.exists():
            pre.unlink()
            voided.append("master.key.pre-wrap")
        # Grants wrapped the retired key. They open nothing now (the key
        # declaration check refuses the key they yield), and grants.py
        # revokes them by name the next time the grant list is read, from
        # key_state.json — so the store does not import the grant layer.
        self._ceremony_path.unlink()
        return {"ceremony_id": cer["ceremony_id"], "state": "committed",
                "current_key_id": new_id, "voided_on_finish": voided}

    def _resume_ceremony(self) -> None:
        cer = self._ceremony()
        if self._explicit_master:
            return                        # a hand-held key does not drive one
        if key_id(self.master) == cer["new_key"]["key_id"]:
            # The key file was promoted before a crash, so the provider now
            # hands over the successor. Finish the commit's tail.
            self._next_master = self.master
            self._finish_commit(cer)
            return
        self._next_master = self._load_next_key(cer)
        committed = any(e.get("type") == "key_ceremony"
                        and e.get("ceremony_id") == cer["ceremony_id"]
                        and e.get("state") == "committed"
                        for e in self._entries())
        if committed:
            self._retire_old_key(cer)
            self._finish_commit(cer)
            return
        try:
            self.rekey_sweep()
        except ValueError as e:
            # A record that will not authenticate stops the ceremony, not the
            # store: every other record stays readable, writes stay refused,
            # and the problem is said out loud rather than swallowed.
            self.ceremony_problem = str(e)
            print(f"[store] re-key ceremony {cer['ceremony_id']} cannot "
                  f"finish: {e}\n         Reads work; writes are refused "
                  f"until the record is restored and the sweep re-run.")

    def ceremonies(self) -> list:
        """Every ceremony state change, from the chain."""
        return [e for e in self._entries() if e.get("type") == "key_ceremony"]

    # -- chain ------------------------------------------------------------
    # -- parse caches -----------------------------------------------------
    # Every get() re-parsed the whole chain (through _status_map) and the
    # whole key registry. One briefing over 300 welfare records took 8.3 s
    # and the cost grew with the square of the log. The caches below are
    # keyed by the file's (size, mtime_ns): a write by this instance or by
    # another process changes the key and the next read re-parses. Nothing
    # is cached across a change, and `_parse_count` lets a test prove it.
    _parse_count = 0

    @staticmethod
    def _fkey(p: pathlib.Path):
        try:
            st = p.stat()
            return (st.st_size, st.st_mtime_ns)
        except OSError:
            return None

    def _entries(self) -> list:
        """Parse the chain, tolerating exactly one torn line at the very end.

        A crash mid-append leaves a partial final line; previously that made
        the entire chain unreadable — one interrupted write locked every
        record. A torn tail is skipped and remembered so verify() can report
        it; a malformed line anywhere else is corruption and still raises.
        Cached per file state (see the note above).
        """
        key = self._fkey(self.chain_path)
        cached = getattr(self, "_entries_cache", None)
        if cached is not None and cached[0] == key and key is not None:
            self._torn_tail = cached[2]
            return cached[1]
        out = self._parse_entries()
        self._entries_cache = (key, out, self._torn_tail)
        self._status_cache = None
        return out

    # -- a write the computer did not finish (20.13.0, D245) ----------------
    #
    # A line that was cut off at the end of the chain was read past, on
    # purpose, so that one interrupted write would not lock every record.
    # The next write then went on in the middle of that line. So the first
    # record after a crash was in no list, and the one after it left a
    # malformed line behind it, after which nothing in the store could be
    # read at all. In the access log the first was already enough.
    #
    # So before anything is added, what was cut off is taken out of the way
    # and kept beside the log, and the next entry says that it was, inside
    # its own hash. And a line this fault has already joined is taken apart
    # when it is read (`chain.after_torn`).
    #
    # Everywhere else a cut-off line is only ended (`util.add_line`). Taking
    # it out shortens the file, and that is for whoever holds the write lock.

    def _set_aside(self, path: pathlib.Path) -> dict | None:
        """Under the write lock, before a line is added to `path`. None when
        the file ends in a whole entry, which is nearly always; else what
        was set aside: {"bytes", "sha256"}. The last line is read, and not
        only the end of it: a computer whose power went can leave a file as
        long as it should be, with nothing in the end of it."""
        try:
            with path.open("rb+") as f:
                size = at = f.seek(0, 2)
                tail = b""
                while at and b"\n" not in tail.rstrip(b"\r\n"):
                    step = min(at, 65536)
                    at -= step
                    f.seek(at)
                    tail = f.read(step) + tail
                torn = tail[tail.rstrip(b"\r\n").rfind(b"\n") + 1:]
                if not torn.strip(b"\r\n"):
                    return None
                text = torn.decode("utf-8", "replace")
                try:
                    whole = is_entry(json.loads(text))
                except ValueError:
                    whole = after_torn(text) is not None
                if whole:
                    if torn[-1:] != b"\n":               # only the end of its line was missing
                        f.seek(0, 2)
                        f.write(b"\n")
                    return None
                note = {"bytes": len(torn), "sha256": _sha(torn)}
                with util.open_own(path.with_suffix(".torn.jsonl")) as side:
                    side.write((json.dumps({"at": _now(), "log": path.name, **note,
                                            "base64": base64.b64encode(torn).decode()}) + "\n").encode("ascii"))
                    util.on_disk(side)
                f.truncate(size - len(torn))
                util.on_disk(f)
                return note
        except FileNotFoundError:
            return None

    def _parse_entries(self) -> list:
        self._torn_tail = False
        self._joined = 0
        type(self)._parse_count += 1
        self._parse_count = type(self)._parse_count
        if not self.chain_path.exists():
            return []
        # (what a power cut leaves need not be text, and is then no entry)
        r = read_entries(self.chain_path.read_text(encoding="utf-8", errors="replace"))
        if r["unreadable"]:
            raise ValueError(f"INTEGRITY FAILURE: line {r['unreadable'][0]} of {self.chain_path.name} is no entry, and "
                             f"entries follow it. An interrupted write does not leave that; something else wrote there")
        self._torn_tail, self._joined = r["torn"], r["joined"]
        return r["entries"]

    def _tip(self) -> str:
        if self._chain_tip_cache is None:
            e = self._entries()
            self._chain_tip_cache = e[-1]["entry_hash"] if e else GENESIS
        return self._chain_tip_cache

    def _append(self, entry: dict) -> dict:
        with self._lock():
            if self._fsize(self.chain_path) != getattr(self, "_chain_size", -1):
                torn = self._set_aside(self.chain_path)
                if torn:
                    entry["after_torn"] = torn
                    self._chain_tip_cache = None
            entry["prev_hash"] = self._tip()
            entry["entry_hash"] = _sha(_canonical({k: v for k, v in entry.items() if k != "entry_hash"}))
            # THE CACHE FOLLOWS THE APPEND. Every put re-parsed the whole
            # chain (the file key changed, so the cache missed): 5,000 puts
            # cost 100 s, quadratic. If the cache matched the file as it was
            # a moment ago, the new entry is added to it — as the JSON round
            # trip of itself, so it is byte-for-byte what a re-parse would
            # give — in a NEW list, so the status map (keyed by identity)
            # rebuilds. Another process's write still changes the file key
            # and still forces a re-parse (19.9.47).
            pre = self._fkey(self.chain_path)
            cached = getattr(self, "_entries_cache", None)
            line = json.dumps(entry, default=str)
            with util.open_own(self.chain_path) as f:
                f.write((line + "\n").encode("utf-8"))
                util.on_disk(f)                          # sealed means it is on the disk, not on its way there
            self._chain_tip_cache = entry["entry_hash"]
            self._chain_size = self._fsize(self.chain_path)
            if cached is not None and cached[0] == pre and pre is not None:
                self._entries_cache = (self._fkey(self.chain_path),
                                       cached[1] + [json.loads(line)], cached[2])
                self._status_cache = None
        return entry

    @staticmethod
    def _fsize(p: pathlib.Path) -> int:
        try:
            return p.stat().st_size
        except OSError:
            return 0

    def _access_tip(self) -> str:
        if self._access_tip_cache is None:
            self._access_tip_cache = GENESIS
            if self.access_path.exists():
                lines = [l for l in self.access_path.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]
                if lines:                                # the last of them is an entry: `_set_aside` has seen to that
                    try:
                        last = json.loads(lines[-1])
                    except ValueError:                   # behind a line that was cut off, as an older version left it
                        last = after_torn(lines[-1])
                    self._access_tip_cache = last["entry_hash"]
        return self._access_tip_cache

    def _log_access(self, action, run_id, note="", **more):
        with self._lock():
            torn = None
            if self._fsize(self.access_path) != getattr(self, "_access_size", -1):
                torn = self._set_aside(self.access_path)
                if torn:
                    self._access_tip_cache = None
            e = {"at": _now(), "actor": self.actor, "action": action,
                 "run_id": run_id, "note": note, "prev_hash": self._access_tip(),
                 **({"after_torn": torn} if torn else {}), **more,
                 "actor_attribution": ("signed" if self._identity_key
                                       else "self-asserted"),
                 # Why this read is unattributed, when it is. "declined"
                 # means an operator turned attribution off on purpose;
                 # "unconfigured" means no identity key was available and
                 # nobody chose either way. A reader is entitled to tell a
                 # decision apart from an omission.
                 "attribution_basis": ("identity key" if self._identity_key
                                       else "declined" if
                                       self._attribution == "none"
                                       else "unconfigured")}
            if self._identity_id:
                e["actor_key_id"] = self._identity_id
                # The public key rides inside the hashed entry, so the
                # signature can be checked by anyone holding the log — a
                # signature nobody can verify is decoration. Which person
                # holds this key is established by enrolment, not by the log.
                from attest import _b64
                from rawkey import public_raw as _pubraw
                e["actor_pub"] = _b64(
                    _pubraw(self._identity_key.public_key()))
            # Any first access, not a guessed subset of action names: the
            # write action is called "write", and a condition listing "put"
            # meant a store that only ever wrote would never record that its
            # accesses were unattributed.
            if not self._identity_key and not self._declined_logged:
                # Recorded once per store instance, before the read it
                # qualifies: the absence of attribution is itself a fact the
                # log should carry, not something a reader must infer from
                # every entry saying "self-asserted".
                self._declined_logged = True
                e["note"] = (str(e.get("note") or "")
                             + ("  " if e.get("note") else "")
                             + ("attribution DECLINED for this session: "
                                + ("explicitly, via attribution='none'"
                                   if self._attribution == "none" else
                                   "no identity key was configured. Reads "
                                   "here name an actor but do not "
                                   "demonstrate one.")))
            e["entry_hash"] = _sha(_canonical({k: v for k, v in e.items() if k != "entry_hash"}))
            if self._identity_key:
                from attest import _b64
                e["actor_sig"] = _b64(
                    self._identity_key.sign(e["entry_hash"].encode()))
            with util.open_own(self.access_path) as f:
                f.write((json.dumps(e) + "\n").encode("utf-8"))
            self._access_tip_cache = e["entry_hash"]
            self._access_size = self._fsize(self.access_path)

    # -- write ------------------------------------------------------------
    def put(self, record: dict, retain_years: int = 7) -> dict:
        # WHAT KIND OF EVIDENCE IS THIS. Asked first, before the record's
        # own id is read and before any store state is touched, because a
        # record that cannot say is a record this store will not hold. No
        # default: only the producer knows what it observed, and a store
        # that guessed would be grading by resemblance. A paste-in once
        # went in beside broker-observed runs wearing the same clothes.
        # See D69 and evidence_grade.py.
        evidence_grade.require(record)
        run_id = record["run_id"]
        # A NAME BECOMES A FILE'S NAME. Every source here mints its own, so
        # nothing is known to have sent a bad one, and a store that puts a
        # record wherever its name says is one import away from it (threat
        # model, 20; 20.13.0).
        util.as_name(run_id, "a record's name")
        # ONE CRITICAL SECTION FOR THE WHOLE WRITE.
        #
        # The lock used to be taken inside `_append` alone, so the chain was
        # serialised and the KEY REGISTRY was not. `put` read the whole
        # registry, added one key and wrote the whole registry back — a
        # read-modify-write outside the lock. Two writers both read, both
        # wrote, and the first one's key was gone, while both chain entries
        # landed safely under the lock. The record was sealed and its
        # content was already unrecoverable.
        #
        # That is not theoretical: it is what happened to 24 records in an
        # operator's store, and `verify` reported it as "the key file may
        # have been altered or restored from a backup" — the store blaming
        # the operator for its own race. Reproduced here with three
        # concurrent writers on the first attempt. See D75.
        with self._lock():
            return self._put_locked(record, run_id, retain_years)

    def _put_locked(self, record: dict, run_id: str, retain_years: int) -> dict:

        # An append-only store must refuse a second write under the same id.
        # The old behaviour overwrote the blob and the wrapped DEK while the
        # chain gained a second record entry — silently replacing content, and
        # resurrecting deleted records, with verify() none the wiser. That is
        # history rewrite through the front door. Corrections are new records
        # that reference the original.
        self._refuse_during_ceremony("write")
        if self._entry_for(run_id) is not None:
            raise FileExistsError(
                f"{run_id} already exists in the chain. Records are append-only: "
                f"write a correction as a new record referencing this run_id.")

        plaintext = _canonical(record)
        content_hash = _sha(plaintext)

        dek = AESGCM.generate_key(bit_length=256)
        nonce = secrets.token_bytes(12)
        ct = AESGCM(dek).encrypt(nonce, plaintext, run_id.encode())
        util.write_whole(self.blobs / f"{run_id}.bin", nonce + ct)

        self._ensure_declared()
        keys = self._keys()
        keys[run_id] = {"wrapped": self._wrap(dek),
                        "key_id": key_id(self.master)}
        self._save_keys(keys)

        expiry = (datetime.datetime.now(UTC)
                  + datetime.timedelta(days=365 * retain_years)).isoformat()

        entry = self._append({
            "type": "record",
            "run_id": run_id,
            "at": _now(),
            "actor": self.actor,
            "content_hash": content_hash,
            "retain_until": expiry,
            "legal_hold": False,
            # non-sensitive index fields, so listing never needs decryption
            "index": {
                "task_hash": _sha(record.get("task", "").encode())[:16],
                "steps": len(record.get("trace", [])),
                "needs_human_review": bool(record.get("needs_human_review")),
                # A run keeps its findings under reconciliation; a chat assay,
                # which has no trace to reconcile against, keeps them at
                # the top level. Reading only the first place indexed a
                # conversation holding a high-severity misquote as zero
                # findings — and a pack counts from this index, not from
                # the record. A count that stands in front of findings it
                # cannot see is the same fault as a check that never ran.
                "finding_count": len(
                    record.get("reconciliation", {}).get("findings")
                    or record.get("findings") or []),
                # Counted at seal time, so a pack can report them without
                # decrypting anything. Only integers and flags: no reasons,
                # no actors, no model names, no timestamps of single events.
                # A record sealed before these fields existed has neither,
                # and reads "not counted", never zero.
                "gate_counts": _gate_counts(record),
                "model_recorded": _model_recorded(record),
                # WHICH PASSES PRODUCED finding_count ABOVE. A count without
                # its declaration is a verdict with nothing behind it, and a
                # pack reads this index rather than the record. States only
                # — ran, failed, not_run — never the prose reason, which
                # stays in the record. None means the record carries no
                # declaration at all, which is how a record sealed before
                # the declaration existed is identified: its finding count
                # is not a clean result, it is an unknown one.
                "checks": _checks_states(record),
                # What the record says it is. Indexed at seal time so a pack
                # can count classified records, and the read policy can be
                # enforced, without decrypting anything. A record that
                # declares nothing is unclassified — never guessed from its
                # contents.
                "classification": _classification(record),
                # Whether this run carries its oversight settings. A record
                # sealed before the snapshot existed reads "not recorded",
                # never a default that would let a pack count it as
                # configured.
                "oversight_recorded": _oversight_recorded(record),
                # WHAT INDEPENDENT BASIS THIS RECORD HAS, indexed at seal
                # time so a pack can count grades without decrypting
                # anything. `put` refuses a record that does not declare,
                # so the only way this reads "ungraded" is a record sealed
                # before the field existed — which is exactly how those
                # records are found rather than silently counted as
                # something they are not.
                evidence_grade.FIELD: evidence_grade.of(record),
            },
        })
        self._log_access("write", run_id)
        return entry

    # -- reviewer roster --------------------------------------------------
    #
    # Software cannot supply competence or authority. What it can do is hold
    # the operator's own statement about a person, sealed and dated, and then
    # say whether the key that signed a read belongs to anyone in it. That
    # turns "a token was presented" into "a token this organization enrolled,
    # for this role, attested by this named person, on this date" — which is
    # still the operator's claim, and is now a claim they cannot revise
    # quietly.
    def enrol_reviewer(self, name: str, role: str, key_id: str,
                       authority: str, attested_by: str,
                       training: str = "") -> dict:
        for field, val in (("name", name), ("role", role),
                           ("key_id", key_id), ("authority", authority),
                           ("attested_by", attested_by)):
            if not (isinstance(val, str) and val.strip()):
                raise ValueError(
                    f"enrolment needs {field}: a roster entry missing it "
                    f"would record that somebody may oversee without saying "
                    f"who vouched for what")
        if attested_by.strip() == name.strip():
            raise ValueError(
                "a reviewer cannot attest to their own competence and "
                "authority: that is the self-attestation this product "
                "exists to catch, applied to the roster")
        e = self._append({"type": "reviewer", "action": "enrol",
                          "at": _now(), "actor": self.actor,
                          "name": name.strip(), "role": role.strip(),
                          "key_id": key_id.strip(),
                          "authority": authority.strip(),
                          "attested_by": attested_by.strip(),
                          "training": training.strip()})
        self._log_access("reviewer_enrol", "", f"{name.strip()} ({role.strip()})")
        return e

    def revoke_reviewer(self, key_id: str, reason: str) -> dict:
        if not reason:
            raise ValueError("revoking an enrolment needs a reason")
        if key_id not in {r["key_id"] for r in self.roster(active_only=False)}:
            raise KeyError(f"no enrolment for key {key_id}")
        e = self._append({"type": "reviewer", "action": "revoke",
                          "at": _now(), "actor": self.actor,
                          "key_id": key_id, "reason": reason})
        self._log_access("reviewer_revoke", "", reason[:200])
        return e

    def roster(self, active_only: bool = True) -> list:
        """Who this organization says may oversee, as it stands now.

        A revocation does not delete the enrolment — the chain keeps both,
        so a read signed last year by a key revoked today is still readable
        as what it was at the time.
        """
        by_key, revoked = {}, {}
        for e in self._entries():
            if e.get("type") != "reviewer":
                continue
            if e.get("action") == "enrol":
                by_key[e["key_id"]] = {k: e.get(k) for k in
                                       ("name", "role", "key_id", "authority",
                                        "attested_by", "training", "at")}
                by_key[e["key_id"]]["enrolled_by"] = e.get("actor")
                revoked.pop(e["key_id"], None)
            elif e.get("action") == "revoke":
                revoked[e["key_id"]] = {"at": e["at"], "by": e.get("actor"),
                                        "reason": e.get("reason")}
        out = []
        for k, row in by_key.items():
            row = dict(row, revoked=revoked.get(k))
            if active_only and row["revoked"]:
                continue
            out.append(row)
        return out

    # -- read policy ------------------------------------------------------
    #
    # "Reads can be signed" and "reads must be signed" are different claims,
    # and only the second is a control. The policy is a declaration in the
    # chain, not a flag in a process: a store that merely happens to have
    # signed reads cannot be told from one that requires them, and a process
    # able to relax the rule quietly would be the control's own bypass.
    # Changing it is allowed and recorded — actor, time, reason — because a
    # downgrade nobody can see is the danger, not a downgrade in the record.
    READ_POLICIES = ("none", "classified", "all")

    def read_policy(self) -> dict:
        """The policy in force: mode, when it was declared, by whom. Every
        get() asks; at 5,000 records the scan was 45% of a briefing, so the
        answer is cached against the parsed entries and recomputed the
        moment they change (a declared policy is an appended entry)."""
        ents = self._entries()
        pc = getattr(self, "_policy_cache", None)
        if pc is not None and pc[0] is ents:
            return dict(pc[1])
        cur = {"mode": "none", "at": None, "actor": None, "reason": None}
        for e in ents:
            if e.get("type") == "read_policy":
                cur = {"mode": e["mode"], "at": e["at"], "actor": e["actor"],
                       "reason": e.get("reason")}
        self._policy_cache = (ents, dict(cur))
        return cur

    def _declare_read_policy(self, mode: str) -> None:
        """Opening with require_signed_reads= declares the policy on a store
        that has none, and refuses to differ from one that has. A constructor
        argument must not be able to change a declared control: that is what
        set_read_policy is for, which records who changed it and why."""
        cur = self.read_policy()["mode"]
        if cur == mode:
            return
        if cur != "none":
            raise ValueError(
                f"this store declares read policy {cur!r}; it was opened "
                f"asking for {mode!r}. A declared policy is changed by "
                f"set_read_policy(), which records the actor and the reason, "
                f"never by how the store was opened.")
        self.set_read_policy(mode, reason="declared when the store was opened")

    def set_read_policy(self, mode: str, reason: str = "") -> dict:
        if mode not in self.READ_POLICIES:
            raise ValueError(
                f"read policy must be one of {', '.join(self.READ_POLICIES)}; "
                f"got {mode!r}")
        self._refuse_during_ceremony("read policy change")
        cur = self.read_policy()
        if cur["mode"] != "none" and mode == "none" and not reason:
            raise ValueError(
                "removing a read policy needs a reason: it is the one change "
                "here that makes the store weaker, and a reader is entitled "
                "to know why it was made")
        e = self._append({"type": "read_policy", "mode": mode, "at": _now(),
                          "actor": self.actor, "reason": reason})
        self._log_access("read_policy", "", f"{cur['mode']} -> {mode}")
        return e

    def _read_refused(self, run_id: str, entry: dict) -> str | None:
        """Why this read must not happen, or None.

        What the store enforces is narrow and stated everywhere it appears:
        it requires that a key signs the access entry. It does not identify
        a person. Who holds the key is established by enrolment.
        """
        mode = self.read_policy()["mode"]
        if mode == "none":
            return None
        cls = (entry.get("index") or {}).get("classification")
        if mode == "classified" and cls in (None, "", "unclassified"):
            return None
        if self._identity_key is None:
            return (f"this store requires signed reads ({mode}); no identity "
                    f"key is loaded, so this read cannot be attributed and "
                    f"was refused. The refusal is in the access log.")
        return None

    # -- read -------------------------------------------------------------
    def get(self, run_id: str, reason: str = "") -> dict:
        entry = self._entry_for(run_id)
        if entry is None:
            raise KeyError(run_id)
        if entry.get("deleted"):
            if entry.get("delete_policy") == "quarantined_unrecoverable":
                # Not a deletion, and the store must not call it one. The
                # bytes were kept on purpose; they can never authenticate.
                raise KeyError(
                    f"{run_id} was quarantined at {entry['deleted_at']} by a "
                    f"re-key ceremony: it did not authenticate under the key "
                    f"it declared. Its bytes are retained as evidence at "
                    f"{entry.get('quarantined_to')} but can never be read. "
                    f"The tombstone in the chain carries its content hash and "
                    f"the reason.")
            raise KeyError(f"{run_id} was deleted at {entry['deleted_at']} — content is unrecoverable")

        refused = self._read_refused(run_id, entry)
        if refused:
            # Logged before raising: a refusal nobody can see is a control
            # nobody can audit, and the count belongs in the pack.
            self._log_access("read_refused", run_id, reason)
            raise PermissionError(f"{run_id}: {refused}")

        out = self._plaintext(run_id, entry)
        self._log_access("read", run_id, reason)
        return out

    def _plaintext(self, run_id: str, entry: dict) -> dict:
        """Decrypt one record and check it against its chain hash.

        No policy and no logging here: this is the mechanism. get() is the
        door that discloses, and it does both.
        """
        raw_entry = self._keys().get(run_id)
        if raw_entry is None:
            raise ValueError(
                f"INTEGRITY FAILURE: {run_id} is in the chain but its key is "
                f"missing from the registry, so its content cannot be "
                f"decrypted. Before V19.9.16 this store could do it to "
                f"itself: the key registry was written outside the write "
                f"lock, so two writers on one store — two installs, or one "
                f"started twice — each read the registry, each wrote it "
                f"back, and the first one's key was lost while both chain "
                f"entries landed safely. If this record predates V19.9.16, "
                f"that is the likely cause and it is not something you did. "
                f"Otherwise: the key file was altered, or restored from a "
                f"backup that predates this record.")
        ke = self._norm_entry(run_id, raw_entry)
        dek = self._unwrap(ke["wrapped"], self._master_for(ke["key_id"]))
        raw = (self.blobs / ke["blob"]).read_bytes()
        plaintext = AESGCM(dek).decrypt(raw[:12], raw[12:], run_id.encode())

        if _sha(plaintext) != entry["content_hash"]:
            raise ValueError(f"INTEGRITY FAILURE: {run_id} content does not match its chain hash")
        return json.loads(plaintext)

    def _status_map(self, entries=None) -> dict:
        """One pass over the chain -> run_id -> merged current status.

        list(), verify() and apply_retention() previously called _entry_for per
        record, and _entry_for re-read the whole chain — quadratic against the
        store's own growth, in the operations an auditor runs most. The map
        over the cached entries is itself cached until the entries change.
        """
        if entries is None:
            ents = self._entries()
            sc = getattr(self, "_status_cache", None)
            if sc is not None and sc[0] is ents:
                return sc[1]
            built = self._build_status(ents)
            self._status_cache = (ents, built)
            return built
        return self._build_status(entries)

    def _build_status(self, entries) -> dict:
        out = {}
        for e in entries:
            rid = e.get("run_id")
            if not rid or e["type"] not in ("record", "tombstone", "hold"):
                continue
            if e["type"] == "record":
                out[rid] = dict(e)
            elif rid in out:
                if e["type"] == "tombstone":
                    out[rid].update(deleted=True, deleted_at=e["at"],
                                    deleted_by=e["actor"], delete_reason=e.get("reason"),
                                    delete_policy=e.get("policy"),
                                    quarantined_to=e.get("quarantined_to"))
                else:
                    out[rid]["legal_hold"] = e["on"]
        return out

    def _entry_for(self, run_id):
        return self._status_map().get(run_id)

    # -- legal hold -------------------------------------------------------
    def set_hold(self, run_id: str, on: bool, reason: str):
        self._refuse_during_ceremony("legal hold change")
        if self._entry_for(run_id) is None:
            raise KeyError(f"{run_id}: no such record — cannot place a hold on nothing")
        self._append({"type": "hold", "run_id": run_id, "on": on,
                      "at": _now(), "actor": self.actor, "reason": reason})
        self._log_access("hold_on" if on else "hold_off", run_id, reason)

    # -- delete (cryptographic erasure + tombstone) -----------------------
    def delete(self, run_id: str, reason: str, policy: str = "manual",
               override_retention: bool = False):
        with self._lock():
            entry = self._entry_for(run_id)
            if entry is None:
                raise KeyError(run_id)
            if entry.get("legal_hold"):
                raise PermissionError(f"{run_id} is under legal hold — deletion blocked")
            if entry.get("deleted"):
                return
            # RETENTION IS ENFORCED, NOT JUST RECORDED. A retain-until date that
            # any delete could ignore was a label, and the SEC 17a-4 view said
            # "deletion blocked before expiry" while nothing blocked it. Early
            # deletion now needs an explicit override and a reason, and the
            # tombstone says it happened. An erasure request is the usual one.
            early = policy != "retention" and entry["retain_until"] > _now()
            if early and not override_retention:
                raise PermissionError(
                    f"{run_id} is retained until {entry['retain_until'][:10]}. "
                    f"Deleting it before then needs override_retention=True and "
                    f"a reason; the override is recorded in the tombstone.")
            if early and not str(reason or "").strip():
                raise ValueError("an early deletion needs a reason")

            # destroy the key: blob backups become unrecoverable. NOTE: a backup of
            # keys.json taken before this moment still holds the wrapped DEK —
            # erasure is only as complete as the key registry's backup rotation.
            self._refuse_during_ceremony("delete")
            keys = self._keys()
            gone = keys.pop(run_id, None)
            self._save_keys(keys)
            blob = self.blobs / (self._norm_entry(run_id, gone)["blob"]
                                 if gone is not None else f"{run_id}.bin")
            if blob.exists():
                blob.unlink()

            # the tombstone is permanent and cannot be removed
            self._append({
                "type": "tombstone", "run_id": run_id, "at": _now(), "actor": self.actor,
                "reason": reason, "policy": policy,
                "content_hash": entry["content_hash"],   # proves what existed
                "originally_written": entry["at"],
                **({"retention_overridden": True,
                    "retain_until": entry["retain_until"]} if early else {}),
            })
            self._log_access("delete", run_id,
                             f"{policy}: {reason}"
                             + (" [retention overridden]" if early else ""))

    def apply_retention(self, dry_run=True):
        """Delete anything past its retention date. Never touches held records."""
        now = _now()
        out = []
        entries = self._entries()
        status = self._status_map(entries)
        for e in entries:
            if e["type"] != "record":
                continue
            cur = status[e["run_id"]]
            if cur.get("deleted") or cur.get("legal_hold"):
                continue
            if e["retain_until"] < now:
                out.append(e["run_id"])
                if not dry_run:
                    self.delete(e["run_id"], "retention schedule expired", policy="retention")
        return out

    # -- integrity --------------------------------------------------------
    def anchor(self) -> dict:
        """The current tip hashes, for recording OUTSIDE this store.

        The chain is only tamper-evident against an attacker who cannot
        rewrite the file wholesale. Recording the tip somewhere this process
        cannot write — a ticket, an email, object-lock storage — and passing
        it back to verify(expected_tip=...) closes that gap. Print this at the
        end of every batch; it costs one line.
        """
        return {"at": _now(), "entries": len(self._entries()),
                "chain_tip": self._tip(), "access_tip": self._access_tip()}

    @staticmethod
    def _verify_chain(rows, label, problems):
        """Delegates to `chain.verify_chain`. ONE implementation, in a
        module that imports no cryptography, so a phone can run it. The
        name stays because `vectors.py` records it as authoritative and
        `chain_vectors.json` was sealed against it."""
        return verify_chain(rows, label, problems)

    def verify(self, expected_tip: str | None = None) -> dict:
        problems = []
        entries = self._entries()
        tip = self._verify_chain(entries, "chain", problems)

        if expected_tip is not None and tip != expected_tip:
            problems.append(f"chain tip {tip[:12]} does not match the externally "
                            f"anchored tip {expected_tip[:12]} — the chain may have "
                            f"been rewritten wholesale")

        # The access log was documented as tamper-evident but never checked —
        # a promise the code did not keep. Same walk, same rules.
        if getattr(self, "_torn_tail", False):
            problems.append("chain has a torn (incomplete) final line — a write was "
                            "interrupted; the last append may not have been recorded")

        access_rows = self.access_log()
        if self._access_read["torn"]:
            problems.append("access log has a torn (incomplete) final line — a write was "
                            "interrupted; the last read may not have been recorded")
        for n in self._access_read["unreadable"]:
            problems.append(f"line {n} of the access log is no entry, and entries follow it")
        # who tried to open the store: a log of its own, and until 20.13.0
        # nothing read it back
        opened = self.dir / "unlock_attempts.jsonl"
        unlocks = verify_lines(opened.read_text(encoding="utf-8", errors="replace")) if opened.exists() else None
        if unlocks and not unlocks["intact"]:
            problems.append(f"the log of who tried to open this store: line {unlocks['broke_at'] + 1} names a line "
                            f"that is not there. A line before it was taken out or changed")
        self._verify_chain(access_rows, "access", problems)
        sigs = access_signature_summary(access_rows, problems)
        # A write that the computer did not finish, and that was set aside
        # since. Said, and not a fault: the entry that names it is sealed,
        # and what was cut off is beside the log (D245).
        cut = [{"log": log, "entry": i, **e["after_torn"]}
               for log, rows in (("chain", entries), ("access", access_rows))
               for i, e in enumerate(rows) if isinstance(e.get("after_torn"), dict)]
        joined = getattr(self, "_joined", 0)

        checked = 0
        status = self._status_map(entries)
        for e in entries:
            if e["type"] != "record":
                continue
            cur = status[e["run_id"]]
            if cur.get("deleted"):
                continue
            try:
                # WHAT THE READ POLICY GOVERNS, AND WHAT IT DOES NOT.
                # It governs content handed to a caller. Integrity
                # verification decrypts a record, compares its hash and
                # discards it: it returns intact or not intact, never
                # content, so a policy-protected store can still be checked
                # by someone holding no identity key. If this check went
                # through get(), a store that required signed reads could
                # not prove its own integrity — a control that breaks the
                # audit it exists to support. The read is still logged,
                # exactly as before, because it still happened.
                self._plaintext(e["run_id"], cur)
                checked += 1
            except Exception as ex:
                # An exception with no message printed "run_x: " and
                # nothing after the colon. The class name is the least a
                # reader is owed.
                _why = str(ex).strip() or (
                    f"{type(ex).__name__} — the record did not decrypt or "
                    f"did not match its chain hash; it was altered after "
                    f"sealing, or its key is wrong")
                problems.append(f'{e["run_id"]}: {_why}')

        # Its own action, not "read". The store decrypted each record and
        # threw it away; nobody saw content. Logging it as a read made every
        # pack count the store's self-checks among the reads a policy
        # governs, which is how a control ends up reading "partially
        # evidenced" forever because of work nobody did.
        #
        # AND ONE LINE FOR THE WHOLE OF IT (20.13.0). It was a line for each
        # record, so checking a store of 5,000 wrote 5,000 lines, and the log
        # of who has read what filled with nobody. The line says how many
        # were opened, and as of which entry of the chain, which is what a
        # line each said between them.
        if checked:
            self._log_access("verify_read", "*", "integrity verification",
                             records=checked, as_of=tip)
        return {"entries": len(entries), "records_verified": checked,
                "chain_tip": tip, "intact": not problems, "problems": problems,
                "interrupted_writes": cut, "joined_lines": joined,
                **({"unlock_log": unlocks} if unlocks else {}),
                "access_signatures": sigs}

    # -- listing / export -------------------------------------------------
    def list(self):
        entries = self._entries()
        status = self._status_map(entries)
        out = []
        for e in entries:
            if e["type"] != "record":
                continue
            cur = status[e["run_id"]]
            out.append({"run_id": e["run_id"], "at": e["at"],
                        "deleted": bool(cur.get("deleted")),
                        "legal_hold": bool(cur.get("legal_hold")),
                        "retain_until": e["retain_until"], **e["index"]})
        return out

    def export(self, dest="export"):
        """Full portable export. Portability is a feature — a customer who
        cannot leave will not join."""
        d = pathlib.Path(dest)
        d.mkdir(exist_ok=True)
        recs = []
        for row in self.list():
            if row["deleted"]:
                continue
            recs.append(self.get(row["run_id"], reason="export"))
        (d / "records.json").write_text(json.dumps(recs, indent=2, default=str), encoding="utf-8")
        util.protect_file(d / "records.json")
        # the chain as it is on the disk, unless a line of it was joined to a torn one (D245): then as it reads, entry by entry
        self._entries()
        (d / "chain.jsonl").write_text("".join(json.dumps(e, default=str) + "\n" for e in self._entries()) if getattr(self, "_joined", 0) or self._torn_tail
                                       else self.chain_path.read_text(encoding="utf-8") if self.chain_path.exists() else "", encoding="utf-8")
        # the log of reads as it is, byte for byte: one spoiled line in it (`verify` names it) must not keep a customer from leaving
        (d / "access.jsonl").write_bytes(self.access_path.read_bytes() if self.access_path.exists() else b"")
        self._log_access("export", "*", f"{len(recs)} records")
        return d, len(recs)

    def access_log(self, run_id=None):
        """Who did what, oldest first; for one record, what touched it, a
        check of the whole store among them (its entry names no record and
        says how many it opened)."""
        self._access_read = {"torn": False, "unreadable": []}
        if not self.access_path.exists():
            return []
        # A line that is no entry is passed over and not hidden: `verify`
        # names it, and the entry after it does not link. A log of who read
        # what must not be able to stop anybody from reading it.
        r = self._access_read = read_entries(self.access_path.read_text(encoding="utf-8", errors="replace"))
        return [e for e in r["entries"] if run_id is None or e["run_id"] == run_id
                or (e["run_id"] == "*" and e["action"] == "verify_read")]


def main(argv=None):
    """The operator's commands. Every other store operation is reached
    through the product; wrapping and re-keying are ceremonies a person runs
    on purpose.

        python3 store.py --wrap-key   --store evidence
        python3 store.py --rekey-status --store evidence
        python3 store.py --rekey-stage --reason "holder left" \\
                         --authorised-by "a.okafor,j.deininger" --store evidence
        python3 store.py --rekey-sweep  --store evidence
        python3 store.py --rekey-commit --store evidence

    The kms provider is not reachable from here on purpose: its backend is an
    object passed in code, never a name typed at a prompt.
    """
    import argparse
    ap = argparse.ArgumentParser(description="store ceremonies")
    ap.add_argument("--store", default="evidence")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--wrap-key", action="store_true")
    g.add_argument("--rekey-status", action="store_true")
    g.add_argument("--rekey-stage", action="store_true")
    g.add_argument("--rekey-sweep", action="store_true")
    g.add_argument("--rekey-commit", action="store_true")
    g.add_argument("--rekey-quarantine", metavar="RUN_ID")
    ap.add_argument("--acknowledge-unrecoverable", action="store_true")
    ap.add_argument("--reason", default="")
    ap.add_argument("--authorised-by", default="")
    a = ap.parse_args(argv)
    if a.wrap_key:
        print(json.dumps(SecureStore.wrap_existing_key(a.store), indent=2))
        return 0
    if (pathlib.Path(a.store) / "master.key.kms").exists():
        print(f"{a.store} is sealed by a key manager. Its backend is an "
              f"object passed in code, never a name typed here: run the "
              f"ceremony from code with SecureStore(path, kms=<backend>, "
              f"kms_key_ref=...).rekey_stage(...).")
        return 2
    s = SecureStore(a.store, create=False)
    if a.rekey_status:
        cer = s._ceremony()
        st = s.key_state() or {}
        print(json.dumps({
            "current_key_id": st.get("current_key_id", key_id(s.master)),
            "provider": st.get("provider") or s._provider_declaration(),
            "ceremony_open": cer is not None,
            "ceremony": cer,
            "remaining_under_old_key": (s._under_key(cer["old_key"]["key_id"])
                                        if cer else 0),
            "problem": getattr(s, "ceremony_problem", None),
            "ceremonies_in_chain": [(c["ceremony_id"], c["state"], c["at"])
                                    for c in s.ceremonies()]}, indent=2))
        return 0
    if a.rekey_stage:
        cer = s.rekey_stage(a.reason, [n for n in a.authorised_by.split(",")])
        print(f"staged ceremony {cer['ceremony_id']}: "
              f"{cer['old_key']['key_id']} -> {cer['new_key']['key_id']}. "
              f"Writes are refused until commit.")
        return 0
    if a.rekey_quarantine:
        t = s.rekey_quarantine(a.rekey_quarantine, a.reason,
                               [n for n in a.authorised_by.split(",")],
                               acknowledge_unrecoverable=
                               a.acknowledge_unrecoverable)
        print(f"quarantined {t['run_id']} to {t['quarantined_to']}. Run the "
              f"sweep, then commit.")
        return 0
    if a.rekey_sweep:
        r = s.rekey_sweep()
        print(json.dumps(r))
        return 0 if r["remaining_under_old_key"] == 0 else 1
    r = s.rekey_commit()
    print(json.dumps(r, indent=2))
    return 0


if __name__ == "__main__":
    from util import any_letter
    any_letter()
    sys.exit(main())
