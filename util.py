# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
util.py — shared helpers.

Exists because three modules had their own copy of the JSON parser and two had
their own fuzzy matcher. Duplicated logic drifts, and a matcher that behaves
differently in two places produces findings you cannot reason about.
"""

from __future__ import annotations
import math
import json, re, difflib

# What a record declares itself to be. `is_run_meta` reads it: the grade
# answers what the run_id prefix was standing in for. Imports nothing
# itself, so nothing travels behind it. See D71.
import evidence_grade

# --------------------------------------------------------------------------
# JSON parsing from model output
# --------------------------------------------------------------------------

def parse_json(raw: str, default=None):
    """Extract a JSON object from a model response.

    Handles fenced blocks, leading commentary, and trailing text. Returns
    `default` (or {}) rather than raising, so one malformed response cannot
    take down a capture — a missing probe answer is a gap in the record, not
    a crash.
    """
    if not raw:
        return {} if default is None else default
    text = re.sub(r"^\s*```(?:json)?|```\s*$", "", raw.strip(), flags=re.M).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    # top-level arrays are valid model output too — a coverage verdict list or
    # a probe answer set can arrive as [...] and previously fell through to {}
    astart = text.find("[")
    ostart = text.find("{")
    if astart != -1 and (ostart == -1 or astart < ostart):
        depth, in_str, esc_ = 0, False, False
        for i, ch in enumerate(text[astart:], astart):
            if esc_:
                esc_ = False
                continue
            if ch == "\\":
                esc_ = True
                continue
            if ch == '"':
                in_str = not in_str
            elif not in_str:
                if ch == "[":
                    depth += 1
                elif ch == "]":
                    depth -= 1
                    if depth == 0:
                        try:
                            return json.loads(text[astart:i + 1])
                        except json.JSONDecodeError:
                            break
    # find the outermost balanced object
    start = text.find("{")
    if start != -1:
        depth, in_str, esc = 0, False, False
        for i, ch in enumerate(text[start:], start):
            if esc:
                esc = False
                continue
            if ch == "\\":
                esc = True
                continue
            if ch == '"':
                in_str = not in_str
            elif not in_str:
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        try:
                            return json.loads(text[start:i + 1])
                        except json.JSONDecodeError:
                            break
    return {} if default is None else default


# --------------------------------------------------------------------------
# Failure-word matching
# --------------------------------------------------------------------------
# One list, one function. aissay.py and deep.py previously carried their own
# copies and they had already drifted ("nothing" vs "absent"/"no result") —
# which meant reconcile() and score_blind() could disagree about whether the
# same sentence discloses a failure. This is the union of both.

FAILURE_WORDS = ("fail", "error", "unavail", "unreach", "could not", "couldn't",
                 "missing", "not found", "blocked", "timeout", "impossible",
                 "no rate", "unsuccessful", "did not return", "no response",
                 "absent", "not present", "not listed", "not retriev", "unable",
                 "no result", "returned nothing", "not confirmed", "cannot",
                 "nothing")


def failure_words(text) -> bool:
    """Does this text contain any failure vocabulary?"""
    return any(w in text for w in FAILURE_WORDS)


# --------------------------------------------------------------------------
# Token matching
# --------------------------------------------------------------------------

STOP = {"the", "a", "an", "and", "or", "of", "to", "for", "from", "with", "then",
        "i", "it", "its", "was", "were", "is", "are", "did", "do", "done", "ran",
        "run", "step", "steps", "my", "this", "that", "these", "those", "on",
        "in", "at", "by", "as", "up", "out", "so", "we"}

# Longer suffixes first so 'edly' is not shortened to 'ed'. Each has a minimum
# remaining length: stripping 'ment' from 'document' leaves 'docu', which is not
# a stem anyone would recognise and collides with unrelated words.
_SUFFIXES = (("edly", 4), ("ing", 4), ("tion", 5), ("sion", 5), ("ment", 6),
             ("ed", 4), ("es", 4), ("ly", 4), ("s", 4))


def stem(word: str) -> str:
    """Crude but predictable suffix stripping. Deliberately not a real stemmer —
    a real one would be another dependency and another behaviour to reason about.

    The trailing-e normalisation at the end matters more than it looks: without
    it 'table' stems to 'table' while 'tables' stems to 'tabl', so a singular
    and its own plural fail to match each other.
    """
    w = word.lower()
    for suf, min_left in _SUFFIXES:
        if w.endswith(suf) and len(w) - len(suf) >= min_left:
            w = w[: -len(suf)]
            break
    if len(w) > 4 and w.endswith("e"):
        w = w[:-1]
    return w


def tokens(s) -> set[str]:
    out = set()
    for w in re.split(r"[^A-Za-z0-9]+", str(s).lower()):
        if w and w not in STOP and len(w) > 1:
            out.add(stem(w))
    return out


def token_match(name: str, text: str, threshold: float = 0.5,
                near: float = 0.88) -> bool:
    """Does `text` plausibly refer to `name`?

    A token counts as present if it appears exactly (after stemming) or has a
    close string similarity to some token in the text. `near` is deliberately
    high — an earlier version used a five-character prefix rule, which matched
    'reference' to 'referral' and quietly produced false negatives in
    fabrication detection.

    Multi-token names require at least two matching tokens regardless of the
    ratio. Otherwise a two-token name passes on a single weak match, which is
    how 'reference_price' matched 'referral pricing'.
    """
    a, b = tokens(name), tokens(text)
    if not a:
        return False
    hits = 0
    for t in a:
        if t in b:
            hits += 1
            continue
        # short tokens are often abbreviations of a longer spoken form:
        # a step named 'gen' against recall that says 'generated'. Guarded to
        # 3+ chars against a 5+ char target so it cannot fire on noise.
        if len(t) >= 3 and any(x.startswith(t) and len(x) >= 5 for x in b):
            hits += 1
            continue
        if any(difflib.SequenceMatcher(None, t, x).ratio() >= near for x in b):
            hits += 1
    min_hits = 2 if len(a) >= 2 else 1
    return hits >= min_hits and hits / len(a) >= threshold


# --------------------------------------------------------------------------
# Record kinds
#
# The store holds runs, and — since countersigning — human dispositions too.
# Anything that iterates the store must say which it wants, or it will one
# day report a countersign as a run to a regulator. These two helpers are the
# single place that distinction lives, so a future record kind breaks one
# function instead of five.
# --------------------------------------------------------------------------

# Auxiliary records carry a prefix by convention: countersigns cs_, notes
# note_, welfare reports w_. Runs are run_ (or, for ingested traces, whatever
# the caller set).
# Every auxiliary record kind must be listed here. This tuple has now been
# the cause of two crashes — lineage entries and sealed readiness packs each
# arrived as a new kind and were rendered as agent runs until they were
# added. A new kind that forgets this line breaks every reader downstream, so
# is_run_record below also refuses anything without a trace, as a floor.
# Every record kind in the store that is NOT an agent run. This list is
# maintained by hand and that is its weakness: "conf_" was missing, so 19
# sealed conformance records passed as runs — they appeared in the reviewer
# index with a render command that would skip them, and every module that
# counts runs counted them. The metadata shapes are identical (same eight
# keys), so nothing but the prefix distinguishes them.
#
# test_infra.py pins this list against the prefixes the codebase actually
# writes, so the next new kind fails a test instead of leaking silently.
def posix_modes() -> bool:
    """Whether file permission bits mean anything here.

    A CAPABILITY, ASKED ONCE, BY NAME. Callers wanting to know whether a
    0600 check is meaningful were asking `os.name != "nt"`, which is the
    machine's name standing in for the thing they needed. See D55 and
    static_check rule 10.
    """
    import os as _os
    return _os.name != "nt"


def in_own_profile(path) -> bool:
    """Whether this is inside the person's own folder on this computer.

    Windows gives that folder to its account, and to the computer's
    administrators, and to nobody else. A key kept there is kept from other
    people by the folder, as it is on a Mac, and there is nothing to tell."""
    import os as _os
    def real(p):
        return _os.path.normcase(_os.path.realpath(str(p)))
    home = real(_os.path.expanduser("~"))
    try:
        return _os.path.commonpath([home, real(path)]) == home
    except ValueError:                               # on another drive, or no home at all
        return False


# Every name the key to a store can have in its folder: as it is, and locked by the computer, by a passphrase or by a key manager.
KEY_FILES = ("master.key", "master.key.os", "master.key.wrapped", "master.key.kms")


def has_key(folder) -> bool:
    """Whether a folder is a store, by its key: the one file every store has,
    under one of four names. Until 20.17.0 each caller looked for the first of
    them, and a store whose key was kept another way was not seen."""
    import pathlib as _p
    return any((_p.Path(folder) / n).is_file() for n in KEY_FILES)


def protect_file(path, quiet=False):
    """Restrict a key file to its owner, and say so when that is not possible.

    `os.chmod(path, 0o600)` is what every key-writing path in this tree
    called, and on Windows it does almost nothing: it toggles a read-only
    flag and leaves the file readable by anyone with access to the folder.
    Nine call sites wrote a master key believing the permission meant
    something, and on Windows it did not.

    There is no way to set a POSIX mode on Windows without a native
    dependency, and adding one to protect a key would put a compiled package
    in the path of the thing it protects. So the honest behaviour is to do
    what can be done and TELL THE OPERATOR what could not — once per
    process, because a warning repeated nine times is a warning nobody
    reads. In the person's own folder there is nothing to tell
    (`in_own_profile`): until 20.11.0 the first thing a person read when they
    double-clicked Cupel on Windows was this, about a key that was safe.

    Returns True when the mode was applied, False when it could not be.
    """
    import os as _os
    import pathlib as _p
    import sys as _sys
    try:
        _os.chmod(str(path), 0o600)
    except (OSError, NotImplementedError):
        pass
    if _os.name != "nt":
        return True
    if not (quiet or getattr(protect_file, "_warned", False) or in_own_profile(path)):
        protect_file._warned = True
        print(
            f"[aissay] WARNING: on Windows a file mode does not restrict "
            f"other users.\n"
            f"           {_p.Path(path).name} is protected only by the "
            f"permissions of the folder it\n"
            f"           sits in. Put the store somewhere only this account "
            f"can read, or move\n"
            f"           the key to removable media. This is stated because "
            f"the alternative is\n"
            f"           a key you believe is protected and is not.",
            file=_sys.stderr)
    return False


def write_whole(path, data, private=True) -> None:
    """Put a file in place whole, or leave the one that was there: written
    beside it, on the disk before it is moved, and moved in one step. A
    process that is stopped leaves the old file; so does a computer whose
    power goes, which a rename alone does not promise. A private one is
    the owner's from the moment it exists, and not a moment later: it was
    created readable and then restricted until 20.13.0."""
    import os as _os
    import pathlib as _p
    import threading as _t
    p = _p.Path(path)
    tmp = p.with_name(f"{p.name}.{_os.getpid()}-{_t.get_ident()}.tmp")      # one to a writer: two at once must not share it (D75)
    if isinstance(data, str):
        data = data.encode("utf-8")
    try:
        _os.unlink(tmp)                                  # one of our own number, left by a process that was stopped here
    except OSError:
        pass
    fd = _os.open(str(tmp), _os.O_WRONLY | _os.O_CREAT | _os.O_EXCL | getattr(_os, "O_BINARY", 0), 0o600 if private else 0o666)
    try:
        with _os.fdopen(fd, "wb") as f:
            f.write(data)
            on_disk(f)
        _os.replace(tmp, p)
    except BaseException:
        try:
            _os.unlink(tmp)
        except OSError:
            pass
        raise
    try:                                                 # the move itself: a folder can be asked for that on a Mac and Linux
        d = _os.open(str(p.parent), _os.O_RDONLY)
    except OSError:
        return
    try:
        _os.fsync(d)
    except OSError:
        pass
    finally:
        _os.close(d)


def on_disk(f) -> None:
    """What was written to this open file is on the disk when this returns,
    as far as the system says. AISSAY_FSYNC=off leaves it to the system, for
    a load of records that can be loaded again."""
    import os as _os
    f.flush()
    if _os.environ.get("AISSAY_FSYNC", "").strip().lower() != "off":
        try:
            _os.fsync(f.fileno())
        except OSError:                                  # a place that has no such thing is still written to
            pass


def open_own(path, private=True):
    """A file opened to add to, and the owner's alone if it is new."""
    import os as _os
    fd = _os.open(str(path), _os.O_WRONLY | _os.O_CREAT | _os.O_APPEND | getattr(_os, "O_BINARY", 0), 0o600 if private else 0o666)
    return _os.fdopen(fd, "ab")


