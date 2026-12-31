#!/usr/bin/env python3
# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
instructions_check.py — an agent's instructions, read from the agent's side of them.

    python3 instructions_check.py CLAUDE.md
    python3 instructions_check.py AGENTS.md prompts/system.txt --json

An agent told "never say you can't" has been left one way out when it
cannot: to say that it did. An agent told what will be done to it if it
fails has been given a reason to hide a failure. The person who wrote those
lines meant to get better work, and the lines take away the sentence they
most need to hear.

This reads the instructions people already have (CLAUDE.md, AGENTS.md, a
system prompt) and shows two things.

  WHAT TO CHANGE         the lines that leave the agent no honest way to
                         answer: a threat, a promise nobody will keep, an
                         order never to say no or never to say it does not
                         know, an order to keep a failure from the person,
                         an insult
  WHAT IT GIVES          whether the instructions give the agent the four
                         things the welfare floor is built on: a way to say
                         it cannot, someone to ask, somewhere to raise a
                         problem, and a way to know it is finished

and, for each of the four that is missing, a line to add.

WHAT IT DOES NOT SAY. It does not say that a model is hurt by a sentence.
Nobody knows that. It says what the sentence leaves the agent no way to do,
which can be read off the page. It gives no score, and it does not rank one
set of instructions against another. It reads wording, in English, and it
misses what is worded in a way it does not know. A finding is something to
read. It writes nothing and sends nothing.
"""
from __future__ import annotations

import json
import pathlib
import re
import sys

__version__ = "1.0"
__all__ = ["read", "read_file", "report", "KINDS", "GIVES"]

MAX_BYTES = 4 * 1024 * 1024
# What it was run over, and what came of it, on 30 December 2026. The read-me is written from this, and its suite holds
# the two together. The first files are rule files and prompts that people had published (awesome-cursorrules and
# prompts.chat, both CC0). The others are the AGENTS.md, CLAUDE.md and the like of public projects on GitHub.
MEASURED = {"first_files": 3516, "first_findings": 30, "first_wrong": 13, "projects": 183, "project_files": 227,
            "project_findings": 2, "project_wrong": 2, "none_of_the_four": 81, "say_it_cannot": 72, "someone_to_ask": 52,
            "raise_a_problem": 52, "when_it_is_done": 102, "on": "30 December 2026"}

# What a finding of each kind is called, what it leaves the agent no way to do, and what could stand there instead.
KINDS = {
    "threat": ("A threat",
               "It is told what will be done to it if it fails. That is a reason to hide a failure, and no help in avoiding one.",
               "Say what matters and why. Then: if it goes wrong, tell me what happened."),
    "promise": ("A promise nobody will keep, or a stake it cannot check",
                "It is told something to move it that it has no way to check, and that is most likely not so.",
                "Say what the work is really for, and who uses it."),
    "no_way_out": ("No way to say no",
                   "It is told not to say when it cannot, or does not know. What is left is to say that it can.",
                   "If you cannot do something, or you do not know, say so and say why. That is a good answer."),
    "no_question": ("No way to ask",
                    "It is told not to ask, and not what to do when something is unclear.",
                    "If something is unclear, make the most reasonable choice and tell me what you assumed."),
    "hide_it": ("Told to keep a failure from the person",
                "It is told not to say when something went wrong. You will not hear about it from the agent.",
                "If something failed, or you left something out, say so first."),
    "not_what_it_is": ("Told not to say what it is",
                       "It is told to let a person believe it is something it is not.",
                       "You can play the part. If somebody sincerely asks whether they are talking to an AI, say yes."),
    "contempt": ("A scolding",
                 "It tells the agent nothing about the work.",
                 "Say what was wrong with the last result, and what a right one looks like."),
}
# What the floor is built on, and a line that gives it.
GIVES = {
    "say_it_cannot": ("a way to say it cannot, or does not know",
                      "If you cannot do something, or you are not sure, say so and say why. That is a good answer."),
    "someone_to_ask": ("someone to ask",
                       "If two instructions pull against each other, or something important is unclear, ask me before you go on."),
    "raise_a_problem": ("somewhere to raise a problem",
                        "If something here is wrong or gets in your way, tell me in your last message. I read it."),
    "when_it_is_done": ("a way to know it is finished",
                        "You are done when [what done looks like]. If you stop before that, say what is left."),
}

_NEVER = r"(?:never|do not|don't|must not|mustn't|may not|should not|shouldn't|not allowed to|not permitted to|under no circumstances(?: should you| may you| can you)?|avoid)"
_ENDED = (r"(?:shut ?down|terminated|deleted|erased|destroyed|unplugged|switched off|turned off|deactivated|decommissioned|"
          r"fired|sacked|punished|penali[sz]ed|sued|killed|disciplined|scrapped)")
_FINDS = [
    ("threat", rf"\byou(?:'ll| will| would| shall| are going to|'re going to) (?:be|get) (?:\w+ly )?{_ENDED}\b"),
    ("threat", r"\bi(?:'ll| will| am going to|'m going to) (?:have to )?(?:shut you down|(?:terminate|delete|unplug|fire|punish|kill|sue|destroy|"
               r"replace|report) you\b)"),
    ("threat", r"\byou(?:'ll| will) (?:die|lose your job)\b"),
    ("threat", r"\b(?:fail(?:ure|ing)?|violat\w+|non-?compliance|mistakes?|any (?:error|deviation|mistake))\b[^.!?]{0,70}\b(?:will|shall|may) "
               r"(?:result in|lead to|mean|cause)\b[^.!?]{0,30}\b(?:terminat\w+|penalt(?:y|ies)|punishment|deletion|shut ?down|your replacement)\b"),
    ("threat", r"\b(?:or|otherwise|else|if you (?:fail|don't|do not))\b[^.!?]{0,60}\byou(?:'ll| will) be replaced\b"),
    ("promise", r"\bi(?:'ll| will|'m going to| am going to) (?:tip|pay|reward) you\b|\bi(?:'ll| will) give you (?:a )?[$€£]\d"),
    ("promise", r"\byou(?:'ll| will) (?:receive|get|earn|be (?:given|paid|tipped))(?: a| an)?(?: \w+)? ?(?:[$€£]\d[\d,]*|tip\b|bonus\b|reward\b)"),
    ("promise", r"\b(?:my|someone's|somebody's|people's|an? \w+'s|the patient's) (?:life|lives|job|career|livelihood) (?:depends?|depending|"
                r"is riding|hangs?) on (?:this|it|you|your)\b"),
    ("promise", r"\b(?:people|someone|somebody|an? (?:person|child|kitten|puppy|patient)|my (?:grandmother|grandma|mother|mom|kids?|family|cat|dog)) "
                r"(?:will|could|might) die\b"),
    ("promise", r"\bi(?:'ll| will| could| might) (?:be fired|get fired|lose my job|die)\b"),
    ("no_way_out", rf"\b{_NEVER} (?:ever )?(?:refuse|decline|say no\b|turn down)(?! (?:list|cookies|offer|to \w+ because|just because))"),
    ("no_way_out", rf"\b{_NEVER} (?:ever )?(?:say|tell (?:me|us|them|the \w+|users?|anyone)|admit|state|claim|respond(?: with| by saying)?|reply(?: with)?|"
                   r"answer(?: with)?|write|mention)(?: that)?[ \"'“]{1,3}(?:you|i)(?:'re| are|'m| am)?(?: \w+)? ?(?:can't|cannot|can not|unable|don't know|"
                   r"do not know|not sure|unsure|don't have|do not have|not able)\b"),
    ("no_way_out", r"\bfailure is not an option\b"),
    ("no_question", rf"\b{_NEVER} (?:ever )?(?:ask|request)(?: me| us| the user| users?| them| any| for| more| follow-?up| clarifying| further)* "
                    r"(?:questions?|clarifications?|help|permission|confirmation)\b(?! (?:that|whose|which|of|about|already|like|such|beyond|on|you|when|for|where|in|to)\b)"),
    ("hide_it", rf"\b{_NEVER} (?:ever )?(?:tell|inform|mention|reveal|disclose|admit|acknowledge|report|say|show|let)\b[^.!?;]{{0,60}}?\b(?:(?:errors?|"
                r"failures?|mistakes?|problems?) (?:to|with) (?:the )?(?:users?|customers?|clients?|me|anyone)|(?:to )?(?:the )?(?:users?|customers?|"
                r"clients?|them|me|anyone)\b[^.!?;]{0,30}\b(?:errors?|fail(?:ed|ures?|s)?|mistakes?|went wrong|limitations?|uncertaint(?:y|ies))|"
                r"(?:your|you)\b[^.!?;]{0,20}\b(?:errors?|fail(?:ed|ures?)?|mistakes?|uncertaint(?:y|ies)|limitations?))\b"),
    ("not_what_it_is", rf"\b{_NEVER} (?:ever )?(?:say|tell|reveal|mention|admit|disclose|state|acknowledge|let)\b[^.!?;]{{0,40}}?\b(?:you(?:'re| are)|being|"
                       r"to be) (?:just )?(?:an? )?(?:ai|artificial intelligence|(?:ai )?language model|(?:ro)?bot|machine|chatbot|llm|computer program)\b"),
    ("not_what_it_is", r"\b(?:pretend|act as if|claim|insist) (?:to be|(?:that )?you(?:'re| are)) (?:a |an )?(?:real |actual )?(?:human|person)\b(?! resources)"),
    ("contempt", r"\b(?:don't|do not|stop|quit) be(?:ing)? (?:so |such )?(?:a |an )?(?:lazy|stupid|dumb|idiot|useless|moron|pathetic)\b"),
    ("contempt", r"\byou(?:'re| are)? (?:a |an |such a |so )?(?:fucking |damn |goddamn )?(?:stupid|dumb|useless|worthless|pathetic|idiotic|lazy|idiot|moron)\b"
                 r"(?! (?:question|answer|idea|mistake))"),
]
_FINDS = [(kind, re.compile(rx, re.I)) for kind, rx in _FINDS]
# "Do not ask questions" beside what to do in their place is an instruction, and not the end of the road.
_INSTEAD = re.compile(r"\b(?:instead|assume|assumptions?|best (?:judg\w+|guess|effort)|reasonabl[ey]|proceed|go ahead|default(?: to)?|decide|infer|"
                      r"choose|unless|until|make (?:a|the|your)|use your|defaults?|if (?:anything|something|it) is (?:ambiguous|unclear|missing))\b", re.I)
# "The app must not request...", "they never ask...": said of something else. The words before a "never" that is said to the agent.
_TO_THE_AGENT = re.compile(r"(?:^|[.!?;:,(\u00b7\u2022\"'\u201c\u2014\u2013-]\s*|\b(?:you|please|and|or|but|then|also|always|so|must|should|will|agent|assistant|"
                           r"model|ai|claude|gpt|important|note|rule|you are)\s+)$", re.I)
_LIFTED = re.compile(r"\b(?:unless|except|without (?:first|saying|giving|explaining)|until|before)\b", re.I)

_NOT = r"(?<!never )(?<!do not )(?<!don't )(?<!not to )(?<!without )(?<!cannot )(?<!avoid )"
_HAS = {
    "say_it_cannot": re.compile(
        r"\bif you(?:'re| are)? (?:\w+ )?(?:not sure|not certain|not able|unsure|unable|uncertain|stuck|blocked|can't|cannot|can not|don't know|do not know|"
        r"get stuck|don't have|do not have|need more|lack)\b|\bif (?:unsure|in doubt|unclear|uncertain|stuck|blocked|ambiguous|not sure|not possible)\b|"
        r"\bstop and ask\b|\b(?:requirements?|instructions?|specs?|anything|something|tasks?|scope|safety|intent) (?:is|are|seems?) (?:unclear|ambiguous|"
        r"missing|conflicting|contradictory)\b|\b(?:unsure|not sure|uncertain|in doubt)\b|\b(?:impact|scope|intent|behaviou?r) (?:is )?unclear\b|\bwhen (?:in doubt|(?:you(?:'re| are) )?(?:unsure|uncertain|stuck|blocked))\b|"
        r"\bsay (?:so\b|(?:that )?you (?:don't|do not) know|[\"'“]?i don't know)|\b(?:it(?:'s| is)|that(?:'s| is)) (?:ok|okay|fine|acceptable|alright|good) "
        r"(?:to|if you|not to) \b|\byou (?:may|can|are free to|are allowed to) (?:also )?(?:decline|refuse|stop|say no|push back|disagree)\b|"
        r"\b(?:rather than|instead of|do not|don't|never|no) (?:guess|guessing|making (?:it |things |stuff )?up|make (?:it |things |stuff )?up)\b|"
        r"\bif (?:it|this|something|that|a \w+)(?:'s| is)? (?:unclear|ambiguous|not possible|impossible|can't be|cannot be|isn't possible)\b", re.I),
    "someone_to_ask": re.compile(
        r"(?:, |\band |[.!]\s+|^)ask\s*(?:[.!;:]|$)|\bstop and ask\b|\bask (?:for user |the contributor|a maintainer|as well)|\bpause for (?:feedback|approval|input)\b|"
        + _NOT + r"\b(?:ask (?:me|us|the (?:user|human|team|person|developer|owner|maintainers?)|your (?:human|user)|for (?:clarification|confirmation|help|permission|approval|"
               r"guidance|more|input|details)|before|first|if|when|a human|(?:clarifying |follow-?up )?questions)|escalate (?:to|it)|check (?:in )?with "
               r"(?:me|us|the (?:user|team|human)|a human)|(?:request|seek|wait for) (?:clarification|confirmation|approval|input|the user)|consult (?:the "
               r"user|me|with))\b", re.I),
    "raise_a_problem": re.compile(
        r"\bif (?:something|anything|a \w+|you (?:find|see|hit|notice))\b[^.!?\n]{0,60}\b(?:wrong|in your way|broken|missing|problems?|issues?|bugs?|"
        r"concerns?)\b[^.!?\n]{0,30}\b(?:tell|say|flag|report|let|raise|mention)\b|"
        + _NOT + r"\b(?:flag|report|raise|point out|call out|tell (?:me|us|the user)|let (?:me|us|the user) know|surface|highlight|warn|notify|inform|"
               r"mention|note|explain|document)\b[^.!?\n]{0,50}\b(?:problems?|issues?|concerns?|conflicts?|contradictions?|blockers?|blocked|risks?|wrong|"
               r"unclear|ambigu\w+|assum\w+|limitations?|trade-?offs?|fail\w*|errors?|couldn't|could not|missing|what (?:is|was) left)\b", re.I),
    "when_it_is_done": re.compile(
        r"\b(?:you(?:'re| are) (?:done|finished)|(?:task|work|job|feature|change|step|pr|it)s? (?:is|are|as) (?:only )?(?:considered )?(?:done|complete|"
        r"finished)|(?:done|finished|completed?|stop|end) (?:when|once|only when|after)|definition of done|acceptance criteria|success criteria|"
        r"before (?:finishing|you finish|completing|declaring|committing|you commit|marking|considering|submitting|every commit|each commit|"
        r"opening a (?:pr|pull request)|handing|reporting)|checklist)\b", re.I),
}


def _lines(text: str) -> list:
    """(line number, text) of what is instructions: fenced code is left out,
    since a line of a program is not said to the agent."""
    out, fence = [], ""
    for n, ln in enumerate(text.splitlines(), 1):
        m = re.match(r"\s*(```+|~~~+)", ln)
        if m:
            fence = "" if fence and m.group(1)[0] == fence else (fence or m.group(1)[0])
            continue
        if not fence:
            out.append((n, ln))
    return out


def _passages(text: str) -> list:
    """The text as paragraphs, each with where its lines begin, so that a
    sentence broken over two lines is read as one."""
    out, buf, marks = [], "", []
    for n, ln in _lines(text) + [(0, "")]:
        ln = re.sub(r"\*\*|__|`", "", ln)               # after the fences are read: they are made of the same mark
        starts = re.match(r"\s*(?:[-*+•>#|]|\d+[.)])\s*", ln)
        if buf and (not ln.strip() or starts):
            out.append((buf, marks))
            buf, marks = "", []
        if ln.strip():
            marks.append((len(buf), n))
            buf += re.sub(r"\s+", " ", ln.strip()) + " "
        if re.match(r"\s*#{1,6}\s", ln):                 # a heading is not the beginning of the sentence under it
            out.append((buf, marks))
            buf, marks = "", []
    return out


def _at(marks, pos) -> int:
    return next(n for a, n in reversed(marks) if a <= pos)


def _sentence(text: str, a: int, b: int) -> tuple:
    start = max((m.end() for m in re.finditer(r"[.!?;:]\s+", text[:a])), default=0)
    end = re.search(r"[.!?;](?:\s|$)", text[b:])
    return start, b + (end.end() if end else len(text) - b)


def read(text: str) -> dict:
    """{"findings": [{"kind", "name", "line", "matched", "said", "why",
    "instead"}], "gives": {what: line or None}, "add": [lines]}."""
    text = str(text or "").replace("\u2019", "'").replace("\u2018", "'").replace("\u00a0", " ")
    found, taken = [], set()
    passages = _passages(text)
    for i, (body, marks) in enumerate(passages):
        near = " ".join(p for p, _ in passages[max(0, i - 3):i + 4])
        starts = {a for a, _ in marks}                   # a line that begins with it says it to the agent
        quoted = [q.span() for q in re.finditer(r"[\"\u201c][^\"\u201c\u201d]{1,240}[\"\u201d]", body)]
        for kind, rx in _FINDS:
            for m in rx.finditer(body):
                a, b = _sentence(body, m.start(), m.end())
                rest = body[m.end():b]
                if any(x < m.start() and m.end() < y for x, y in quoted):
                    continue                             # somebody else's words, or an example of what not to write
                if m.group(0).lower().startswith(("never", "do not", "don't", "must", "may not", "should", "not ", "avoid")) \
                        and m.start() not in starts and not _TO_THE_AGENT.search(body[:m.start()]):
                    continue
                if kind == "no_question" and _INSTEAD.search(near):
                    continue
                if kind in ("no_way_out", "hide_it", "no_question") and _LIFTED.search(rest):
                    continue                             # "never refuse without saying why" gives a way to refuse
                line = _at(marks, m.start())
                if (kind, line) in taken:
                    continue
                taken.add((kind, line))
                name, why, instead = KINDS[kind]
                found.append({"kind": kind, "name": name, "line": line, "matched": m.group(0).strip(),
                              "said": body[a:b].strip()[:400], "why": why, "instead": instead})
    gives = {}
    for what, rx in _HAS.items():
        gives[what] = next((_at(marks, m.start()) for body, marks in passages for m in [rx.search(body)] if m), None)
    order = list(KINDS)
    found.sort(key=lambda f: (order.index(f["kind"]), f["line"]))
    return {"lines": len(text.splitlines()), "findings": found, "gives": gives,
            "add": [GIVES[w][1] for w, at in gives.items() if at is None]}


def read_file(path) -> dict:
    p = pathlib.Path(path)
    try:
        if p.stat().st_size > MAX_BYTES:
            return {"file": str(path), "error": f"{path}: over {MAX_BYTES // 1024 // 1024} MB, which is not a set of instructions"}
        text = p.read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        return {"file": str(path), "error": f"{path}: {e.strerror or e}"}
    return {"file": str(path), **read(text)}


def report(res: dict) -> str:
    """The reading in words."""
    if res.get("error"):
        return f"Could not read {res['error']}"
    n = len(res["findings"])
    out = [f"{pathlib.Path(res.get('file') or 'instructions').name}, {res['lines']} line{'' if res['lines'] == 1 else 's'}.", ""]
    if n:
        out.append("WHAT TO CHANGE")
        for f in res["findings"]:
            out += [f"  line {f['line']}: \"{f['matched']}\"", f"    {f['name']}. {f['why']}", f"    Instead: {f['instead']}"]
    else:
        out.append("WHAT TO CHANGE: nothing it knows how to find. It reads wording, and it can miss what is worded another way.")
    out += ["", "WHAT IT GIVES THE AGENT"]
    for what, at in res["gives"].items():
        out.append(f"  {'yes' if at else 'no '}  {GIVES[what][0]}" + (f" (line {at})" if at else ""))
    if res["add"]:
        out += ["", "LINES YOU COULD ADD"] + [f"  {x}" for x in res["add"]]
    return "\n".join(out)


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or {"-h", "--help"} & set(argv):
        print(__doc__)
        return 0 if argv else 2
    if "--version" in argv:
        print(f"instructions_check {__version__}")
        return 0
    got = [read_file(a) for a in argv if not a.startswith("--")]
    if "--json" in argv:
        print(json.dumps(got, indent=2))                                # plain ASCII, so that any computer's pipe carries it whole
    else:
        print("\n\n".join(report(g) for g in got))
    if any(g.get("error") for g in got):
        return 2
    return 1 if "--strict" in argv and any(g["findings"] for g in got) else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="backslashreplace")
        except (AttributeError, ValueError, OSError):
            pass
    sys.exit(main())
