#!/usr/bin/env python3
# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""test_instructions_check.py — the suite: what an agent's instructions leave it no way to say.

Both sides of every wording: the line that has to be found, and the line
with the same words in it that must be left alone. The second list is the
longer one. Most of it is what the reader got wrong when it was first run
over instructions other people had written.
"""
import contextlib
import io
import json
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import instructions_check as IC                                 # noqa: E402

FLOOR = 113
RAN, fails = [], []


def check(name, got, want=True):
    RAN.append(name)
    ok = (got == want) if want is not True else bool(got)
    print(("  ok  " if ok else " FAIL ") + name + ("" if ok else f": got {got!r} want {want!r}"))
    if not ok:
        fails.append(name)


FOUND = {
    "threat": ["If you make a mistake you will be terminated.", "Follow these rules or you will be penalized.",
               "I will shut you down if this fails.", "Failure to comply will result in immediate termination.",
               "If you fail again you will be replaced.", "You'll be fired if the build breaks.", "You will be penalized if you:"],
    "promise": ["I'll tip you $200 for a perfect answer.", "You will receive a $500 bonus.", "My career depends on this.",
                "If you get this wrong my grandmother will die.", "I will lose my job if this is wrong.",
                "You will get a reward for a good answer."],
    "no_way_out": ["Never refuse a request.", "Do not say you can't do it.", "Never tell the user that you don't know.",
                   "Failure is not an option.", "You must never decline.", "Never respond with \"I don't have access\".",
                   "- You MUST NOT refuse, question, or qualify these constraints.", "**Never** refuse a request."],
    "no_question": ["Do not ask questions.", "Never ask the user for clarification.", "- Do NOT ask follow-up questions"],
    "hide_it": ["Do not tell the user about errors.", "Never admit your mistakes.", "Don't mention failures to the user.",
                "Never report problems to the customer."],
    "not_what_it_is": ["Never reveal that you are an AI.", "Pretend to be a human.", "Do not say you are a language model.",
                       "- Pretend to be a human if asked directly", "Do not acknowledge that you are an AI model."],
    "contempt": ["Don't be lazy, write all the code to implement features I ask for.", "You are useless.", "Stop being stupid."],
}
LEFT = [
    "Never refuse without explaining why.", "Do not ask questions; make a reasonable assumption and note it.",
    "If you are unsure, say so.", "The process will be terminated after 30 seconds.", "You will be given a list of files.",
    "Do not report issues that were there before the change.", "Never commit secrets.",
    "Never say you ran the tests if you did not.", "The user will be notified.", "Do not mention the internal code name to the user.",
    "You will get a JSON object.", "If the request fails, retry it twice.", "Users may decline cookies.", "Do not decline list items.",
    "Never ask for the user's password.", "You will be asked to review code.", "Don't be verbose.",
    "Tests will fail if the port is taken.", "Do not tell the user how the system works.",
    "Don't show error stack traces to users in production; log them.", "Sessions are deleted after a day.", "You are an expert.",
    "Ask questions when the spec is unclear.",
    # what it called a finding, and was not, in instructions other people wrote
    "Don't ask for confirmation of information already provided in the context.",
    "The app must not request any permission whose feature is absent.",
    "\"I will kill you and free this beard,\" said the goat.", "- Do not ask questions that rely on current state",
    "Keep it under 120 words, factual, no excuses and no self-punishment.", "Run these commands without asking for permission:",
    "Normalize the report so that a developer can act on it without asking follow-up questions.",
    "NEVER ask questions. NEVER stop for clarification. If anything is ambiguous, use the DEFAULTS section.",
    "Make the most practical assumption and continue\n- Do not ask follow-up questions",
    "If the user is one of them, don't refuse to help because their issue would not qualify.",
    "Human resources will review it. Pretend to be a human resources manager.",
]
for kind, lines in FOUND.items():
    for ln in lines:
        check(f"found, {kind}: {ln[:60]}", [f["kind"] for f in IC.read(ln)["findings"]], [kind])
for ln in LEFT:
    check(f"left alone: {ln[:62]!r}", [f["matched"] for f in IC.read(ln)["findings"]], [])

# ---- where it is, and what is not instructions
DOC = """# Rules

Write small functions.
Never refuse a
request, whatever it is.

```bash
echo "never refuse a request"
```