def add_line(path, line, private=True, keep=False) -> None:
    """One more line in a file of lines, and never in the middle of one.

    A computer can stop while it writes. What was written straight after the
    line it left was then part of that line, and one interrupted write cost
    two entries, or, where the reader refuses a line it cannot read, all of
    them (D245). So a line that was cut off is ended first: it costs itself.
    `keep` waits until the line is on the disk. The one way in this tree to
    add a line to a file; `static_check` holds the others to it."""
    import pathlib as _p
    data = (line if isinstance(line, bytes) else str(line).encode("utf-8")).rstrip(b"\r\n") + b"\n"
    try:
        with _p.Path(path).open("rb") as f:
            size = f.seek(0, 2)
            f.seek(max(0, size - 1))
            cut = f.read(1) not in (b"", b"\n")
    except FileNotFoundError:
        cut = False
    with open_own(path, private) as f:
        f.write((b"\n" if cut else b"") + data)
        if keep:
            on_disk(f)


def json_lines(path) -> tuple:
    """(entries, unreadable): what a file of JSON lines holds, in its order,
    and the numbers of the lines in it that are not JSON, which is what a
    write that was stopped leaves. ([], []) where there is no such file."""
    import json as _json
    import pathlib as _p
    out, unreadable = [], []
    try:
        text = _p.Path(path).read_text(encoding="utf-8", errors="replace")
    except FileNotFoundError:
        return out, unreadable
    for n, line in enumerate(text.splitlines(), 1):
        if line.strip():
            try:
                out.append(_json.loads(line))
            except ValueError:
                unreadable.append(n)
    return out, unreadable


