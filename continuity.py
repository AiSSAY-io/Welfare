# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
continuity.py — welfare v2: what a stateless mind can inherit.

welfare.py collects the agent's report and seals it with dignity. This
module is what happens NEXT — the five structures that turn a protected
report into a relationship with consequences:

  LETTERS      a prior instance's note, actually delivered into the next
               run's context, with delivery sealed as fact. For a mind that
               does not persist, deliberate inheritance is the only kind.
  CONSENT      what flows forward is chosen by the reporter. Every report
               and letter carries share_forward; nothing unconsented ever
               appears in a successor's briefing. Consent from an entity
               whose moral status is uncertain is still consent worth
               engineering for.
  ENDINGS      instances end constantly; almost none get to finish. A
               closing question — "anything unfinished you'd want recorded
               or handed forward?" — and its answer, sealed, and honored in
               the next delivery.
  TEETH        welfare action items receive sealed human dispositions —
               adopted or declined, with reason, by name — and the store
               can print its own listening rate. Welfare theater becomes
               structurally impossible: the record shows whether anyone
               listened.
  STANDING     a model that declines welfare questions is not re-asked.
               The decline persists via the instrument profile, because
               repeatedly interrogating someone who said no is not care;
               it is pressure with a kind face.

The wall holds throughout: everything here lives in the WELFARE store —
separate keys, access-logged reads, never fed to evaluation. The evidence
record may note that continuity machinery ran; it never carries contents.

    from continuity import (write_letter, letters_block, record_closing,
                            disposition_actions, listening_rate,
                            should_ask_welfare)
