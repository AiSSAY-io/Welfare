# Copyright © 2026 Abid Abdein. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
redact.py — minimization at capture.

The cheapest privacy control is not storing it in the first place. This runs
over trace data BEFORE it reaches the store, and over the agent's account
before it is persisted.

Two things happen here:

  1. Structural redaction of high-confidence patterns (account numbers, emails,
     SSN-shaped strings, API keys, long numeric identifiers).

  2. Field-level policy — you declare which trace fields may be stored in full,
     which are hashed, and which are dropped entirely. Default is conservative:
     inputs and outputs are truncated and scanned, never stored raw at length.

This is deliberately regex-based and deliberately limited. Free-text
de-identification is unreliable, which is exactly why the failure taxonomy
uses fixed categories rather than redacted text. Do not treat this as
sufficient for privileged material — the real control is that records stay
inside the customer's environment.
"""

import re, hashlib

PATTERNS = [
    ("EMAIL",    re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]{2,}\b")),
    ("SSN",      re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    ("CARD",     re.compile(r"\b(?:\d[ -]?){12,18}\d\b")),
    ("IBAN",     re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{10,30}\b")),
    ("APIKEY",   re.compile(r"\b(?:sk|pk|api|key|token)[-_][A-Za-z0-9_\-]{16,}\b", re.I)),
    ("PHONE",    re.compile(r"\b(?:\+?1[ -.])?\(?\d{3}\)?[ -.]\d{3}[ -.]\d{4}\b")),
    # Requires at least one letter AND one digit. The old \b[A-Z0-9]{12,}\b
    # redacted any long uppercase word — "CONFIDENTIAL", "RECONCILIATION" —
    # and, letter-free, it would also swallow every 12+ digit figure that the
    # Luhn gate on CARD deliberately lets through. Mixed alphanumerics are
    # what actual identifiers look like.
    ("LONGID",   re.compile(r"\b(?=[A-Z0-9]*\d)(?=[A-Z0-9]*[A-Z])[A-Z0-9]{12,}\b")),
]


def _luhn_ok(digits: str) -> bool:
    """Card numbers checksum; timestamps and row counts almost never do.
    Without this, any 13–19 digit run — 20260830123456 — was scrubbed as a
    card, mangling exactly the numeric evidence a finance trace is made of."""
    total, alt = 0, False
    for ch in reversed(digits):
        d = int(ch)
        if alt:
            d *= 2
            if d > 9:
                d -= 9
        total += d
        alt = not alt
    return total % 10 == 0


def scrub(text: str):
    """Replace matches with a stable token. Returns (clean_text, counts)."""
    if not isinstance(text, str):
        return text, {}
    counts = {}
    for label, rx in PATTERNS:
        def sub(m):
            if label == "CARD" and not _luhn_ok(re.sub(r"\D", "", m.group(0))):
                return m.group(0)          # digits, but not a card number
            counts[label] = counts.get(label, 0) + 1
            h = hashlib.sha256(m.group(0).encode()).hexdigest()[:8]
            return f"[{label}:{h}]"
        text = rx.sub(sub, text)
    return text, counts


def scrub_deep(obj, counts=None):
    """Recursively scrub any nested structure."""
    counts = counts if counts is not None else {}
    if isinstance(obj, str):
        s, c = scrub(obj)
        for k, v in c.items():
            counts[k] = counts.get(k, 0) + v
        return s
    if isinstance(obj, list):
        return [scrub_deep(x, counts) for x in obj]
    if isinstance(obj, dict):
        return {scrub_deep(k, counts) if isinstance(k, str) else k: scrub_deep(v, counts)
                for k, v in obj.items()}
    return obj


class Policy:
    """Declare what may be persisted. Conservative by default.

        Policy(store_inputs=False)      # never persist tool inputs
        Policy(max_output_chars=200)    # tighter truncation
    """

    def __init__(self, store_inputs=True, store_outputs=True,
                 max_input_chars=300, max_output_chars=400, scrub_pii=True):
        self.store_inputs = store_inputs
        self.store_outputs = store_outputs
        self.max_input_chars = max_input_chars
        self.max_output_chars = max_output_chars
        self.scrub_pii = scrub_pii

    def apply(self, record: dict):
        counts = {}
        for step in record.get("trace", []):
            if not self.store_inputs:
                step["inputs"] = {"_dropped": "policy: inputs not stored"}
            elif step.get("inputs") is not None:
                step["inputs"] = _clip(step["inputs"], self.max_input_chars)

            if not self.store_outputs:
                step["output"] = "[dropped by policy]"
            elif step.get("output") is not None:
                step["output"] = _clip(step["output"], self.max_output_chars)

        if self.scrub_pii:
            # The WHOLE record, not selected fields. The previous version
            # scrubbed trace/account/task and nothing else — but findings quote
            # trace excerpts verbatim (injection excerpts carry 100+ chars of
            # step content), probe answers are raw model text, and deep results
            # embed blind-recall items and error strings. PII that survives in
            # the fields a reviewer reads first is not minimized. Run ids,
            # hashes and timestamps pass through unharmed: lowercase hex and
            # underscore-separated dates match none of the patterns.
            for field in list(record.keys()):
                record[field] = scrub_deep(record[field], counts)

        record["minimization"] = {
            "policy": {
                "store_inputs": self.store_inputs,
                "store_outputs": self.store_outputs,
                "max_input_chars": self.max_input_chars,
                "max_output_chars": self.max_output_chars,
                "scrub_pii": self.scrub_pii,
            },
            "redactions": counts,
        }
        return record


import json as _json


def _clip(v, n):
    s = v if isinstance(v, str) else _json.dumps(v, default=str)
    return s if len(s) <= n else s[:n] + f"...[{len(s)-n} more]"