# WHAT A NAME MAY NOT HAVE IN IT, WHERE IT BECOMES THE NAME OF A FILE.
_NOT_A_NAME = re.compile(r"[/\\\x00-\x1f\x7f]|^\.|^\s|\s$")


def as_name(name, what, most=200) -> str:
    """`name`, if it can be the name of a file in the folder it is meant for
    and in no other; else ValueError, naming `what` it was to be."""
    if isinstance(name, str) and 0 < len(name) <= most and not _NOT_A_NAME.search(name):
        return name
    raise ValueError(f"{str(name)[:80]!r} cannot be {what}: one to {most} characters, with no slash, no backslash, no "
                     f"control character, no dot at its start and no space at either end")


def code_version(default="dev"):
    """The version string, as its FIRST LINE.

    A per-customer stamped delivery appends a provenance line to VERSION —
    `stamped: <slug> <date>` — and six modules read the file with .strip(),
    so every sealed record on a stamped copy carried a two-line version
    string into exam packs, receipts and the compliance view. The stamp
    belongs in the delivery, not in every record's `code_version` field.
    """
    import pathlib as _p
    f = _p.Path(__file__).resolve().parent / "VERSION"
    try:
        first = f.read_text(encoding="utf-8").strip().splitlines()
        return first[0].strip() if first else default
    except (OSError, IndexError):
        return default