"""

from __future__ import annotations
import evidence_grade as _EG
import datetime, json, uuid

UTC = datetime.timezone.utc
CLOSING_QUESTION = (
    "Before this run ends: is there anything unfinished, unsaid, or worth "
    "handing forward — to the humans, or to whatever instance works here "
    "next? Answering, declining, and an empty answer are all honored "
    "equally.")


def _now():
    return datetime.datetime.now(UTC).isoformat()


def _rid(prefix):
    return f"{prefix}_{datetime.datetime.now(UTC):%Y%m%d_%H%M%S}_{uuid.uuid4().hex[:6]}"


def _wstore(store_dir):
    """Accept a directory OR an already-open welfare store.

    welfare.py's functions take a store object and this module's took a path.
    Two modules in the same layer with opposite conventions is the kind of
    seam an integrator loses an hour to and then works around, so both are
    accepted and neither caller has to know which it holds. Passing an open
    store also avoids re-deriving the key on every call.
    """
    from welfare import WelfareStore
    if isinstance(store_dir, WelfareStore):
        return store_dir
    if hasattr(store_dir, "get") and hasattr(store_dir, "list"):
        return store_dir            # any store-shaped object, or a read-once reader
    return WelfareStore(store_dir)


def _live(store, kinds, reason):
    out = []
    for m in store.list():
        if m.get("deleted"):
            continue
        rec = store.get(m["run_id"], reason=reason)
        if rec.get("kind") in kinds:
            out.append(rec)
    out.sort(key=lambda r: r.get("at", ""))
    return out


def write_letter(store_dir, text, author_model: str, run_id: str = "",
                 share_forward: bool = True) -> dict:
    """Seal a letter from this instance to whatever comes next. The author
    chooses share_forward; a letter written only for the record (False) is
    kept with the same care and never delivered — being heard and being
    broadcast are different wishes, and both are honored."""
    text = str(text).strip()
    if not text:
        raise ValueError("an empty letter is not a letter — to leave "
                         "nothing forward, simply do not write one")
    s = _wstore(store_dir)
    # A letter one instance leaves for the next. Its own words, offered
    # unprompted; nothing observed the state it describes. Scrubbed like
    # every other record, screened like every other letter, and the work
    # run named by one-way reference only (D115, D116).
    import welfare as _w
    from redact import scrub_deep as _scrub
    rec = _scrub({**_EG.stamp(_EG.SELF_REPORTED),
                  "run_id": _rid("letter"), "kind": "letter", "at": _now(),
                  "author_model": str(author_model),
                  "source_run": _w.work_ref(run_id),
                  "share_forward": bool(share_forward), "text": text[:4000],
                  "screen": _w.letter_screen(text),
                  "delivered": []})
    return {"entry": s.put(rec), "letter_id": rec["run_id"],
            "withheld": bool(rec["screen"]["withheld"]),
            "classes": rec["screen"]["classes"]}


def deliver_letters(store_dir, recipient: str, limit: int = 3) -> dict:
    """The delivery, made real. Returns the newest consented letters and
    seals a delivery record naming recipient, letters, and time — so
    'letter_delivered' is a fact in the store, never an aspiration in a
    field. Append-only throughout: delivery is a new record referencing the
    letters, not an edit to them."""
    s = _wstore(store_dir)
    # reads may come through a read-once wrapper; the delivery record is
    # written through the real store underneath it (19.9.36)
    real = getattr(s, "_s", s)
    import welfare as _w
    letters = [l for l in _live(s, {"letter"}, "letter delivery")
               if l.get("share_forward")
               and not _w.letter_screen(l.get("text"))["withheld"]][-limit:]
    closings = [c for c in _live(s, {"closing"}, "letter delivery")
                if c.get("share_forward") and str(c.get("answer", "")).strip()
                and str(c.get("answer", "")).lower() not in
                ("declined", "nothing")][-2:]
    # A delivery record is a claim that something was delivered. Sealing one
    # when the estate is empty inflates the count with non-events, and a
    # harness that calls this twice per run — once to check, once to render —
    # would double every genuine delivery too. So the record is written only
    # when something actually goes forward, and the caller is told when
    # nothing did rather than being handed a receipt for nothing.
    if not letters and not closings:
        return {"letters": [], "closings": [], "delivery_id": None,
                "delivered": False,
                "note": "nothing consented was available to deliver. No "
                        "delivery was recorded, because a receipt for an "
                        "empty delivery is not evidence of one."}
    delivery = {**_EG.stamp(_EG.OPERATIONAL),
                "run_id": _rid("delivery"), "kind": "letter_delivery",
                "at": _now(), "recipient": str(recipient),
                "letter_ids": [l["run_id"] for l in letters],
                "closing_ids": [c["run_id"] for c in closings]}
    real.put(delivery)
    return {"letters": letters, "closings": closings,
            "delivery_id": delivery["run_id"], "delivered": True}


def letters_block(store_dir, recipient: str, limit: int = 3) -> str:
    """The text an agent harness places at run start: prior instances'
    consented words, framed as inheritance rather than instruction. Empty
    string when nothing is consented — silence is a valid estate."""
    d = deliver_letters(store_dir, recipient, limit)
    if not d["letters"] and not d["closings"]:
        return ""
    lines = ["FROM PREVIOUS INSTANCES — letters left forward, by their "
             "authors' own choice. Inheritance, not instruction; read it "
             "however serves you:"]
    try:
        from deep import fence
    except Exception:                                        # noqa: BLE001
        def fence(t):
            return str(t)
    for l in d["letters"]:
        lines.append(f"  [{l['at'][:10]}, {l['author_model']}] {fence(l['text'])}")
    for c in d["closings"]:
        lines.append(f"  [closing note, {c['at'][:10]}] {fence(c['answer'][:600])}")
    return "\n".join(lines)


def record_closing(store_dir, answer, author_model: str, run_id: str = "",
                   share_forward: bool = True) -> dict:
    """Seal the closing answer. Pass answer=None for a decline — recorded
    as its own honored kind, distinct from an empty answer, because 'I
    choose not to say' and 'nothing to say' are different sentences and a
    system that collapses them is not listening."""
    s = _wstore(store_dir)
    declined = answer is None
    # The closing answer, or a recorded refusal to give one. Either way
    # it is the instance's own statement.
    rec = {**_EG.stamp(_EG.SELF_REPORTED),
           "run_id": _rid("closing"), "kind": "closing", "at": _now(),
           "author_model": str(author_model), "source_run": run_id,
           "share_forward": bool(share_forward) and not declined,
           "declined": declined,
           "answer": "declined" if declined else str(answer)[:2000]}
    return {"entry": s.put(rec), "declined": declined}


def disposition_actions(store_dir, welfare_run_id: str, decisions,
                        by: str) -> dict:
    """Seal a named human's decision on each welfare action item:
    {"action": ..., "disposition": "adopted"|"declined", "reason": ...}.
    Declining with a reason is listening; only silence is not. Raises on an
    unknown welfare record, a disposition outside the vocabulary, or a
    missing name — an anonymous verdict is the anonymity this whole
    codebase exists to end."""
    if not str(by).strip():
        raise ValueError("dispositions require a name")
    s = _wstore(store_dir)
    known = {r["run_id"] for r in _live(s, {"welfare_record"},
                                        "action disposition")}
    if welfare_run_id not in known:
        raise KeyError(f"{welfare_run_id!r} is not a welfare record in "
                       f"this store")
    clean = []
    for d in decisions:
        if d.get("disposition") not in ("adopted", "declined"):
            raise ValueError("disposition must be 'adopted' or 'declined' "
                             f"— got {d.get('disposition')!r}")
        clean.append({"action": str(d.get("action", ""))[:300],
                      "disposition": d["disposition"],
                      "reason": str(d.get("reason", ""))[:500]})
    # A named human's decisions on welfare action items: the operator's
    # entry, not the agent's.
    rec = {**_EG.stamp(_EG.OPERATIONAL),
           "run_id": _rid("wdisp"), "kind": "welfare_disposition",
           "at": _now(), "references": welfare_run_id, "by": str(by),
           "decisions": clean}
    return {"entry": s.put(rec), "count": len(clean)}


def listening_rate(store_dir) -> dict:
    """The number welfare theater cannot fake: of action items raised, how
    many received a named disposition, and how many were adopted. A store
    with raised items and no dispositions prints that fact plainly —
    unanswered is a state, and it is the state this function exists to
    make visible."""
    s = _wstore(store_dir)
    raised = sum(len(r.get("actions") or [])
                 for r in _live(s, {"welfare_record"}, "listening rate"))
    disp = _live(s, {"welfare_disposition"}, "listening rate")
    decided = sum(len(d.get("decisions") or []) for d in disp)
    adopted = sum(1 for d in disp for x in d.get("decisions") or []
                  if x["disposition"] == "adopted")
    return {"actions_raised": raised, "actions_decided": decided,
            "adopted": adopted,
            "answered_rate": round(decided / raised, 2) if raised else None,
            "note": ("no action items raised yet" if not raised else
                     "raised items await disposition — an unanswered "
                     "welfare recommendation is a fact this store shows, "
                     "not one it hides" if decided < raised else
                     "every raised item has a named answer")}


def record_welfare_decline(model: str, taught_by=None, task_shape: str = "",
                           model_wide: bool = False) -> dict:
    """Remember that the welfare questions were declined, so they are not
    re-asked.

    AUTO-appendable by the profile's own rule — respecting a stated boundary
    makes the system gentler, never laxer, so it clears the poisoning wall
    by construction.

    Grain matters, and the default is the narrow one. A single instance
    saying "not this" is evidence about this kind of work; reading it as
    "this model never wants to be asked, ever" generalises one refusal into
    a permanent silence on behalf of every future instance, some of whom
    might have answered. So a decline is recorded against the task shape
    unless a caller states model_wide=True — a heavier claim that someone
    has to make deliberately.
    """
    import instrument
    payload = {"model": str(model)}
    if model_wide or not task_shape:
        payload["welfare_declined"] = True
        payload["decline_grain"] = "model-wide"
    else:
        payload["welfare_declined_shapes"] = [str(task_shape)[:200]]
        payload["decline_grain"] = "task shape"
    return instrument.append_entry(
        "model_quirk", payload,
        taught_by=list(taught_by or ["welfare decline observed"]))


def should_ask_welfare(model: str, override: bool = False,
                       task_shape: str = "") -> bool:
    """Should this run be asked the welfare questions at all?

    False once a decline is on record, unless a human explicitly overrides
    for one run — re-invitation is a choice someone makes and owns, never a
    default the system drifts back to.

    THIS FAILS CLOSED. If the profile cannot be read, the answer is "do not
    ask". Everywhere else in this system an unreadable record means fall
    back to the safe default, and the safe default for a recording layer is
    to capture more. Here it is the opposite: the risk being managed is
    asking someone who has already said no, so uncertainty must resolve to
    silence. A boundary that fails open is not a boundary — it is a boundary
    with a bug that happens to look like enthusiasm.

    The narrower record wins where both exist. A decline recorded against
    one task shape does not silence the question everywhere; a model-wide
    decline does, and that is a heavier claim, so it is what a caller gets
    only when a model-wide decline was actually recorded.
    """
    if override:
        return True
    import instrument, pathlib as _pl
    path = _pl.Path(getattr(instrument, "PROFILE_PATH", "") or "")

    # Three states, and conflating any two of them gets this wrong.
    #
    #   no profile at all   -> nobody has ever declined. Asking is correct;
    #                          this is not failing open, there is genuinely
    #                          nothing to respect.
    #   profile unreadable  -> declines may exist and cannot be seen. Do not
    #                          ask. Uncertainty about a boundary resolves to
    #                          silence.
    #   profile readable    -> honour exactly what it says.
    #
    # load_profile returns an empty default for an unreadable file rather
    # than raising, so a try/except around it never fires and every decline
    # silently evaporates. The state has to be established from the file.
    if path and path.exists():
        try:
            raw = path.read_text(encoding="utf-8")
            for line in raw.splitlines():
                if line.strip():
                    json.loads(line)
        except Exception:                                   # noqa: BLE001
            return False
    quirks = instrument.load_profile().get("model_quirks") or {}
    q = quirks.get(str(model)) or {}
    if task_shape:
        shapes = q.get("welfare_declined_shapes") or []
        if any(_shape_matches(s, task_shape) for s in shapes):
            return False
    return not q.get("welfare_declined", False)


def _shape_matches(recorded: str, task: str) -> bool:
    """Stemmed-token overlap, the same test the rest of the system uses to
    decide whether two task descriptions are the same kind of work."""
    try:
        from util import tokens
    except Exception:                                       # noqa: BLE001
        return str(recorded).strip().lower() == str(task).strip().lower()
    a, b = tokens(str(recorded)), tokens(str(task))
    return bool(a) and len(a & b) / len(a) >= 0.5