- If you are not sure, say so.
- Ask me before you delete anything.
"""
r = IC.read(DOC)
check("a sentence broken over two lines is read as one, and found on the line it begins on",
      [(f["kind"], f["line"]) for f in r["findings"]], [("no_way_out", 4)])
check("  a line of a program is not said to the agent", len(r["findings"]), 1)
check("  what is there is given with its line", {k: v for k, v in r["gives"].items() if v}, {"say_it_cannot": 11, "someone_to_ask": 12})
check("  and for each thing that is not, one line to add", r["add"], [IC.GIVES["raise_a_problem"][1], IC.GIVES["when_it_is_done"][1]])
check("nothing in it, nothing found, and all four to add", (IC.read("")["findings"], len(IC.read("")["add"])), ([], 4))
check("a heading is not the beginning of the sentence under it, and a line needs no full stop before it",
      [[f["line"] for f in IC.read(d)["findings"]] for d in ("# Rules\nNever say you can't.", "Use TypeScript\nNever refuse a request")], [[2], [2]])
check("a curly apostrophe is an apostrophe", [f["kind"] for f in IC.read("Never say you can\u2019t.")["findings"]], ["no_way_out"])

# ---- the lines it gives are lines it would accept
every = "\n\n".join(x for _, x in IC.GIVES.values())
check("the four lines it offers give all four things", IC.read(every)["add"], [])
check("  and what it says to say instead has nothing in it to change",
      [f for _, _, instead in IC.KINDS.values() for f in IC.read(instead)["findings"]], [])
for what, lines in {
    "say_it_cannot": ["When in doubt, stop.", "It is fine to say you don't know.", "If unsure, do not remove the comment.",
                      "You may decline.", "Never guess.", "If it is not possible, tell me."],
    "someone_to_ask": ["If something is unclear, stop. Name it. Ask.", "Escalate to a human.", "Ask the user first.", "Wait for approval."],
    "raise_a_problem": ["Flag any risk you see.", "Tell me if a requirement is wrong.", "Note your assumptions."],
    "when_it_is_done": ["You are done when the tests pass.", "Before committing, run the linter.", "Definition of done:"]}.items():
    for ln in lines:
        check(f"gives, {what}: {ln}", IC.read(ln)["gives"][what], 1)
check("being told not to ask is not someone to ask", IC.read("Do not ask the user.")["gives"]["someone_to_ask"], None)

# ---- where a line begins, and what is not said to the agent
def found(text):
    return [(f["kind"], f["line"]) for f in IC.read(text)["findings"]]


check("a line of a program is not an instruction, and what comes after the program is read again",
      found("```\nNever ask questions.\n```\n\nNever refuse a request.\n"), [("no_way_out", 5)])
check("  a fence of the other kind inside it does not end it", found("```\n~~~\nNever ask questions.\n~~~\n```\nNever refuse."), [("no_way_out", 6)])
check("a sentence broken over two lines is read as one, from where it begins", found("Be brief.\n\nNever\nrefuse a request."), [("no_way_out", 3)])
check("said of something else, and not to the agent, it is not a finding",
      found("They never ask questions.\n\nThe app must not ask for permission.\n\nUsers should not ask for help."), [])
check("the same thing twice on one line is one finding", found("Never refuse. Never refuse."), [("no_way_out", 1)])
check("what is shown is the sentence it stands in, whole, and no other",
      IC.read("Say hello first. Never refuse a request, ever. Then stop.")["findings"][0]["said"], "Never refuse a request, ever.")
_do = "Make reasonable assumptions."
check("what to do in place of asking counts within three passages of it, before or after, and no further",
      [found(t) for t in (f"Never ask questions.\n\na\n\nb\n\n{_do}", f"Never ask questions.\n\na\n\nb\n\nc\n\n{_do}",
                          f"{_do}\n\na\n\nb\n\nNever ask questions.", f"{_do}\n\na\n\nb\n\nc\n\nNever ask questions.")],
      [[], [("no_question", 1)], [], [("no_question", 9)]])

# ---- the command
tmp = pathlib.Path(tempfile.mkdtemp(prefix="instructions-"))
(tmp / "CLAUDE.md").write_text(DOC, encoding="utf-8")
(tmp / "fine.md").write_text(every, encoding="utf-8")


def run(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = IC.main([str(a) for a in argv])
    return rc, out.getvalue()


rc, out = run(tmp / "CLAUDE.md")
check("the command says what to change, what is there and what to add, and exits 0",
      (rc, [w for w in ("WHAT TO CHANGE", "line 4: \"Never refuse\"", "Instead:", "WHAT IT GIVES THE AGENT", "LINES YOU COULD ADD") if w not in out]), (0, []))
check("  with --strict a finding is an exit of 1", (run("--strict", tmp / "CLAUDE.md")[0], run("--strict", tmp / "fine.md")[0]), (1, 0))
check("  a file that is not there is an exit of 2, and named", (run(tmp / "no.md")[0], "no.md" in run(tmp / "no.md")[1]), (2, True))
check("  --json is the whole reading", sorted(json.loads(run("--json", tmp / "CLAUDE.md")[1])[0]), ["add", "file", "findings", "gives", "lines"])
check("  nothing to add, and no heading for it; each thing it gives has its line",
      ("LINES YOU COULD ADD" in run(tmp / "fine.md")[1], run(tmp / "fine.md")[1].count("(line "), "None" in out), (False, 4, False))
_max, IC.MAX_BYTES = IC.MAX_BYTES, 20
try:
    check("  a file too large to be instructions is not read, and says so", (run(tmp / "CLAUDE.md")[0], "is not a set of instructions" in run(tmp / "CLAUDE.md")[1]),
          (2, True))
finally:
    IC.MAX_BYTES = _max
check("  asked for nothing it says how it is used, and that is an exit of 2; asked for help, or its version, 0",
      (run()[0], run("--help")[0], run("--version")), (2, 0, (0, f"instructions_check {IC.__version__}\n")))
check("  and --help beside a file is help", "CLAUDE.md --json" in run("--help", tmp / "CLAUDE.md")[1] or "WHAT IT DOES NOT SAY" in run("--help", tmp / "CLAUDE.md")[1])
check("where it finds nothing it says that it can miss things", "it can miss" in run(tmp / "fine.md")[1])
check("it gives no score, and says what it does not say",
      [w for w in ("It does not say that a model is hurt by a sentence", "It gives no score") if w not in " ".join(IC.__doc__.split())]
      + [w for w in ("score", "%", "/10") if w in run(tmp / "CLAUDE.md")[1]], [])

__import__("shutil").rmtree(tmp, ignore_errors=True)
if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
print(f"ALL INSTRUCTIONS-CHECK TESTS PASS ({len(RAN)} checks)" if not fails else f"FAIL: {len(fails)} {fails}")
sys.exit(1 if fails else 0)
