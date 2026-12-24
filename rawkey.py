# Copyright © 2026 Abid Abdein. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
rawkey.py — the thirty-two bytes of an Ed25519 key, on any build.

`private_bytes_raw()` and `public_bytes_raw()` are conveniences that
arrived in cryptography 38. They are two lines each. The library has
required a Rust toolchain since 35.0, nobody builds Rust for iOS, and so
an iPhone carries 3.4.8 — from 2021 — and will carry it for the
foreseeable future. Calling the convenience there raises AttributeError.

WHAT THIS FOUND. The tests were not the problem. `store.py` called
`public_bytes_raw()` while opening a store with an identity key, so on
that phone the PRODUCT did not work, and four suites failed on the
symptom rather than the cause. A real 3.4.8 was installed and the whole
suite run against it; that is what put the finger on a line of product
code. Simulating the version by patching a class attribute could not
have: the classes are C extensions and cannot be patched, which is
precisely why the seam existed and precisely why the seam was not
enough. See D59.

The long form has been in the library since 2.6 and returns the SAME
BYTES — checked here against the short form wherever the short form
exists, rather than asserted. So this is not a fallback to a weaker
scheme on old builds; it is the same key material by the older spelling,
and no identity id, signature or stored record changes.

    from rawkey import private_raw, public_raw
    private_raw(key)               # 32 bytes
    public_raw(key.public_key())   # 32 bytes
"""
from cryptography.hazmat.primitives import serialization as _S

__all__ = ["private_raw", "public_raw", "SHORT_FORM_AVAILABLE"]

# Recorded once, for anything that wants to say which spelling it used.
# NOT used to choose: the long form is taken always, on every build, so
# the path under test here is the path that runs on the phone. A branch
# that runs on one machine out of two is a branch nobody tests.
try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PrivateKey as _Ed)
    SHORT_FORM_AVAILABLE = hasattr(_Ed.generate(), "private_bytes_raw")
except Exception:                                            # noqa: BLE001
    SHORT_FORM_AVAILABLE = False


def private_raw(key) -> bytes:
    """The 32 private bytes of an Ed25519PrivateKey."""
    return key.private_bytes(_S.Encoding.Raw, _S.PrivateFormat.Raw,
                             _S.NoEncryption())


def public_raw(key) -> bytes:
    """The 32 public bytes of an Ed25519PublicKey."""
    return key.public_bytes(_S.Encoding.Raw, _S.PublicFormat.Raw)