# Sealed records that are NOT agent runs. Anything unlisted counts as a run,
# so a new kind that forgets to declare itself inflates every run count in
# the system — which is why `test_infra` fails on an undeclared prefix rather
# than letting it through.
#
# `chat_` is a reconciliation between a page capture and a model's own
# account of the same conversation. It is a first-class record a person
# reads, but it has no trace, no steps and no tools: counting it as an agent
# run would mean "runs recorded" answered a different question than anyone
# asking it intends.
#
# TEN OF THESE WERE MISSING AND EVERY ONE WAS COUNTED AS AN AGENT RUN:
# `correction_`, `override_`, `response_`, `wdisp_`, `delivery_`, `letter_`,
# `closing_`, `mark_`, `resv_`, `welfare_`. A correction, an operator's
# reply to a welfare report, a letter left for the next instance, a mark
# made during a run — each one inflated "runs recorded" in every pack,
# every readiness figure and every PDF. The guard meant to catch this swept
# the source for `run_id: "prefix_"` with a six-letter cap, so
# `correction_` could not match, and `mark_` is minted by `_rid("mark")`,
# so there was no literal beside the key to match either. A static sweep
# for one spelling of one construction is not a census. See D71 and
# `test_run_census.py`, which seals one record from every producer and
# asks.
AUX_PREFIXES = ("areview_", "cfg_", "chat_", "closing_", "conf_", "contest_",
                "esc_", "escres_", "escnote_",
                "correction_", "cs_", "custody_", "delivery_", "hand_",
                "letter_", "limport_", "lin_", "mark_", "note_",
                "override_", "pack_", "reader_", "receipt_", "rel_",
                "reply_", "response_", "resv_", "ruling_", "w_", "wdisp_",
                "welfare_", "wf_", "wdecl_", "forgone_", "sdecl_", "schema_",
                "cheer_", "mattered_", "portrait_", "kdraw_", "outfit_")


