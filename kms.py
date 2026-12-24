#!/usr/bin/env python3
# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
kms.py — the store's master key, held by the customer's own key manager.

WHAT THIS IS. A fetcher, not an integration. The store generates its master
key locally, asks the customer's key manager to wrap it, and keeps only the
wrapped form. At open time it asks the key manager to unwrap it. Whoever the
key manager refuses cannot open the store: their users, their roles and
their revocation, enforced at a boundary we do not control and should not
imitate.

THE WHOLE INTERFACE IS TWO OPERATIONS.

    wrap(key_ref, plaintext, context=None)    -> ciphertext
    unwrap(key_ref, ciphertext, context=None) -> plaintext

That maps without adapters onto AWS KMS Encrypt/Decrypt, Azure Key Vault
wrapKey/unwrapKey, GCP KMS encrypt/decrypt and Vault transit. Nothing else is
asked of a backend. No generate-data-key (it is composable from local random
plus wrap), and no create, rotate or destroy: the key's lifecycle belongs to
the customer's key manager, and a vendor that manages keys has written the
key manager this project refuses to write.

BINDING CONTEXT. The store binds every wrap to its own store_id. That buys
two things: the key manager's own audit log records which store each unwrap
was for, and a wrapped key cannot be spliced with another store's context.
It does NOT stop a whole key file being copied to another store — the
store_id travels inside the file, so the copy carries its context with it.
What stops that copy is the key declaration: a store is declared under its
key at creation, and refuses any key it did not declare. A backend that
cannot bind context must say so and REFUSE a context it is handed —
silently ignoring a binding is inferring that the binding held.

NO BACKEND IS SELECTED FROM THE ENVIRONMENT. A backend is an object passed to
SecureStore in code. An environment variable that could switch the store to a
stub is a spoofable control, so `AISSAY_KEY_PROVIDER=kms` alone is refused.

NO CLOUD SDK SHIPS. `StubKMS` below proves the seam in tests. A real backend
(AWS, Azure, GCP, Vault) is added when a customer names one and it has run
against the real service — never before, because key-handling code that has
never run is the mechanism-that-does-not-fire failure in the place it would
hurt most.

KEY REFERENCES NEVER APPEAR IN OUTPUT. An ARN or key URL names the
customer's infrastructure. Errors, logs and packs carry `ref_label()`, a
short one-way fingerprint that lets a reader match two references without
seeing either.
"""
from __future__ import annotations

import hashlib
import json
import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


class KMSError(Exception):
    """Base class. Every failure opening a KMS-sealed store is one of these,
    and none of them falls back to anything."""
    failure = "kms_error"


class KMSUnavailable(KMSError):
    """The key manager could not be reached. Not a verdict on the caller."""
    failure = "unavailable"


class KMSDenied(KMSError):
    """The key manager refused this caller. This is the access control."""
    failure = "denied"


class KMSRejected(KMSError):
    """The key manager refused the ciphertext: wrong key, wrong context, or
    altered. Authentication failed; nothing was decrypted."""
    failure = "rejected"


class KMSBindingUnsupported(KMSError):
    """The backend cannot bind a context and was handed one. It refuses
    rather than ignoring the binding."""
    failure = "binding_unsupported"


FAILURES = (KMSUnavailable, KMSDenied, KMSRejected, KMSBindingUnsupported)


def ref_label(key_ref: str) -> str:
    """A reference a reader can compare but not read."""
    return "ref:" + hashlib.sha256(
        b"aissay-kms-ref:v1\x00" + str(key_ref).encode()).hexdigest()[:12]


def context_aad(context: dict | None) -> bytes | None:
    if context is None:
        return None
    return json.dumps(context, sort_keys=True, separators=(",", ":")).encode()


class StubKMS:
    """An in-process key manager for tests. Never a default, never selected
    by environment: a test constructs one and passes it in.

    It can be told to be unreachable, to deny, or to lack context support,
    so every failure path the store must handle is exercised."""

    kind = "stub"

    def __init__(self, supports_context: bool = True):
        self.supports_context = supports_context
        self._keys: dict[str, bytes] = {}
        self.unavailable = False
        self.denied: set[str] = set()
        self.calls: list[tuple[str, str]] = []

    def create_key(self, key_ref: str) -> None:
        """Test setup only. Key lifecycle is the key manager's, not ours;
        this exists because a stub has no console to create one in."""
        self._keys[key_ref] = AESGCM.generate_key(bit_length=256)

    def _gate(self, op, key_ref, context):
        self.calls.append((op, ref_label(key_ref)))
        if self.unavailable:
            raise KMSUnavailable(f"key manager unreachable ({ref_label(key_ref)})")
        if key_ref in self.denied:
            raise KMSDenied(f"key manager denied {op} on {ref_label(key_ref)}")
        if context is not None and not self.supports_context:
            raise KMSBindingUnsupported(
                "this backend cannot bind a context and was handed one")
        if key_ref not in self._keys:
            raise KMSDenied(f"no such key, or no access: {ref_label(key_ref)}")

    def wrap(self, key_ref: str, plaintext: bytes, context=None) -> bytes:
        self._gate("wrap", key_ref, context)
        n = os.urandom(12)
        return n + AESGCM(self._keys[key_ref]).encrypt(
            n, plaintext, context_aad(context))

    def unwrap(self, key_ref: str, ciphertext: bytes, context=None) -> bytes:
        self._gate("unwrap", key_ref, context)
        try:
            return AESGCM(self._keys[key_ref]).decrypt(
                ciphertext[:12], ciphertext[12:], context_aad(context))
        except Exception as e:                               # noqa: BLE001
            raise KMSRejected(
                f"ciphertext rejected under {ref_label(key_ref)}: wrong key, "
                f"wrong context, or altered") from e


def check_backend(backend) -> None:
    """Refuse an object that is not a backend, before it is trusted with a
    key. Declared attributes, not duck-typed guesses."""
    missing = [a for a in ("kind", "supports_context", "wrap", "unwrap")
               if not hasattr(backend, a)]
    if missing:
        raise TypeError(f"not a KMS backend: missing {', '.join(missing)}. "
                        f"A backend declares `kind` and `supports_context` "
                        f"and provides wrap() and unwrap().")
    if not isinstance(backend.kind, str) or not backend.kind:
        raise TypeError("a KMS backend must declare a non-empty `kind`")