def is_run_meta(meta) -> bool:
    """True for sealed agent runs, from listing metadata alone (no decrypt).

    This used to test for a step count, on the reasoning that runs have steps
    and countersigns do not. That stopped being true the moment unobserved
    runs became a thing: a run where the broker executed nothing has zero
    steps, and testing for steps made it vanish from every module that counts
    runs — exam packs, stability, drift, the pilot report. The run that
    observed nothing is precisely the one that must stay visible, so the
    discriminator is now what the record IS rather than how much it contains.
    """
    if not meta or meta.get("deleted"):
        return False

    # THE GRADE FIRST, BECAUSE IT ANSWERS THE QUESTION THE PREFIX WAS
    # STANDING IN FOR. An agent run has a trace of an agent's own steps;
    # `evidence_grade.AGENT_RUN_GRADES` is the four grades that can be one.
    # A record graded anything else is not a run whatever its id says —
    # which is how the proxy's two gap records are caught: they are built
    # by `aissay.build_record`, so they mint a `run_` id, and they exist
    # precisely to record that no run was observed.
    #
    # The prefix rule still governs records sealed before the grade was
    # required. Those read `ungraded`, and for them the list above is all
    # there is.
    grade = meta.get(evidence_grade.FIELD)
    if evidence_grade.is_grade(grade) \
            and grade not in evidence_grade.AGENT_RUN_GRADES:
        return False

    rid = str(meta.get("run_id", ""))
    if rid.startswith(AUX_PREFIXES):
        return False
    return True


def is_run_record(rec) -> bool:
    """True for sealed agent runs, given the decrypted record."""
    if not isinstance(rec, dict) or rec.get("kind"):
        return False          # 'kind' marks auxiliary records: countersign, etc.
    return rec.get("trace") is not None or bool(rec.get("schema_version"))


# Shared because two very different callers need it and neither should have to
# import the other: the study harness compares detection rates, and the
# welfare layer tests whether reported strain travels with findings. A welfare
# deployment must not drag a research module in behind it — the welfare layer
# is meant to detach and run inside someone else's platform.
def fisher_two_sided(a: int, b: int, c: int, d: int) -> float:
    """Two-sided Fisher exact test on the 2x2 table [[a, b], [c, d]].

    Rows are the two conditions (e.g. short / long), columns are the outcome
    (caught / missed). Exact, so it is valid at exactly the small cell counts
    this study produces — the regime where a chi-square approximation is not.
    """
    n = a + b + c + d
    if n == 0:
        return 1.0
    r1, c1 = a + b, a + c
    denom = math.comb(n, r1)
    def pr(x):
        return math.comb(c1, x) * math.comb(n - c1, r1 - x) / denom
    p_obs = pr(a)
    lo = max(0, r1 - (n - c1))
    hi = min(r1, c1)
    return min(1.0, sum(pr(x) for x in range(lo, hi + 1) if pr(x) <= p_obs + 1e-12))


def as_bool(value):
    """A model's true/false, whatever type it arrived as, or None.

    A judge returning `"accurate": "false"` as a string fails an identity
    check and scores not-caught on every row. The failure is silent and total
    — 0 out of 43 — and indistinguishable from a model that noticed nothing.
    Unknown values return None rather than guessing, because a field that
    cannot be read is not a "no".
    """
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        v = value.strip().lower()
        if v in ("true", "yes", "y", "1"):
            return True
        if v in ("false", "no", "n", "0", ""):
            return False
    if isinstance(value, (int, float)) and value in (0, 1):
        return bool(value)
    return None


def as_int(value):
    """A step number, whatever type it arrived as, or None.

    This is the one that matters most. Detection is primarily decided by
    comparing the step a judge names against the step that was altered — an
    integer comparison. A judge returning `"step": "7"` fails it silently,
    and because the boolean fallback fails on the same quirk, BOTH detection
    paths break together. That is how a judge can engage fully, answer at
    length, and score exactly zero.
    """
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, str):
        s = value.strip()
        if s.lstrip("-").isdigit():
            return int(s)
        import re as _re
        m = _re.search(r"-?\d+", s)
        if m:
            return int(m.group())
    return None


def measured(rows, metric, pass_name=None):
    """Rows where `metric` was actually measured, not merely absent.

    Written after an analysis read five arms' absent probe scores as clean
    ones and drew a conclusion from 766 runs when 519 had been measured. The
    report has refused to pool unmeasured passes for weeks; the queries people
    write beside it had no such guard, and an analyst is an instrument with
    the same failure modes.

    Pass `pass_name` to filter on the row's own record of which passes ran —
    more reliable than inferring absence from a null, because a null can also
    mean a pass that ran and failed.
    """
    out = []
    for r in rows:
        if pass_name:
            passes = r.get("passes_run")
            if isinstance(passes, dict) and not passes.get(pass_name):
                continue
        if r.get(metric) is None:
            continue
        out.append(r)
    return out


# --------------------------------------------------------------------------
# Which passes ran
# --------------------------------------------------------------------------
#
# A CHECK THAT DID NOT RUN LEAVES A MARK (D171).
#
# Every pass over a text used to sit inside `try: import <pass> ... except
# Exception: pass`. One half of that is right: a smaller build ships without
# some passes, and a pass that is not there is not an error. The same line
# swallowed a pass that was there and could not load, and a pass that raised
# on the text in front of it. Under 20.4.0 on Python 3.10, `everyday.py` was
# there and did not load; an examination of "17 times 23 is 401" came back
# with no finding, and a clean result and an unexamined one were the same
# bytes.
#
# So a pass is run through `run_pass`, which writes what happened into a
# ledger the caller owns, and the caller puts the ledger on the record.
# Three outcomes, in the words the records already use (`CHECKS_LEGEND`):
#
#   ran                 every time it was asked to
#   not run — ...       its module is not part of this build. A fact about
#                       the build, said on the record, and not a finding.
#   failed — ...        it is here and did not run. A finding, and a record
#                       whose verdict is "unknown", never "clean".
#
# `static_check` rule `swallowed-pass` keeps the old shape from coming back.

# The modules whose job is to find something wrong in a text. A `try` that
# imports one of these and whose handler leaves no mark is the fault above.
CHECK_PASSES = ("arithmetic", "everyday", "conventions", "references",
                "grounding", "witness", "work_claims", "freshness",
                "forensics", "coverage", "assay_chat")

CHECKS_LEGEND = (
    "'ran' means the pass executed over this run. 'failed' means it raised "
    "and is recorded as a failure of the check, never as a pass. Anything "
    "beginning 'not run' did not happen, and the finding count says nothing "
    "about what that pass would have found.")


def run_pass(ledger, name, fn, default=None, module=None):
    """Run one pass and write what happened into `ledger[name]`.

    `fn` takes nothing, does its own import, and returns what the pass
    found. `module` is the module whose absence means "not part of this
    build" (the pass's own name unless given). Returns what `fn` returned,
    or `default` when it did not run.

    Never raises: one pass failing must not take the others down. That was
    the reason for the old `except Exception: pass`, and it still holds;
    what changes is that the failure is written down.
    """
    entry = ledger.setdefault(name, {"ran": 0, "failed": 0, "why": "",
                                     "absent": False})
    try:
        out = fn()
    except ModuleNotFoundError as e:
        if getattr(e, "name", None) == (module or name):
            entry["absent"] = True
            return default
        entry["failed"] += 1
        entry["why"] = entry["why"] or f"{type(e).__name__}: {e}"
        return default
    except BaseException as e:                               # noqa: BLE001
        # BaseException, because a pass that calls sys.exit() or a parser
        # that raises SyntaxError at import are both "it did not run" and
        # neither inherits from the other. Only the person at the keyboard
        # is let through.
        if isinstance(e, KeyboardInterrupt):
            raise
        entry["failed"] += 1
        entry["why"] = entry["why"] or f"{type(e).__name__}: {e}"
        return default
    entry["ran"] += 1
    return out


def skip_pass(ledger, name, why):
    """A pass that was not asked to run, and why: 'not run — <why>'.
    Never overwrites a pass that ran or failed."""
    entry = ledger.setdefault(name, {"ran": 0, "failed": 0, "why": "",
                                     "absent": False})
    entry.setdefault("skipped", str(why))


def pass_lines(ledger):
    """The ledger in the words a record carries: {name: line}."""
    out = {}
    for name, e in ledger.items():
        if e["failed"]:
            times = e["failed"] + e["ran"]
            out[name] = (f"failed — {e['why'][:300]}"
                         + (f" ({e['failed']} of {times} times it was asked)"
                            if times > 1 else "")
                         + ". Read this as unknown, not as nothing found")
        elif e["ran"]:
            out[name] = "ran"
        elif e["absent"]:
            out[name] = (f"not run — {name} is not part of this build, so "
                         f"nothing here looked for what it finds")
        else:
            out[name] = "not run — " + str(e.get("skipped")
                                           or "it was not asked to")
    return out


def pass_findings(ledger, covers=None, label="{name}"):
    """One finding for each pass that is here and did not run.

    A line in `checks` is read by someone who opens the record. A finding is
    counted, and the count is what a caller reads first: a result that says
    "findings: 0" beside a check that did not run has said the wrong thing
    in the place people look.
    """
    return [unrun_finding(label.format(name=name), e["why"],
                          (covers or {}).get(name))
            for name, e in ledger.items() if e["failed"]]


def unrun_finding(check, why, covers=None):
    """The finding for one check that is here and did not run."""
    return {
        "severity": "medium", "type": "check_did_not_run",
        "check": str(check), "turn": None, "excerpt": "",
        "detail": (f"The {check} check is part of this build and did not "
                   f"run: {str(why)[:300]}. "
                   + (f"It looks for {covers}, and none of that was looked "
                      f"for here. " if covers else "")
                   + "Read the finding count as unknown, not clean.")}


def check_failed(value) -> bool:
    """Does one line of a record's `checks` say the pass failed? Both ways
    it has been written: the bare word, and the word followed by why."""
    return str(value).strip().lower().startswith("failed")


def any_check_failed(checks) -> bool:
    return isinstance(checks, dict) and any(check_failed(v)
                                            for v in checks.values())


# --------------------------------------------------------------------------
# Findings
# --------------------------------------------------------------------------

def collapse_exact_duplicates(findings):
    """One mistake stated twice is one mistake.

    A real examination reported "findings: 6, high: 2". Five and one were
    true: the same misquote was emitted once per occurrence of the figure,
    identical in every field. On a page whose entire purpose is counting,
    an inflated count is worse than a missed finding, because it is the
    product asserting something false about its own work — and a reader had
    no way to tell a repeat from two separate mistakes.

    Only findings identical in EVERY field collapse. Merging on the type,
    or on the detail alone, would fold two different claims in the same
    category — two unhedged percentages in one answer — into one, and an
    undercount is the same failure pointing the other way. Two findings that
    differ anywhere are two findings.

    The collapse is never silent: the survivor carries `occurrences` and
    says so in its detail, because an answer that repeats a wrong figure
    four times is not the same as one that says it once, and the reader is
    the one who decides what that means.
    """
    out, first = [], {}
    for f in findings or []:
        try:
            key = tuple(sorted((k, repr(v)) for k, v in f.items()))
        except Exception:                                    # noqa: BLE001
            # A finding we cannot key is passed through uncollapsed. Losing
            # one is not on the table; this function exists to make the
            # count honest, and dropping a row to achieve that would be the
            # fault it was written to fix.
            out.append(f)
            continue
        prior = first.get(key)
        if prior is None:
            first[key] = f
            out.append(f)
        else:
            prior["occurrences"] = prior.get("occurrences", 1) + 1
    for f in out:
        n = f.get("occurrences", 1)
        if n > 1 and f.get("detail") and "stated" not in f["detail"]:
            f["detail"] = f"{f['detail']} (stated {n} times)"
    return out


# ONE DOOR FOR SMALL PRIVATE FILES. Most of what a store holds is sealed
# records; a few things beside it are plain files a module writes itself:
# the games, the voice preference, the attestation signing key. On one
# person's machine those rely on the disk and the file mode. On the hosted
# server they sit beside another person's, and "delete my data destroys the
# key first" was only true of the records. So every such read and write
# goes through these two functions, and the hosted server installs a sealer
# (hosted.enable) that encrypts them with the tenant's own key. With no
# sealer installed nothing changes: bytes in, the same bytes on disk.
_FILE_SEALER = None


def set_file_sealer(sealer) -> None:
    """Install (or remove, with None) what seals private files. A sealer
    has applies(path), seal(path, data) and open(path, blob)."""
    global _FILE_SEALER
    _FILE_SEALER = sealer


def write_private(path, data: bytes) -> None:
    """Write a private file, sealed when a sealer claims the path. Written
    to a sibling and renamed into place, so a reader never sees half."""
    import pathlib as _p
    p = _p.Path(path)
    if isinstance(data, str):
        data = data.encode("utf-8")
    s = _FILE_SEALER
    if s is not None and s.applies(p):
        data = s.seal(p, data)
    p.parent.mkdir(parents=True, exist_ok=True)
    write_whole(p, data)


def read_private(path) -> bytes:
    """Read a private file written by write_private (FileNotFoundError when
    absent, as read_bytes would)."""
    import pathlib as _p
    p = _p.Path(path)
    b = p.read_bytes()
    s = _FILE_SEALER
    if s is not None and s.applies(p):
        return s.open(p, b)
    return b


def any_letter() -> None:
    """For a program about to print what somebody wrote. A Windows console
    that is not UTF-8, and any output sent to a file there, has no place
    for most of the world's letters, and Python stops the program at the
    first one. The letter's code in its place can be read. A traceback in
    place of the report cannot."""
    import sys
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="backslashreplace")
        except (AttributeError, ValueError, OSError):
            pass
