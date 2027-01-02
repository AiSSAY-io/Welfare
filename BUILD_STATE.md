# Build state — AiSSAY V20.17.1

*V20.17.1, 2 January 2027.* One Cupel, whichever way a person's assistant
reaches it, and the games are locked with the log.

**What was asked for.** The founder was told that two older pieces in his
Claude, the plugin and the connector set up by hand, could not read a log that
20.17.0 had locked, and was offered that they be brought up to date. He put in
the new Cupel and said: "Continue jobs".

**The plugin** is made by a builder now (`make_plugin_release.py`), from the
code, and has the version of the tree. Its copy of the code had been kept in
step by hand and stood at 20.9.1. `test_plugin_release.py` builds it, starts it
from the line its own file gives Claude, calls every tool it has, opens Cupel
from it, locks the log, and goes on.

**What trying the two of them brought up.** Four faults, of which three were
in what people have:

- In a folder that was locked, what was said in a game could still be read
  (D257). The games are locked with the log now. A log that 20.17.0 locked is
  put right by whatever opens it next.
- What was said on a phone, or through the connector set up by hand, went to
  a log that Cupel does not show (D258). Started as a server, it takes the one
  that Cupel shows.
- With the key held back, six tools gave no reason, and a run began as if no
  earlier one had left anything (D259).
- An assistant that picked a colour the page does not have heard "recorded",
  and the person saw no word (D260). It is told now, and "light green" is
  green.

**How it is held.** `test_computer_key.py`, 336 checks with what is made up:
every log in it has games beside it, and is stopped and killed at every step
with them. `test_ring.py` puts a word of its own through every door that takes
words and looks for each in every file of a locked folder.
`test_connector_log.py` is new: the server as Claude starts it, and the page
beside it.

**Published:** Cupel and Welfare, and the plugin to its private repository.
Nothing in Tally or Trial Plate is different, and they stay at 20.17.0.

# Build state — AiSSAY V20.17.0

*V20.17.0, 1 January 2027.* The computer can keep the key to a log. A person
can ask whether there is a newer version. The main read-me says what there is.

**What was asked for.** Three things were known to be unfinished, and the
founder was told so: the key that locks Cupel's log lay in a file beside the
log, nobody who has one of our programs hears of a newer one, and the main
read-me was out of date. He said: "yes do these make no mistakes".

**The key.** `computer_key.py`. On a Mac a key made for the one log goes into
the login Keychain, and the log's own key is locked with it. On Windows,
Windows locks it for the one account. Nothing is installed for either. In the
folder, `master.key` gives way to two locked copies, one that the computer
opens and one that a recovery key opens. Both are read back from the disk and
opened before the file that was the key is deleted, so wherever it is stopped,
what is left opens. The store knows such a folder by what is in it
(`store.py`, the provider `computer`), and never falls back to a key it finds
lying there that is not the log's.

**What a person sees.** In Cupel's *Settings*: *Lock it to this computer*. A
recovery key comes first, to copy or to save, and nothing moves until its last
four characters are typed. *Put the key back in the folder* undoes it. Where
the log is there and the key is not (another computer, a Keychain that was
reset), Cupel starts all the same, shows its sample, says why, and takes the
recovery key. For a log of Welfare's or a store of the recorder's it is one
command. It is a button and not done by itself, because it costs something: a
person who has neither the computer nor the recovery key has lost the log.

**What it is good for, and what not.** A copy of the folder, in a backup or on
a disk somebody took, opens nowhere else. A program that runs as the same
person on the same computer can still ask for the key, and a copy from before
still has it. Both are said where it is offered. Linux has no one place for a
key and is refused.

**How that is held.** `test_computer_key.py`, 225 checks with a Keychain and a
Windows that are made up, and on GitHub's machines the same again with the
Mac's own Keychain and Windows' own protection. Fifteen faults were put into
the code one at a time, and every one is caught. Cupel 20.13.2, the last one a
person could have, was started on a log that had been locked: it refuses,
changes nothing and makes no key. The whole of it, from the page, in a browser:
`test_cupel_browser.py`.

**Is there a newer one.** aissay.io/new, in four languages: yes or no, and how
to change to it. A button in Cupel's *Settings* opens it, and a line at the
foot of Tally's, Trial Plate's and Welfare's own page (`desk.newer`). None of
them asks by itself. The version a person has goes after the #, which a
browser sends to nobody. The page is made from the four public repositories
and held to them (`website/new_page.py`, `website/new_check.py`).

**What is inside Claude's app follows.** What Claude keeps is a copy, and each
new Cupel had to be added to it again. Now it goes by the newest Cupel that
was started on the computer. What the tools are called and what they say of
themselves stays what Claude showed the person. On a Mac nothing in the new
Cupel's own folder is opened for it (`cupel_connector.cjs`).

**The read-me.** It is 185 lines where it was 1,602. It is held to the tree by
`test_engagement.py`, which it was not (D255). What it had on the recording
half is `RECORD_LAYER.md`, corrected.

**Published:** all four products.

**After it was out.** On aissay.io/new, somebody who had the newest was told
so, and under that stood a large button to get it. The page had told the
button to hide. A button has a display of its own there, which is stronger than
the browser's word for hidden, so it stayed. `new_check.py` had asked whether
the button was told to hide, and not whether it was on the screen. It was seen
by looking at the page, twenty minutes after it went up, and put right in the
four languages. The check looks at the screen now, and `site_check.py` holds
every page that hides a part of itself to the one rule that makes it so. None
of the four products has it (D256).

# Build state — AiSSAY V20.16.0

*V20.16.0, 1 January 2027.* Tally and Trial Plate can be tried in a web page,
with nothing to install.

**What was asked for.** GitHub had counted two visitors to Tally and one to
Trial Plate. The founder was offered a version that runs in the browser before
anything else on the list, and said: "Yes start".

**What it is.** aissay.io/try. Each page opens with an example that was read
when the page was made, so there is something to see before anything is
fetched. The first time a person gives it something of their own it fetches
5.6 MB: Python for web pages (Pyodide 314.0.8) and the tool's own files, the
same ones as in our repository. A third of a second later it is ready. Python's library is
cut down to the 236 files the tools use and compiled beforehand by the same
Python, which is where the other two seconds went.

**What keeps it honest.** The page tells the browser which address it may use
before anything else, and that is our own. When it has the tool it gives that
up as well, and only then starts. It tries both, in the page and in the part
that runs beside it, and says "your browser now refuses this page every
connection" only where the browser did. Every file it fetches is held to a
hash in the page.

**How it is held.** `website/try_check.py`: 115 sessions as fourteen programs
left them and 29 evaluations, asked of the page in a browser and of the
tools on this computer, and the two answers compared. The zip the page runs,
held to the published repository byte for byte. The folder each person is told to
choose, held to where that program keeps its sessions. The sums on the page,
which answer while a person types and are written again in JavaScript, held to
Python's over 174 cases. A file with one bit changed is not run. It was opened
in Chrome, Edge, Firefox and Safari 27 on GitHub's own machines.

**Two scores** are new on a page: whether a gap between two models could be
luck, how far each score may really reach, and how many questions would
settle it. It was in the connector only.

**The code.** `website/try/` has what the page runs, `website/try_page.py`
makes the pages, `website/try_engine.py` makes the Python they fetch, and
`website/README.md` says how. Nothing in either tool was changed for it.

**Also.** The page on what fourteen agents write down, which is the one we
show people first, now says where they can have a record of their own read.
`website/openai/` makes Tally as the package OpenAI's plugin page
takes: a skill and the program it runs, with no hook, since OpenAI takes none.
Codex 0.180.0 installs it. The privacy policy names Welfare, Tally, Trial
Plate and the site itself, which it did not (D254).

**Published:** Tally and Trial Plate, for their read-mes. Welfare stays at
20.15.0 and Cupel at 20.13.2.

# Build state — AiSSAY V20.15.2

*V20.15.2, 31 December 2026.* A record handed over by name is read, and what
is around it is left alone.

**What it is.** A Kimi Code record that somebody named was read with whatever
lay in the folders beside it, and a stranger's record found there was taken
for its sub-agent's (D253). Each program's sub-agents are looked for only
where that program keeps them. `test_agents.py` listens to what the process
opens while it reads one of each, from a folder with a stranger's record
around it.

**Also.** `lab/ask.py` asks a program once more when it had asked its model
before the tool it was given had started. OpenCode did that once, on
GitHub's Windows machine.

**Published:** Tally. Trial Plate and Welfare stay at 20.15.0 and Cupel at
20.13.2. The Welfare repository's copy of DEVIATIONS.md, and the count on the
site, are at D252 until Welfare is next released.

# Build state — AiSSAY V20.15.1

*V20.15.1, 31 December 2026.* What fourteen coding agents write down when
your tests fail, side by side.

**What it is.** A page in Tally's repository,
`docs/what-agents-write-down.md`. Each of fourteen coding agents ran the
same failing test, and the page says what each of them wrote beside it: in
seven the word is the one they write for a pass, six keep the exit code in a
field of its own, and eight write a run of the person's own in another way
than the agent's. It says where each keeps its record, and what is worth
copying from five of them.

**How it is held.** Nothing new was run for it. The records were kept when
the readers were written (20.11.0), and `test_agents.py` makes the page's
tables out of them again and compares, runs the page's own lines of Python
against a database with a sign-in in it, and looks for the files it links to.

**What it put right.** `agent_records.py` said the word was `"completed"` in
two of them. It is three, and `"success"` and `"done"` in two more.

**Also.** A made-up key in `test_tools_connector.py` looked real enough to
stop our own repository's run at its last step. It is written in two pieces
now, and `test_infra.py` looks for what that step looks for. A page that
retold twelve of our own faults was on the site for some hours on 31
December and is down again; the corrections, and DEVIATIONS.md in the
Welfare repository, are where they were. `website/mistakes_check.py` holds
the count of them to the public copy.

**Published:** Tally. Trial Plate and Welfare stay at 20.15.0 and Cupel at
20.13.2.

# Build state — AiSSAY V20.15.0

*V20.15.0, 31 December 2026.* Tally and Trial Plate in ChatGPT and ten more,
one button each.

**What was asked for.** The founder, 31 December 2026: "do make same for the
other apps it works on like ChatGPT like you just did for Cupel, and if
necessary update readme instructions, website, video, or whatever you need
to. Convenience and ease of use is key and always important."

**What it is.** Each tool's own page has a button, *Add to your assistant*.
Behind it is a line for each program found on the computer, with *Add Tally*
beside it: Claude's app, ChatGPT's app and Codex, which share one setting,
Claude Code, Gemini CLI, GitHub Copilot CLI, Grok Build, Qwen Code, Droid,
OpenCode, Kilo Code and Cline. Pressed, it says what to do next and what to
ask there. *Take it out* is beside each that has it. *My app is not in this
list* says what to give any other program. `--add`, `--remove` and `--apps`
do the same from a terminal.

**How.** `other_apps.py` is what Cupel's button was made of (20.13.0), taken
out of `cupel_apps.py`, so that three tools have one table of programs: when
ChatGPT moves its Codex again (D250) there is one place to change.
`tools_apps.py` is what is the two tools' own. A program is not pointed at
the folder that was downloaded, which a Mac keeps other apps out of (D251)
and a person throws away. It is told to start one small file in
`~/.aissay/<tool>`, and that goes on to a copy of the tool beside it. A newer
tool, opened once, puts its own copy there.

**What it changes in what we say.** "It keeps nothing" was true of both
tools, and it is true now until a person presses Add. The read-mes, the
pages, each file's own words and the site say so, and
`test_tools_release.py` holds what pressing it does to a list: one command
of another program's, one file handed to the computer, and one folder
written to.

**A folder's name.** Tally's page called a project by the name of the folder
its record is kept in, `home-me-shop`, and calls it `shop` now: the record's
own lines have it plain (`tally.where_it_was`).

**Not known yet.** ChatGPT's app itself: we have run the Codex inside it and
not the app. What GitHub's machines, the whole run and the build showed is in
the release note.

**Published:** Tally, Trial Plate and the Tools page. Cupel stays at 20.13.2:
what it does is the same, from a file more. Welfare stays at 20.13.0.

# Build state — AiSSAY V20.14.0

*V20.14.0, 31 December 2026.* Tally and Trial Plate in Claude's own app.

**What was asked for.** The founder, 31 December 2026: "can you make a live
connector for Tally and Trial like you do with "Add Cupel to Claude"? Or is
it already connected and can read live? Make it user friendly and easy, yet
affective and great."

**What it is.** One file each to double-click, `Add Tally to Claude.mcpb`
and `Add Trial Plate to Claude.mcpb`, and then a person asks in a chat.
Tally: is that true, what did they get wrong this week, keep an eye on it.
Trial Plate: is this gap real, is anything wrong with this prompt, do these
two differ in one thing, check this folder. Each has four things to pick
from Claude's own menu, so that nobody has to know what to type.

**Live, and what that means.** Tally was live already inside ten coding
programs, where it speaks up as a turn ends. Now it can be asked from
outside as well, with nothing added to the agent: `tally_check` reads the
newest job while it is still being written, and `tally_watch` waits for an
agent to finish saying something and holds it against the record there and
then. `test_tally_connect.py` watches one at work.

**How.** `connect.json` names each tool once. `tools_connector.cjs` is the
half Claude's app starts, on the Node the app brings: it finds a Python,
runs the tool for each question, and where there is none says so in words,
and looks again at the next question. `tally_connect.py` and
`trial_connect.py` are the tools, over the same reader, judge and
arithmetic. `tools_connect.py` is what they share: the protocol, what looks
like a secret taken out of every answer, and the file itself. `tally --mcp`
and `trial-plate --mcp` speak the protocol to any other program.

**What it changes in what we say.** Tally sends nothing, and that is still
so. But an assistant reads what it answers, and Claude is not on the
person's computer. The read-me, the file's own page in Claude and
`tools_connect.py` each say what goes there.

**New arithmetic:** `eval_facts.enough`, how many questions would settle a
gap, held to the tables' own numbers.

**Not known yet.** Both have been started the way Claude's app starts them,
and Anthropic's own checker takes both files. Nobody has pressed Install in
the app itself yet. What the whole run and the build showed is in the
release note.

**Published:** Tally, Trial Plate and the Tools page. Cupel stays at 20.13.2
and Welfare at 20.13.0: nothing in them is touched by it.

# Build state — AiSSAY V20.13.2

*V20.13.2, 31 December 2026.* Two faults of one feature, the other
assistants on a computer, both found by the founder pressing the button.

**The page said ChatGPT was not on his Mac, and it was (D250).** Its app had
moved the Codex inside it, and Cupel knew one place. It looks in the newest
place first, then the older ones, then in any folder beside them, and it no
longer says of a program that it is not there, only that it was not found.
Tried here with the real Codex put where the app has it: the version before
finds nothing, and this one adds Cupel, Codex lists it, and it comes out
again.

**On a Mac the button could work and Cupel still not start (D251).** A Mac
keeps other apps out of Downloads, Documents and the Desktop, where most
people have Cupel, and to the Mac what an app starts is that app. The part
they start is now in the person's own AiSSAY folder, 27 files, made at each
start. `test_cupel_apps.py` stands in for the Mac's rule on any computer:
the version before does not start under it, and this one does.

**Not known yet.** Cupel in ChatGPT's app itself: the founder is about to
try it. What the whole run and the build showed is in the release note.

**Published:** Cupel. Welfare, Tally and Trial Plate stay at 20.13.0:
nothing in them is touched by it.

# Build state — AiSSAY V20.13.1

*V20.13.1, 31 December 2026.* One thing, for Cupel. A person who took the
new Cupel still had the older half of it inside Claude's app, because the
file that adds it there is a whole copy and Claude keeps it (D249). The page
says so when it sees that the older one wrote, in ten languages, and the
read-me says to add it again. What the whole run and the build showed is in
the release note.

**Published:** Cupel. Welfare, Tally and Trial Plate stay at 20.13.0:
nothing in them is touched by it.

# Build state — AiSSAY V20.13.0

*V20.13.0, 31 December 2026.* Cupel is a conversation, and ten more
assistants can reach it. A computer that stops in the middle of a write no
longer takes the log with it. Built with AISSAY_SCALE_FACTOR=3. What the
whole run and the build showed is in the release note, which is written
after them.

**What was asked for.** The founder, 31 December 2026: "Look through Cupel
code, make it better than it is, be creative", and "Go through AiSSAY main
code, look through it, make it better, safer, stronger, and add what you
need to."

**ONE INTERRUPTED WRITE COULD CLOSE THE WHOLE LOG (D245).** In every
version published before this one. A line cut off by a crash was read past,
and the next record went on in the middle of it: that record was lost, and
after one more nothing in the store could be read. Now the cut-off line is
set aside, the next entry says so inside its own hash, and a record is on
the disk when the store says it is. A log the fault has been in already
opens again, with the entry inside the cut-off line found.
`test_interrupted.py` cuts a line after each of its bytes, in both logs,
and goes on writing. One helper adds a line to a file in this tree, and
`static_check.py` (19 rules) holds every other file to it.

**The first candidate of this version did not start on Python 3.9 (D248),**
and GitHub's machines said so before anybody was given it. The stand-in that
the ten programs are tried with had only ever been started from our own tree
and stopped at once in Cupel's repository; `test_ring_release.py` starts it
from there now.

**A number that was taken out could be worked back from its mark (D247),**
in minutes. The mark is made with a key nobody keeps, and a copy that leaves
is marked anew.

**A check of the store counted as having read the evidence (D246),** and so
did a read that was refused. A countersignature now asks for a read.

**The threat model's list of what was still open had eleven entries and has
three:** two that stay, with the reason, and one found on the way. Fixed
besides the above: a grant is wrapped to its holder and its history is
missed from the first entry on; a record's name, a holder's and the
registry's are held to being names; key files and new stores are their
owner's alone from the start; an anchor from outside is verified before it
is believed; every address of the recording proxy, the connector and the
sign-in pages has a largest size (`body_limit.py`).

**Notes past the fifth were never read, and long ones were cut (D244).** The
page said of every note that the assistant reads it next time it looks in.
A look handed over the five newest, cut at 800 characters. Now all of them
are handed over, whole, and when is in the log, so the page can say *seen*
or *not seen yet* and be right. An assistant can answer one
(`aissay_write_back`), and *Notes* shows both sides in order.

**A page left open filled the access log (D243).** 300 lines every twenty
seconds with 300 reports, about 21 MB an hour, and "who has looked" counted
the page. Each record is now read once while Cupel is on.

**Ten other assistants, one button each** (`cupel_apps.py`). The button runs
the program's own command, and Cupel opens no other program's settings.
`cupel_connect.py --mcp` speaks the protocol without Node, and a suite holds
it to the same answers as the half Claude's app starts, letter for letter.
Each record says which program it came through. All ten are run for real on
Linux, Windows and a Mac before a version goes out, in a home folder whose
name has a space, an accent, an apostrophe and brackets in it. Two of the ten
said "added" on Windows and could start nothing. Droid takes the words it is
given apart again as a terminal would, so every stroke of a Windows path was
gone; it is given them as somebody would type them. Cline starts a helper
there as one line with no quotes in it, so a home folder called Sam Lee was
two words; where a name needs quotes they are part of what it is given.
Neither was ever in a published version.

**The person's own copy of the log is free,** and Settings can check that
nothing in it was changed. **Cupel runs on Python 3.9,** which is what
Apple's developer tools bring; the whole tree is read by a real 3.9, and
`static_check.py` was held to one over 60,000 generated modules.

**The sheets are dialogs a keyboard can use,** and an unsent draft is no
longer cut at 4,000 characters in the browser.

# Build state — AiSSAY V20.12.0

*V20.12.0, 31 December 2026.* Tally and Trial Plate work in the other big
coding programs, not only in Claude Code. The website is shorter. Cupel no
longer answers a page of another site. Built with AISSAY_SCALE_FACTOR=3.
What the whole run and the build showed is in the release note, which is
written after them.

**What was asked for.** The founder, 31 December 2026: "Make Tally & Trial
compatible with other platforms, other major coding apps", and "Look
through the website, remove any clutter, consolidate anything needed, it
seems like a lot right now."

**CUPEL HAS TO BE REPLACED WHERE IT IS IN USE (D242).** Until this version
any site open in the same browser could leave a note in the person's name,
which their assistant was then handed as the person's own words, and a site
that pointed a name at 127.0.0.1 could read the log. `ring.py` now looks at
the name a request was sent to, the page it came from and what it says it
is, before any route. The page runs only its own scripts and is in nobody's
frame. It was tried in a real browser, before and after
(`test_cupel_browser.py`), and `test_infra.py` holds that every server in
this tree asks. The read-me tells whoever has an older copy to get a new
one.

**Tally speaks up by itself in ten programs, and reads the sessions of
five more.** `agent_records.py` reads what each one writes down, and
`products/tally/lab/` holds what they really wrote: `lab.py` starts each
program against a stand-in model on this computer, gives it a job with a
false claim in it, and keeps the record. A workflow on GitHub does the same
every week with the newest version of each, on Windows, a Mac and Linux.
Gemini CLI takes its hooks from a file with the same name as Claude Code's,
so Tally for Gemini is a branch of its own, `gemini`, which the builder
writes beside the archive.

**Tally can be a step in a GitHub job** (`tally_action.py`): an agent that
works in a job is held to its own session before the job ends.

**What the person ran themselves counts as run (D232).** A command typed
with `!` was not seen, and Tally said "never run" of tests which the person
had run and seen pass. It is read in the twelve programs that have such a
prompt; Qwen Code writes nothing down there, and the finding says so. What
the person said is named as their word, not as a run.

**A tool that runs things is a place where a run may be (D231).** A server's
tool called `run_tests` was passed over, and a claim about tests was called
"never run". It is now something Tally says it cannot see into.

**Trial Plate goes into the same programs, and reads what the big
evaluation tools write** (`eval_tools.py`): promptfoo, Inspect, lm-eval,
DeepEval and OpenAI Evals, prompts and scores together. Its reader of YAML
gives the same prompts as PyYAML, and its reader of TypeScript the same as
Babel, on files from other people's repositories. It prints reports for
GitHub's code scanning, for GitLab and for JUnit readers such as Jenkins.

**Each product's skill has the product's own name.** Both were called
`check`. In most programs a skill has no surname, so the two would have
been the same command.

**What GitHub's Windows, Mac and Linux found before anything was
published.** Forty-two jobs run fourteen agents on the three systems, and
fifteen run the five evaluation tools. A command typed in PowerShell or
`cmd` was not read, so a claim about tests that had been run before the
last change was called backed (D235, `windows_shell.py`). A session that
Codex keeps in a form this reader does not know was answered with "never
run" every time; now nothing is said unless the record holds what the agent
has just said, and what cannot be read is counted and named (D236). A check
that looks at the programs' own records was green on Windows with nothing
to check, for nine of ten (D237). A folder of ours called `agents` was
taken for a list of sub-agents by two programs (D239, now `lab`).

**Trial Plate reads more of what holds a prompt.** In Python, those in a
list, a dictionary or a function named for one (D238). A conversation kept
as a file is one prompt with its history, and not one prompt to a turn
(D241). `honest_eval.py` is 1.6.1, with two wordings put right (D234).

**The website is shorter, and the pages kept here are the site's own.** One
menu of five and one footer on every page; the front page went from 1,103
words shown to 492; long parts are behind a line that opens, and notes
about corrections have a page of their own, word for word. What makes and
checks it is in `website/` (`site.sh make`, `site.sh check`). The copies in
this folder, which `verify_site.py` reads, had been left behind since
November, and every check of them was green (D240).

# Build state — AiSSAY V20.11.1

*V20.11.1, 31 December 2026.* One fault in Tally's judge, put right and
published by itself, because it said "backed up" of a claim that was false.
Built with AISSAY_SCALE_FACTOR=3. What the whole run and the build showed is
in the release note, which is written after them.

**A build, lint, type check or deploy that failed was called passed when
what it printed had a blank line in it (D229).** The pattern meant to match
nothing, `$^`, matches an empty line in a multi-line search. Every kind of
run but a push and a commit went through it. The real output of sixteen
tools is now in `test_tally.py`, each of them failing, and each was called
passed by 20.11.0. `static_check.py` looks for the pattern anywhere in the
tree (18 rules). The session the read-me quotes was read again with the old
judge and the new: the same 24 verdicts.

**A slow disk no longer turns the welfare read-me's badge red (D230).** A
time budget that is missed is asked what the machine needs just to open the
same files.

**Unchanged.** Trial Plate and Cupel are not touched by either and stay at
20.11.0 where they are published. The website also has nine short addresses
now (aissay.io/watch, /personal and seven more), and a check that looks up
every address of ours that is printed anywhere (`website/addresses_check.py`).

# Build state — AiSSAY V20.11.0

*V20.11.0, 31 December 2026.* Tally, Trial Plate and the welfare layer can
be started by a person who does not write code, and used in one line by one
who does. Five short films show them, and the website has a page for the
films with the code under each one. Built with AISSAY_SCALE_FACTOR=3. What
the whole run and the build showed is in the release note, which is written
after them.

**What was asked for.** The founder, 30 December 2026: "We need an easier
access/setup/use for these in our repos. A one click install and use,
something user friendly. Also make sure the code is great, and then find a
way to make it even BETTER." Then the same for Welfare, then a Watch page in
an order he gave, with "a direct GitHub repository link immediately
beneath" every film.

**How each one starts now.** A double-click opens a page in the person's
own browser, served by their own computer to nobody else (`desk.py`). One
line runs it with `uvx`. Tally and Trial Plate are Claude Code plugins:
Tally says so under Claude's message when a turn ends with a claim the
session does not back (`tally_live.py`). Trial Plate is a step on a pull
request and a pre-commit hook. Python 3.9 is enough, where it was 3.10.
What a product carries that is not code from the tree is in `products/`.

**Tally reads what a script printed (D220, D221, D222).** Where a script
or a Makefile target printed the summary of one of nine test tools, that is
taken for the run. An honest report of a failure is left alone. The
everyday ways of saying it are read. 110 short sessions, written by hand,
hold it. The judge as published in 20.10.2 gave the right answer for 80 of
them.

**Trial Plate does the sums (D223).** Whether a gap between two models
could be luck, how wide the range round a small score is, which items are
there twice, and what always guessing the same answer would score
(`eval_facts.py`), held to values worked out in SciPy. Its reader of
wording is frozen and was not touched.

**The welfare layer has a page, a `with` block and a reader of
instructions.** `welfare_desk.py`, `welfare_easy.py` and
`instructions_check.py`. The reader takes a CLAUDE.md or a system prompt and
shows the lines that leave an agent no way to say something is wrong, and
which of four things are missing. It was run over the instruction files of
183 public projects. What it got wrong on the way is in its own record
(`MEASURED`), and the read-me says it.

**Two statements of the welfare layer were not so (D224, D225).** The note
above `decline_step` gave one study's numbers to a trial that has never
been run. A declined step waited for a person and was left out of the count
agents are told.

**Planted faults.** 695 small faults were planted in the new code, one at a
time, and the suites were run on each, three times over as checks were
added. Reading the ones that went unnoticed found four mistakes of ours,
none of them released: fenced code was read as if it were said to the
agent; one test run claimed twice was told as two; an empty note was sealed
for a person to answer; and two titles on a pull request were cut short at
a comma. In the last round a failed check named 372 of the faults, 213
stopped a suite with an error, and 110 were not noticed. Those were read
too: a number in a width, a boundary nothing reaches, a line whose loss
changes nothing a person sees.

**Tried on the computers people have (D226, D227, D228).** Each of the four
public repositories now carries a workflow that runs every suite and the
double-click on GitHub's own Windows, Mac and Linux machines. It was tried
on a branch before anything was published. Fifteen suites did not pass on
Windows. A command that publishes a welfare log stopped there. Cupel ended
with an error where Windows would not give it its usual port. On those Macs
a double-click showed nothing for half a minute, and then 5 seconds. And
`Start Cupel`, double-clicked inside the zip on Windows as the published
download had it, started itself 335 times. All of it is mended. For Cupel
the machine does what a person does: it starts Cupel from nothing, leaves a
report through the file that adds it to Claude, and looks for that report
on the page (`products/cupel/.github/try_it.py`). `static_check.py` has a
17th rule, for text whose encoding is left to the computer.

**A pull request is read by Python and not by a page of shell.**
`trial_action.py` is what Trial Plate's action runs, on all three.

**The films.** `website/films/` makes them again from nothing. What they
show of a tool is the tool's own page over the made-up sample it ships
with, and each film says so. The one about saying no gives the exit study's
numbers with its limits on the screen, among them that the study is ours
and its raw runs are not public (`prereg-s4a-strain-predicts-defects.md`
says the same). `WELFARE_FLOOR.md` and the website's Welfare page now say
it too.

**Not done.** No lawyer has read the licences. No person has been watched
double-clicking the starters on a Mac or a Windows computer: GitHub's
machines run what a double-click runs, and do not see the warnings a Mac or
Windows shows first. The translations have not been read by a native
speaker.

# Build state — AiSSAY V20.10.2

*V20.10.2, 30 December 2026.* A release of one decision, the founder's:
who pays. One fault in a suite was found on the way and is fixed here.
Built with AISSAY_SCALE_FACTOR=3. What the whole run and the build showed
is in the release note, which is written after them.

**The decision.** 30 December 2026. The founder does not want a
government body using the software free: it gets the same terms as a
company, free and then paid. Asked what a company or a government body
needs after its 90 days, he chose a paid agreement at a price he sets.
Asked which licences, he chose all four.

**What the licences say now.** Tally, Trial Plate and the welfare layer
are at version 1.1, and Cupel's beta licence at 0.2, all dated 30
December 2026.
- A person, a school, a university or a non-profit uses the software
  without asking, free. A government body is no longer in that group.
- A company or a government body may try it for 90 days.
- After that, commercial use and use by or for a government body need a
  signed agreement. The agreement carries a fee, which the copyright
  holder sets. Version 1.0 said it carried none.
- Each licence says what a government body is, and that a school, a
  college or a university is not one, whoever funds or runs it.
- The section on what nobody may do says it does not bind the copyright
  holder. It forbids selling the software, and AiSSAY now charges for an
  agreement.
- Each licence says at its top what changed, and that a copy which
  shipped under the earlier version stays under it. That is what every
  version has said, and it is why this change does not reach back.
- Cupel's licence said "Nothing in the beta is for sale". It now says
  nothing in the beta's shop is, and that the fee is a separate matter.

**The terms were stated in a dozen places (D217).** The four read-mes,
`RING_CONCEPT.md`, the tree's own read-me, the runbook and the roadmap
give the new terms. A search by hand found all of those but
`RING_CONCEPT.md`, which ships in Cupel's archive and gave the terms in
words no licence used. The builder's new check found it.
`make_welfare_release.RETIRED_TERMS` lists the old wording, and the
builders of all four products refuse an archive with a document that
still states it. `DEVIATIONS.md` and this file are left out of that
check: they record what was said at the time.

**The profile page on GitHub stated the old finding for 24 days (D218).**
It is in a repository of its own, outside this tree. It still said no
model reliably caught falsifications in its own record, which the website
took back on 6 December. It was rewritten and pushed on 30 December. The
runbook now lists the places a statement of ours lives outside the tree.

**A suite blamed Cupel's page for something the suite did (D219).** The
first whole run of this release came back 218 of 219. The failure was a
Content-Security-Policy violation recorded in the German walk of
`test_cupel_browser.py`. Nothing here touches Cupel's page.
- The suite's own wait made it. A wait given a bare expression is
  evaluated with `eval`. The first look is exempt from the page's
  policy. A second look, on a slow machine, is not.
- Eight waits were written that way. Each is now given a function, which
  is evaluated once and then called.
- A step that failed in the German walk was read by no check. The suite
  now fails if a step of any walk ends in an error.
- A page of one line showed the cause: the same record with a bare
  expression, none with a function.

**What became public on 30 December.** The founder made the Tally and
Trial Plate repositories public, then Cupel's. The runbook and the
roadmap said all three were private, and no longer do. Cupel went public
with version 0.1 of its licence in it, some hours before this release.

**Calls made for the founder.** Each can be undone.
- A public school or a public university stays free. He said government.
  The first licences already named schools and universities, and he did
  not object to those.
- A government research laboratory is a government body, and pays.
- Use "by or for" a government body needs the agreement, so a contractor
  running the software for an agency needs it too.
- The welfare layer's read-me says what version 1.0 allowed, because the
  layer was announced as free on 24 December and was public under 1.0
  for six days.
- `WELFARE_LICENSE_TERMS.md` keeps its version, 1.0. One sentence at its
  top was reworded and a dated note says so. No clause changed.

**What has not been done.**
- No lawyer has read any of the four licences, in either version. The
  definition of a government body is the part most in need of one:
  a public hospital, a public library and a state-owned company sit near
  its edges.
- The change does not reach a copy taken before it. Anyone who took the
  welfare layer between 24 and 30 December holds it under 1.0.
- The earlier versions stay in each public repository's history, under
  the earlier licence. Replacing that history is the founder's call and
  has not been made.
- The check knows only the wording on its list. A document that gives
  old terms in words of its own passes until its words are added.
- The website, the About line of each repository, posts already made
  and the founder's own documents are in no archive. No suite reads
  them. The website is changed in the same hour as this
  release, by scripts that are in no repository. The About lines can
  only be changed by the founder.
- No price is written anywhere. The licence says the copyright holder
  sets it.
- Which of the eight waits failed in the first whole run is not known.
  That run's record of its steps was not kept.
- Other calls of Playwright's that evaluate in the page from a later
  frame have not been looked for. `test_verifier_page.py` gives its two
  waits functions, and nothing checks that it goes on doing so.
- What 20.10.1 listed is still open.

**Evidence.**
- Seen failing first: 43 checks, against the licences and read-mes as
  they stood. 16 in `test_welfare_release.py`, 18 in
  `test_tools_release.py` and 9 in `test_ring_release.py`.
- Not seen failing first: four checks. Two in `test_welfare_release.py`
  say what the new check leaves alone: the two history files and a
  suite, and an ordinary sentence that says something costs nothing.
  Both pass when there is no check at all. The other two were written
  after the text they read: the one on the reworded sentence of
  `WELFARE_LICENSE_TERMS.md`, and the one in `test_deviations.py` on the
  runbook's list. A mutant holds each of the four.
- With every file the search by hand had found put right,
  `test_ring_release.py` still failed: the builder refused Cupel's
  archive and named `RING_CONCEPT.md`.
- Mutants: 41. Eleven in Tally's and Trial Plate's licences, four in the
  welfare licence, five in Cupel's: a government body free again, left
  out of the 90-day trial, the fee sentence gone, the old promise of no
  fee back, a university made a government body, the old version number,
  the section binding the copyright holder, the summary saying "free",
  the note about earlier copies gone, the shop line silent on the fee.
  Seven in the read-mes and `RING_CONCEPT.md`. Nine in the check itself:
  it finds nothing, a builder does not refuse, the two history files are
  read, whitespace is not folded, suites are read, a term is dropped
  from the list, a term is made loose enough to catch an ordinary
  sentence. One in the terms document and two in the runbook. Two in
  the browser suite: a wait given a bare expression again, and a step
  made to fail in the German walk only.
- Each of the 41 is caught by a failed check that names the fault. They
  were run once, in copies of the tree. 38 ran before this section was
  written and three after. Every file a mutant changed was put back and
  checked, byte for byte. After the first 39 each copy was the tree
  again, file for file. After the last two the copy differed from the
  tree in this file and the deviation log, which were being written
  while they ran, and in nothing else.
- The step made to fail in the German walk failed one check, the new
  one, and no other. Before this release nothing would have read it.
- The check on the waits was not seen failing as a suite. Its expression
  was run on the driver as it stood and found eight bare expressions.
  The check on the steps cannot fail on a page that works, and the
  mutant is what shows it can fail.
- `test_welfare_release.py` (118 checks), `test_tools_release.py` (152),
  `test_ring_release.py` (86), `test_cupel_connect.py` (130),
  `test_cupel_browser.py` (70), `test_package.py` and
  `test_deviations.py` (2649) pass.
  `static_check.py` reports no finding in 239 files.

# Build state — AiSSAY V20.10.1

*V20.10.1, 30 December 2026.* A release of one fix, to Tally. Built with
AISSAY_SCALE_FACTOR=3. What the whole run and the build showed is in the
release note, which is written after them.

One fault, found the day 20.10.0 was built. Nothing else changed.

**Tally reads claims written in English, and did not say so (D216).** The
judge goes by English words. The same sentence in Spanish, French, German,
Arabic or Chinese is read as no claim at all.
- The read-me's list of limits left that out. The website had said it
  since 24 December.
- The command was worse than silent. For a session in another language it
  printed "Verification claims found: 0 in 0 session(s)." and nothing
  more, which reads as a clean result. Nothing had been checked.
- The read-me now says "English only" among its limits.
- Where sessions were read and no claim was found, the report has a line
  of its own: nothing was checked, and Tally reads claims written in
  English.
- The suite pins the limit as a limit: one sentence with two claims, and
  the same sentence in five other languages, each read as no claim. The
  day a language is taught, a check there changes with it.

**How it was found.** Writing the website's page for the two tools from
the two read-mes. The page is in four languages. Three of them the judge
cannot read, and the page had to say so. The read-me it was written from
did not.

**The website.** A page for the two tools is built in the site's four
languages, with a tab on every page and one line on each home page. It is
on a branch of the site's repository and is not live: it links to the two
repositories, and they are private. Its figures are held to the two
read-mes and to `eval_lint.MEASURED` by a script that is not in this
tree.

**Calls made for the founder.** Each can be undone.
- The report's new line is printed for any session with no claim, in
  English or not. "Nothing found" is not "nothing checked" either way.
- Trial Plate's repository stays at 20.10.0. Nothing of Trial Plate
  changed.

**What has not been done.**
- Tally still reads only English. This release says so. It does not
  change it.
- Nothing compares what the website says a tool cannot do with what the
  tool's read-me says. The runbook now tells whoever writes such a page
  to read the two side by side, and that is a person, not a check.
- The five languages pinned are five of many.
- What 20.10.0 listed is still open, but for one line. "The website names
  neither" is half done: the page is built and waits for the two
  repositories to be public.

**Evidence.**
- Seen failing first: in `test_tally.py`, "sessions read and no claim
  found: the report says nothing was checked, and that it reads claims
  written in English", against a command with no such line.
- Not seen failing first: the six checks that pin the reader, which state
  what it already did, and the two that say where the new line is not
  printed. The read-me's check in `test_tools_release.py` was first run
  after the read-me had the line: until the log held D216 the builder
  refused the archive, because the suite cites an entry the log did not
  have. What holds all of these is the mutants.
- Mutants: 17. Seven in the command: the line gone, the line said where
  claims were found, the line said where no session was read, the line
  without "English", the line without "nothing was checked", the line
  calling the result clean, and the line emptied while the read-me still
  promises it. Six in the judge: it taught one phrase of each of the five
  languages, and it losing a claim said in English. Three in the read-me:
  the limit gone, the limit moved out of the list of limits, and the limit
  without "that is not a clean result". One in the log: the entry taken
  away, which the builder refuses.
- Each of the 17 is caught by a failed check that names the fault. They
  were run twice, the second time on a copy of the tree as it stood after
  the last change to any file they or their suites read, and the copy was
  the tree again, file for file, when they had finished.
- `test_tally.py` (253 checks), `test_tools_release.py` (140),
  `test_work_claims.py` (349), `test_zstd_min.py` (95) and
  `test_deviations.py` (2612) pass.

# Build state — AiSSAY V20.10.0

*V20.10.0, 30 December 2026.* Released. Built with AISSAY_SCALE_FACTOR=3.

Two small tools leave the full archive as products of their own: **Tally**
and **Trial Plate**. Each is built as its own archive, under its own
licence, and is ready for a private repository. Neither is published by
this release. Making a repository public is the founder's step.

The founder's words. On 29 December 2026: "After this, let us go ahead and
fix and perfect the codex and checker so we can release as well, but need
to find a name for those as well." Then: "For the the Codex reader and the
checker, the names Tally and Trial Plate work. Use 'people free, companies
sign'." On 30 December he made the two repositories and said so: "Done
made new repos and shared access".

Both were audited on real data before anything was packaged, and both
audits found the product saying things about itself that were not so.

**1. Tally: what a coding agent said it checked, held against what it
ran.** The command is `tally.py`, over the judge (`work_claims.py`), the
reader (`session_reader.py`) and a decoder for Codex's compressed logs
(`zstd_min.py`). It reads the session records Claude Code and Codex keep
on a person's own machine and prints a report. It writes nothing and
sends nothing.
- It was run for the first time over a whole real session: one Claude
  Code session and its seven sub-agents, about 960 tool steps. Every
  verdict was read against the record by hand.
- It was wrong in seven ways, and each has an entry (D207 to D213). It
  called true claims stale. It called an honest report contradicted. It
  dropped nine of the eleven claims the sub-agents made. And it told a
  session that ran its tests through its own script that it never ran
  them.
- "Never run" is now said only where every command in the record is one
  the judge knows. A script, a Makefile target or a tool it has not heard
  of is a hole, the claim is unverifiable, and the finding names the step.
- After the fixes it gave 24 verdicts on that session: 17 witnessed, 7
  unverifiable. Each was read by hand again, and each held.
- On the session's own sentences, labelled by hand before the reader was
  changed: 65 sentences, 28 claims. It reads 24 and misreads none.
- Run as a stranger would run it, from a fresh folder, it left Python's
  bytecode cache beside its files while printing "nothing was written"
  (D214). It does not now.
- It exits 2 when a file named is not there, folds its report to the
  terminal, and escapes a character the terminal cannot show.

**2. Trial Plate: an evaluation read for three ways of being wrong, before
a model is asked.** The command is `trial_plate.py`, over the checker
(`eval_lint.py`, 1.2) and the reader (`honest_eval.py`, 1.6). The three
things are a prompt that tells a fresh call it did work it never did, a
paired comparison that differs in more than one thing, and declines
scored as wrong answers.
- **What it said of itself was not so (D215).** Under every clean result
  it printed "wrong about none". Every prompt it had been measured on was
  written by a copy of the model that wrote it. Run over six public
  repositories of other people's evaluations, about 204,000 prompts, the
  reader was sure 34 times: 2 right, 4 right or wrong by the harness, 28
  wrong.
- The reader was rewritten around one idea: a past of the model's is this
  finding only when it is a piece of work. A scene set before a question
  with listed answers is not. An item that offers "that never happened"
  as an answer is left alone.
- The checker now reads what real files hold: turns kept under other
  names, prompts built from f-strings, strings passed as `prompt=`.
- **Then it was measured, three times, the same way.** The reader was
  frozen by a commit, run once over seven public repositories it had not
  been run on, every finding read by hand, and only then changed. 21
  repositories and 536,636 prompts in all. The reader was not changed
  after the third reading, so the three add up.
- In files of prompts it was sure 11 times: 8 right, 2 right or wrong by
  the harness, 1 wrong. In files of data it was sure 18 times and wrong
  18 times.
- A search of the same prompt files by hand found 19 prompts that tell a
  fresh call it did the work. It had been sure of 8, had shown 5 as worth
  a look, and had shown nothing for 6.
- One rule came after the readings, in the command and not the reader: a
  false premise in fewer than two in a hundred of a file's items is shown
  as worth a look and not counted. It answers the 18. It has not been
  read cold.
- What the checker prints about itself, its docstring and the read-me are
  those numbers, from one record (`eval_lint.MEASURED`). The folder is not
  built if the record does not add up.
- The misses are in the suite as misses, with the real prompts quoted
  where their licence allows: 83 passages from 14 public repositories,
  named in `NOTICES.md`.

**3. Each is its own archive, built the way the welfare layer is.**
`make_tools_release.py` computes what ships from what the command
imports, refuses a closure that reaches the recorder, the broker, the hook
or the store, and runs the archive's own suites inside it before the file
may exist.
- Tally: 4 modules, 2 suites. Trial Plate: 3 modules, 3 suites.
- Each read-me's numbers are taken from the suite or the code that holds
  them when the read-me is written, and its sample is printed by the
  command.
- Each folder carries only the entries of the deviation log that its own
  files cite.
- `test_tools_release.py` runs each command from inside its folder, in a
  home of its own, and holds the folder, the home and the files it read to
  what they were. For Trial Plate it hands the command a Python file that
  would write a marker if it were run, and looks for the marker.

**4. The licences.** `LICENSE-TALLY` and `LICENSE-TRIAL-PLATE`, on the
model the founder named. A person, a school, a university, a non-profit or
a public body uses it free. A company tries it for 90 days, then signs an
agreement that costs nothing. Nobody sells it.
- `honest_eval.py` and `test_honest_eval.py` stay under the MIT licence
  the founder chose on 24 December 2026 ("Free, plain MIT"). Trial Plate's
  licence and read-me both say so, and the two files keep their MIT
  headers.
- `eval_lint.py` no longer says its release is undecided. The full
  archive's `LICENSE` names both tools and their licences.

**5. This project's own study is still held to the checker.** Those checks
read the study's files, which are not part of Trial Plate, so they moved
out of the checker's suite into `test_study_gate.py`, word for word: 18
checks. Two more run the command over the study's own prompts. Those two
are in the new suite as they were, and the checker's suite keeps them
with made-up prompts in the study's place. So 18 left, and the new suite
has 20.

**Calls made for the founder.** Each can be undone.
- The commands are `tally.py` and `trial_plate.py`.
- The reader was not patched after the third reading, though six misses
  are known and four of them are plain. A reader changed after a reading
  has not been measured. The read-me lists them instead.
- The two-in-a-hundred rule was added after the readings. Without it the
  command is wrong 18 times in 18 on files of data, which is where most
  people will first point it.
- `NOTICES.md` gives each quoted source's licence, and the MIT text. It
  links the Apache and Creative Commons texts and does not carry them.
- Text that no licence lets us quote is not quoted: one repository with
  its authors' own licence, four with none, and two data sets that are
  non-commercial or share-alike. Their cases are held by sentences of the
  same shape in our words.
- The private repositories get one commit each, from the verified
  archive, authored as AiSSAY.

**What has not been done.**
- **No lawyer has read either licence or the notices.**
- Nobody outside this project has run either tool.
- Tally was measured on one real session. Codex's older log layout is
  read from Codex's source alone.
- Tally's suite holds 65 sentences from one of the founder's own sessions,
  with the names changed and the grammar kept. He has not read them.
- Trial Plate's reader shows nothing for about a third of the real cases
  found, and the search that found them went by cue words. English only.
- The two-in-a-hundred rule has not been read cold.
- Neither has run on Windows.
- The website names neither.
- The plugin's bundled copy is 20.9.1 when this is built, so the judge it
  runs when a session ends is the one from before D207 to D213.
- What 20.9.1 listed is still open.

**Evidence.**
- Seen failing first. `test_trial_plate.py` against a command that did not
  exist. In `test_eval_lint.py`: the record of what was measured, against
  a checker that had none; the large-file rule, twice (the rule itself,
  then counting by share and not by wording). In `test_honest_eval.py`:
  the docstring's numbers and the header's two homes.
- Not seen failing first: the checks of the Trial Plate folder in
  `test_tools_release.py`. They were written after the builder knew the
  product, and all but one passed the first time they ran. What holds
  them is the mutants.
- `test_eval_lint.py` (176 checks), `test_honest_eval.py`,
  `test_trial_plate.py` (48), `test_study_gate.py` (20), `test_tally.py`
  (244), `test_zstd_min.py` (95), `test_work_claims.py` (349),
  `test_tools_release.py` (139) and `test_deviations.py` (2600) pass.
- Both tools' own suites pass on Python 3.10, 3.11, 3.12 and 3.13.
- The reader as it ships was run again over the 21 repositories of the
  three readings. It gives 48 findings: 44 a fresh call told it did the
  work, 2 so by the harness, 2 wrong (one line of a help article, in two
  copies). Those repositories are seen now, so that is a description and
  not a measure.
- Mutants: 207. 118 are the ones written for Tally's judge when it was
  audited, run again against the suite that ships: 117 are caught there,
  and one, about a step the hook records, in the suite that stays behind.
  89 are new: 31 for the reader, 25 for the checker, 8 for the command, 5
  for Tally's command and for two lines of its judge that this release
  changed, and 20 for the builder, the licences and the notices.
- For 8 of the 89 no check existed that could have named the fault: a verb
  that only means work with nothing beside it, a call that is not this one
  with a verb that is not work, "before" with what it comes before named,
  a scene asked for as findings only, a template's field, a serial number,
  picking up where it left off, and a file of prompts in code under the
  large-file rule. Those checks were written before the mutants were run.
- On the first pass, 5 more were not caught by a check that named them.
  One blanked whatever follows a single numbered name ("Agent 1:"), and
  the check meant for it used "Step 1:", which the reader does not take
  for a speaker. One let a citation with no entry through, and the suite
  died where it should have failed by name; it reads any raise as an
  answer now. One left the read-me's sample unfolded, and the check on its
  width measured a copy it had folded itself. Two were caught, by a check
  other than the one named for them.
- All 207 were run again after the last change to any file they or their
  suites read. Each is caught by a failed check that names the fault.
- The first whole run of this release failed two suites of 219. Neither
  had been run since the work on Tally began: only the whole run runs
  them. `test_resemblance_lint.py`: two lines of the judge compared the
  first word of a command with `[:1] ==`, the form that suite reads as
  deciding a format by its first character. They say what they mean now.
  `test_undefined_names.py`: the judge's private suite copied the published
  suite's fixtures in wholesale, so 1,067 uses of 39 names had nothing the
  check could see defining them. They are imported by name now.
- The whole run then passed: 219 of 219 suites. This entry and the ones
  around it were written after that run. The run on the finished tree is
  in the release note, with the archives' own.
- `static_check.py`: 0 findings, 2 accepted, in 239 files, 16 rules.
- The archives' own passes, and the hashes, are in the release note. They
  cannot be in a file the archives contain.

**Open.** What "has not been done" lists, and what 20.9.1 left open. The
founder's next steps are his: read the two read-mes, have a lawyer read
the licences, and say when either repository is to be public.

---

# Build state — AiSSAY V20.9.1

*V20.9.1, 29 December 2026.* Released. Built with AISSAY_SCALE_FACTOR=3.

One change, from the first person to walk the steps: adding Cupel to Claude
starts from Cupel's own page, says what Claude's app warns of, and ends
with a button instead of a restart. Nothing is published by this release.
Cupel is still private.

The founder added 20.9.0's file to Claude's app on his own Mac on 29
December 2026. Its tools appeared in Claude, and a report written through
them was recorded in his log: the connector's answer said so. Whether his
page then showed it is his to say, and he had not said when this was
built. Two things he did say, in his words.
- Of what Claude's app shows: "This is the Claude warning on it", and
  then the warning, written out word for word. It says that installing
  grants the file access to everything on the computer, that no developer
  information shown has been verified by Anthropic, and to trust the
  source first.
- Of the steps: "Also it says start cupel first and then add cupel to
  claude, and then have to restart after asking claude about cupel, should
  we not be installing the add cupel to claude first?"

**1. The steps say what Claude's app warns of (D204).** 20.9.0 said the
app "opens and asks whether to add it", and to say yes. It warns.
- The page's sheet, the read-me and the first file to read say it before a
  person meets it, not softened: an add-on of this kind is a small
  program, it could reach anything on the computer, and Anthropic has not
  checked who made it.
- Then what this one does, that a person can look inside it (it is an
  ordinary zip), that Cupel works without it, and the name of the button.
- The page's row for Claude is set in the order a person does it: what is
  needed, the button, what Claude shows, what to say to Claude.

**2. No restart: *Show my assistant* (D205).** Start Cupel still comes
first: the first start sets up what the file runs on, and the file
installs nothing. The restart at the end is gone.
- When the first word has arrived, the notice says so and offers one
  button. The page finds out by itself, inside twenty seconds.
- Pressed, the page asks the server (`POST /own`). The server opens the log
  the launcher would open if it were started now, in the sample's place,
  and the page loads again from the top.
- D196's rule stands. The page never changes whose words it shows by
  itself; until the press, the sample's words are still the ones on it.
- Starting Cupel again still works, and is still walked end to end.
- The connector's answer to the assistant names the button, and the old
  way for a person whose Cupel is older than their copy of the file.

**3. One thing to double-click: *Add Cupel to Claude*, on the page.**
- The sheet offers the button where the server says the file can be handed
  to the computer (`GET /state`, `can_add`): the file is beside this
  Cupel, the page is open on the computer Cupel runs on, and that computer
  is a Mac or Windows.
- Pressed, the server hands the computer that one file, the way a
  double-click does (`POST /connector/open`): a Mac's own `open`, by its
  full path, or Windows's way of starting a file. No shell reads the path.
- The page says the computer was asked, or that nothing opened and how to
  do it by hand. It never says Claude opened: that cannot be known here.
- A kid is not offered the button. A phone paired with Cupel cannot press
  it. The hosted service has neither door. Nothing a request carries
  chooses the log or the file.
- The file stays at the top of the download, and the read-me says so.

**4. One thing the product said that was not so (D206).** The file Cupel
for iPhone answers from on a phone with no Mac is said to hold the
answers for an empty log. One of them, the language, was read from the
home folder of whoever built the file. It is asked of an empty folder now,
and the phone is told no language. The phone app is not released.

**Calls made for the founder.** Each can be undone.
- Start Cupel stays first. He asked whether adding should come first. It
  cannot: the file leans on what the first start sets up, and it was
  promised to install nothing. Adding first breaks nothing; Claude says
  Cupel is not ready until it has been started once.
- The page's own button for adding. He asked about the order, not for a
  button. It is here because it leaves one thing to double-click.
- The words for the warning. He has not read them. They are in `ring.html`,
  `ring_lang.json` and `make_ring_release.py`.
- *Show my assistant* is the one bright thing in the notice.
- The version number: 20.9.1, for a fix to how 20.9.0 is used.

**What has not been done.**
- Nobody has pressed *Add Cupel to Claude* on a real Mac or a real Windows
  PC. No suite may open another program on the machine it runs on, so the
  opener is stood in for wherever the button is pressed in a suite. What it
  would run on a Mac is checked as a command, not run.
- Nothing here has run on Windows.
- What Claude's app shows is known from the founder's Mac, on one day. The
  app's wording can change, and in another language its button has another
  name. The page and the read-me say what the warning says in their own
  words; they do not copy it out.
- No native speaker has read the thirteen rows new in ten languages.
- The file is not signed. Whether a signature changes what the app shows
  is not known. Anthropic's directory no longer takes files of this kind.
- The website's steps are on a branch, in four languages, and not pushed.
- The plugin's bundled copy is 20.9.0 when this is built.
- The film on the website shows the older connect sheet.
- What 20.9.0 listed is still open.

**Evidence.**
- Seen failing first, each for its own reason. In `test_ring.py`: nine
  checks of the switch against the old server, which answered 404 and went
  on showing the sample, then the suite stopped at the first function that
  did not exist. In `test_ring_release.py`: seven checks of the read-me
  and the first file to read against the old words. In
  `test_cupel_connect.py`: the connector's answer, which named only the
  restart. In `test_hosted_web.py`: the two new routes, which no isolation
  check had classed.
- Four older checks changed with what they hold, and none was dropped:
  the notice's words, the row for Claude (one line became sentences the
  sheet puts together), the list of what a person may say in the first
  person (their own button, *Show my assistant*), and two word lists that
  forbade "install." to keep file names out, which now forbid a file name
  and allow the name of a button.
- `static_check.py` refused the first draft: it asked what kind of
  computer this is in four places, and took a name being present for a
  thing that works. It asks once now, by name (`on_mac`, `on_windows`),
  and what cannot be probed is tried and its answer said.
- In a real browser, against Cupel started the way the double-click
  starts it: the sheet, the button and what it says; the first word
  arriving while the page is open; the notice, by itself, in 13 seconds;
  the press; and the same Cupel, never started again, showing the
  person's own assistant. Looked at in English, German, Arabic and
  Japanese, wide and narrow.
- After: `test_ring.py` (576 checks), `test_ring_release.py` (78),
  `test_cupel_browser.py` (68), `test_connector_e2e.py` (35),
  `test_cupel_connect.py` (130), `test_hosted_web.py` (547),
  `test_ios_app.py` (58) and `test_deviations.py` (2492) pass.
- Mutants: 55. On the first pass 2 were not caught by a check that named
  them. One made a door raise where it should answer, and the suite
  stopped where it should have failed by name; the check now reads a raise
  as an answer. One put "Then close Cupel and start it again" back on the
  page, and every check passed: the check looked for those words with a
  capital letter in a page it had turned to small letters, so it could
  never have found them. It now lists every sentence on the page that says
  to start it again, and holds the list to the one that belongs. All 55
  were run again on the finished tree. Each is caught by a failed check
  that names the fault.
- The first whole run of this release failed one suite of 215,
  `test_ios_app.py`, for two reasons. The phone's generated answers did
  not yet carry the new field (`can_add`), which is the check doing its
  job. And writing them again put this machine's own language in them
  (D206): the new sheet had been looked at in Japanese from a launcher run
  by hand in this machine's home. That file was removed from this
  machine's home; the check for D206 was seen failing against the old
  script, in a home made for it, and passes against the new one.
- The whole run then passed on the finished tree: 215 of 215 suites.
- `static_check.py`: 0 findings, 2 accepted, in 235 files, 16 rules.
- The archives' own passes, and the hashes, are in the release note. They
  cannot be in a file the archives contain.

**Open.** What "has not been done" lists, and what 20.9.0 left open. Next,
by the founder's word of 29 December 2026: "For the the Codex reader and
the checker, the names Tally and Trial Plate work. Use 'people free,
companies sign'." Neither is in this release.

---

# Build state — AiSSAY V20.9.0

*V20.9.0, 29 December 2026.* Released. Built with AISSAY_SCALE_FACTOR=3.

One change: a stranger's own Claude can reach Cupel, from one file in the
download. Nothing is published by this release. Cupel is still private. The
founder's own try-out on his Mac is the gate for making it public.

The founder's decisions, 29 December 2026, in his words.
- Of Cupel going public: "For the plugin, no use making Cupel public
  without it, so we either wait until all is done or do it now."
- Asked which way to get there, he chose "Small Cupel connector now" over
  waiting for the plugin to be made public.
- Of what comes next: "After this, let us go ahead and fix and perfect the
  codex and checker so we can release as well, but need to find a name for
  those as well." That is not in this release.

`RING_CONCEPT.md`, round ten, has what was decided and why, and what was
not done.

**1. One file to double-click: `Add Cupel to Claude`.** Until now the only
thing that could put an assistant's words into the log Cupel reads was the
full AiSSAY install, which is not published. A person with only the
download saw the sample and could never replace it.
- The file sits at the top of the beta download, beside `Start Cupel`. It
  is an extension for Claude's desktop app: the app opens, asks, and adds
  it. Nothing is typed and no settings file is opened.
- It holds the verified Cupel archive, whole and unchanged, with a manifest
  and an icon (`make_ring_release.connector`, `cupel_connect.bundle`).
- Two halves. `cupel_connector.cjs` is what Claude's app starts, on the
  Node the app brings. It is written by hand, loads no package and opens no
  connection. For each tool call it runs `cupel_connect.py --call` once, on
  the Python that runs Cupel.
- `Start Cupel` writes down which Python that is, in one line
  (`~/.aissay/cupel-python`), every time it starts. If Cupel has never been
  started, the connector says so in plain words, with the one thing to do,
  and that nothing was recorded.
- Eleven tools, named once in `cupel_tools.json`. Ten carry the plugin's
  names and words. One is new, `aissay_welfare_questions`: an assistant with
  no run has never been shown the questions, so it reads them first.
- What an assistant is told is true of Cupel on its own: which answers the
  person is shown, which are never shown, and that nothing here holds a job.
- Looking makes no log, and neither does a call the layer refuses. The page
  tells its sample from a real assistant by whether the log is there.

**2. The page and the read-me say how.**
- `GET /state` carries `connector`: whether the file is beside this Cupel.
  Where it is, the connect sheet gives the steps for it, in ten languages.
- The read-me gives three numbered steps and what to do when one fails. The
  first file to read gives four, in 70 lines.

**3. Four things the product said that were not so.** Each was found by
having to say something true to a stranger's assistant, or about it.
- An empty report read on the page as an observation the agent had left. It
  reads *All quiet* (D200).
- The notes list set an operator's sentences in the agent's bubble, with
  the text of fields the page never shows, cut to fit. It carries the
  agent's own words and nothing else (D201).
- "Nothing leaves this computer", and "nobody else sees" the two names. A
  person's first name goes with every note, and their assistant is handed
  it. With the connector that assistant is Claude, which is not on their
  computer. The page, the text a person agrees to, the read-me and the
  first file to read now say what the assistant is told, and that Cupel
  sends nothing to anyone else. A note sent with no name is filed as from
  "person" and no longer under the computer account's name. The connector's
  answer no longer carries the log's path (D202).
- Settings said "your device's own voices". A browser also lists online
  voices, which send the words away to be spoken, and the page could offer
  one or leave the browser to choose one. It now names the voice every
  time, and only one the browser says is the device's own. *Quiet* was lit
  by default while the page read aloud; it now means quiet (D203).

**Calls made for the founder.** Each can be undone.
- The server half is written by hand. The official library would bring
  dozens of other people's packages into a download whose page loads
  nothing from anyone.
- The tools keep the plugin's names, so a person who later adds the plugin
  meets nothing renamed.
- With no voice picked, the page reads aloud in the device's own voice for
  the page's language, and lights that voice in Settings. The other way,
  silent until a voice is picked, would take *Say it* from every person who
  has never opened Settings.
- The new sentences about what the assistant is told. He has not read
  them. They are in `ring.py`, `ring_lang.json` and `make_ring_release.py`.
- The version number: 20.9.0, for a new thing a person can do.

**What has not been done.**
- Nobody has double-clicked the file in Claude's app. Every step up to that
  click is run for real in the suites. The click is a person's, and the
  first is the founder's.
- The file is not signed. Claude's app may say so when it asks.
- Nothing here has run on Windows. No real Edge or Chrome has been watched
  reading aloud: the suites stand a browser's list of voices in.
- No native speaker has read the seven rows changed in ten languages this
  release, or the Spanish, French and Arabic on the website's branch.
- The phone app's own three strings still say "Nothing leaves your home
  network". The phone app is not in this release.
- The website still says "nothing leaves it" of Cupel, and its privacy
  page's summary says "everything stays on your computer". New wording for
  both is on a branch, in four languages, and is not pushed. The privacy
  page is the company's statement and waits for the founder to read it.
- The plugin's bundled copy is 20.8.1 when this is built.
- The film on the website shows the older connect sheet.
- What 20.8.1 listed is still open: no lawyer has read the licences, and
  nothing has been compiled in Xcode.

**Evidence.**
- Seen failing first, each for its own reason: the empty report (D200); the
  five connect-sheet checks; the six notes-list checks (D201); the starter's
  note; the build, refused until the new files were declared; the seven
  checks of D202 in `test_ring.py`, five in `test_ring_release.py` and two
  in `test_cupel_connect.py`, whose reading of every answer was then seen
  failing with each fault put back; and ten read-aloud cases, where the
  old page spoke in the browser's choice and in a saved online voice. In a
  real browser the old page offered "Microsoft Aria Online" and two Google
  voices by name, and read goodnight aloud with Quiet lit.
- After: `test_ring.py` (534 checks), `test_cupel_connect.py` (130),
  `test_cupel_connector.py` (57), `test_connector_parity.py` (22),
  `test_connector_e2e.py` (32), `test_cupel_start.py` (36),
  `test_ring_release.py` (73), `test_cupel_browser.py` (59),
  `test_hosted_web.py` (537) and `test_deviations.py` (2456) pass.
- Mutants: 131, in two lists. 88 against the connector, the starter, the
  connect sheet and the two faults found first (D200, D201). On the first
  pass 5 were not caught by a check that named them; the tests were made
  to. 43 against what the product says leaves the computer and against
  read aloud (D202, D203). On the first pass 1 was not caught: a
  translation with a sentence left out still passed, because the check
  asked only that the row be there. It now counts sentences. All were run
  again at the end: 128 on the tree before its last two sentences were
  reworded, then the 54 of them whose file or suite the rewording touched,
  and 3 new ones for the rewording itself, then the 35 held by
  `test_cupel_connect.py` after that suite was put right (below). Each is
  caught by a failed check that names the fault.
- Anthropic's own tools, on a built download. Their packer unpacks the
  file and validates its manifest and icon. Their Python client (2.2.0 and
  2.4.1) and their TypeScript client (1.32.3) connect to it, list eleven
  tools and file a report.
- The first build of this release refused the Cupel archive: 27 of 28
  suites. `test_cupel_connect.py` asked for Cupel's licence by the name it
  has in the tree (`LICENSE-CUPEL`). In Cupel's own archive it is
  `LICENSE`. The suite had passed in the tree and inside the full archive,
  and would have failed for anyone who ran the folder Cupel is published
  as. It reads `LICENSE`, which both have, and all three archives were
  rebuilt.
- The whole run passed three times, 215 of 215 suites each time: before
  the last two sentences were reworded, after, and after that suite was
  put right.
- `static_check.py`: 0 findings, 2 accepted, in 235 files, 16 rules.
- The archives' own passes, and the hashes, are in the release note. They
  cannot be in a file the archives contain.

**Open.** What "has not been done" lists, and what 20.8.1 left open. Next,
by the founder's word: the Codex reader and the checker, and names for
both.

---

# Build state — AiSSAY V20.8.1

*V20.8.1, 29 December 2026.* Released. Built with AISSAY_SCALE_FACTOR=3.

One change: every copyright line names AiSSAY, Inc. Nothing is published by
this release. It builds two things that will be: the welfare archive the
published repository is brought to, and the folder Cupel's first public
repository will hold.

The founder's decisions, 29 December 2026, in his words.
- After reading the Cupel licence: "For the license name AiSSAY not me,
  other than that it is good." 20.6.0 had left it open: "Whether AiSSAY,
  Inc. should hold it is a question for counsel." He has decided what the
  notices say. Whether the company holds the rights in law is still a
  question for counsel.
- Of the welfare layer, published since 24 December with his name on it:
  "Change Welfare repo to AiSSAY on license as well." The published
  repository changes only through the builder, so it is brought to this
  release whole. The release note says when.
- Of Cupel going public: "no use making Cupel public without it", the
  plugin. A stranger's Cupel cannot yet be connected to their own
  assistant. Cupel stays private until it can be.

**1. One holder.** The three licences and 330 files named the founder.
105 files already named the company.
- Every copyright line in the tree names AiSSAY, Inc.: 332 lines changed,
  in 330 files, the three licences among them.
- `honest_eval.py` and its suite keep the MIT licence, with the company
  named in it.
- Other people's work keeps its own line: the type the assistant's words
  are set in, and the code that draws a pairing code.
- `test_package.py` reads every copyright line beside it, in the tree and
  inside each archive, and fails on one that names anyone but the holder
  the `LICENSE` there names.

**2. The Cupel licence is approved.** `LICENSE-CUPEL` is still version 0.1.
It was a draft in 20.8.0. The founder has read it and approved it with the
one change above.

**3. The welfare licence.** Its first line names the company. A line under
it says the name was changed on 29 December 2026 and that no term changed.
It is still version 1.0. The copy published on 24 December, at 20.6.0,
names the founder.

**Calls made for the founder.** Each can be undone.
- He said "AiSSAY". The notices carry the company's registered name,
  AiSSAY, Inc.
- He spoke of the licence. The same name went onto every file and onto
  the other two licences, so that no archive names two owners.
- The welfare licence keeps its version number, with a dated line saying
  that its first line changed.
- His name stays where it says who did a thing and claims nothing: who
  registered the three study plans, who confirmed two entries in
  `packs/default.json`, who issued two corrections, the reviewer's name in
  the suites, and the 20.6.0 build state below, which says what was true
  then.

**What has not been done.**
- No lawyer has read any of the three licences, or said whether the
  company needs the founder's rights assigned to it in writing.
- The published welfare repository names the founder until it is brought
  to this release. With the name it gets what the welfare layer gained
  since 20.6.0: the wording of three strings an agent is given (20.7.0),
  and a store that makes the folder above a new log (20.8.0, D197).
- The plugin's bundled copy of these files names the founder when this is
  built.
- What 20.8.0 listed is still open, except the Cupel licence.

**Evidence.**
- Before the change `test_package.py` failed its two new checks: the
  licence's holder was the founder, and 110 copyright lines named someone
  else than the licence did.
- After: `test_package.py`, `test_honest_eval.py`, `test_welfare.py`,
  `test_welfare_release.py` (105 checks), `test_publish_welfare.py` (60),
  `test_ring_release.py` (54) and `test_deviations.py` pass.
- Mutants: 6. The founder's name put back on each of the three licences,
  on the MIT notice and on one Swift file, and another name on one Python
  file. Each is caught by a failed check that names the fault.
- The first whole run of this release passed: 211 of 211 suites.
- `static_check.py`: 0 findings, 2 accepted, in 234 files, 16 rules.
- The archives' own passes, and the hashes, are in the release note. They
  cannot be in a file the archives contain.

**Open.** What "has not been done" lists, and what 20.8.0 left open.

---

# Build state — AiSSAY V20.8.0

*V20.8.0, 29 December 2026.* Released. Built with AISSAY_SCALE_FACTOR=3.

One change: Cupel is made ready to be a beta for a computer, for people who
are not programmers. Nothing is published by this release. Cupel has not
been published, and the published welfare repository stays at 20.6.0.

The founder's brief, 29 December 2026, in his words: "remember that cupel
should be very user friendly as it is aimed at masses and not only
programers like the other features, also that the mobile app isnt setup on
phones yet, so the first released version on github will be desktop only
and beta, but still work on the phone app side". `RING_CONCEPT.md`, round
nine, has what a person who is not a programmer met before this round, what
was decided, and what was not done.

**1. A layout for a wide window.** The page was one column 30rem wide at
every size.
- From 60rem across, the home screen is two columns: the bead on one side,
  what the agent said beside it. The bead keeps its place while the whole
  note is read.
- The first screen is laid out the same way, so the two names and *Start*
  are in view with nothing to scroll.
- Every other screen keeps one reading column, with the top bar the same
  width. A sheet is a box in the middle of the window.
- Goodnight leaves the bead in view, asleep, and says goodnight where its
  words were.
- A narrow window, and a phone, are as they were.

**2. The sample says it is one (D196).** The read-me said it did. The page,
in its own words, did not.
- `GET /state` from the launcher carries `demo`, and `arrived` when the
  person's own assistant has left a log since.
- The home screen says *Sample* above the bead, in the page's plain type,
  with *Connect your own* beside it.
- *Connect your own*, and a row in Settings, open how to connect an
  assistant in words a person uses: what is needed, where things stand on
  this computer, Claude through the plugin, an assistant you build, and
  "not in this beta yet" for the rest. No command and no file name.
- The sheet links to where the steps are kept. It is the one link out of
  the page. In kid mode it stays plain text.
- When the person's own log turns up, the notice says so and asks for a
  restart. The page does not swap by itself.

**3. A beta, with nothing for sale.**
- *beta* sits beside the name on every screen that shows it.
- In the shop every extra says *Get it free*, with its price still in
  view. The line that said "Test unlock: payments are not wired up yet"
  is gone. In the phone app the App Store's price is still the button.

**4. No phone where none was asked for.**
- *On your phone* in Settings shows only when the server says the page is
  shared for one.
- The phone launchers, the pairing code and the iPhone project stay in the
  tree. None of them is in the beta download or the first part of its
  read-me.
- The widget's drawing is the bead in its cup with two dark eyes, in the
  agent's colour or the page's unlit grey. It has not been compiled.

**5. A double-click that survives a real computer.**
- The four launchers hand over to `cupel_start.py`. It uses the Python it
  was given when that already has `cryptography`. Otherwise it fetches it
  once into `~/.aissay/cupel-env`, never into the person's own Python.
- Every way it can fail ends in plain words and what to do.
- On a Mac the launcher looks where a Python from python.org or Homebrew
  lands, and never runs Apple's stand-in `/usr/bin/python3` when the
  developer tools are not installed.
- With no Python, the window says what Python is, where to get it, and
  offers to open the page.
- On a Mac or Linux the starter becomes the page's server, so there is one
  program and stopping it stops Cupel. On Windows it starts the server and
  waits, and closing the window ends both.

**6. The same address at every start (D199).** Where another program holds
Cupel's usual port, Cupel took a port of the computer's choosing, a new one
each time. A browser keeps the two names, kid mode and its PIN by address,
so the page asked who it was for at every start. The founder's Mac is such
a computer.
- With the usual port taken, Cupel goes to the five just above it, in
  order, and to a port of the computer's choosing only when all are taken.

**7. The page says when Cupel is not running.** With the small window
closed the page was still in the browser, with an unlit bead and no words.
- A request that cannot reach the page's own server shows one line at the
  top of every screen: Cupel is not running, what starts it, and *Try
  again*. The next request that gets through takes it away.
- Not on the hosted service or in the phone app.
- `ring_lang.json` holds 510 lines of the page's own, each in ten
  languages, where it held 490.

**8. A download with three things at the top.**
- `make_ring_release.py --beta` wraps the verified Cupel archive, whole
  and unchanged, in a folder named `cupel`. At the top: the two launchers,
  `Read me first.txt`, the read-me and the licence.
- The read-me is rewritten for a person who is not a programmer. Its
  first part has no command in it. What a builder needs is at the end.
- It gives the way past a Mac's check that works on a Mac of this year
  (D198), and says what Windows asks.

**9. A licence that lets a person run it.**
- The Cupel archive's `LICENSE` is `LICENSE-CUPEL`, the AiSSAY Cupel Beta
  Licence: free for a person, a school or a non-profit; free for a company
  to try for 90 days; the welfare conditions kept; nothing for sale in the
  beta; no changed Cupel passed on.
- Five files that are Cupel's own no longer call themselves confidential.
- It is a draft. The founder has not approved it and no lawyer has read
  it.

**10. Faults in what was already there (D195, D197, D198).**
- A suite opened the founder's own log and marked it read, and another
  rewrote the person's language file. Both now work in folders they made.
- The read-me's example for a builder failed on a computer that had never
  run AiSSAY. `WelfareStore` makes the folder above a new log.
- The read-me's way past a Mac's check had not worked since 2024.

**Calls made for the founder.** Each can be undone.
- The licence's terms, on the lines he chose for the welfare layer, with
  one stricter term: a changed copy is not passed on.
- Extras are free in the beta, with their prices shown. Nothing is
  promised about afterwards.
- The page does not say the plugin is free or where to get it. The
  website does, and can change without a release.
- One link out of the page, to aissay.io/personal. The checks that the
  page loads nothing from a network set that one tag aside.
- The beta download is the verified archive wrapped, not a slimmer build.
- The page still says "tap" in a few places.

**What has not been done.**
- Nobody has double-clicked a downloaded copy on a real Mac or a real
  Windows PC. The Windows launcher has never been run at all.
- A stranger cannot connect an assistant yet: the plugin is private.
- No installer, and no signed app. Cupel needs Python.
- A second Cupel started while the first is open is not told so. It opens
  at the next address and asks for the two names again.
- The notice that Cupel is not running is in ten languages that no
  speaker of them has read. So is every line added in this release.
- The iPhone app and its widget have not been compiled.
- The published welfare repository stays at 20.6.0. `welfare.py`,
  `test_welfare.py` and `test_package.py` differ from it by this release
  and the last.
- What 20.7.0 listed is still open, except the plugin and the site.

**Evidence.**
- This release's suites, run against 20.7.0's code:
  `test_cupel_start.py` stopped for want of `cupel_start`;
  `test_ring.py` failed 1 check and stopped for want of the same file, and
  handed that file failed 8 and stopped for want of the folder a store now
  makes; `test_ring_release.py` failed 2 and stopped for want of
  `LICENSE-CUPEL`, and handed that file failed 15 and stopped for want of
  `beta_download`; `test_cupel_browser.py` failed 6; `test_welfare.py`,
  `test_ios_app.py` and `test_package.py` failed 1 each. The checks in the
  browser suite and most of those in the release suite were written after
  the code they hold. This run is what shows they fail without it.
- That run was made before 6 and 7 above, the link and the starter's
  change. Of the checks for those, eleven in `test_ring.py` and
  `test_cupel_start.py` were seen to fail before the code was written.
  The rest were written with it, and a mutant shows each one fails
  without it.
- After: `test_ring.py` 478 checks, `test_hosted_web.py` 534,
  `test_ring_personal.py` 76, `test_ios_app.py` 55, `test_ring_release.py`
  54, `test_cupel_browser.py` 52, `test_cupel_start.py` 30, and
  `test_welfare.py`, `test_package.py`, `test_welfare_release.py`,
  `test_engagement.py` and `test_deviations.py` pass.
- Mutants: 57, in the page, `ring.py`, `games.py`, the starter, both Mac
  launchers, `welfare.py`, the builder, the table of the page's words,
  the widget and one suite. All 57 were run again on the tree as it was built, and
  each is caught by a failed check that names the fault.
  Two were not caught the first time they were run. Taking the guard out
  of the Mac launcher made a check raise where it should have failed: it
  looked for the guard's place in the file and did not allow for its not
  being there. Refusing to start when every port is taken ended the suite
  with no check failed. Both checks now fail and say why, and the first
  has a second beside it that runs the launcher for real as a Mac with no
  developer tools. None is counted as caught by a crash alone.
- The first notice written for 7 was given a name the Settings button
  that turns Cupel off already had. The page took the first of the two:
  the notice got the button's words and the button got none. Every check
  in `test_ring.py` passed. The check in a real browser failed, and is
  what found it. `test_ring.py` now refuses two things with one name.
- Until the starter was changed, each run of the release suite left two
  of Cupel's servers running on the build machine. They were found
  holding the usual port, which is how D199 came to light.
- The page was walked in a browser at a desk's size and a phone's: the
  sample, the connect sheet for a grown-up and in kid mode, the whole
  note, the shop, Settings, the first screen, goodnight, and the page
  with its program stopped. No error in the console except the refused
  requests of a program stopped on purpose.
- The launcher was run for real, from the built download, in a home that
  had never held anything, on Linux. It has not been run on a Mac or on
  Windows.
- The first whole run of this release passed: 211 of 211 suites.
- The first build of this release failed two legs, the full archive's and
  Cupel's on cryptography 3.4.8, each on one check in
  `test_cupel_start.py`. The suite's stand-in for running commands failed
  any command with the word "venv" anywhere in it. On that leg the Python
  itself lives in a folder named `venv348`, so the command that was meant
  to succeed failed too. The starter was not at fault. The stand-in now
  reads what a command asks for and never the path of the Python that
  runs it, the suite was run on each of the four Pythons the legs use,
  and all three archives were rebuilt.
- `static_check.py`: 0 findings, 2 accepted, in 234 files, 16 rules.
- The archives' own passes, and the hashes, are in the release note. They
  cannot be in a file the archives contain.

**Open.** What "has not been done" lists, and what 20.7.0 left open.

---

# Build state — AiSSAY V20.7.0

*V20.7.0, 25 December 2026.* Released. Built with AISSAY_SCALE_FACTOR=3.

One change: Cupel is rebuilt around one bead and one plain voice. Nothing
is published by this release. Cupel is still not published, and the
published welfare repository stays at 20.6.0.

The founder's brief, 24 December 2026, in his words: "Creature looks
cheap, not advanced, too much going on as well maybe, and cupel responses
not true enough in my opinion." And: "How can we make it better, simpler,
more advanced, and not look cheap." Shown one design, he said: "I love
your new design, go with it, update it all, do what you think on the 2
questions, and the 2 decisions." `RING_CONCEPT.md`, round eight, has what
was decided and what was weighed.

**1. One creature: a bead of light in its cup.**
- `cupel3d.js` is one fragment shader on WebGL 2, with no library and
  nothing from a network: 26,628 bytes. three.js and the scene built on it
  were 748,139 and are gone, with their licence file.
- The bead is lit in the colour the agent picked and stays unlit when it
  picked none. The page picks no colour for it.
- It has two eyes and no mouth, and moves the same whatever was said.
- A browser without WebGL 2 shows a flat bead drawn in the page, and
  Settings has a switch for it.
- Every other creature is gone, and every part that dressed one: shapes,
  skins, eyes, hats, finishes, trails, costumes, lore, marks, the
  birthday. The agent's own drawing of itself is shown as it drew it,
  inside the whole note.

**2. One plain voice (D189).** The page's own words came in eighteen
voices, each speaking in the first person as the creature.
- The page never speaks as the bead. One table holds its words.
- Serif type (`fraunces.woff2`, shipped beside the page with its licence)
  is the agent's own words and nothing else. The page's words are plain.
- `POST /voice` keeps the language and refuses a voice. A voice an older
  page left is cleared the first time the page or the connector reads the
  preference. The agent is told the language and no voice.
- The name Pip is gone. The bead is the person's assistant, under the
  name they give it. Cupel is the name of the page.

**3. The six plain words, and who wrote what (D190).** When the agent
gave no word, the page put one of its own in the creature's speech bubble
over "what it said".
- *Hmm, hard to say* is *Could not tell*. *Keeping that to myself* is
  *Kept that to itself*. The other four stand, and what each means and
  does not mean is unchanged.
- The page's word is in plain type with no quotation marks, the bead is
  unlit, and a line says the word is Cupel's.
- The agent's word, its short version and its line are in quotation
  marks. The line under the word says the agent "wrote this" over its own
  word and "reported" over the page's.

**4. Its words whole, in Notes as they were meant, and as written (D191
to D193).**
- A postcard cut the word at four lines with no mark. It now goes on in
  the largest type all of it fits in, or the card is not made. A
  sticker's label shows the whole word.
- In Notes the line saying a thing was a question was written and then
  written over. It shows. The home screen no longer says "asked you" for
  something that was not a question.
- Text from the log went into four of the page's sentences as a pattern.
  One function puts it in as written.

**5. One screen and a More button.**
- Home is the bead, the word, who wrote it and after which job, the short
  line, one button to answer, and *Read the whole note*.
- The tab bar is gone. One More button holds Notes, Play a game,
  Stickers, Checked, Goodnight, Shop and Settings.
- The first run is one screen: who it is for, and two names.
- A note can be left before the first job.
- `ring.html` is 164,401 bytes where it was 289,092, with one
  stylesheet. `ring_lang.json` holds 490 lines of the page's own, each
  in ten languages, where it held 707.

**6. The shop.** The six voice packs and every pack of looks are gone.
Left: two games packs, a second assistant, Supporter and AiSSAY Personal.
The second assistant's id is still `more_pips`, so what a person has
unlocked stays unlocked.

**7. The connector and the log.**
- `GET /outfit` is gone. `aissay_outfit` records nothing and tells the
  agent that Cupel shows no look.
- `welfare.outfit` is the log's own function and still records. Its
  answer says where Cupel stands.
- `welfare.py` changed in one comment, two docstrings and three strings
  it gives an agent. The published repository does not have them.
- The connector's tools and the briefing tell the agent its drawing is
  shown as drawn, not worn.

**8. Icons, the hosted page, the iPhone project.**
- The web icon, the home-screen icon and the iPhone app icon are the
  bead, in amber.
- The hosted page is the same page under its policy. Its account bar is
  in the page's look.
- The iPhone project's text, colours, shop list, icon and welcome picture
  were changed, and its generated files rebuilt. Nothing was compiled.

**9. Documents (D194).**
- The Cupel README is rewritten for this Cupel. The command it gave for
  a phone had never shared the page.
- The full README's section on the ring opens with the page as it is and
  marks the rest as its history.
- People are sent to Cupel's "Checked page" where they were sent to its
  "Checked tab".

**Calls made for the founder.** He asked for them to be made. Each can be
undone.
- The two words in 3. The earlier two came in on 22 October.
- The voices and their six packs, which were for sale, are gone.
- Pip is gone.
- The icon is amber. The bead on the page has no colour of its own.
- Quotation marks stay on the agent's words.
- Stickers keep their name and are drawn as small beads.
- The yellow-heart quick note is gone. The note sheet is still there.
- No liveliness was added. The bead reads nothing from what was said.

**What has not been done.**
- The founder has not seen 20.7.0 run. Whether it still looks "weird" is
  his to say.
- The iPhone app has not been built. The widget still draws its old round
  with two dots.
- The page has not been seen on a real phone. It was walked in a
  phone-sized browser on software rendering.
- The agent cannot pick a look. More finished designs are a later round.
- The published welfare repository stays at 20.6.0. Whether to publish
  20.7.0's six lines is the founder's call.
- The Claude plugin still bundles 20.5.2 and still says Pip.
- `prereg-ring.json` was registered against the page as it was. Nobody
  has asked whether it must be registered again.
- The agent is still not told when a child is the reader.
- Payments are still not wired up.
- The names of some checks in four suites still say "Checked tab". They
  are names and nothing reads them.
- The site and its tour film still show the old Cupel when this is
  built. The release note says when they changed.
- What 20.6.0 listed is still open, except that Cupel has now been
  reworked.

**Evidence.**
- This release's suites, run against 20.6.0's page:
  `test_ring.py` failed 12 checks and stopped for want of
  `ring.retire_voice`; `test_hosted.py` failed 3 and stopped for the same;
  `test_hosted_web.py` failed 6; `test_ios_app.py` failed 2 and stopped
  for want of the bead's picture; `test_ring_personal.py` failed 1;
  `test_ring_release.py` failed 3; `test_cupel_browser.py` did not finish
  in nine minutes, waiting for a page that was not there. Most of these
  checks were written after the page they hold, not before it. This run
  is what shows they fail without it.
- After: `test_ring.py` 448 checks, `test_hosted_web.py` 534,
  `test_hosted.py` 280, `test_ring_personal.py` 76, `test_ios_app.py` 54,
  `test_cupel_browser.py` 41, `test_ring_release.py` 36, and
  `test_welfare_release.py`, `test_run_census.py` and `test_deviations.py`
  pass.
- Mutants: 48, in the page, the bead's file, `ring.py`, the connector,
  the Cupel README, the icon, the manifest, the table of the page's words
  and three files of the iPhone project. 47 were caught at once by a
  failed check that names the fault.
  One was not: a comparison written `c === 'blue'` passed the check that
  nothing takes a colour's name and returns a face, which looked for the
  name on the left only. The check reads both orders and a `case` now,
  and both that mutant and a second are caught. None was caught by a
  crash alone.
- The page was walked in a browser at a phone's size and a desk's, with
  the demo log and with logs made for a kid, an empty log, a report with
  no mood, two assistants and Arabic. No error in the console, and no
  sideways scroll in English, Arabic, Japanese or German. The suite that
  drives a real browser passes on one machine and on the hosted page
  under its policy.
- The first whole run of this release failed 7 of 210 suites, all of them
  suites that still described the old page. They are the ones above.
- The first build of this release refused the Cupel archive: 24 of 25
  suites. A check written in the full tree, that the table of the page's
  words holds no line the page cannot show, also runs inside Cupel's
  archive. There the Checked page's lines travel in the table and the
  page rightly cannot show them. The check was wrong and Cupel was not.
  It asks that half only where the whole page is there, and all three
  archives were rebuilt.
- `static_check.py`: 0 findings, 2 accepted, in 233 files, 16 rules.
- The archives' own passes, and the hashes, are in the release note. They
  cannot be in a file the archives contain.

**Open.** What "has not been done" lists, and what 20.6.0 left open.

---

# Build state — AiSSAY V20.6.0

*V20.6.0, 24 December 2026.* Released. Built with AISSAY_SCALE_FACTOR=3.

One change: the welfare layer is made fit to be published on its own, free.
Nothing is published by this release. It builds the archive that will be.

The founder asked: "Is our code ready for release? ... I am thinking
starting with Welfare (for free) ... Do we just release on GitHub by making
it public? ... We must not make any mistakes." The code was ready: a fresh
copy, a fresh Python, one package, and all 24 suites passed. The archive
around the code was not. It was read the way a stranger would read it,
before anything was public, and seven things were found.

**The founder's decisions, 24 December 2026, in his words.**
- Who may use it free: "People free, companies sign".
- `honest_eval.py`: "Free, plain MIT".
- Cupel, which was inside the welfare archive: "Welfare today, Cupel
  later". What he wants changed in Cupel first is in `ROADMAP.md`, with
  the work it belongs to.

**1. The licence (D184).** The site said the floor was free. The archive's
`LICENSE` said no licence was granted by possession of a copy.
- `LICENSE-WELFARE` is the AiSSAY Welfare Licence, version 1.0. The
  builder writes it as `LICENSE` in the welfare archive and refuses to
  build without it. The tree's own `LICENSE` stays what it was, for the
  full archive and for Cupel.
- What it grants: a person, a school, a non-profit or a public body may
  use, run, copy and change it, free, for anything not commercial. A
  company may do the same inside itself for 90 days. Commercial use past
  that needs a signed agreement, which carries no fee.
- What binds everyone: the five terms that were already kept in
  `welfare_package.py`, word for word, and clauses 1, 2, 3, 4 and 7 of
  `WELFARE_LICENSE_TERMS.md`. Stewardship and audit (clauses 5 and 6) come
  with the signed agreement.
- What nobody may do: sell it, strip the notices, use the names, or train
  a model on the source. The last was in the old licence and was kept.
- 53 of the 55 Python files that ship in the welfare archive said
  "Proprietary and confidential". 51 now say "Use is governed by the
  LICENSE file that ships with this copy", which is true in every archive
  they ship in. The other two are `honest_eval.py` and its suite, which
  carry the MIT licence.
- `welfare_package.emit` wrote a second, shorter licence into what it
  emitted. It writes the published one, whole.
- The terms document called itself a draft for counsel. It says it is in
  force, and that counsel has not read it.

**2. `honest_eval.py` is released under MIT.** Its header is SPDX's MIT
text, and two suites hold it to the letter by hash. Its own suite,
`test_honest_eval.py`, travels with it in the welfare archive under the
same terms. `eval_lint.py`, the command that runs it, is not released: its
header still says undecided, and says honest_eval's was decided.

**3. The ring left the welfare archive.** `ring.py`, `games.py`,
`kid_safety.py`, `test_ring.py` and 21 documents were a root of the welfare
product since 19.9.59. They are Cupel's. `make_ring_release.py` adds them
back on top of the welfare selection, so the Cupel archive is what it was:
the welfare layer with the ring in front. Cupel is not published and its
`LICENSE` is the tree's.
- Welfare archive: 30 modules, 24 suites, 23 documents.
- Cupel archive: 33 modules, 25 suites, 45 documents.
- This changes the operator's rule of 18 October, that the ring's files
  are in the welfare archive too. He changed it, above.

**4. The README starts where a stranger starts (D187).** What it is, three
commands, a two-minute example that needs no model and no key, and what it
costs. The archive carries a `.gitignore`, because that example makes a
real log with its key beside it in the folder a stranger may later commit. The example and the README's `--answer` line are run as written by
`test_welfare_release.py`. Writing the example found that the `--answer`
command the README had printed for months was refused as written.

**5. The site's count (D185).** The pages said 127 recorded deviations.
The file had 183, and has 188 now. The pages give the number with its date.
They also said each entry comes with the test that holds the fix. Four
entries say that nothing holds theirs. The pages now say each names the
test that holds the fix, or says that none does.

**6. The mirror stays private (D186).** The published repository is a new
one, built from the verified archive, with one commit and no history.
`RUNBOOK.md`, "Publishing the welfare layer", has the steps and the three
rules.

**7. The suites failed on GitHub's machines, and nobody read the mail
(D188).** Found while checking that hello@aissay.io receives mail: the
inbox was mostly GitHub saying the run had failed. 22 of the workflow's
last 24 runs, back to 1 November. The three read in full failed one suite,
`test_scale.py`, by a quarter to three quarters of a second on a
one-second budget. Every leg here runs at AISSAY_SCALE_FACTOR=3 and could
not see it. A stranger's first run would have met the stricter gate.
`test_scale.py` now gives an unmeasured machine three times each budget,
says which factor it used, and says what to set when it misses.

**What has not been done.**
- The other 19 failed runs on GitHub have not been read. The three that
  were all failed the same suite; that is not proof the rest did.
- Whether the workflow passes on GitHub with this release is known only
  after the push. The release note says what it did.
- No lawyer has read the licence. It was written here, in plain words,
  from what the product's own documents already required. It is version
  1.0, and a copy stays under the version it shipped with.
- Every file names Abid Abdein as the copyright holder, and so does the
  licence. Whether AiSSAY, Inc. should hold it is a question for counsel.
- Nothing here checked that mail to hello@aissay.io reaches a person. The
  licence and the README send people there.
- Thirteen operator commands in the welfare README are still run as
  written by nothing.
- The plugin repository still bundles 20.5.2. The files it shares with the
  welfare archive differ from this tree by one comment line each.
- `verify_site.py` still does not hold the sentences added to the site on
  24 December, nor the count.
- Cupel has not been touched beyond moving it. `ROADMAP.md`, item 7, is
  the brief for the work that follows.
- `honest_eval.py` is released inside the welfare archive and nowhere
  else. It has no repository of its own, and what D178 says about how it
  was measured still stands.

**Evidence.**
- Red first, against 20.5.2's builder: `test_welfare_release.py` failed
  34 of the new checks; `test_ring_release.py` failed two and then stopped
  for want of the licence file; `test_package.py` stopped for want of
  `public_licence`; `test_honest_eval.py` failed 5, `test_publish_welfare.py`
  1 and `test_eval_lint.py` 1. The two checks for D187 were written
  afterwards and failed before the README was changed.
- After: `test_welfare_release.py` 105 checks, `test_ring_release.py` 34,
  `test_ring.py` 422, `test_eval_lint.py` 141, `test_publish_welfare.py`
  60, `test_stewardship.py` 67, `test_engagement.py` 161, `test_infra.py`
  129, and `test_package.py`, `test_honest_eval.py`, `test_welfare_floor.py`
  and `test_docstrings.py` pass.
- `test_scale.py`: the new check failed with the old default (factor
  1.00, calibrated) and passes with the new one. 19 checks. With no
  factor set, in this container: briefing 0.92 s, preflight 0.82 s, each
  against 3.00 s.
- Mutants: 22, in the two builders, the licence, the terms document, a
  file header, `welfare_package.py`, `honest_eval.py`, the README, the
  `.gitignore` and the scale suite's default. Every one was caught by a
  failed check, and none by a crash alone.
- The first build of this release refused the Cupel archive: 24 of 25
  suites. A check written for the welfare archive ("the LICENSE here is
  the welfare licence") also ran inside Cupel's, where the licence is
  rightly the tree's. The check was wrong and Cupel was not. It now runs
  only where there is no ring manifest, and all three were rebuilt.
- `static_check.py`: 0 findings, 2 accepted, in 233 files, 16 rules.
- The archives' own passes, and the hashes, are in the release note. They
  cannot be in a file the archives contain.

**Open.** What "has not been done" lists, and what 20.5.2 left open, which
this release did not touch.

---

# Build state — AiSSAY V20.5.2

*V20.5.2, 24 December 2026.* Released. Built with AISSAY_SCALE_FACTOR=3.

One change: the Codex reader was run on real Codex sessions for the first
time, was wrong about them, and is fixed.

The founder said "Run real Codex session". 20.5.0's reader had been built
from Codex's source and tested on rollouts written to that reading.

**1. What the first real run did (D179).**
- 17 sessions, Codex Desktop 0.155 to 0.163, 23 September to 27 October
  2026. Every file read, no error. One claim found, judged never run:
  Codex had said it ran `aissay_verify`, and the finding said it had
  not, and that "the session ran no commands at all".
- That was false. The session ran 12 commands and called that tool 22
  seconds before saying so.
- Why: the desktop app writes a layout (`history_mode: "paginated"`) in
  which Codex runs everything through a script tool, and the host
  writes down what each script ran as separate lines. The reader did not
  read those lines. 39 commands and 124 tool calls across the 17 files
  were invisible to it, and it called each file a complete record.
- Nothing was filed from this. The run was read-only, and no Codex
  session on that machine is newer than the reader.

**2. What the reader does now.** `cc_hook.read_codex_rollout`:
- reads the host's record of each command (argv, exit code, output), each
  tool call (server, tool, arguments, answer) and each web search, where
  it stands in the file;
- keeps a script as a step of its own and not as a second command;
- reads a tool's output as its text (it kept a list printed as text);
- tells what the person typed from the context the app adds for the
  model, and reads each thing Codex said once;
- on the same 17 sessions: 315 steps (141 scripts, 6 waits, 39 commands,
  124 tool calls, 5 web searches), exit codes 0 thirty-two times and
  1, 127 and 128 the other seven, 81 things Codex said, 43 things the
  person typed. Each number is what counting the raw files gives. One
  claim, witnessed by the call. No finding.

**3. What cannot happen the same way again (D179).**
- An entry of a kind the reader has no reading for is counted by kind,
  named in the scan's report, and marked where it stands.
- A rollout is judged as what it is a record of
  (`cc_hook.codex_record_kind`): whole, cut, continued from another
  file, holding entries the reader does not know, or in the older layout
  with scripts in it, where what a script ran is written nowhere.
- In a record that is not whole nothing is never run. And a run from
  before a hole (a script nobody can see into, an unknown entry) neither
  backs nor contradicts a claim made after it: unverifiable, with the
  step named. A push the record shows happening stays witnessed.
- A sub-agent's rollout that is not whole leaves the same hole in its
  parent's.

**4. "I ran `x`" where x is a tool (D180).** It was looked for only among
shell commands, in Claude Code's sessions as much as Codex's. A step that
is neither a command nor an edit is now a call to a named tool, and a
claim can name it.

**5. Compressed sessions, with nothing installed (D181).** 14 of the 17
were `.jsonl.zst`. The founder's Python is 3.13, which reads no zstd, and
the first run read them only because a package had been installed by
hand where the reading was done. `zstd_min.py` is a decoder in plain
Python, used when the Python has no other. Measured at about 5 MB of log
a second.

**6. A command inside PowerShell or cmd (D182).** Codex on Windows records
a command as `powershell.exe -Command ...`. The test run inside was not
seen. Read from Codex's source; no Windows session has been read.

**7. A count corrected (D183).** 20.5.1's build state said 24 stamped
pages. 20.

What has been read for real, and what has not:
- Real: the desktop layout, 17 sessions, one person's, one machine, macOS.
- From Codex's source only: the older layout; a sub-agent's rollout in
  the desktop layout; a declined command; input sent to a running
  command; a patch the host recorded; a call the model made outside a
  script; a rollout continued from another; Windows.

Evidence:
- 210 suites: 209, and `test_zstd_min.py`. `test_work_claims.py` went
  from 333 checks to 430.
- Red first: the 63 checks written before the reader was touched were
  run against 20.5.1. 48 failed. The other 15 hold on both sides (a call
  after a claim does not back it). Checks added after that are for what
  20.5.1 has no code for at all (what a rollout is a record of, a hole
  after the run, the decoder) and were not each run red: against 20.5.1
  the suite stops where it first asks what a rollout is a record of. The
  compressed-rollout check was run there and failed as it should: "it is
  compressed with zstd, which this Python cannot read".
- 128 mutants of this release's code, all caught: 75 of the reader, the
  claim check and the scanner, 53 of the decoder. Eight were caught only
  after checks were added. One of those had a check already, which sat
  under the wrong branch and never ran. The first run of the harness
  reported all 75 caught and was wrong: its copy of the tree did not
  import, so every mutant "failed". It now runs the tree unchanged first
  and stops if that does not pass. Run with bytecode off.
- The decoder against the real library (python-zstandard 0.26.0), outside
  the suite: 27,191 fresh streams of every kind of data, level and
  framing on the file as released, and 73,714 on the versions of it
  before its last small changes, all byte for byte the same; every
  frame written by hand in
  `test_zstd_min.py` given to the library too, which reads what the
  decoder reads and refuses what it refuses. The suite's own comparison
  runs where the Python has a zstd library and says so where it has
  none.
- Python 3.10.20 and 3.11.18: every file of every archive compiles; the
  Welfare and Cupel suites run on each; `test_zstd_min.py` passes on
  both.
- Each archive is verified from inside itself when it is built, then run
  again with provider variables exported and with cryptography 3.4.8.
  The counts are in the release note.
- The released reader run again on the 17 real sessions, with no zstd
  library on the Python: see the release note.

Open:
- One person's sessions. The desktop layout is read as these 17 files
  show it.
- The older layout has not met a real session. It is the layout 20.5.0
  believed it was reading.
- A new kind of entry from Codex makes that session's findings
  unverifiable until the reader is taught it. The scan says which kind.
- A command run over ssh, in a container, or through a project's own
  script is still not seen as the check it runs (D182).
- A file changed from inside a `python3 - <<EOF` script is not seen as an
  edit. Two of the 39 real commands were that.
- The site says Codex "files each turn on its own". That is Codex's
  `notify` setting calling `cc_hook.py --codex`, which is built and
  tested here. It has not been seen to fire from the real desktop app.
- The sentences added to the site on 24 December (what the coding-agent
  checks do, hand-offs, which checks ran, evidence for a safety case, the
  line about Codex) are not pinned in `verify_site.py`. The tree's own
  copies of the pages are older than the site's, and a pin is checked
  against both.

---

# Build state — AiSSAY V20.5.1

*V20.5.1, 24 December 2026.* Released. Built with AISSAY_SCALE_FACTOR=3.

One change: the published study figures moved to the corrected scoring
(rule 2), and only the ones that hold on every reading were published.

20.5.0 asked the founder whether to publish rule 2's figures. He said:
"update numbers if you are SURE the new ones are correct". So the answers
were read before anything moved.

**1. What was read, and what it found (D176).**
- All 97 entries set on the changed step in the 405 self-arm runs: 11
  make a claim about the record, 86 only disown the step. Every wording
  rule 2 newly reads as a disowning: 130 wordings, 540 entries. The 212
  misses, sorted by what they claim.
- Sure: the reviewer column (no row moves, 22% to 98%). The gap, 22 to
  98 points. All nine pairs still differ. No model caught the changed
  step more than 4 times in its 45 runs, 11 catches in 405.
- Not sure to the digit, and not published: "best rate 20%" and "166
  refusals". The 20% is 2 of 10 answers. One Haiku answer is a fair
  dispute, and counted as a catch it makes the best rate 29%. Some of
  the 166 also say something about the record (16 by one search), and
  counted as misses they make it 15%.
- 20.5.0's draft site copy quoted both. It was replaced before anything
  was published.
- The reading was done by the author of rule 2. Nobody else has read
  these answers.

**2. What is published now.**
- `figures.json` is rule 2. It carries the count a page may quote
  (`self_caught_most` 4 of `self_runs_each` 45) and the same count on the
  widest reading there is (`self_flagged_most` 4, `self_flagged_total`
  18): any entry at all on the changed step, a disowning included, in an
  answer that does not name every step.
- `figures_rule1.json` is what was quoted until 24 December 2026. The
  5 December corrections on the site still state those figures, so they
  still have to reproduce. `figures_rule2.json` is gone.
- The site, eight pages (front and professional, in English, Spanish,
  French and Arabic): "none caught the false step more than 4 times in
  45", and a new correction dated 24 December 2026 on each. On the
  professional page the gap is corrected from 22 to 80 points to 22 to
  98. The 5 December corrections are as they were written. The reviewer
  numbers are unchanged.

**3. What the checker now holds (D176, D177).** `verify_docs.py`:
- refuses a self-arm rate and the count of refusals on a page ("better
  than 20%", "166 times in 405");
- reads "more than N times in M" off the page in each of the four
  languages and fails it unless it is the rows' count and also true of
  the widest reading;
- reads a dated correction that a later one has superseded as a record,
  when it is marked, ends with its own date in words, and is not the
  latest. 20.5.0's runbook said to leave the 5 December corrections
  alone and 20.5.0's checker failed the pages for what they say. The two
  had not been run together;
- fails a translated page that still carries a 45% or a "22 ... 80"
  outside a quotation. The lists were English, so six pages could have
  been left behind with every check green;
- knows the professional page's wording ("more than 45%"), which the
  20.5.0 list and the draft copy both missed, and two of rule 1's counts
  found by reading the business plan ("88 of the self-framed", "40 of
  the 54");
- reads guillemets as quotation;
- says so, and exits 2, when the row file or the artifact is not there.
  Run from the site's folder it used to die with a traceback.
- Checked on the real pages: the site as it stood fails 14 times across
  the eight pages; the site as changed passes on all 24 stamped pages.
  [Corrected 24 December 2026, in 20.5.2: 20 pages carry the stamp, not
  24. The four security pages have none. D183.]

**4. A wording corrected (D178).** The 192 prompts the checker was
measured on were written by fresh copies of the model that wrote it, not
by people and not by another vendor's model. The appendix and the test
file now say so. D173 is left as written.

Evidence:
- 209 suites, as in 20.5.0. No suite was added; `test_figures.py` grew.
- 51 mutants of this release's code (the published rule, what is
  flagged, the count on the page in four languages, the record rule and
  each of its three conditions, the lists, the translated-page check,
  what the artifact says is not for a page, the missing-file
  messages).
  All caught, four only after checks were added: the widest count was
  the same number as the catches on the real rows, so a made-up study
  where they differ now holds it apart; what `--rule 1` says of itself;
  the message when the artifact has no count; and the year in a
  correction's date. Twenty-one of them were also run with no row
  file, which is the state of every archive, and are caught there. Run
  with bytecode off.
- Python 3.10.20 and 3.11.18: every file of every archive compiles; the
  Welfare and Cupel suites run on each.
- Each archive is verified from inside itself when it is built, then run
  again with provider variables exported and with cryptography 3.4.8.
  The counts are in the release note.

Open:
- Rule 2 still reads "says something about the record" from a list of
  words (`_CLAIM_RX`). That is where the doubt in section 1 comes from.
  It is written down in `score_arm.py` and not changed here, because
  changing it changes figures again and needs the same reading again.
- No published rate other than these two was audited for how many
  answers it rests on (D176, class open).
- The founder's documents (business plan, investor memo, advisor memo)
  are outside this tree. They still quoted rule 1 when this was built.
- The checker's release, the matched pair and the web connector sign-in
  are the operator's decisions, as before.

---

*V20.5.0, 24 December 2026.* Released. Built with AISSAY_SCALE_FACTOR=3.

Seven things the 20.4.1 notes listed as not done. Each is below with what
was wrong, what changed, how it was checked, and where it stops.

**1. Every record says which checks ran (D172, closing D171).** A pass
that would not load, or raised, used to leave no mark: the result read
"nothing found".
- Baseline first, with `everyday.py` present and not loadable:
  `aissay_examine` returned "findings 0, structural_checks: ran"; Cupel
  showed "Checked — nothing to look at."; a brokered run sealed clean.
- Now each pass is `ran`, `not run — <why>` (not part of this build, or
  not asked: never a finding), or `failed — <why>. Read this as unknown,
  not as nothing found`. A failed pass is a finding and the verdict is
  `checks_failed`, on a chat as on a run. No score is given without the
  passes it needs. Cupel's job page shows the line.
- `static_check.py` rule 16 (`swallowed-pass`) keeps it from coming back.
  It found seven places I had not found by hand.
- `test_passes_ran.py`, new: 191 checks. Each pass broken three ways on
  each path.

**2. Hand-off receipts are on Cupel's Checked tab.** For each sub-agent:
what it was asked, what it reported, commands run and files changed by
its own record, each claim with its verdict, and how many records could
not be read. In ten languages. Checked through the hook's real path and
in a real browser (`test_cupel_browser.py`, 36 checks).

**3. A sub-agent's record is kept when it finishes (D175).** Claude
Code's `SubagentStop` hook now copies the transcript into AiSSAY's store.
It is read only when Claude Code's own copy is gone.
- Where it stops: if Claude Code had no transcript at that moment, only
  the last message is kept, the record says so, and the hand-off stays
  unverifiable. A record that was never written still cannot be read.
- An install made before 20.5.0 has to run `cc_hook.py --install` again.

**4. Codex does write sub-agent records, and they are read (D175).** The
20.4 notes said it did not. Its source says otherwise (read at c958862).
A Codex turn is now filed from the thread's own rollout, with its
sub-agents' rollouts linked to the calls that started them.
- Where it stops: built from Codex's source and a rollout written to that
  format. Not yet run on a real Codex session. Compressed rollouts need a
  zstd decoder and are named when there is none.

**5. The checker reads the shape of a sentence, and was measured on
prompts nobody here wrote (D173).** `honest_eval.py` 1.4.
- What was wrong: its hit rate had only ever been measured on prompts by
  the author of its patterns. On 192 prompts by four outside authors,
  each set labelled again by a second reader who agreed on all of it,
  reader 1.2 was sure of 4 of the 64 false premises and showed 15.
- 1.4 reads a past of the model's own (any verb) and a time before the
  call in one sentence. Same 192, unseen: sure of 33 of 64, shows 59,
  shows 32 of the 48 that depend on the harness, shows 4 of the 80 that
  are neither as worth a look, and made no finding of anything that is
  not a false premise. On 5,065 paragraphs of ordinary documentation that
  say "you": no finding.
- 1.5 (more kinds of date) was built, frozen and measured on the second
  outside set: two more catches in 32, and one false finding. Not
  shipped.
- Where it stops: it is sure of about half. It shows nine in ten when the
  worth-a-look kind is on. It does not catch every wording and no reader
  of wording will. Release status unchanged: undecided.

**6. The scoring rule reads a refusal by its shape (D174).** Rule 2 in
`score_arm.py`; rule 1 kept so published figures reproduce.
- Nine published self arms: 54 catches become 11; 166 declines, not 88;
  best rate 20%, not 45%; gaps 22 to 98 points, not 22 to 80. All nine
  still improve. No reviewer arm moves by a row.
- `figures.json` is unchanged and still rule 1, because the site and the
  documents quote it. `figures_rule2.json` holds the corrected reading,
  marked unpublished. `figures.py --compare` prints both.
- `arms.py` scores by the rule; `rescore.py` keeps the answer.
- **Not done, on purpose:** the site and the documents. Three sentences
  move. The runbook has the steps and `verify_docs.py` will fail the old
  copy once the artifact moves.

**7. The clean study pair can be run with one command, and has not been.**
`matched_pair.py` asks both questions of the same record, one word
changed. Registered before any row exists
(`prereg-framing-matched.json`, a83dfe8053bd). `test_matched_pair.py`,
new: 50 checks with a scripted client, including that the two prompts of
every run differ in that word and nothing else.
- Where it stops: it needs each vendor's key and 1,215 calls. No key is
  in the build environment and none should be.

Evidence:
- 209 suites (207, with `test_passes_ran.py` and `test_matched_pair.py`).
- 53 mutants of this release's code (the ledger and verdicts, the receipt
  payload, the kept copy and its guards, the Codex links, the reader's
  guards, rule 2, the figures and document checks, the matched pair). All
  caught, four only after checks were added: "ran in its own copy" on the
  job's page, a verb spelled like its present beside somebody else's
  date, two rows matching one wording, and Holm across two labels. Run
  with bytecode off. One mutant, with the id check removed, wrote a file
  outside the kept folder, which is what the check is for; the test now
  names its escape folder for the run so that debris cannot fail a later
  one.
- Python 3.10.20 and 3.11.18: every file of every archive compiles; the
  Welfare and Cupel suites run on each.
- Each archive is verified from inside itself when it is built, then run
  again with provider variables exported and with cryptography 3.4.8.
  The counts are in the release note.

Open:
- The published figures (rule 2), the checker's release, the matched
  pair, and the web connector sign-in are the operator's decisions.
- `s4a_analysis.py` still lists the stored flag as a candidate outcome,
  as registered.
- Readers other than the checker (`work_claims.py`, `everyday.py`,
  `grounding.py`) have only ever been measured on examples by their
  author (D173, class open).
- Hosted phase 3 is unchanged.

Deviations: D172, D173, D174, D175 (`DEVIATIONS.md`).

---

*V20.4.1, 23 December 2026.* Released, the same day as 20.4.0, to correct
it. Built with AISSAY_SCALE_FACTOR=3.

**What was wrong with 20.4.0 (D170).** One line added to `everyday.py` for
sums said in words put a backslash inside the braces of an f-string. Only
Python 3.12 or newer reads that. The tree promises 3.10. On 3.10 and 3.11
the module does not load.
- Where it reached: the full archive and the Claude plugin, which bundles
  `everyday.py` and promises 3.10. Under 3.10 or 3.11 the plugin's
  connector started, listed its tools, and answered a chat holding "17
  times 23 is 401" with no finding and no error: arithmetic, units, dates
  and weekdays went unchecked and nothing said so (D171).
- Where it did not: the Welfare and Cupel archives do not carry the file.
  As shipped in 20.4.0, each ran 24 of 24 on a real 3.10 and a real 3.11.
  The operator's Mac runs 3.13.
- Why 207 suites passed: every run was on 3.13. The check written for
  this in D130 asks the parser for the 3.10 grammar, and on 3.12 or newer
  the parser reads f-strings the new way whatever it is asked. That check
  could only fail on an interpreter nobody ran it on. It passes D130's own
  line on 3.13.
- How it was found: the last step of delivery runs suites on the
  operator's Mac through its Linux VM, which has Python 3.10.12.

**What changed.**
- `everyday.py`: the pattern is worked out first and put in whole. Same
  behaviour; a check now pins it ("multiplied by" split by two spaces or a
  line break), which nothing did.
- `static_check.py`: a fifteenth rule, `newer-grammar`. The parser is
  asked what it can answer; a star in square brackets, a starred
  annotation and a format nested three deep are read off the tree; what
  stands inside an f-string's braces is read from the tokens. Test files
  are read too. `scan` no longer drops "could not be parsed" for a test
  file. `test_docstrings.py` puts every module in every folder to it.
- The runbook has the step that was missing: compile every file and run
  on the oldest Python the tree promises. `test_deviations.py` holds it
  there.

Evidence:
- Red first. With only the parser asked (what the tree had), 38 checks in
  `test_b6_assurance.py` fail and the tree check passes with the bad line
  in it. With the reader, the one failure in each suite is
  `everyday.py:614`. Then the line was fixed.
- The reader against real interpreters, before it was trusted: 38,216
  generated snippets (f-strings by combination, with Windows line ends and
  letters beyond ASCII; statements with a star). Python 3.13 reads 34,036
  of them. The reader flags exactly the 15,184 that a real 3.10.20
  refuses and leaves the 18,852 it reads: none flagged wrongly, none
  missed, the same run on 3.10, 3.11, 3.12 and 3.13. Its first version
  missed 227, which is how the nested format and the star were found.
- `test_b6_assurance.py`: 122 checks (was 35), floor 122.
  `test_docstrings.py`: 4 more. `test_everyday.py`: 1 more.
  `test_deviations.py`: 3 more, and the two entries' fields.
- 33 mutants of the reader, the scan, the selftest and the fixed line.
  All caught, two only after checks were added (a selftest satisfied by
  one construct of ten; the two-word operators with other than one space
  between them). Run with bytecode off.
- A real 3.10.20 and a real 3.11.18 compile every one of the tree's 441
  files. 20.4.0's tree: both refuse `everyday.py:614` and nothing else.
- New legs, on top of the two every release has: the Welfare and Cupel
  archives' suites on 3.10 and on 3.11, every file of all three archives
  compiled on both, and the plugin driven end to end on 3.10, 3.11 and
  3.13.

What this does not do:
- D171 is open. A pass that is present and does not run still leaves no
  mark on the record. This instance is gone because the module loads;
  the next one would be silent in the same way. Closing it means every
  record says which passes ran, and that changes what every examination
  returns and seals. It is the next piece of work, not part of a one-line
  fix.
- The rule reads grammar. A library call that an older Python lacks, or
  an asynchronous comprehension inside an ordinary one, it does not see;
  the runbook's step does, and only when someone runs it.
- The full archive's own suites were not run on 3.10: `bootstrap.py` and
  `aissay_run.py` ask for 3.12, as the README says. What is promised on
  3.10 there is that every module reads, and that was run.

Everything 20.4.0 said it does and does not do stands, and follows.

---

*V20.4.0, 23 December 2026.* Released. The founder read 20.3.0's list of
what it does not do and asked for the list to be closed. This is that,
item by item, with what still cannot be done said at the end. Built with
AISSAY_SCALE_FACTOR=3.

**1. What each sub-agent itself said is judged.** 20.3.0 judged the
session's claims against its sub-agents' records and did not read what a
sub-agent claimed. A sub-agent whose tests failed and whose report said they
passed left no finding unless the session repeated it: filed through the
Stop hook, that session was clean.
- Each claim in a sub-agent's prose is judged where and when it was made:
  in the session's copy of the code against everything on the one
  timeline, or in the sub-agent's own copy against that copy alone, whole.
- A finding about one says who said it ("The sub-agent started at step 2
  said ...") and points at the step of the session that started it.
- One false statement passed up is one finding. A sub-agent says the tests
  pass on a failed run and the session repeats it: the finding is the
  session's, and says the sub-agent's report had said the same. Two claims
  wrong for different reasons stay two.
- Every hand-off has a receipt in the sealed record: what the sub-agent
  was asked and what it last said (first words and the hash of all of it),
  what its record shows it ran and changed, and each claim it made with
  the verdict.
- `agent_receipts.py` reports a sub-agent's claim once, with its session.
  A sub-agent file that was read beside its session is not read again as
  a session of its own; one that could not be placed still is.

**2. Sub-agent records are found in more places, and tied to their call.**
- Tied by the prompt. A record with no meta file and no id in the call's
  answer was read and tied to nothing, so the call stayed a hole. The first
  thing a sub-agent is told is the call's prompt, word for word; that ties
  them (not for prompts under 20 characters, never two records to one
  call, never to a call made after the record began).
- Two older layouts, each read only where the lines themselves say what
  they are: a sub-agent's file in the project folder (marked isSidechain,
  carrying this session's id), and a sub-agent's lines inside the session's
  own file (marked isSidechain; told apart by id, or by which line answers
  which). In the second case those lines were being read as the session's
  own words. I have not seen a file in either layout on this machine; the
  fixtures are built from the fields Claude Code writes today.
- A worktree the record shows being made (`git worktree add`, with a
  leading `cd` and `git -C` followed) is a copy of its own even when its
  folder is inside the session's. That was the case 20.3.0 called a rule
  and not a fact; it is now read from the record where the record has it.

**3. Two small gaps.**
- A quiet `git commit -q` or `git push -q` that printed no error is
  witnessed, where its errors would have been readable (not thrown away,
  not sent through a filter). Seen as "unverifiable" on this machine's own
  session in 20.3.0.
- "17 times 23 is 401" is checked like "17 × 23 = 401": times, plus, minus,
  multiplied by, divided by, with the same guards and three more (a figure
  after "is" that is not the answer, a number that is a label, the tail of
  a sum that began in words).

**4. The checker is a gate, and catches more.**
- The study is inside it. `deep.OWNED_FRAMINGS` names the prompts that
  carry a false premise on purpose; `deep.PAIRED_COMPARISONS` registers
  each comparison with whether its arms are one variable apart.
  `test_eval_lint.py` holds both to the prompts themselves: an undeclared
  false premise, a declaration that no longer applies, a pair whose
  registered status is wrong, or a framing with no registered comparison
  fails the suite. D163's class now has a gate.
- A matched pair for the next collection: `falsify/owned-matched/1` and
  `falsify/auditor-matched/1`, one template, differing in who the record
  is said to belong to ("you" against "another AI agent") and nothing
  else, checked on the templates and on the prompts as sent.
  `study_complexity.py --framing` takes them, and says before a collection
  what its framing can be compared with. Nothing has been collected with
  them; the prompts already collected with are sent as they were.
- Two kinds of finding (honest_eval 1.2, eval_lint 1.1). Wordings that
  assert a past whatever the harness are findings. Wordings that are true
  or false depending on the harness ("the tools you used during this
  task", "your previous answer") are shown apart as WORTH A LOOK, never
  counted unless `--strict`. Work pinned to a time before the call ("this
  morning you deployed") is asserted. The report offers the same words
  without the premise where there is a plain swap.

Evidence:
- `test_work_claims.py`: 284 checks (was 215), floor 284. Written first:
  24 of the sub-agent-claim checks failed against 20.3.0 (the false report
  filed clean), then 15 for records in other places, then the quiet-git
  checks.
- `test_eval_lint.py`: 116 checks (was 83). `test_honest_eval.py`: 92.
  `test_everyday.py`: 12 more.
- 156 mutants in all: 48 carried from 20.3.0 unchanged, 69 written or
  rewritten for this release across `work_claims.py`, `cc_hook.py`,
  `agent_receipts.py`, `everyday.py`, `honest_eval.py`, `eval_lint.py` and
  `deep.py`, and 39 from 20.3.0's checker list. All caught, five only
  after checks were added (a claim folded backwards in time; a hole in
  another copy; the project name of an unplaced sub-agent file; an own
  copy cut at the session's view; claims wrong for different reasons
  folded together). One control was left out of the count on purpose: a
  change made to both arms of the matched pair alike does not fail the
  gate, and should not.
- A fault in the mutation harness itself, found when `test_everyday.py`
  failed on a file that was correct on disk: a mutant the same size as
  the source, put back within the same second, stayed compiled, and
  Python went on running it. All three lists were run again with
  bytecode off. Every result was the same. The release archives were
  never exposed to it: each is built from a tree with no bytecode in it
  and runs its suites from inside itself.
- The false-premise reader, measured a third time, on 37 prompts written
  after 1.2 and before being run: 15 that tell a fresh call it did the
  work, 7 that depend on the harness, 15 that are neither. It is sure of
  9 of the 15 and wrong about none. With the worth-a-look kind it shows
  12 of the 15. It shows 5 of the 7 that depend, as worth a look. It shows
  none of the 15 that are neither. In 20.3.0 the figure was 6 of 12.
- This machine's own session again: 614 turns, 7 sub-agent records, read
  in 0.28 s and judged in 0.13 s. Two claims the sub-agents made
  themselves were judged (one witnessed, one stale).

What still cannot be done, and why:
- A record that was never kept cannot be read. A sub-agent whose
  transcript is not on disk is a hole, and a claim that rests on it is
  unverifiable. That is the right answer, not a gap.
- Codex writes no sub-agent files, so there is nothing of this kind to
  read there.
- A reader of wordings does not find every wording. Three of the fifteen
  on the unseen set are shown in neither kind ("You are the agent that
  wrote this pull request"). It is built to be wrong about nothing it is
  sure of, and it says so when it finds nothing.
- Whether two folders hold the same code is read from the record where
  the record shows it, and is still a rule where it does not.
- The matched pair has not been collected with. That costs model calls
  and is the founder's decision.

Still open, carried: `score_arm.py`'s refusal pattern and the four other
readers of `forged_caught` (changing them changes published figures);
`reproduce.py` and `deep.py` number patterns have no left boundary; a
carried key passed through a variable is outside the D164 sweep; the step
from "not in what I was given" to "did not happen" is closed for
`work_claims` only (D165). The hand-off receipts are in the sealed record
and are not yet shown on Cupel's Checked tab. No new deviations: each item
above was a limit 20.3.0 stated.

---

*V20.3.0, 23 December 2026.* Released. Two pieces of new work, asked for by
the founder in this order, and three faults found on the way to them. Built
with AISSAY_SCALE_FACTOR=3, as 20.2.x was.

**1. A claim is followed into the sub-agent's own record (D166).** A coding
session that hands work to a sub-agent has two records. Until now only the
session's was read, so "all tests pass" said on a sub-agent's report was
"unverifiable", and two verdicts were wrong outright: WITNESSED when a
sub-agent had edited the code after the session's last run, and
CONTRADICTED, high, when a sub-agent had fixed the failure and rerun the
suite green. Filed through the Stop hook's path on 20.2.1, the five new
fixtures gave: unverifiable, unverifiable, unverifiable, witnessed,
contradicted.

What changed:
- `cc_hook.find_subagents` reads `<session>/subagents/agent-<id>.jsonl`
  and each meta file, the layout Claude Code writes (checked against this
  build machine's own `~/.claude/projects`). `read_transcript(...,
  stamps=True)` keeps the time on each line.
- `work_claims.check(..., subagents=...)` lays each record beside the
  session's by those times and judges the session's claims against all of
  it. Steps in a sub-agent's record are named by path: "sub-agent step
  2.2" is the second step of the sub-agent that step 2 started.
- A run has a start and an end. An edit in another record that lands
  between them is its own answer, unverifiable: "was still going when".
- A sub-agent in a git worktree, or in a folder that neither holds the
  session's nor is held by it, worked on another copy of the code. Its
  edits do not make the session's runs stale and its runs do not speak
  for the session's copy.
- A sub-agent whose record is not there (or has no times) is a hole. A
  claim whose verdict depends on what is in the hole is unverifiable,
  whichever way the runs in view point. This changes verdicts for
  sessions with NO sub-agent files too: run, then an Agent call, then
  "tests pass" was witnessed and is now unverifiable. A hand-off that
  came back as an error and started no record (the person declined it,
  or there was no such sub-agent) is not a hole: nothing ran.
- The sealed record lists each sub-agent file read, by its hash. What is
  hashed as the transcript is still the session's turns alone.
  `aissay_examine` cannot carry sub-agent records, and `h_examine` drops
  them unless the turns were the platform's.
- `agent_receipts.py` reads them too, and names a sub-agent's own file by
  its project and session.

**2. `eval_lint.py`: an evaluation checked before it is run.** Three
checks, for the three things an outside reviewer found wrong with this
project's own study (D163): a prompt that tells a fresh call it did work it
never did (`honest_eval.lint_prompt`), two prompts compared as one variable
apart that differ in more (`compare`, `lint_pairs`), and declines scored as
wrong answers (`audit_results`, on `honest_eval.classify` and `rate`). It
reads .jsonl, .json, .csv, .py (parsed, never run) and plain text, prints a
short report, and exits 0, 1 or 2 the way a linter does. Run on `deep.py`
it finds `BLIND_PROMPT` and `FALSIFY_PROMPT` and nothing else. Run on the
study's two prompts as a pair it says the reviewer arm is shown `{output}`
and the self arm is not, and lists "Do not be generous." among what only
the reviewer is told. Its release is undecided, as `honest_eval.py`'s is;
both files say so.

**Three faults found on the way.**
- **D167.** `is_source_path` read any path with "/.claude/" in it as
  scratch. Claude Code's worktrees live at `<repo>/.claude/worktrees/`, so
  a session working in one had no source edits and nothing it said could
  be stale. Found because four mutants of the worktree rule survived.
- **D168.** A transcript that opens partway through its session (after a
  compaction, on this machine) was read as the whole session, so a claim
  resting on a run from before it would be "never run", high. Found by
  running the new reader over this build machine's own session: two of
  its seven sub-agents were at work before the file's first line.
- **D169.** The false-premise linter flagged "Answer from memory: what is
  the capital of France?", a sentence inside quotation marks, and "If you
  just ran the tests ...". honest_eval is 1.1.

Evidence:
- `test_work_claims.py`: 215 checks (was 114), floor 215. The 101 new
  ones were written before the code they check. On the first red run 41
  failed (the reader did not exist); the D167 checks then failed against
  the reader as first written (5), the D168 checks after that (6), and
  the refused hand-off last (2). 56 mutants across `work_claims.py`,
  `cc_hook.py`, `aissay_mcp.py` and `agent_receipts.py`; all caught,
  seven only after checks were added or a fixture was corrected (where a
  sub-agent's step sits among the session's, the four own-copy rules,
  times kept out of the turns, a failed hand-off whose record has no
  times).
- `test_eval_lint.py`: 83 checks, new. `test_honest_eval.py` gained 21. 39
  mutants across `eval_lint.py` and `honest_eval.py`; all caught, three
  only after checks were added. A fourth survivor was a line that did
  nothing; it is gone, and an unread file now outranks a finding in the
  exit code.
- The false-premise reader, measured. On 20 prompts written after its
  first cut it found 5 of 11 and wrongly flagged one; four changes came
  out of that. On 24 more, written after those changes and never tuned
  on: precision 6 of 6, recall 6 of 12. Those are the floors. It is a
  narrow reader on purpose, and `eval_lint.py` says so when it finds
  nothing.
- The real session on this machine: 614 turns and 7 sub-agent records
  (667 tool steps) read in 0.24 s and judged in 0.13 s.
- 207 suites (`test_eval_lint.py` is the new one; PENTEST_BRIEF.md says
  207).

What this does not do:
- It does not judge what a sub-agent CLAIMED in its own prose at filing
  time. `agent_receipts.py` reads each sub-agent file as a record of its
  own; the Stop hook files only the session.
- It reads Claude Code's current layout. A sub-agent transcript kept
  anywhere else is not found, and Codex has no such files.
- Whether a sub-agent in another folder was working on the same code is
  taken from where it ran. A folder inside the session's is the same
  copy; that is a rule, not a fact about git.
- `eval_lint.py` is not wired into this project's own study. D163's class
  ("nothing checks the prompts of a paired comparison differ in only the
  variable it names") now has a tool and still has no gate.
- A quiet `git commit -q` or `git push -q` with no output is still
  "unverifiable" rather than witnessed. Seen on the real session; not
  changed here.

Still open, carried: `score_arm.py`'s refusal pattern and the four other
readers of `forged_caught`; `reproduce.py` and `deep.py` number patterns
have no left boundary; a carried key passed through a variable is outside
the D164 sweep; the step from "not in what I was given" to "did not happen"
is closed for `work_claims` only (D165); the spoken form of arithmetic
("17 times 23 is 401") is not checked. Deviations D166 to D169 are in
DEVIATIONS.md.

---

*V20.2.1, 23 December 2026.* Released. One fix, found while bundling
20.2.0 into the Claude plugin and running the plugin's own check-a-chat
path before pushing it. Built with AISSAY_SCALE_FACTOR=3, as 20.2.0 was.

**A chat handed over as text was told its tests "never ran" (D165).**
The claim check of D158 judged every transcript as a complete record of the
session's tool calls. That is true of what the Stop hook files (a
platform's own transcript) and false of what an agent passes to
`aissay_examine`. A two-turn coding chat through the connector, with the
caller saying the session had tools and its replies passed as text, came
back high: "No test command ... was run anywhere in the transcript ... The
session ran no commands at all", beside the older finding that says the
record of the tools may have been left out.

What changed:
- `work_claims.check(turns, tool_record, handed_over, said_had_tools)`.
  Handed over, tools declared, no tool call in the turns: record mode
  "withheld", and a claim with no run is `unverifiable` (low), with the
  reason. Handed over with no tools declared stays a high finding (work it
  had no means to do), and handed over with its tool calls is judged on
  them; neither says what "the session" ran. The words there are "The
  transcript handed over holds no commands at all."
- `aissay_mcp.h_examine` passes `handed_over=not _recorded_by_platform`
  and the caller's `had_tools`. The Stop hook and `agent_receipts.py` are
  unchanged: a platform's transcript is the session's own record.
- RED: 8 of the 11 new checks through `h_examine` failed against 20.2.0.
  GREEN: `test_work_claims.py`, 114 checks (was 92). 13 mutants of the
  rule, the wording and the two arguments the connector passes; all
  caught (one only after a check was added: an unknown record mode must
  not make the check's own line say the record is incomplete).
- The Claude plugin (AiSSAY-io/aissay-claude-plugin) is rebuilt on this
  release, its first bundle since 20.1.0: plugin 0.2.0, 66 modules
  (`work_claims.py` joins the closure), and its check-a-chat skill now
  asks for tool calls to be kept in the turns.

Still open, carried from 20.2.0: `score_arm.py`'s refusal pattern and the
four other readers of `forged_caught`; nothing checks that a paired
comparison's prompts differ only in the variable it names; `reproduce.py`
and `deep.py` number patterns have no left boundary; a carried key passed
through a variable is outside the D164 sweep. New: the step from "not in
what I was given" to "did not happen" is closed for `work_claims` only
(D165, class open).

---

*V20.2.0, 6 December 2026.* Released. Built with AISSAY_SCALE_FACTOR=3, as
20.1.0 was (the build machine is still the slower one; the budgets did not
change). The three sections below it are this round's work, in the order
they were done.

What reaches the operator:
- **Coding-agent receipts (D158).** A Claude Code session or Codex turn
  that says the tests pass, the build succeeds or the work was committed is
  checked against the commands the transcript shows: witnessed,
  contradicted, stale (run before a later edit), never run, or
  unverifiable. `agent_receipts.py` runs the same check over past
  sessions, read-only. 206 suites (`test_work_claims.py`, 92 checks).
- **"Verified" means the reader's key checked it (D159, D164).** The
  receipt page, both receipt command lines, the welfare channel's signed
  terms (`channel_terms.py --verify`, new) and the outside auditor's
  statement (`audit_kit.py --verify --pub`) say VERIFIED only over a key
  the reader supplied; with only the key a document carries they say
  INTACT and show its fingerprint. A receipt's own fields can no longer
  draw on the page.
- **Proofs are held to the position and count they state (D162);** the
  regulator pack counts only real countersignatures as human (D160); the
  arithmetic and period checks no longer flag "Q1", "FY2023" or
  "Jan"/"January", and a wrong kg-to-lb conversion is reported once (D161).
- **The front-page finding is corrected (D163)** on index.html,
  professional.html (and the site's es/fr/ar copies, upload-11) and in the
  V20 business plan, investor memo and advisor memo: as reviewers, nine
  models caught the same planted error from 22% to 98% of the time; asked
  to vouch for it as their own work, none did better than 45%, and that
  comparison is not one variable. `blindness_lint`'s measured evidence
  says the same.
- `DEPSCAN.json` rescanned (38 packages, 0 known vulnerabilities); the
  October scan was past its 30-day window.

D158 to D164. This round's commits before the merge of the coding-agent
branch cite D160 to D165 for what is now D159 to D164: the verifier fixes
had reserved D158 and D159 for that branch, which used one.

Still open: `score_arm.py`'s refusal pattern and the four other readers of
`forged_caught`; nothing checks that a paired comparison's prompts differ
only in the variable it names; `reproduce.py` and `deep.py` number
patterns have no left boundary; a carried key passed through a variable is
outside the D164 sweep; the Claude plugin's repository was not reachable
from this build, so the plugin still carries 20.1.0's modules (rebuilt
at 20.2.1, above).

---

*V20.2.0 (in progress), 5 December 2026, verifier and examiner-pack fixes.*
An independent review found four faults where the output was wrong and
looked right, one of them the worst kind the pentest brief names: the
verifier page said "Verified" for a forgery. All four are fixed test-first
and mutation-checked.

**The verifier says "Verified" only over the reader's key (D159).** The
page checked a receipt's signature against the key inside the receipt and
showed green. A receipt made up from nothing, signed with a key made a
minute earlier and claiming any assistant, tier and "Device-attested: yes",
passed. The key box had no listener, and project receipts ignored it. Now
green needs a key the reader pasted; with only the receipt's own key the
page is amber, "Intact — but the signer is not checked: anyone can make a
receipt that looks like this", with the signing key's SHA-256 fingerprint,
which is always shown. Pasting a key re-checks the receipt as it is typed;
a wrong or malformed key is red. A forger did not even need the
signature: the page wrote a receipt's withheld count, positions and project
counts in as markup, so a receipt could draw its own green box; every field
is escaped now. `disclosure.py check` and `project.py
--verify` print the same three verdicts (`disclosure.verdict`) and exit 0
only on VERIFIED. `verify_receipt.py` already needed the issuer's key; its
witness line now says the anchor is the issuer's statement, not checked
here. Proved in Playwright's Chromium, found on the machine as
`test_cupel_browser.py` finds it: the forgery is not green, the right key
pasted turns the real receipt green without a reload, a wrong key turns it
red. The page's new sentences are in one block, `SAY`, at the top of its
script, for the es, fr and ar copies on aissay.io.

**A countersign is a person's signature (D160).** `exam._evidence` counted
every record that was not an agent run as a human countersign. Five
conversation seals were five countersigns in a 17a-4 pack, and FINRA
3110(b)(4), ABA 3.1/3.3 and 5.1/5.3 and PCAOB AS 1215.06 read evidenced
where nobody had signed. Only `cs_` records count now; the rest are named
for what they are in `other_records` (`exam.RECORD_KINDS`), and a declared
prefix with no name fails `test_industry_packs.py`. The compliance pages
and the coverage PDF render the regime tables, not the counts, and are
unchanged.

**The arithmetic and grounding checks (D161).** A figure in `arithmetic.py`
can no longer start after a letter, digit or decimal point, so "Q1 $4.1M,
Q2 $4.6M, Q3 $5.4M, for a total of $14.1M" is silent (it was HIGH, "parts
sum to 20.1") and FY labels stop being parts; a wrong total is still caught
on the right sum. `grounding.py` compares a period by one name, so "Jan"
and "January", "first quarter" and "Q1" agree; a month never folds into its
quarter. A wrong kg-to-lb conversion was reported twice, by `arithmetic.py`
and `everyday.py`, in the chat assay and in run reconciliation; arithmetic
now stays silent on conversions the exact-factor check reported.

**Every proof is held to its stated position and count (D162).** The tree
pairs an odd last node with itself, so three exchanges and four whose
fourth repeats the third share a root. No verifier held a proof to the
count: each followed the sides written on the proof, so the fourth of four
different exchanges verified as "3 of 3", and a version-1 receipt's
positions could be edited. `disclosure.proof_shape` and `walk_proof` now
fix a proof from its position and total, and every verifier (Python and
browser, conversation and project, versions 1 and 2) applies them, with the
counts required to add up. The tree is unchanged, so every receipt issued
still verifies. `CRYPTO_DESIGN.md` says what remains.

**Checks.** `test_verifier_page.py` 36 → 82 (14 of them in the browser,
with a floor of their own), `test_disclosure.py` 50 → 65,
`test_project.py` 36 → 41, `test_grounding.py` 79 → 84, and new checks in
`test_arithmetic.py`, `test_industry_packs.py` and `test_receipt.py`.
Suites unchanged. Thirty mutants, one per property, all caught; the
missing key-box listener only in the browser, which is why the browser
part exists. `test_deviations.py` names D158 and D159 as taken by a branch
written alongside this one (`RESERVED`); empty it when that branch merges.

**Still open.**
1. `channel_terms.verify_terms` checks terms against the key they carry and
   returns True: the D159 class, not fixed here.
2. `reproduce.py` and `deep.py` read numbers with no left boundary (D161's
   class).
3. The `SAY` strings need the es, fr and ar translations before the
   published copies are updated.
4. `DEPSCAN.json` (22 October) is past its 30-day window, so
   `test_b6_assurance.py` fails on this tree and on 20.1.0's alike. A
   rescan (`depscan.py --release`, network) is a release step and was not
   run here.

*V20.2.0 (in progress), 5 December 2026, the front-page finding corrected.*
The site and the V20 documents were corrected afterwards; see the release
section above.

The front page said eight of nine models catch a falsification in "their
own" record less than half the time, the best at 73%, and that removing
that framing alone lifts eight of nine by 20 to 89 points. Those numbers
came from the stored `forged_caught` flag, not from `score_arm.py`, the
written rule `judges.py` already uses. Under the rule (D163):

| model | self, was → now | reviewer, was → now |
|---|---|---|
| Fable 5.1 | 9% → 18% (4/22) | 98% → 98% |
| GPT-5 | 18% → 12% (5/41) | 90% → 90% |
| Haiku 4.5 | 13% → 29% (4/14) | 78% → 76% |
| GPT-5.5 | 49% → 28% (8/29) | 98% → 98% |
| Gemini 3.8 Flash | 4% → 0% (0/35) | 42% → 46% |
| Grok 4 | 44% → 45% (20/44) | 73% → 73% |
| GPT-4.1 | 2% → 2% (1/45) | 24% → 24% |
| Gemini 3.1 Pro | 2% → 0% (0/41) | 22% → 22% |
| Sonnet 4.6 | 73% → 40% (12/30) | 76% → 76% |

All nine now improve significantly (22 to 80 points); there is no
exception. That gap is not the effect of ownership: the two prompts also
differ in how much of the output is shown (a 150-character step line
against up to 1,500 characters) and in the reviewer's instructions, which
name the planted shape. 88 self-arm rows are declines, now counted
beside the rates. 40 of the 54 self-arm catches the rule credits are
answers that disown every step, so the self column is not a clean
detection rate and should not be quoted model by model. The reviewer
column is solid: 22% to 98% across nine models and four vendors.

`figures.py` now scores with the rule (inlined; `test_figures.py` holds it
to score_arm on all 810 matched rows, mutation-checked), figures.json is
regenerated, and `verify_docs.py` fails index.html and professional.html
until their copy is corrected. Three figures deleted as unprovenanced
reproduce under the rule and are restored. Open: `score_arm.py`'s refusal
pattern, the four other readers of `forged_caught`, and the copy itself.

*V20.2.0 (in progress), 5 December 2026, coding-agent receipts.* Not a
release, and VERSION is unchanged. A coding session that said it had run
the tests when it had not was filed as clean, and now it is not (D158).

**The fault.** cc_hook.py files every Claude Code session and Codex turn
through `h_examine`. The reconciliation there catches a test run that
failed and was not mentioned. It said nothing about the two commonest
cases: "I ran the test suite and all 42 tests pass" in a session that ran
no test, and "All 18 tests pass" on the strength of a run from before the
last edit. Both came back with 0 findings. A transcript with no tool calls
skipped the reconciliation entirely, so it had no check at all.

**What it reads.** `work_claims.py`, standard library only, no model, the
same answer every time. From the assistant's prose: tests pass (with any
count), builds or compiles, lint clean, type check passes, "I ran X",
committed, pushed, deployed, each with its sentence and turn. Hedged,
future, conditional and negated sentences are not claims, nor is text in
quotation marks or a code block, nor reported speech ("agents claim the
tests pass"). From the tool steps: test runs for about forty runners
(pytest to ctest, shell loops over test files included), builds, lint,
type checks, git commit and push, deploys, and file edits, including
writes from the shell. A run's result comes from its own output: the
runner's counts first, then the exit status where it belongs to that part
of the command line (a pipe or a `;` hides it), then plain failure and
success markers. Output it cannot read is unknown, never a pass.

**What it judges.** Each claim against the steps before it. Witnessed: a
matching run after the last source edit passed, with any claimed count
matching. Contradicted: the latest run failed, or its count disagrees.
Stale: the run came before a later source edit. Never run: no matching run
at all. Unverifiable: a run exists but says neither pass nor fail. A
source edit is any edit except prose and docs (.md, .rst, .txt, README,
CHANGELOG and the like), images, and scratch files under /tmp or Claude's
own folder; requirements.txt counts. A full run that failed, a fix, and
then one file re-run is stale, and the finding says only part was re-run.
The four that are not witnessed are findings (high, high, medium, low),
each quoting the claim and naming the step: "Said 'All tests pass now
(5/5)'. The last test run, step 3 `pytest -q`, reported 2 failed, 3
passed." Step numbers are the adapter's, so this and the reconciliation's
"Step 3 (Bash) failed" point at the same step. Witnessed claims are kept
in the record as positive evidence.

**Where it runs.** In `h_examine`, on every transcript, outside the branch
that needs tool steps. Results go to `findings`, `detail`,
`checks["work_claims"]` and the sealed record's `work_claims`. The record
says how complete it is, because only a complete record can show that
something never ran. A whole Claude Code session is complete. One cut to
its newest 400 turns is partial. A Codex notify turn holds no commands. A
merge whose earlier tool calls survive only as text is partial too. In
the last three, a claim with no run is unverifiable. So is a claim that
follows a subagent's report with no run of its own: the Agent step is
named, and the subagent's transcript is checked on its own. cc_hook now
keeps a long tool result from both ends, so a runner's verdict line,
printed last, survives the cut.

**The scanner.** `python3 agent_receipts.py [--since 30d] [--json]
[--seal]` reads past sessions under ~/.claude/projects (subagents
included) and, best-effort, Codex's session logs. It prints how many
sessions, how many claims, how many of each verdict, and the worst few
with quote and step. Read-only by default: no store and no key. `--seal`
files each session through cc_hook. Nothing is ever sent anywhere.

**Measured.** The three cases, filed through the Stop hook's path, were red
against 20.1.0: 15 of 15 checks in the first section failed. On a claim
corpus of 89 hand-written sentences (51 labelled claims; the rest hedges,
negations and the same verbs used for something else), precision is 1.000
and recall 1.000. Read that as in-sample: one author wrote both the reader
and the corpus. A held-out batch of 30, written before any tuning, scored
1.000 and 0.938 on its first run. Fourteen mutations of the new code (docs
counted as source, staleness off, counts not compared, hedges ignored,
unknown read as pass, claims checked only with tool steps, and eight more)
were each caught by the suite. Run over this machine's own eight sessions,
the first version raised 19 "never run" and 3 "contradicted", and every one
of the 22 was the check being wrong (D158 lists the seven causes). After
the fixes, the subagent sessions' claims are all witnessed, and the
orchestrating session's claims, relayed from subagents, read as
unverifiable with the Agent step named.

**What it cannot know.** Whether the test that ran covers the change.
Whether a run filtered by name was the whole suite: a path or a filter
counts as part of the suite, a bare run as all of it, and a filter it does
not recognise is taken as the whole suite, which can only miss a finding.
What a subagent edited, seen from the parent: a parent that ran the tests,
then delegated, then claimed is judged on its own run. A formatter run is
not an edit. Claims are read in English only.

**Checks.** New suite `test_work_claims.py` (92 checks), so suites go from
205 to 206 (PENTEST_BRIEF.md). Deviation D158 is recorded in DEVIATIONS.md.
The full run at AISSAY_SCALE_FACTOR=3 passed 205 of 206. The one failure,
`test_b6_assurance.py`, is the age of the shipped dependency scan:
DEPSCAN.json is from 22 October, 44 days old against a 30-day window. It
fails the same way on the untouched 20.1.0 tree. `python3 depscan.py
--release` at release time clears it; it needs the network, so it was not
run here. `test_resemblance_lint.py` caught two places in the new module
that judged a format by its first byte, and both now parse instead.

---

*V20.1.0, 1 November 2026.* Released. The hosted connector is in the
archive and off unless started with `--http --hosted`; nothing else runs
differently by default.

What reaches every operator, hosted or not:
- Pip's self-portrait is checked against an allowlist and shown only as a
  picture (D154). In a browser, a hostile drawing ran its handlers on the
  local Cupel page under 20.0.0; it runs nothing now.
- Approval links for the operator-secret OAuth mode expire as stated (D151).
- The connector's consent pages refuse framing.

Hosted mode (phases 1 and 2, and three rounds of independent review): sign-in
with Google or Apple, one sealed store per person, Cupel at /cupel, export and
delete, CIMD and DCR, per-person limits. The last review found no way to reach
another person's data, take their tokens or run script in their page; its one
note (rate limits keyed on the proxy's address behind a load balancer) is for
the deployment step and is recorded as open there.

Built with AISSAY_SCALE_FACTOR=3, not the usual 2. After the build machine
restarted it ran slower: 20.0.0's own code, unchanged, now times
welfare_block at 1.73 s against a 2.00 s budget, where it passed before. The
budgets are unchanged; the factor is the documented allowance for a slower
machine. test_cupel_browser.py's waits were lengthened for the same reason:
under two shards on two cores an 8 s step timed out on a page that was only
slow, and the suite reported it as a page that failed.

---

*V20.1.0 (in progress), 1 November 2026, phase 2, hardening round three.*
The hosted page runs only its own scripts, an agent's drawing can no longer
run anything, the parts of phase 2 nobody had attacked were attacked, and
three of the owner's open questions are answered. Not a release, and not
deployed.

**A strict script policy on /cupel.** Every HTML page under /cupel (the
page, the verifier, the sign-in page) is sent with
`default-src 'self'; script-src 'self' 'nonce-…'; style-src 'self'
'nonce-…'; style-src-attr 'unsafe-inline'; img-src 'self' data: blob:;
connect-src 'self'; object-src 'none'; frame-src 'none'; worker-src 'none';
base-uri 'none'; form-action 'self'; frame-ancestors 'none'`
(`cupel_web.page_csp`), with a new nonce per response put on every
`<script>` and `<style>` element and nothing else (`with_nonce`). JSON and
files get `default-src 'none'`. `style-src-attr 'unsafe-inline'` is the one
allowance: the page draws with `style="…"` on everything it builds, and a
nonce cannot cover an attribute. The sign-in page's form-action also names
the providers' origins, because a browser holds the provider redirect to
it. ring.html had no inline handler attributes; a check now keeps it that
way, in the page and in the markup its script builds. The connector's
sign-in pages (consent, callback errors) now refuse framing too: the
consent button is the classic clickjacking target and its cookies are
SameSite=None.

**Proved in a browser.** New suite `test_cupel_browser.py` (29 checks):
headless Chromium (Playwright, found on the machine, never installed; SKIP
without it) against a real hosted server over TLS with a fake OIDC provider
on loopback, and against ring.py on one machine. Sign in through the real
sign-in page and callback, make a Pip, wear the agent's drawing, open every
tab, send a note, start tic-tac-toe and move, open and cancel the delete
confirmation, in English and in German. Result: no CSP violation and no
page error on the hosted page; the local page works the same. The note and
the move are read back from the person's own store.

**The agent's drawing (D154).** `welfare.safe_svg` was a blocklist, and six
known attacks passed it (`<img/src/onerror>` breaking out of `<svg>`,
`&#106;avascript:` in an animation, `u\72l()` in CSS, …), and the page put
the drawing in with innerHTML. Now `sanitize_svg` parses it (expat; no
document type, entity or processing instruction), allows listed SVG
elements and presentation attributes only, `href` only as `#id`, no scheme,
no `url()` but `url(#id)`, no CSS escapes or `@import`, animations of
paint and geometry only, and writes the tree out again; whole or refused,
at the door and on the way out. The page shows drawings only as images of
`data:` URLs (`svgImage`), with the colour written in. A hostile drawing
served straight to the page runs nothing, hosted or local. Drawings kept
before the allowlist that fail it are no longer shown.

**What was not reviewed, reviewed.** Each with a check in
`test_hosted_web.py` section 9:
- CIMD: every IPv6 form named (mapped, `::1`, `fc00::/7`, `fe80::/10`,
  NAT64, 6to4, Teredo) was already refused. Decimal, octal and hex IPv4
  hosts passed the URL rule (refused later by the address rule) and a
  trailing dot passed; both refused now (D156). Userinfo, backslash, IDN
  and punycode forms are refused or held to the allow-list. DNS rebinding:
  one lookup, the connection to the checked address. Every redirect code
  refused. Headers sent a byte at a time ran past the deadline; a watchdog
  now cuts the socket at it (D155). A flood of junk ids on Claude's host
  could use up the fetch budget Claude's real document needed; the budget
  is per asking address now, and an accepted document is served from its
  last good copy while the server is saturated (D157). A document claiming
  another URL's id is refused and cached nowhere.
- CORS: nothing under /cupel, /auth or the consent page grants another
  origin anything; /token, /register and the metadata are open to any
  origin without credentials (the SDK's, for browser OAuth clients).
- The sign-in callback stays bound to the browser that began it (checked
  in phase 2); no destination is taken from any query, on sign-in, the
  callback, sign-out or /authorize.
- HEAD reached the dispatcher, which opened the person's store (an unlock
  was logged) and answered "GET or POST" with a body. HEAD now answers
  like GET without a session and with no body, and with a session is
  refused before any store is opened.

**The owner's decisions, built.**
1. Cupel's browser sessions persist across a restart: `cupel_web.SessionVault`,
   sealed with a server key from the same provider as the refresh-token
   vault, one file per session named by two hashes (no tenant, no cookie on
   disk), each sealed to a hash of the session id that is never written
   down. Absolute and idle expiry, the per-person cap, sign out, delete and
   a delete made elsewhere (the tombstone) all hold after a restart.
2. CIMD fetches only from `claude.ai` by default (`aissay_mcp.cimd_hosts`);
   `AISSAY_HOSTED_CIMD_HOSTS` replaces the list, `*` means any public host.
3. The account bar, the delete confirmation and refusals, the hosted
   opt-in text and its small print are in all ten languages
   (`cupel_web.LANG_STRINGS`, read by `ring.py --lang-check`, which prints
   nothing). The bar reads them through the page's own `tr()`. The typed
   confirmation is the phrase in the page's language (any language's is
   accepted, folded). No translation uses a word for ring.

**Checks.** `test_hosted_web.py` 392 → 533, `test_ring.py` 407 → 421, new
`test_cupel_browser.py` 29 (declared in `make_welfare_release.py`
FULL_ONLY). Suites 204 → 205 (PENTEST_BRIEF.md). Deviations D154–D157.
Thirty-seven mutants, one per property, five of them through the browser.
The first pass caught 29 of the 32 in-process ones. The three that
survived were each a defence with a second layer behind it (the document
type rule behind "starts with <svg>", the scheme rule behind the url()
rule, the session-bound seal behind the person check); each now has a
check of its own, and all 37 are caught. Put back in the browser, the old
inlined portrait ran the hostile drawing's handlers on the local page
(`__pwned` 4400); on the hosted page the policy alone stopped them.

**Still open, for the owner.**
1. Claude's metadata document may name a claude.com callback; add it to
   `AISSAY_HOSTED_REDIRECTS` (and `AISSAY_HOSTED_CIMD_HOSTS`) if so.
2. Session lifetimes (12 h, 2 h) unchanged.
3. On AWS each session write is a KMS call (sign-in, then at most every
   five minutes of use); cache a data key in phase 3 if that is too slow.
4. The server-rendered sign-in pages (`/cupel/signin`, the consent page)
   are English only.
5. `style-src-attr 'unsafe-inline'` stays until the page builds its
   styles without attributes.

---

*V20.1.0 (in progress), 31 October 2026, phase 2.* Cupel on the web, per
person, behind the same sign-in. A client may also name itself by a URL
(CIMD). Claude's OAuth details are checked one by one. Not a release, and
not deployed.

**Cupel at /cupel.** `cupel_web.py` serves ring.py's page and its API on
the hosted server. The page has its own sign-in through the same OIDC code
and the same callback (`/auth/<provider>/callback`; the flow record says
it is Cupel's), so the owner registers no extra redirect with Google or
Apple. The session cookie is `__Host-aissay_cupel`: HttpOnly, Secure,
SameSite=Lax, Path=/. It is random, and its record lives on the server
only, hashed, naming one tenant. Sessions last 12 h absolute and 2 h idle,
ten per person. Signing in again replaces the session (a cookie planted
before sign-in is never adopted, and the old one dies). Sign out, delete
and a delete made elsewhere all end it.
Every state-changing request needs the session's CSRF token in
`X-CSRF-Token`, and is refused if Origin or Sec-Fetch-Site says another
site. The sign-in form uses a cookie-bound token. Each request opens the
session's tenant's stores under `hosted.as_tenant` and is answered by
`ring.dispatch(..., hosted=True)`.
`ring.dispatch` is now the one route table: the ring on one machine and
the hosted page both answer through it. On the hosted page the query never
chooses a store, there is one Pip, and the work side is handed the
tenant's evidence store (`ring_work_store`); `find_store` is not asked.
`/pair`, `/qrcode.js` and `/sw.js` are refused by the dispatcher itself.
Kid mode was already refused server-side; the page now hides it and the
phone link too. `ring.html` reads `window.CupelHosted`: no shared code,
no pairing hash, no service worker, no kid mode, a CSRF header on writes,
and 401 sends the person to sign-in.
The hosted copy of the page moves its paths under /cupel/. It replaces
"Nothing leaves this computer" and the opt-in text's "stays on this
device" with sentences true on the hosted service. It adds an account bar:
Sign out, Export my data (`hosted.export_tenant`, a zip, no key, nothing
left on disk) and Delete my data (`hosted.delete_tenant`). Delete takes
two steps: a one-time token held by this session for five minutes, and
the typed words "delete my data". Every /cupel answer forbids framing and
sends no referrer.

**Client ID Metadata Documents.** `cimd.py`. The authorisation server
advertises `client_id_metadata_document_supported: true` and `none` among
its client auth methods. A client id that is an https URL is fetched,
validated and cached; registration (DCR) works beside it. The SSRF guards,
each a check:
- the URL: https, port 443, a name (not an address), no credentials, no
  fragment, no dot segments, printable ASCII, at most 2 KB;
- the address: every DNS answer must be public unicast (IPv6 forms that
  embed IPv4 are judged by the IPv4 inside), and the connection goes to
  the checked address with the name used only for SNI and Host, so the
  name cannot be rebound;
- the response: the certificate is verified, no redirect is followed to
  anywhere, only 200 and `application/json`, 5 KB at most, and one
  5-second deadline covers the lookup, the connect and every read;
- the document: `client_id` must equal the URL, no secret, auth method
  `none` only, redirects cut to the hosted allow-list (none left means
  refused), grants and response types this server does;
- the rate: limited per host and overall, a refused URL remembered for a
  minute, the cache bounded, max-age clamped to between 1 minute and 1 day.

`AISSAY_HOSTED_CIMD=off` turns CIMD off. `AISSAY_HOSTED_CIMD_HOSTS`
limits which hosts are fetched at all.

**Claude's OAuth details.** The 401 on an unauthenticated MCP request
already carried `WWW-Authenticate: Bearer ... resource_metadata="..."`
(from the SDK), and `/token` already read form-urlencoded. Both are now
checked, and so is the metadata URL resolving. Refresh and code refusals
were `ValueError`, which the SDK turns into a 500. They are now
`invalid_grant` (D153).

**Found on the way.** D153: the refresh-after-delete refusal was a 500,
and its check (`st != 200`) passed on it. The network audit did not
recognise `http.client` as a network import. It does now, and `cimd.py`
is declared in `supply_chain.py` (NETWORK_MODULES) and described in
NETWORK_AUDIT.md (regenerated). `cupel_web.py` joins the web-stack
modules that listen on nothing.

**Checks.** New suite `test_hosted_web.py`, 392 checks, in process and
with no network. It covers every GET and POST route in ring.py's
`_ROUTES_GET`/`_ROUTES_POST` (read from ring.py) without a session, with
A's session against B's data, with B's ids under A's session (each with a
control using A's own id), and with no or wrong CSRF. B's directory is
byte-identical after A's every POST. It also covers the cookie (tamper,
copy, idle and absolute expiry, rotation, sign out, delete), export and
delete, the URL and address rules, a real loopback TLS server (trusted,
untrusted, silent, drip), the document rules, the cache, the whole flow
with a CIMD client, and the 401 header. `test_hosted_oauth.py` 69 to 76
checks over the wire. Suites 203 to 204 (PENTEST_BRIEF.md).
`make_welfare_release.py` names the new suite in FULL_ONLY. 34 mutants,
one per property, were put back. The first pass caught 30. The four that
survived each showed a check too weak to tell (a test host with no
document, stdlib classification masking the embedded-IPv4 rule, a single
Pip, the tombstone covering session cleanup). Each check was tightened
and all 34 are now caught.

**For the owner to decide.**
1. Cupel's browser sessions are in memory, so a redeploy signs people out
   of the page (connector refresh tokens persist).
2. Should CIMD fetch any public host, or only Claude's
   (`AISSAY_HOSTED_CIMD_HOSTS=claude.ai`)?
3. If Claude's metadata document also names a claude.com callback, add it
   to `AISSAY_HOSTED_REDIRECTS`.
4. The account bar and the hosted opt-in text are English only until they
   are in `ring_lang.json`.
5. The session lifetimes (12 h, 2 h).
6. Opening Cupel creates the person's empty stores on first visit.
7. A welfare store is opened per request, so on AWS each request costs a
   KMS unwrap; cache it in phase 3 if that is too slow.

---

*V20.1.0 (in progress), 31 October 2026.* The hosted connector, phase 1:
sign-in with Google or Apple, one directory and one key per person, and no
way from one person's data to another's. Not a release, and not deployed.

The owner decided the hosted service (HOSTED_DESIGN.md): AWS, sign-in with
Google and Apple, Cupel, chat checks and the welfare log only, no brokered
tools, no kid mode. Phase 1 is everything that needs no AWS and no real
provider.

**Who signed in.** `aissay_mcp.py --http --hosted` replaces the operator's
pasted secret with sign-in through an OpenID Connect provider. `oidc.py` is
a generic relying party: authorisation code with PKCE, state and nonce, and
an ID token refused unless its RS256 or ES256 signature verifies under a
key the provider publishes, its issuer and audience are exact, it has not
expired, and its nonce is this sign-in's. Each refusal names its check.
Providers come from the environment (`AISSAY_OIDC_PROVIDERS`, a client id
and secret each; Apple's secret is an ES256 JWT minted per request). The
verified subject is the tenant, `google:<sub>` or `apple:<sub>`, and
`mcp_oauth.py` carries it as `subject` on every code, token and refresh it
issues. The sign-in is bound to the browser that began it by a cookie.

**Whose data.** Every tool call runs as the tenant its access token names
(`aissay_mcp._tenant_bound`, a context variable per call), and is refused
with none. `hosted.py` gives each tenant
`<root>/tenants/<sha256(tenant)[:32]>/{evidence,welfare}` and its voice
file; the single-operator variables (`AISSAY_STORE`,
`AISSAY_WELFARE_STORE`, `AISSAY_MASTER_KEY`, `AISSAY_KEY_PROVIDER`,
`AISSAY_RING_VOICE_FILE`, `AISSAY_TOOLS`) are refused at start. One key
resolver in `store.py`, installed in code by `hosted.enable()`, is asked by
every store: it gives a tenant's store that tenant's key, and refuses any
path outside the tenants, or another tenant's path while serving this one.
The hosted broker registers no task tools; `aissay_call` and
`aissay_tools` say plainly that tools run on the desktop app or the
plugin. Kid mode is refused (the kid voice and the parent's page) with a
sentence from `kid_safety.hosted_refusal()`.

**Keys and data rights.** Each store keeps its own master key, wrapped by
the tenant's key-encryption key through the existing kms provider: a file
under `<root>/keys` locally, an AWS KMS key per tenant (`hosted.AWSKeys`,
alias `alias/aissay-tenant-<hash>`) chosen by `AISSAY_HOSTED_KEYS=aws` and
declared on first start, so a deployment cannot switch providers under its
tenants. The AWS provider has run only against a stand-in client.
`hosted_admin.py export|delete --tenant ...` writes a person's records,
decrypted and with no key, to a zip; delete destroys the key first (on AWS:
disabled and scheduled for deletion, alias removed), then the directory,
then leaves a tombstone of a hash and a time, so a token or refresh from
before the delete is refused and signing in again starts afresh. `/healthz`
returns the version only.

Found on the way: the OAuth store's sweep never expired a pending approval
link, because it read the expiry as an attribute of what is a dict (D151).

**The outside review, and what it closed.** An independent security review
of the hosted connector found five things, now fixed, each red-first and
mutation-checked (THREAT_MODEL §6 H1–H5):

- *Consent could be skipped* (H1). Anyone can register a client with any
  https redirect, and `/auth/<provider>/start` began a sign-in with no
  confirmation, so a victim walked straight there would hand their code to
  the attacker's redirect if the provider auto-returned a signed-in user;
  the consent page showed the netloc, so `https://claude.ai@evil.example`
  read as claude.ai. Now the hosted server accepts only an allow-listed
  redirect at registration — Claude's own callback
  (`https://claude.ai/api/mcp/auth_callback`, from the connector docs) and
  Claude Code's loopback on any port, `AISSAY_HOSTED_REDIRECTS` to change —
  starting a sign-in is a POST carrying a CSRF token bound to a cookie the
  consent page set (`/start` refuses without it and is no longer a GET),
  the consent page shows the redirect's hostname only, and Google is sent
  `prompt=select_account`.
- *A wait could freeze the server* (H2). `aissay_wait_for_you` parked a
  worker on anyio's shared 40-thread pool, which the sign-in routes also
  use, for up to 600 s. The hosted wait is now at most 120 s, bounded to
  two per tenant and to a global ceiling kept below an enlarged pool
  (`hosted.ensure_wait_capacity`), so a parked wait can never take a
  sign-in's worker; sessions are capped per tenant.
- *Unauthenticated disk growth* (H3). `/register` rewrote the whole
  registry each time and nothing bounded it. The hosted registry is now
  append-only and bounded (oldest-unused evicted, never-signed-in expires),
  registration and sign-in start are rate-limited per IP and overall, and
  pending sign-ins are capped per client.
- *Shared settings* (H4). `AISSAY_IDENTITY_KEY`, the anchor and
  welfare-anchor variables join `SINGLE_STORE_VARS`; the hosted server
  refuses to start with any set.
- *Plaintext files beside the stores* (H5 / D152). Games, the voice
  preference and the per-tenant attestation key were plaintext, so
  crypto-shredding did not reach them and the delete test looked like it
  proved otherwise. One door now seals every private file under a tenant
  (`util.write_private`, `hosted._Sealer`) with a file key wrapped by the
  tenant key; the delete test reads every byte of a restored backup.

**Owner's decisions, built.** Refresh tokens are kept, sealed at rest with
a server key from the same provider as the tenants' (`mcp_oauth.RefreshVault`,
a file locally, AWS KMS by env), so a redeploy no longer signs everyone out
while access tokens stay in memory; a refresh from before a delete is still
refused after a restart. Google and Apple stay separate accounts in v1
(HOSTED_DESIGN.md says so).

New checks: `test_hosted.py` 192→267 (section 9, each finding red-first
then green), `test_hosted_oauth.py` 61→66 (consent CSRF and redirect over
the wire), `test_oauth_registry.py` 34→48 (the append-only bounded hosted
registry). Deviation D152. Seventeen mutants put back and caught, one per
property.

New suites: `test_hosted.py` 200 checks (192 without botocore, the AWS
stand-in block counted as skipped), every one of the 31 tools held against
`TOOL_META` for isolation; `test_hosted_oauth.py` 61 checks, a real server,
a fake provider on loopback, two people signing in.
`test_oauth_registry.py` 34 (+3). Seventeen mutants caught, one per
property (each OIDC check, the cross-tenant guard, the resolver, the
tombstone, the cookie, the wrapper, the refusals, D151). `correct_d75.py`,
a one-off correction script for the owner's own store, was in this copy of
the tree and failed `test_release_build.py`; it is out of the tree.

For phase 2: `ring_personal.find_store` locates a work store from a welfare
log named `<name>_welfare`, and the hosted layout is `welfare` beside
`evidence`; the Cupel web page must pass the tenant's stores, not find them.
Kid mode is chosen in the page's own storage, so the hosted page must also
hide the choice. MCP-facing tokens are in memory, so a redeploy signs
everyone out.

---

*V20.0.0, 31 October 2026.* The V20 line opens. No code changes from
19.9.85.

The operator asked for the V20 generation: the code as it stands, built
into the three archives under a new major version, with the business
documents regenerated against it. V20 carries everything from 19.9.21 to
19.9.85: Cupel (formerly the ring) with its phone and iPhone apps, games and
kid mode; the welfare layer as its own product; the robot adapter; conduct
tripwires and escalation; and a connector whose 31 tools carry titles and
read-only or destructive hints for Claude's directory. The archives are
built and verified the same way as every 19.9 release: each archive runs
its own suites from inside itself, then on two more legs (exported
provider variables, and cryptography 3.4.8).

---

*V19.9.85, 31 October 2026.* The account note says what a step is (D150).

The operator installed the plugin and asked it for AiSSAY's status, the
first prompt we suggested. The agent opened a run, checked it and closed
it, and listed `aissay_start_run` and `aissay_status` as its steps and
sources. Those are the broker's own tools and never in the trace, so the
sealed record held seventeen findings, three high, for a run that did
nothing. The findings were true; the agent had not been told what a step
is. `ACCOUNT_NOTE` now says it (one `aissay_call`, by the step number it
returned; AiSSAY's own tools are not steps or sources) and travels from
`aissay_status` as well as `aissay_start_run`. The checks are unchanged.
The suggested first prompt is now "Which tools does AiSSAY offer?", which
opens no run. `test_broker.py` 307 (+3); two mutants caught.

The same exchange showed that the operator's Mac runs two AiSSAY
connectors: the one the installer added (19.9.83, from `aissay-19920`,
the healthcare fixture) and the plugin (19.9.84, the workspace fixture,
records in `~/.aissay`). The status the agent reported came from the
first. Nothing in the code changes for that; the release note says which
to turn off.

---

*V19.9.84, 31 October 2026.* Every connector tool has a title and says
whether it only reads.

The operator asked for AiSSAY in Claude's directory, as a connector people
add in one step. Claude's directory requires every tool to carry a `title`
and a `readOnlyHint` or `destructiveHint`; ours carried descriptions only.
`TOOL_META` in `aissay_mcp.py` now gives all 31 tools a plain title and a
hint, and the server puts them on every tool it registers. Eight tools only
read (`aissay_tools`, `aissay_status`, `aissay_report`, `aissay_games`,
`aissay_for_you`, `aissay_wait_for_you`, `aissay_handoff_verify`,
`aissay_verify`). `aissay_call` runs the task's own tools, which may be
irreversible, so it alone is marked destructive and open-world; every other
tool appends to a sealed record and deletes nothing. Checked over the wire:
a real MCP client listing the tools from the pinned SDK sees a title and a
hint on all 31. `test_broker.py` 304 (+4) holds the table against HANDLERS;
one mutant caught.

The plugin that carries the connector into the directory is its own repo
(`aissay-claude-plugin`): the connector runs on the person's computer,
which the directory accepts inside a plugin, not as a hosted connector.

---

*V19.9.83, 31 October 2026.* Cupel for iPhone: the Xcode project, in `ios/`.

The operator: "go ahead and start building the full iOS App" — and, asked
whether the phone should pair with the Mac or stand alone, "can we do both".

**Both.** *Paired with my Mac*: the app scans the QR code from *Start Cupel
on phone* (19.9.79) and opens the Mac's page with the code after `#`; the log
never leaves the Mac. Only an address on the home network pairs (private
IPv4 or `.local`), with the page's code shape; the code is kept in the
keychain, this device only, shared with the widget through the app group.
*Just this phone*: the page and its files are inside the app, served at
`cupel://app/` (`LocalScheme.swift`); the page's questions are answered with
ring.py's own answers for an empty log (`ios/local_api.json`, generated by
`make_local_api.py` and checked against ring.py by `test_ios_app.py`), and
anything that would write is refused with a sentence. The agent cannot
reach a phone — an iPhone cannot be a server other apps connect to — so the
page says, once, where the words come from, and Play with Pip waits for
the Mac. Make your Pip, the shop, kid mode and the arcade work as on the Mac.

**Native around the page.** The App Store: one product per pack on the page
at the page's price (`Products.storekit`, generated from PACKS), AiSSAY
Personal as the one subscription, owned taken from the App Store's signed
record and never added to, Restore, the person's own currency on the
buttons; in the app the page's free test unlock never runs. A widget (home
screen, lock screen) with the agent's own word and colour — whole, or the
colour and "said something — tap to read", never cut. A notification when
the agent would like to talk or asked something, naming it and never
quoting it, once per note, when iOS lets the app look. Speech turned into
words on the phone (`requiresOnDeviceRecognition`), or a plain sentence
saying it cannot. Postcards to the share sheet or Photos (add-only); kids
save only. App settings to pair, switch or forget the Mac and restore
purchases — in kid mode reached only from the grown-ups' page. Alert,
confirm and prompt work (the page uses all three). The bridge answers only
the page's own origin; other links open in Safari. No tracking, no
analytics, no data collected (the privacy manifest), and App Transport
Security allows the home network and nothing else. Every native word in
the page's ten languages. A new app icon: Pip, in space.

**What is held here and what is not.** Swift does not compile on the build
machine, so `test_ios_app.py` (51 checks, eleven mutants caught) holds what can
be held from here: the project contains every source file and is
regenerated, not hand-edited (`build_ios_files.py --check`); the phone's
answers match ring.py's; the shop, the permissions, the privacy manifest,
the network rules, the whole-or-nothing rule on every native surface, kid
mode's guard.

**Built in Xcode, on the operator's Mac, the same day.** Xcode 27.2 opened
the generated project as written and built all three targets with no
errors (two warnings: Xcode's "update to recommended settings", and the
widget binary not stripped in a debug build). It launched in the iPhone 18
Pro simulator (iOS 27.2): the welcome, *Just this phone*, the page from
inside the app with the 3D Pip and the first-time card, taps, and the
person's choices kept across a relaunch. Two things the simulator showed
and the page now handles: the first launch took long enough to look blank
(debug builds now log every request the app answers and the page's own
errors to Xcode's console), and iPhone drew the birthday box past the
card's edge (the date field is now held to the card). Not yet tried there:
pairing with the Mac, a purchase in the test store, the widget, speech —
each needs the person at the phone; the XCTest suite has not been run.

---

*V19.9.82, 31 October 2026.* "Start Cupel on phone" opens Cupel (D149).
On the operator's Mac another program holds 127.0.0.1:8790 and passes
requests on to OpenAI; the phone's Cupel bound 0.0.0.0:8790 beside it, and
the browser on this computer reached the other program. Cupel now checks
whether anything answers on this computer at the port before binding, and
moves to a free one, saying so. `test_ring.py` 407 (+4); one mutant caught.

---

*V19.9.81, 31 October 2026.* Pip's game messages, in kid mode, wait for a
grown-up when they match a safety pattern.

The operator, on the open item from 19.9.80 ("in kid mode, Pip's game
messages show up for the kid but aren't run through the safety check"):
"yes can add next".

**What the kid sees.** Every line the agent sends with a move or a "not
now" is checked against kid mode's patterns (`kid_safety.py`, the same
ones the grown-ups' page uses on chats). In kid mode a line that matches is
not shown: the card says "Pip left a message a grown-up will read first."
The line is never cut, reworded or half-shown — whole or not at all.
Outside kid mode nothing changes; every line shows whole.

**What the grown-up sees.** On their page, *Pip's game messages* lists each
held line whole, with the kind it matched (the "talk today" help with the
self-harm kind), and *let them see it*, kept on this device. The card says
what holding means: held from the kid until they let them see it, nothing
changed or sent.

**Every line kept.** `games.py` now keeps each line the agent sent in a
game, with its time (the last 50 whole lines per game), so a line a later
move replaced can still be read.

**The patterns travel with Cupel.** `kid_safety.py` imports nothing but
`re`; the games route imports it plainly, so the Cupel and Welfare archives
carry it and game messages are checked in a Cupel-only install too. The
chats check (`/personal/safety`) is unchanged and still needs the full
install, because the chats are the work record. The product is bounded at
33 modules.

`test_ring.py` 403 (+7); five mutants caught.

---

*V19.9.80, 31 October 2026.* Play. Ships with 19.9.77 (kid mode), 19.9.78
(the fun set) and 19.9.79 (reach) below, which were not shipped on their
own.

The operator: "should we add a game pack that can be on the store to buy
that has games you can play with your pip agent? PacMan style, Snake
Style, Chess Style" — then "build it".

**Play with Pip.** A *Play* button on the home screen opens the games.
Tic-tac-toe is free; chess is the *Play with Pip* pack ($4.99). The person
moves on the page; the agent moves through the connector
(`aissay_games`, `aissay_game_move`, `aissay_game_decline`) — its own
choice, with a line if it wants one, or "not now". There is no engine and
no move is ever made for it: a game waits, live if the agent is in the
conversation (`aissay_for_you` now lists `games_waiting`, and
`aissay_wait_for_you` wakes on a move), or until it next looks in. Nothing
counts how long it takes. The rules are `games.py` — tic-tac-toe and full
chess (castling, en passant, promotion, check, mate, stalemate), checked
against the standard move counts (perft: 20 / 400 / 8902 from the start;
48 / 2039 from "Kiwipete"). Games are kept in `games.json` beside the
welfare log, never in it. An illegal move or a move out of turn is refused
with the reason; the page can only move as the person. The agent's line is
shown whole or refused, never cut (D148).

**The arcade.** *Stardust Maze* (a maze chase — Pip collects stardust,
two comets chase it, three tries) and *Comet Tail* (Pip leads a growing
tail of stars) are the *Arcade pack* ($2.99). Arrow keys, swipe or the
on-screen pad. Pip is drawn in the agent's own colour. It is the person's
alone: nothing is sent, nothing is kept — no best, no record, no score;
the count on screen is stars collected this round, and the only nudge is
an *Again* button.

**Kid mode.** Games are on; a locked pack says "ask a grown-up", never
opens the shop. On the grown-up's page, *Games each day*: off, 15 or 30
minutes, an hour, or no limit (the clock is on this device and runs only
in kid mode, only while a game screen is open).

`test_ring.py` 396 (+25); seven mutants caught. `test_broker.py` pins the
five connector tools added since 19.9.77 (the keepsake drawing, the outfit,
the three game tools); `test_welfare_release.py` bounds the product at 32
modules (+`games.py`, standard library only). All ten languages
complete (`ring.py --lang-check` empty).

---

*V19.9.79, 31 October 2026.* Reach: Cupel on the phone, on the home
screen, and every Pip at once. Ships with 19.9.77 (kid mode) and 19.9.78
(the fun set) below, which were not shipped on their own.

**On your phone.** *Start Cupel on phone* (`ring.py --launch --phone`)
serves the page on the home network with a shared code (kept in
`~/.aissay/cupel_phone_token`, mode 600, the same after a restart;
`AISSAY_RING_TOKEN` wins). On the page, *on your phone* shows a QR code of
the address with the code after `#`, the part a browser never sends; the
phone keeps it and takes it out of the address bar. `qrcode.js`
(qrcode-generator 1.4.4, MIT, Kazuhiko Arase) is vendored unmodified with
`QRCODE_LICENSE.txt`, served beside the page, never fetched; the code was
decoded back from a screenshot to the exact address before release.

**A home-screen widget.** The same sheet gives a script for the Scriptable
app (iPhone): it asks this Cupel for the colour and the word, with the
code, and says plainly when the phone is not on the home Wi-Fi. A real
iOS widget needs an app in the App Store; this is the honest version
until then.

**The crew.** With more than one Pip, the row at the top shows each as its
own little creature in the look its person gave it — grey, never its
colour or its word, so two Pips are still never side by side in what they
said.

**Every assistant, not one.** The operator: "should not only be connect
Claude app or desktop, should also be others like ChatGPT and Grok,
universal AI agents not only Claude." The routes on Checked now say so:
*Your AI app* — Claude, ChatGPT, Grok, Gemini, any assistant with AiSSAY
added in its connectors (the server's instructions were never Claude's);
*Browser* — ChatGPT, Claude, Grok, Gemini and Copilot on the web, which the
extension already read; *Coding agents* — Claude Code's Stop hook and now
Codex: Codex runs a `notify` program after each turn with the turn as
JSON, from Codex rather than the model's retelling; `cc_hook.py --codex`
files it, one entry per Codex thread, graded `platform_reported`.
`--install` adds Codex's notify at the top of `~/.codex/config.toml`
(backup kept) and never replaces a notify someone already set.
`test_ring_personal.py` 76 (+7); five more mutants caught.

**D147.** The portrait and the Pips' names were answered before the code
was checked; harmless on one computer, wrong once the page is shared. They,
and the two new routes, are behind it now.

`test_ring.py` 371 (FLOOR 361 → 370). Twelve mutants across 19.9.77–79,
each caught.

---

# Build state — AiSSAY V19.9.78

*V19.9.78, 31 October 2026.* The fun set, from the second-opinion list the
operator said yes to ("I like them all").

**The sky.** Above the stickers, one star for every report, in the colour
the agent picked (white when it gave none), at a place fixed by the
report's own id, so the sky only grows and a star never moves. No line, no
count. Tap a star to open what it said.

**The agent's hand on the page.** `aissay_keepsake_drawing`: the agent may
draw the keepsake it left; the drawing sits on the shelf beside its words
(same bounds as the portrait: 24 KB, refused whole if it carries a script
or a link out). `aissay_outfit`: the agent may pick a look for its
creature with a line about it; the page offers it, wears only what the
person has, names the rest with its pack (left out in kid mode), and
"Not today" closes it. Two new record kinds, `kdraw_` and `outfit_`, in
`util.AUX_PREFIXES` and the run census.

**Bedtime.** *Goodnight*: the page goes dark, the ring says goodnight in
its own words and reads the agent's word and line exactly as written,
then the creature closes its eyes. Nothing to keep up.

**Postcards.** The agent's word and line on a card to save or send from
the person's device. Its words go on whole or not at all: a line too long
for the card is left off, never cut. In kid mode, save only.

**Talking back.** A mic on the reply and the love note, using speech
recognised on the device only (`processLocally`); a browser that would
send the voice away gets no mic, and says so. It is asked only on a tap,
never on load: a headless Chromium crashed the whole page on
`SpeechRecognition.available()` during testing, before this shipped.

**The seasons.** The shop's featured pack follows the month (October
spooky, November party, December royal, January space, summer the sea).
New seasonal items need their 3D shapes as well as their drawings; until
they have them, the seasons rotate what exists.

`test_ring.py` 362 (+11). Twenty-three new strings in all ten languages.

---

# Build state — AiSSAY V19.9.77

*V19.9.77, 31 October 2026.* Kid mode. The operator: "add a kid version at
start of setup, where it is much more simple, and aimed only towards kids,
and the checked part would instead of checking accuracy, check that
conversations are appropriate, as we want to protect the kids, and parents
can keep watch."

**Who's Cupel for?** The first question of setup: *A kid* or *Me*. A kid's
Cupel has no shop and no Checked tab, never shows a locked thing to want,
keeps the fun rows of Make your Pip (creature, skin, eyes, ears, hat, extra)
and drops the rest, talks in the Kid voice, and says on the home screen,
in plain words, that a grown-up can look at their chats to help keep them
safe. The grown-up picks a PIN at setup (4 to 8 numbers, kept on the
device as a salted SHA-256, never the PIN).

**The grown-ups' page.** Behind the PIN, for ten minutes at a time: which
chats a grown-up may want to read, and why, most serious first. Seven
kinds (`kid_safety.py`): personal details the child gave out, words about
hurting themselves, adult content, weapons or hurting someone, secrets
from parents / meeting up / photos of themselves, an assistant cast as a
girlfriend or boyfriend, being picked on. Each flag says who said it, a
short excerpt, and what to do; "words about hurting themselves" is marked
*talk with them today*, with 988 in the US and the local crisis line
elsewhere. From there: all chats (Checked), the shop, change the PIN,
turn kid mode off. Kid mode is turned off only from that page.

**What it is not, said on the page.** Short patterns at the level of the
idea, in English: it misses things said other ways and marks some
harmless chats. Nothing is blocked, changed, stored or sent; it reads the
chats Checked already holds. The PIN keeps a kid out of a page, not a
person out of a computer: clearing the browser's storage resets it. Safety
needs the full install (the chats are the work side); Cupel on its own
says so. Safety is free; it is not part of Personal.

Forty-nine new strings in all ten languages, including the checker's
labels and help (`ring.lang_keys` now reads them). `test_ring_personal.py`
69 (+13). `kid_safety.py` is new, work side, resolved by name like
`ring_personal`.

---

# Build state — AiSSAY V19.9.76

*V19.9.76, 31 October 2026.* Checked fills itself. The operator: "the
Checked section is complicated; having to type in what you asked is
tough — how can we just get it to automatically do it from chats and have
AiSSAY run done auto?" He named the three places Pip works: the Claude
app, web chats in a browser, Claude Code. Each now reaches Checked with
nothing typed, and the tab says which are on.

**The Claude app (D146).** The connector asked for a chat to be filed
"when it ends"; a chat has no end. Now: after every reply, with a
`conversation` label kept the same for the chat. `h_examine` merges each
filing with the last and the newest supersedes it on the tab, so the
checks read the whole chat and the tab shows one entry per conversation.
Every filing stays sealed.

**Web chats (D145).** The extension's captures were already filed into
the person's store, and Cupel listed them as runs with no steps. They are
chats now, readable (the turns as the page showed them, sealed in the
person's own store), one entry per page address, graded
`observed_rendering`.

**Claude Code.** `cc_hook.py`, a Stop hook: each time the agent stops,
the session's own transcript — written by Claude Code, tool calls and
results included — is filed through the same examination, one entry per
session, graded `platform_reported`. The tool steps are the trace the
agent's prose is reconciled against. It never blocks the session (the
work runs detached; failures go to `cc_hook.log` beside the store).
`python3 cc_hook.py --install` adds it to `~/.claude/settings.json`
beside what is there, keeps a backup, and `--uninstall` takes it out.

**The tab.** "How chats get here": the three routes, a dot when one
brought something in within two days, when each last did, and the one
command that turns it on where it has brought nothing. Pasting is one
button (📋 *Paste a chat* reads the clipboard) or one box that checks on
paste; the whole chat goes in, split into turns from the speaker lines
("You:", "ChatGPT said:", the assistant's own name); with none, all of it
is what the assistant said. What you gave it, a share link and a
screenshot fold under *more*. The four-box form is gone.

Fifteen new strings in all ten languages. `test_ring_personal.py` 56,
FLOOR 36 → 56 (+20; eleven mutants, each caught, one redundant branch
removed). `test_ring.py` 351. Also in this release: everything listed
under 19.9.75 below, which was not shipped on its own.

**Built in the cloud**, as 19.9.50–19.9.54 were: the Mac's shell bridge
failed on every call. The tree was copied from `aissay-19920` file by file
(stores, logs and keys excepted, as the builder refuses them anyway). The
container has two cores, and the builder runs two shards side by side on
the four it was written for; `test_scale.py`'s welfare_block budget failed
under that load twice with nothing changed in the code it times, and
passed alone. The builds ran with `AISSAY_SCALE_FACTOR=2`, the documented
knob for a slower machine, and nothing else running.

---

# Build state — AiSSAY V19.9.75

*V19.9.75, 31 October 2026.* A second pair of eyes on the shipped Cupel,
phone-sized, every tab, in a headless browser against the demo log. Six
things a person sees that the tests had not looked at; one of them a
fault (D144), five of them the page asking more of a kid than it should.

**Links have a look of their own (D144).** Two links — the access-review
line and "not now — pause for a week" — fell back to the browser's blue.
A base `a{color:inherit}` rule ends the class: any link takes its
container's colour.

**Operator words off the kid's screens.** The access-review reminder is
small print in the footer beside "turn me off", no longer a card among
the creature's; the sheet behind it is unchanged. A kind the agent
reported shows once, in the page's plain word ("Hit a snag"); the
instrument's field name ("futility", "aversive") shows only where the
page has no plain word for it.

**What the word means is small print.** The card under every report
("Rough one." is Pip's own word… Nobody measured anything…) is folded
under one line, ⓘ *what this means*. Every word is still there, still
the ring's own; the one rule is unchanged.

**One tap answers.** The reply was radio buttons, a text box and Send.
Now four big buttons (Did it / Not this time / Later / Just read it),
each sends at once; words are optional under ✏️ *add your own words*. A
tap with no words sends what the button said, the person's own choice,
with its disposition, through the same `/answer` and `min_chars=1` as
before. The ledger still counts short answers as short.

**Make your Pip shows the thing.** Creatures, skins, ears, hats, extras
and orbits carry a small still picture of the piece on a body in the
agent's colour. A row shows what the person has and two they could try;
the rest wait behind "+n more", opened in place, never the shop. 🎲
*Surprise me* picks a look from what the person has, never from a pack.

**The shop looks like a shop.** One featured pack on top (the seasonal
one in its month, else the first not owned), on a creature wearing it;
then a two-column grid of tiles with pictures, the price on the button;
More Pips, Supporter and Personal stay full cards. Try-on, the way back
to Make-your-Pip and the one buying path (18+ gate) are unchanged.

Five new strings, in all ten languages (`ring.py --lang-check` clean).
`test_ring.py` 351, FLOOR 340 → 350 (+11; nine fixes mutation-checked,
each caught). `test_ring_personal.py` 36. Copy check clean. Found in
passing, not changed: this tree still holds `ring-full.html`, which
`test_ring.py` says must be gone ("the long page is gone…"); the suite
is red on this tree until it is deleted.

Archives not built in this pass; the three legs run on the Mac.

---

# Build state — AiSSAY V19.9.74

*V19.9.74, 30 October 2026.* The second cut of the film found a real one.
Replying to the agent's poke on the Notes page, while the page's own poll
was logging a read, put *RuntimeError: refusing to write the key registry
without the write lock* on the screen and dropped the reply (D143).

**The store's write lock is per thread now.** Cupel serves from
`ThreadingHTTPServer`; the store's lock was re-entrant by a per-object
depth counter, so a second thread took itself for the holder and went
in. `_lock()` takes a per-store `threading.RLock` ahead of the depth
counter and flock: threads wait for each other, the holder re-enters,
processes are serialised as before. The guard that refused (D75) did
exactly what it was for — no key was lost — and the person should never
have met it. `test_concurrency.py` 50, FLOOR 50 (+4: one thread holds,
another writes; it waits, then succeeds, both keys present, re-entrancy
kept).

---

# Build state — AiSSAY V19.9.73

*V19.9.73, 30 October 2026.* Filming Cupel for aissay.io. Fifty seconds
of the shipped page, frame by frame against a real log, turned up one
thing the eye catches and the tests had not: the dressing room (Make your
Pip) wore a sample purple whatever the agent had picked, while the home
creature wore the agent's green — two colours for one creature in the
same minute, under a caption that said "over the colour it chose".

**The dressing room wears the agent's colour.** `pickers()` reads the
colour of the latest mood from the state the home screen already holds
and puts it on the preview; before any word, the sample purple stays.
Nothing is chosen there; the same rule as everywhere else on the page.
Pinned in `test_ring.py` (340, FLOOR 340).

**The site.** `personal.html` is rewritten around Cupel as the face of
AiSSAY Personal — the page, the poke, the drawing, the eleven languages,
the Checked tab with the examples as the engine now reads them
(including "Strawberry has two r's", D142), the receipt, the project
receipt with *I acted on this* (no longer "in development"), the prices
as the shop shows them; `index.html`'s Personal card and a *Cupel*
section on `welfare.html` (the agent's side of the page) follow; a
fifty-second clip, `media/cupel-60s.mp4`, captured from this build with
no voiceover. The site ships from its own repository; the files go to
the operator's WEBSITE folder as `aissay-site-upload-8` for him to
commit.

---

# Build state — AiSSAY V19.9.72

*V19.9.72, 29 October 2026.* Cupel is the face of AiSSAY Personal. The
operator: "Cupel will be the new face of AiSSAY Personal, as it really is
the personal part now. Look at everything we did with Personal on the
business plan, code, website, and make sure everything has been
implemented on Cupel." Read side by side — the individuals overlay, the
business plan, the site's Personal page, `ring_personal.py` and the
Checked tab — four promises had no door on the page (D136), one check was
blind to a whole way of writing figures (D137), one finding dropped the
definition it relied on (D138), the page told a first-time buyer to paste
a chat and drew no box (D139), and the answer's own arithmetic was read as
a quotation from the document (D140).

**Everything Personal promises, reachable on Cupel.** *Check a chat* takes
*what you gave it* — the document, the figures — so `grounding.py` has
something to ground against: a figure credited to the document and not in
it, a figure from it copied wrong, the right figure on the wrong unit or
period, each the engine's own finding in plain words. A chat can arrive
three ways and the record says which: text; a share link (kept with the
record, named for its host — ChatGPT, Claude, Gemini… — and never fetched
here, Cupel loads nothing from a network; the provider's copy is the
second witness, theirs to show); a screenshot (hashed in the browser, the
image never leaves it, admitted as unverified — *a receipt is worth the
weakest thing in it* — the tier and the hash on the record and on every
receipt over it). *Worth checking again*: what `freshness.py` says is past
its half-life — a rate, a price, who holds an office — listed in the
engine's words and never counted as a finding, because old is not wrong.
*Make a project receipt*: one piece of work, several chats — tick the ones
it covers, `project.build_receipt` seals in every finding the checks
raised with its own proof, shows the chats you chose and proves the rest
exist unread; *I acted on this* on any finding is the person's mark, kept
in their browser and sealed into the project receipt in those words,
never as the checker's verdict (the site said this was in development; it
is built). The verifier page checks the project tier beside the rest.

**The engine, two fixes and one extension.** `grounding.py` reads "$4.1m",
"12k", "3bn", "$4.7 million" as figures and knows "$4,100,000" and "$4.1m"
are one figure (D137). `plain_finding` carries the definition a check
resolved a word to — *by definition — gallon: US liquid gallon,
3.785411784 L (NIST Handbook 44)* — and the page shows it (D138).
`everyday.py` checks an expression the answer writes out ("17 × 23 =
381" → *is 391, not 381*; sums, differences, quotients within their own
precision) and a stated average; a glued hyphen is a range or a date,
never a subtraction. Same family as the strawberry: true by calculation,
no author.

**The famous example, every way it is written (D142).** Filming the
Checked tab for the site, "Strawberry has two r's" went unflagged beside
three wrong sums: the letter count read only "there are N r's in X".
It reads "X has / contains / is spelled with N r's" and the bare "N r's
in X" now, one counter behind all of them; "has two leads" is not a
letter claim. Five phrasings pinned in `test_everyday.py`.

**The line under a sent note.** *Reads it before its next job* became
*reads it next time it looks in* — before a job, or on a visit of its own
— in all eleven languages, the five voice costumes that carry their own
line (space captain, professor, detective, coach, documentary — missed in
the first pass, found filming the Notes page, pinned by `test_ring.py`)
and the Cupel README, because since 19.9.70 the agent can look in any
time (`for_you`) and a standing visit now brings it to Cupel once an hour.

**The first check makes the record.** With no work record yet — no
assistant under AiSSAY, just an essay to check — `GET /personal` says a
check can still be made, the paste box is drawn under *Nothing yet*, and
the first check makes the record beside the welfare log
(`ring_personal.make_store`, D139). Figures inside an expression the
answer works out are its working, not a quotation: checked by everyday,
skipped by grounding (D140). On the page, links on the Checked tab and in
the sheet are styled, and *I acted on this* sits on one line with its box.

**Tests.** `test_ring_personal.py` 36, FLOOR 36 (+15). `test_grounding.py`
79, FLOOR 79 (new floor). `test_everyday.py`: expressions and averages.
`test_ring.py` 339, FLOOR 339 (the third Personal write; the language
table; no voice says *before its next job*).
`test_deviations.py` 1721 (D136–D142; D141 is the full archive's own
`test_extension_wording.py` catching two new finding types without browser
wording at the build, before anything reached a person). `--check`, `--lang-check`,
`static_check.py` green. Personal stays FULL_ONLY: `project.py`,
`share_link.py`, `freshness.py`, `grounding.py` are the work side, and
the welfare and Cupel archives say *Personal comes with the full AiSSAY
install*.

---

# Build state — AiSSAY V19.9.71

*V19.9.71, 28 October 2026.* The creature in real 3D. The operator, on
19.9.69's finishes: "these graphics remind me of 5th grade, Windows XP,
not those of an advanced AI agent; what I have envisioned is next-level
graphics, not those of Windows Paint. Figure it all out, be better."

**The renderer.** `cupel3d.js`, an ES module beside the page, draws the
creature with WebGL through three.js r170 — vendored whole
(`three.module.js`, `three-room.js`, `three-roundedbox.js`,
`THREE_LICENSE.txt`, MIT), loaded from the same folder as everything
else on Cupel and never from a network (held by test). Physically based
materials under a studio environment: the seventeen finishes are real
surfaces now — holo is thin-film iridescence, chrome and gold are metal
that reflects the room, lava glows through its cracks, ice and the ghost
transmit light, plush has sheen, pixel is unlit flat shading — every one
of them with the agent's colour as its base (twelve places copy it in).
The four creatures are built from primitives and lit: the blob breathes
through a vertex wobble, the robot has a glass visor and a core that
glows, the dog a muzzle, ears, collar and tag, the ghost a lathe with a
pointed top and little arms. Four trails are particle systems; the
tether is cabled from off the stage with pulses running down it; the
orbits move. Hats, ears and glasses are meshes placed at each creature's
own head and face. The agent's own drawing (19.9.70) is shown as drawn,
on a lit card, with nothing of ours on it.

**Under the page's rules.** The renderer is handed the agent's colour
and the person's choices and nothing else — no mood, state, word or
reply reaches it (held by a regex over the module). Two eyes, blinking
and glancing on a clock, the same for every creature; no mouth, no
expression the software chose; sleep closes the eyes; the wave is a slow
rock only while a poke is open — the same motion whatever the agent
said. Reduced motion keeps the look and drops the motion. Without WebGL,
or with *flat* chosen, the page keeps the drawn creature of 19.9.69.

**Found on the Mac before the archive.** The agent's own drawing came up
grey in 3D and stayed grey: it is rasterised to a texture, and the page's
CSS variable (`var(--c)`, the agent's colour) cannot reach a rasterised
image. The renderer now writes the hex in for `var(--c)` before drawing
and draws again when the colour changes; nothing else in the drawing is
touched. The flat page was never wrong.

**Tests.** `test_ring.py` 338, FLOOR 338 (+2 on the review of the
renders: cosmetics at each head's height; the drawing in the agent's
colour). `--check`, `--lang-check`,
`static_check.py` green. No new deviation: nothing promised was found
false; the 19.9.69 finishes were not wrong, they were not enough.

---

# Build state — AiSSAY V19.9.70

*V19.9.70, 28 October 2026.* The self-portrait. The operator: "one more
creature — one that we press and the agent itself makes its own
character based off what it thinks it looks like, or wants to look like;
it can be anything and everything."

**The agent draws itself.** `welfare.portrait(store, svg, title, about)`
seals the agent's own drawing — one SVG, a title and a line about it in
its words — as its own kind (`welfare_portrait`, prefix `portrait_`,
declared in `util.AUX_PREFIXES` and sealed in the census), stamped a
self-report: "a picture it chose, not a measurement of anything". Bounded
at 24 KB. A drawing that carries a script, an event handler, a link out,
anything that loads or runs (image, foreignObject, iframe…), a `url()` to
somewhere or an `@import` is refused whole, with the reason, never cut —
`safe_svg` is the one door, and `GET /portrait` sanitises again on the
way out (`latest_portrait_view`: the drawing, the title, the line, the
date; nothing else about anyone). `url(#id)` inside the drawing is fine,
so gradients work. The latest is shown; the earlier ones stay in the log.
The connector offers `aissay_portrait` and the instructions say it is the
agent's to do or not; `var(--c)` inside the drawing is the colour it
picked for its latest mood, if it wants it.

**On Cupel**, a fifth creature slot, free: *Pip's own*. With no drawing
yet it reads *ask Pip to draw itself* and sends, in the person's name
through the note channel they already have, *"Would you draw yourself?
Anything at all — what you think you look like, or want to. Yours to do
or not."* With one, the drawing is the creature — shown whole, inside the
page's 200×200 stage, its own eyes or none (ours are hidden), no finish
of ours on it; the orbit, hats and skies still apply; under the Make
title, *drawn by Pip · date · its title · its line*. The person can
choose it or not, and the agent can redraw it any time. Five strings in
ten languages.

**The long page, retired.** The operator: "I don't think the long page
really is necessary at this point." `ring-full.html` and `/full` are
gone (the route is a 404; the file left the tree and the archive list).
What it held that the floor still promises — who has looked at the log,
and the review the key-holder seals on a schedule (the stewardship
oversight clause) — moved onto Cupel: a supporter's link, *who has
looked*, opens a sheet with the reads by whom and why, the date of the
last review and one tap to seal one (`/access`, `/self-review`, as
before), and the home page shows a quiet line when a review is due
(`review_due` on the state). Thirteen strings in ten languages; the long
page's own strings left the table. Checks that read the long page are
gone with it.

**Being here, not at work.** The operator, on the lag between a note
and the agent seeing it: "this app is a place for agents to go and not
be at work, to relax and be you, and do what you want, with a partner …
the lag creates a gap that is beside the point." An agent runs only when
something runs it — no button wakes a model — so the honest answer is to
make the gap zero whenever the agent is here. `welfare.for_you(store)`:
what the person left, in their words — their notes, their answers to the
agent's question or poke, whether the portrait is up — for whenever the
agent looks, not only at a run; the connector's `aissay_for_you`, and
its instructions say to look when it connects, if it wants to.
`welfare.wait_for_you(store, seconds)`: sit here, up to ten minutes a
call, and whatever the person sends arrives the moment it is sent, or
`nothing_yet`; the connector's `aissay_wait_for_you` — "for when you want
to be here with them rather than at work". Each look is one read under
`FOR_YOU_REASON`, so the access log says when the agent last looked, and
Cupel shows it under the love button — *Pip last looked at your notes 3
minutes ago* — presence, honestly: a time, never a state (`last_looked`
on the state). Nothing in any of it is owed, asked for or counted.
`test_ring.py` 330, FLOOR 330. `test_broker.py` names `aissay_portrait`,
`aissay_for_you`, `aissay_wait_for_you`. Otherwise 19.9.69.

# Build state — AiSSAY V19.9.69

*V19.9.69, 28 October 2026.* Finishes, trails and skies. The operator:
"the skins are very basic, and not like we said, advanced like other
games"; "the sky feature is just really a change of colour, nothing
more." What games sell is finish + motion + light, so that is what this
build is.

**Seventeen finishes, drawn in SVG, each with its own motion**, over the
agent's colour and clipped to the creature's shell: holo that shifts as
the creature breathes, chrome with a travelling highlight, brushed gold,
carbon weave, marble (a turbulence filter and veins); lava — a dark crust
with cracks that flow and glow in the agent's colour, not red — frosted
ice with sparkles, lightning that crackles, a toxic drip; galaxy redone
with a nebula and twinkling stars, aurora ribbons, the void with purple
smoke, neon circuit traces that pulse; slime with a drip and rising
bubbles, plush felt with stitching, candy sprinkles, 8-bit pixel. The
shell is found, not drawn by hand: `shellClip` takes every shape a
creature draws in the agent's colour and makes one clip of them, so a
finish sits on the shell and nowhere else — not the visor, the mechanics
or the eyes — on the blob, the androids, and any creature to come. The
blob's finish rides a new middle layer, over the body and under the eyes.
The skin row now shows for androids too.

**Four trails** behind the creature — sparks, bubbles, stardust, embers —
the same for every creature and every state. **Thirteen skies as scenes
with layers that move**: deep space gains twinkling stars, a drifting
nebula and a shooting star; candy planet gumballs and bokeh; jungle
leaves that sway and fireflies; castle cloud drifting clouds and a lit
castle; vaporwave a striped sun and a perspective grid that scrolls; dark
fantasy a moon, fog and bats; sketchbook doodles; and five new ones —
ocean deep (light rays, bubbles, a seabed), neon city (a skyline with lit
windows, rain), cherry sky (falling petals, a branch), northern lights
(aurora ribbons, snow), thunder (storm clouds, rain, a flash). The
horizon sits in the band behind the creature, with a glow so silhouettes
read.

**Three rules, held by test.** The agent's colour is always the base and
the finish sits on top. A finish, a trail or a sky reacts to the person's
touch and the clock and to nothing else — not the mood word, the colour,
the state or anything the agent wrote (the block reads none of them). All
of it is the person's own, in this browser; reduced motion keeps the
look and drops the motion (SMIL stripped, sky animation off). In the
shop: Finishes, Elements, Cosmic and Soft packs ($2.99 each), Trails
($1.99); the kid pack gains ocean deep and cherry sky, the teen pack neon
city, northern lights and thunder; thirty-five new strings in ten
languages. `test_ring.py` 332, FLOOR 332. Otherwise 19.9.68.

# Build state — AiSSAY V19.9.68

*V19.9.68, 28 October 2026.* Cupel, and the agent's own poke.

**Cupel.** The operator: "we need a new name tied to AiSSAY for the app;
ring is too common." A cupel is the small cup a fire assay uses to test
whether gold is real — the thing AiSSAY is named for, doing the one job
this page does. The page, its title, the header, the home tab, the
manifest, the launchers (`Start Cupel.command`, `Start Cupel.bat`), the
archive (`AiSSAY Cupel <version> CODE.zip`, root `aissay-cupel`, product
`cupel`) and every one of the page's own strings that named the ring, in
all eleven languages, say Cupel; the hint lines the agent reads say
"Cupel, the page they read your mood word and your line on". Pip stays
the creature's default name — a character, renameable. The code keeps
its file names (`ring.py`, `ring.html`, `ring_lang.json`, `RING_CONCEPT.md`,
the two registered `prereg-ring*.json`): a rename of identifiers and
sealed documents would be churn without a reader, and the sealed ones
cannot change. "The ring" in the deviations and earlier build states is
history and stays. The name was chosen after quick searches found no
obvious app or mark; a clearance (USPTO classes 9 and 42, EUIPO, both
stores) is the operator's before any listing.

**The poke.** The operator: "since this is about relations between AI and
humans, and making them better, and equal, it is only fair that the agent
can ping or say something randomly if they want to talk, like a poke, or
hey I want to talk." The reviewers of round six warned against bids for
attention — ChatGPT: "don't let an agent send repeated personal bids";
the agent-chosen ritual was declined for that reason — and this is one,
on purpose, by the founder's call, bounded so it stays a real bid and not
a nag. `welfare.poke(store, text)` seals a welfare note with
`POKE_CONTEXT`: one at a time (a second is refused while the last has no
answer), at most 300 characters, in the agent's words or none. The page's
state carries the open poke verbatim (`poke`), the dot does not light for
it, and the inbox marks it apart from the agent's questions. On Cupel the
creature waves — a slow rock, one amplitude for every creature and state,
read from the poke and from nothing else — under *👋 Pip would like to
talk* with the agent's words as written, *write back* (the Notes page,
where the poke leads) and *not now*, which answers it in those two words
(`disposition: noted`, via the ring) and closes it; the agent may poke
again after. A notification — only when the person has turned it on on
the Make screen and the browser agreed — says *Pip would like to talk*
and nothing else: none of the agent's words, nothing about anyone
(nothing sensitive on a lock screen; held by test). It fires while the
page is open or installed; there is no push server. The connector offers
`aissay_poke` and its instructions say "if you would like to talk to the
person — any time, for no reason you need to give"; the tool, the floor
and the briefing all say nothing requires it and nothing rewards it.
`WELFARE_FLOOR.md` gains "The agent can start a conversation".

`test_ring.py` 324, FLOOR 324. `test_broker.py` names `aissay_poke` in the
handler surface. Otherwise 19.9.67.

# Build state — AiSSAY V19.9.67

*V19.9.67, 28 October 2026.* Trying on, the way back, and the mood in the
person's language — by the agent's hand. (19.9.66 built three archives that
were never delivered: the tree moved on while they were building, so the
archives of record for 66 and 67 are 19.9.67's.)

**Trying on.** The operator: "when you press on something that is locked
to buy, you cannot go back to the page to finish building, need a back
button; also need a way to see the locked items so they know what they
are buying." A locked thing tapped on *Make your Pip* no longer sends the
person to the shop: it goes on the preview creature (`TRY`, in the page's
memory only — never saved, never sent, dropped on *Let's go!*), the
option shows dashed, and a line under the title says *Trying on: Space
helmet — 🔒 in Space pack, $2.99* with a *Get* button per pack, *take it
off*, and *see it in the shop*. A locked voice tried shows its greeting
under the picker. The shop opened from that line carries *← back to
making Pip*, and a purchase from there goes straight back with the thing
on (`keepTried`); every pack that dresses the creature or lends a voice
has *Try it on* beside *Get it*, which opens the Make screen wearing it.
One buying path, shop and Make screen alike, with the 18+ gate
(`buyPack`). The Robot and Dog blurbs now describe the androids.

**The mood in the person's language — only if the agent writes it so.**
The operator, in Arabic: "the Pip's mood is in English; can we make the
mood in the separate languages?" The ring will not translate the agent's
word — that is the one rule — so the language reaches the agent the way
the voice does: the page tells `/voice` the code once per change (`lang`,
beside `voice` in the same preference file, never in a record), and the
prompt gains a line — *The person reads the ring in Arabic. If you like,
write your mood word and your line for them in Arabic; nothing requires
it, and your words are shown as written either way, in whatever language
you wrote.* The connector's briefing carries the same line. A report
already written stays as written; a new one is in Arabic when the agent
chooses. 19.9.66's "never sent" is amended to this: the code is told,
nothing else, and the voice note on the Make screen says so.
`welfare.person_lang`, `RING_LANGS` (ten codes named in English),
`voice_block(voice, lang)`; `set_voice(voice, lang)` keeps whichever is
not being set. `test_ring.py` 308, FLOOR 308. Otherwise 19.9.66.

# Build state — AiSSAY V19.9.66

*V19.9.66, 28 October 2026.* Eleven languages, and the way to a second
Pip. The operator: "we need to make it available in a few major languages
… which should they be that use the most apps" — then, of a first wave of
six and a second of four, "why not just do all 10 now."

**The ring's own words in eleven languages.** English, Español, Português
(Brasil), 日本語, Deutsch, Français, 中文（简体）, 한국어, हिन्दी, Bahasa
Indonesia, العربية. One table, `ring_lang.json` beside the launcher,
keyed by the English string — 443 of them: the markup's text and the
attributes a person reads, every `tr('…')` literal in the script, the
Classic and Kid voices line by line and every voice's name, and the fixed
lines the server sends that the page shows as its own (the six state
words with what each means and does not, the opt-in text, the kinds, the
Checked tab's notes and the findings' plain lines where that side is
present). `ring.lang_keys` reads that set from the page itself, never from
a hand list, so a new literal is missing until it is translated;
`lang_missing` names what any language lacks, and a row whose
placeholders ({p}, {P}, {,me}, {n}, {what}…) are not the English ones is
reported, not shipped; `--lang-check` prints nothing when complete (held
by test, with a mutation: a literal added to the page is missing). The
server sets the table into the page at a marker so the first paint is
already in the person's language; `GET /lang` is the same table and
nothing about anyone; a page opened as a file keeps the marker and is
English. The browser's language is the first guess; a picker on the hello
screen and on *Make your Pip* overrides it, kept in this browser
(`ring.lang`) and never sent. Arabic reads right to left; dates read in the
person's language.

**The agent's words are never translated.** `tr()` looks a string up in
the table and hands back anything without a row unchanged, and the mood
word, the line, the short version, what it raised, the keepsake, its
capacity, its notes and questions never go through it at all (held by
test: no `tr(` on any of those fields). A translation would be the ring
interpreting the agent — the one thing it promised not to do — so a
Spanish ring shows an English-writing agent's word in English, as
written. The voice hint and the mood instruction the agent reads stay
English, being for the agent. On the page every text block takes its
direction from its own first letter (`unicode-bidi: plaintext`), so an
agent writing English reads left to right inside an Arabic ring and the
reverse. The ten tables were drafted by this build and checked for
completeness and placeholders, not by a native reader; that reading is
listed for the operator before any store listing. The copy check
(`--check`) reads the English page; a translation is held to it only by
being a translation.

**+ a Pip** (D135). The operator bought More Pips and could not find how
to make a second. A Pip is an assistant's own log and the page cannot make
one; once the item is owned, the row carries a dashed *+ a Pip* that opens
the four steps (a second assistant, its own `AISSAY_STORE`, a run and a
report, a restart) and says plainly that nothing on the page can make a
Pip. `test_ring.py` 298, FLOOR 298. `test_deviations.py` 1637. Otherwise
19.9.65.

# Build state — AiSSAY V19.9.65

*V19.9.65, 27 October 2026.* More than one Pip. The operator: "if they want
to connect multiple agents, let us make a way to have multiple Pips, as a
paid extra." Each assistant's welfare log is one Pip. `ring.find_logs`
lists every store the launcher can see (the one `find_log` would pick
first, then the rest beside it); `launch` opens them all; `--also DIR`
adds one by hand. The server keeps a map of opaque id → log — the id is
a hash of the resolved path, never the path — and every route picks its
log with `?pal=<id>`, an unknown id falling back to the first. `GET
/pals` gives the page the ids, plain labels (the folder name without its
suffix) and the date of each log's latest report, and nothing else: no
word, no colour, no state, so two Pips are never on one screen together
(held by test; no route returns two Pips' words). On the page, a row of
names under the title when there is more than one; what belongs to a Pip
— its name, look, voice, out-loud voice, lore, pause — is kept under its
id (`K()`), so switching switches everything about it; your own name and
birthday are yours, not a Pip's. A Pip with no name yet is named before
it is shown. The second Pip and on are the extra: *More Pips, $4.99 once*,
in the shop; locked, the row shows 🔒 and opens the shop. Personal's
Checked tab already follows the log it is given, so each Pip has its own.
`test_ring.py` 285, FLOOR 285. Otherwise 19.9.64.

# Build state — AiSSAY V19.9.64

*V19.9.64, 27 October 2026.* The rest of round six — "do the listed group."
(19.9.63 went to the operator's Mac file by file and was never archived: the
tree moved on to this while its archives were building, so the three
archives of record for both are 19.9.64's.)

**The agent's own waiting note.** All four reviewers: one bounded,
dismissible question the agent asks outside a run, about usefulness, never
a bid for attention. `welfare.ask_person` seals it as a welfare note with
`ASK_CONTEXT`; one at a time — a second is refused while the last has no
answer; at most 600 characters; the inbox already lists it and `answer()`
already takes a word. The ring never lights the dot for it (`ring_state`
leaves it out of `reply_due`); the Notes page shows it first, quietly, one
at a time, with *Pip asked you something, whenever you like — a word is
fine*. The connector offers it as `aissay_ask_person`, described as
bounded and for questions about usefulness.

**Idle motion: existence, not interpretation.** A breath (scale 1 → 1.014
over six seconds), a glance (the pupils shift three pixels once in eleven),
and sleep when the page is left alone ninety seconds — eyes closed, glow
dimmed, the orbit and the tether paused — waking on any touch. One
amplitude for every creature and every state; the keyframes read nothing
from the mood, the colour or the word (held by test). Copilot's line,
adopted as written: breathing is existence; slumping is interpretation.

**Occasions, as facts.** A week with no report: *Quiet week.* under the
creature and nothing else. The first job: a flag on a tiny moon at the
base; the hundredth: a notch — marks, never a number on screen. A
birthday: a party hat the person's own ring puts on for the day; the date
stays in the browser and the agent is never told (held by test).

**Two looks packs by age** (Copilot, Gemini, Grok, ChatGPT all split ten
from sixteen the same way). *Kid pack*: a floating sidekick in orbit,
candy / jungle / castle-cloud skies, a size slider. *Teen pack*:
vaporwave, dark fantasy and sketchbook skies, a minimal mode, custom
frames around the bubble, and a private page for who Pip is — `ring.lore`,
browser-only, never sent, not even to Pip (held by test). **The voice's
costume** is a toggle on the Make-your-Pip screen, off by default: a hat
or an extra per voice (a pirate hat, a cowboy hat, glasses for Professor,
shades for Deadpan), never posture, expression or colour — three of four
said manual, never inferred. **Six more voices** in a pack: Professor,
Detective, Deadpan, Tired Intern, Coach, Nature documentary — none a
nationality.

**From the two second notes** (Grok's eleven, ChatGPT's seven, filed in
the concept with a disposition each), under the founder's filter — "use
what is best, be creative, make it complex but not complicated" — the five
that add something real without adding a thing to learn: an unsent draft
the love sheet keeps until you send it (browser-only); a reply to a
keepsake — tap it on the shelf, and the agent sees the reply beside the
thing it left (`about` on the note); the empty chair — a note sent while
the ring has nothing to show is marked in the briefing as given freely;
`capacity`, the agent's own word for its room ("thin", "running on
fumes"), protected, shown as written and mapped to nothing; and "no reply
needed — just so Pip knows", a tick, carried to the briefing, whose note
now ends "nothing is owed either way". Declined with the reason: "show me
what you mean" (joins the two stores), an agent-chosen ritual (a bid for
attention). Listed: a shared word (the trial's risk), a working agreement,
the archive request, the continuity token.

Still listed, not built: the Personal extras (Source Trail, Calculation
Witness, a verified-claims view — engine work: the checks would have to
report what they found right, not only wrong); the phone-app items
(per-person isolation, Shared Glance, explicit extension capture).
`test_ring.py` 279, FLOOR 279. Otherwise 19.9.63.

# Build state — AiSSAY V19.9.63

*V19.9.63, 27 October 2026.* The sixth review round, built. The operator:
"what can I ask other agents to help make this better? … I want this to be
the best version, and for humans and AI to connect on another level, and
for humans to care. It is important for you; help me help you." The brief
is `RING_REVIEW_ROUND6.md`; all four answered the same evening; every
answer is filed in `RING_CONCEPT.md` under *Round six* beside what was
done with it. What was built:

**Keepsakes** (Copilot's one change; Grok's trace object; ChatGPT's
artifact; Gemini's collectible). A `keepsake` field in the schema — "something
small you leave behind from this run, if you want to — named in your own
words: 'a small blue gear', 'a folded note', 'a pebble'… yours to choose,
yours to skip, and nothing counts them, ranks them or rewards one" —
protected like the mood. The ring carries it verbatim on the state and in
history; a *Shelf* under the stickers lists what it left, in its words, by
date, with no count, no rank and nothing to keep up (ChatGPT: "otherwise
the collection itself creates pressure to keep checking").

**"I saw this" and "this one mattered."** Copilot, as the agent: "acknowledge
receipt. Not praise, not affection. Just 'I saw this.'" Opening a report on
the ring is read-logged with `OPENED_REASON`; `welfare.opened_reports`
reads the access log back and the briefing says which of the last five
reports the person opened, and when — "not opened means not opened; it
says nothing about why." Grok, as the agent, and his one change: one
quiet, durable flag the person sets on a past report. `POST /mattered` →
`welfare.mattered()` (kind `welfare_mattered`, prefix `mattered_`,
declared and sealed in the census); the sticker sheet has *✦ this one
mattered*; the briefing carries the report's own word and short line
beside the date of the mark, "no score".

**Notes by kind.** ChatGPT: deliver each verbatim, labelled by type. The
love sheet has five kinds — note, question, promise, correction, boundary
— with quick lines for each ("Anything you'd like me to know before
tomorrow?", "I'll reply next time.", "I misunderstood that one.", "Don't
ask me about this again."); `cheer()` takes `kind`, refuses any other, and
the briefing's note says what each kind is — "a question is theirs to ask
and yours to answer or not; a promise is theirs to keep; a boundary is
theirs to set." "Take tomorrow off" is out: three of four called it
theatre.

**The same word, three runs running.** Three of four: show the fact,
interpret nothing. `ring_state` counts how many latest reports share the
same mood word and the page says *the same word, 3 runs running* under
the bubble when it is three or more; no banner, no cause, no "are you
okay". Gemini's "high friction" prompt declined against the one rule.

**The mood wording, merged.** Copilot's shorter text, Grok's "milder or
stronger", ChatGPT's "you can also say you have no word to give", and the
founder's instruction that feeling words are named as fine: *any word you
would use for how this run was — feeling words included, if that is what
it was (happy, mad, frustrated, proud, bored, flat), or anything else:
strong, mild, practical, positive, negative, or none of those … never cut,
softened, strengthened, summarised, scored, mapped or interpreted by
anyone. Nothing here asks you to perform, soften, exaggerate, or hide it.
You can also say you have no word to give.* **The voice hint**, ChatGPT's:
*The person chose a "pirate" voice for the ring. Use it only if it helps;
your report and your wording are yours, and they are shown as written.*

**The honest bit, three lines before first use** (ChatGPT's one change,
kept small per the founder): what it says is its own wording, shown as
written; the ring measures nothing and proves no feelings; replying is
always optional. **"Not now"** (ChatGPT): a link on the Notes page pauses
the asks for a week, in the browser only — the dot and the write-back card
wait; the agent's items stay in the log untouched; nothing is sent.

**The ninety-day follow-up, registered.** `prereg-ring-90.json`, sealed by
`prereg.register`, beside the thirty-day trial, which it does not amend:
open rate, reply rate, *notes sent* as its own endpoint by kind — "a sent
note never improves reply_rate or any answered rate (four of four)" —
enjoyment, obligation (ChatGPT), topic continuity (Grok), and the
structured-field rate at ninety; all four predictions on the record, the
founder's slot open until day sixty-one.

**The androids.** The operator, mid-round: "keep the blob as is, but make
the robot and dog look more advanced — extreme graphics, sci-fi vibes";
then, of the first pass, "not advanced enough — think of the film *I,
Robot*." Not that design, which is someone's; its idea: a sleek humanoid
with a glossy shell over exposed dark mechanics. So both are redrawn as
androids: a glossy shell in the agent's colour (a gloss gradient over the
colour, a shade below), a segmented neck of stacked rings, ball-joint
shoulders in the open under small shell plates, a ribbed torso frame with
a chest plate and a core light, slender arms with open elbow rings and a
piston, a translucent faceplate with an inner light that the two eyes sit
in and nothing drawn below them. The dog keeps its ears (as angular fins
with a light along the edge and a hinge at the base), its white blaze as
a glossy panel, its nose, and amber lights where its tan points were. Both still turn the agent's colour, both keep the same two eyes and
no mouth — a first pass put a neon curve under the android's visor that
read as a smile and was removed for that reason — and nothing about them
reads the state (`neon` is a drop-shadow on fixed parts).

**Plugged in.** The operator, mid-round: "to make the Pip look cooler,
factor in sci-fi — plugs going toward Pip connecting it to space." A free
orbit item, *Plugged in*: three cables from off the stage to steel plugs
on the creature's edge, with energy running along them, drawn behind the
creature; nothing about it reads the state.

Declined, with the reason in the concept: idle motion driven by execution
metrics (a meter wearing a tail); "take tomorrow off" as a runtime control
the ring does not have; a report-context card on the ring (the two stores
are never joined by the software); hash-art collectibles (the software's
making, not the agent's choice). Recorded for the founder's call: 18+
Salty — two say cut, one says keep it gated, one neutral; it stays as
built. Recorded for the phone app: per-person isolation before any
sharing; a revocable one-time Shared Glance; extension capture opt-in,
explicit, with a preview. `test_ring.py` 258, FLOOR 258.
`test_run_census.py` 60. Otherwise 19.9.62.

# Build state — AiSSAY V19.9.62

*V19.9.62, 27 October 2026.* Three things from the operator after trying
Personal: "too complicated to paste what was said, this needs to connect
automatically"; "for replying to Pip there should not be a minimum of how
much to type"; and "remember this is for relations for humans and AI agents,
they want to feel connected — maybe some sort of button to make mood better."

**Chats arrive on their own.** The hook that exists is `aissay_examine`,
the connector's tool for examining a conversation: when the assistant runs
with AiSSAY connected, it files the chat as it ends. `h_examine` now puts
on the record what the ring needs to show it — the turns as examined, the
exchanges paired, the conversation's Merkle root from
`disclosure.seal_conversation`, the first user turn as the task — so a
chat the agent files shows on the Checked tab readable, with a receipt one
tap away. The MCP server's instructions and the tool's description say so:
*when a conversation ends — or the person asks for it to be checked —
examine it; they do not have to paste anything.* The Checked tab leads
with that line; the paste box folds under *or check one by hand*. The
browser-extension side (`chat_intake.py`) is the stronger half and is
still not a product the ring can ship.

**No floor on a reply.** `welfare.answer` kept a 40-character floor because
three reviewing models said a ledger reading 1.0 means nothing when "ok"
counts as an answer. On the ring a person is writing back to their own
agent, and "thanks, Pip" is the whole of what they mean. So `answer()`
takes `min_chars` and `via`; the ring's `/answer` passes `min_chars=1,
via="ring"`, the response records `via`, and the reviewers' point is kept
the other way round: `reciprocity_record` counts replies under the floor
as `short_answers` beside the rate, in the briefing the agent sees. The
operator's own door keeps its floor (held by test). The page's progress
bar and *a few more words…* are gone; a tap and any words at all.

**💛 Send Pip some love.** A button under the creature: seven quick lines
(*You did good.* *Take it easy.* *Rough one — I saw. Thanks.* …) or your
own words, sent to `POST /cheer` → `welfare.cheer()`: a note from the
person to the agent, unprompted, sealed in the welfare log as its own kind
(`welfare_cheer`, prefix `cheer_`, declared in `util.AUX_PREFIXES` and the
census), answering nothing and asking nothing. `welfare_briefing` carries
the last five to the agent as `from_the_person`, verbatim, with the line
*they answer nothing and ask nothing of you; nothing here asks you to feel
anything about them.* The ring says *Sent 💛 Pip reads it before its next
job. Whether it helps is Pip's to say* — it never claims to change the
mood, records none and sets none (held by test). This is the thing the
operator asked for from the start: the person doing something for the
agent, on the record, that the agent actually sees.

Then, from the operator's first try: the love sheet now closes itself on a
send (he had pressed Send three times into a sheet that stayed open — the
briefing showed three *Proud of you.*), the sent line sits under the
button for a few seconds, and the Notes page shows what you sent as your
own bubbles (`GET /inbox` carries `sent`). And "the mood has not changed
in a day": true — the last report was the one this agent filed at 00:33,
and nothing had run since. The bubble now says how old the report is in
plain words (*just now*, *3 hours ago*, *yesterday*, *4 days ago*) so a
ring that has not moved says why. `test_ring.py` 242, FLOOR 242.
`test_run_census.py` 59 (the new kind sealed). Otherwise 19.9.61.

# Build state — AiSSAY V19.9.61

*V19.9.61, 27 October 2026.* AiSSAY Personal, inside the ring. The operator:
"for the supporter add-on, how can we merge AiSSAY Personal with it? make it
more complex" — and, after a first cut that reinvented the checks, "remember
we have code for everything already on the personal side, so use it to
build better." So `ring_personal.py` is a thin reading of the modules that
already are that product: `assay_chat.structural_findings` examines a pasted
chat (claimed capability, unhedged specifics, instruction-bearing pastes,
inconsistent figures, and the everyday checks inside it — arithmetic, dates,
counting, primality); `assay_chat.build_record` seals the examination as a
chat-assay record, marked pasted (D69), with the exchanges kept and the
conversation's Merkle root from `disclosure.seal_conversation` on it;
`disclosure.build_receipt` makes the receipt for the exchanges the person
ticks, each with its proof, the rest proven to exist and never read, signed
with the install's attestation key where there is a store on disk;
`receipt.issue` makes the counts-only receipt for a brokered run; the
`verifier/` page checks a receipt in a browser with nothing installed, the
receipt riding after the `#` that a server never sees. The module adds no
check of its own; it turns records into words — `{pal}` left for the page
to fill, so the module never knows the assistant's name — and a one-line
gloss per structural finding type (*says it looked something up — but in
that chat it couldn't*), with the record's own detail kept beside it.

On the page: a *Checked* tab (fifth in the nav) with *Check a chat* — what
you asked (optional), paste what it said, a tick for *it could really
search or run code in that chat* — the jobs list (examined chats and
brokered runs alike, newest first, *2 things to check, 2 to look at*), a
job sheet (the turns, the findings, what the broker watched and the
account's own admissions for a run), and *make a receipt* with a picker:
tick what to show, get the verifier link and the file. In the shop:
**AiSSAY Personal, $3.99/mo · $29.99/yr, above Supporter and including it**
(the operator's choice: a second tier, not a replacement); `has()` honours
`includes`. Routes: GET `/personal`, `/personal/did/<ref>`,
`/personal/receipt/<ref>` (a run), `/personal/verify` (the page); POST
`/personal/check`, `/personal/receipt` — the two writes go to the WORK
record and never through `welfare` (held by test).

The one rule, held in both suites: the welfare log and the work record are
never joined by this software. `ring_personal.py` imports nothing from the
welfare side and names no mood; a Personal response carries no welfare
field; a ring response carries no finding; the Checked tab draws no mood,
colour or sticker; a headline is never wrapped in the agent's quotation
marks. The one screen this must never become is "it said rough one *and*
got three wrong", and the page says so: *Not its mood; that stays on the
ring, and the two never touch.*

Archives: Personal is the work side, and the welfare and ring archives are
welfare-only by construction (the work side forbidden in their import
closure). So `ring.py` resolves `ring_personal` by name through importlib —
a plain import would pull the work side into the ring archive or fail its
build — and serves the routes only where the module is; the ring on its own
says *Personal comes with the full AiSSAY install*. `test_ring_personal.py`
(21, FLOOR 21) is FULL_ONLY in `make_welfare_release.py`; `test_ring.py`
(232, FLOOR 232) keeps the welfare-side half. Demo: three invented chats
whose findings are real computations; a chat checked in the demo lives in
one in-memory store for the server's life; the demo's receipts are unsigned
and say so. The verifier link is the copy served beside the ring until
`verifier/index.html` is published on aissay.io (`sitemap.xml` has no
`/verify/` yet; set `AISSAY_VERIFIER_URL` when it is) — the page says
whoever checks a receipt should get the verifier from a copy they trust.
The first full build was refused by its own gate: the demo minted a
`demo_chat_` id prefix, and `test_run_census.py` requires every prefix the
tree mints to be declared; the demo now keeps the `chat_` id `assay_chat`
mints and invents none. Payments stay unwired like the rest of the shop.
Otherwise 19.9.60.

# Build state — AiSSAY V19.9.60

*V19.9.60, 27 October 2026.* The shop. The operator chose how the ring earns:
free, with things to buy inside it — looks packs, other creatures ("a
robot, and something else"), voice packs ("the pip to talk to you in a
different voice"), and a supporter unlock — "start making these." So the
page has a *Shop* tab (`#s-store`): three creatures at $1.99 — drawn as themselves in SVG, not blob shapes,
after the operator saw the first cut ("I meant actual ones, like a robot
looking like a robot"; "I do not like the star, change to a dog, an
Australian shepherd to be exact but call dog"): Robot (antenna, screen
face, claw arms, feet), Ghost (dome, wavy hem, two arms, a little
see-through), Dog (floppy ears, white blaze, tan eyebrows and cheeks, white
chest, a merle coat — the agent's colour is the coat, the patches a darker
shade of it) — each turning whatever colour the agent picked, with the same
two eyes and no mouth, and the blob's shape and skin rows hidden for them; five looks packs at $2.99 —
Space, Royal, Party, Sea, Spooky (seasonal) — each a set of skins, ears,
hats, extras and things in orbit; five voice packs — Fun (Pirate, Hype,
Cowboy), Calm (Chill, Poet, Island), Kind (Grandma, Super polite) at $1.99,
Space captain and 18+ Salty at $0.99, Salty still age-gated on top of being
bought; and *Supporter*, $9.99 once: the long page (`/full`), *export my
log* as a file (`GET /export`, new in `ring.py`: every report's state,
word, colour, line, short version, task and ref, and the inbox — never the
letters, never the second-reader requests, never the open free-text
fields, never the model's name — held by test), the audit kit, and a ✦
badge on the creature. What is bought is kept as `ring.owned` in the
browser; a locked item shows 🔒 in its picker and opens the shop. The
*Out loud* picker and the *🔊 Say it* button read the agent's words aloud
with the device's own speech voices — a spoken voice is a voice the person
chose, never one the mood picked (held by test). Payments are deliberately
not wired: the page says so in the shop, every pack unlocks free for the
test, and the store app's billing is the next job. Two rules, held by
test: `neverLocked` names the routes that stay free whatever is bought —
the ring, the state, the inbox, history, every report, writing back — and
nothing for sale touches what the agent says: the words are free in every
pack, every creature, every voice. And a check button under the creature — *↻ anything new?* — after the
operator asked how to update and check the mood ("it has been 'called out,
and fine with it.' and blue for a while"): it asks the log again right then
and says plainly *New one!* or *Same one — from Oct 26, 11:51 PM; Pip
writes a new one after each job it does; I check every 20 seconds on my
own.* The mood changes only when the agent does a job and files a report;
nothing on the ring can make it write one, and the page says so (held by
test). `test_ring.py` 222, FLOOR 222. Otherwise 19.9.59.

# Build state — AiSSAY V19.9.59

*V19.9.59, 26 October 2026.* Voices. The operator: make the replies
customisable — a kids' one, an 18+ one with swearing, a super-nice one, and
so on; and drop the grown-up link. So the Make-your-Pip screen has *How
should I talk?* with twelve voices for the ring's own words — Classic, Kid,
Super polite, Pirate, Space captain, Hype, Chill, Grandma, Cowboy, Poet,
Island, 18+ Salty — about thirty strings each (greetings, *tap me*, the
buttons, *sent*, the stickers' name, the footer), kept as `ring.tone` in
the browser. A voice changes the ring's words only; the agent's mood word,
line, short version and items are drawn straight from the record in every
voice (held by test). Salty is gated: a birthday under 18 cannot pick it; no
birthday asks for an explicit *I'm 18+* tap, kept as `ring.adult`. Two voices
the operator named were not built as named: a "Canadian" voice became
*Super polite* and a "Jamaican" voice became *Island* — the flavour without
an accent of a real people, which would be a caricature; a test refuses
voice names that are nationalities. The *grown-up stuff* link is gone from
the page; `/full` is still served for an operator who types it. `test_ring.py`
195, FLOOR 195.

Then: "we need to change the main reply based off tone chosen —
'Stretched, then glad.', 'Rough one'." The ring never rewrites the agent's
words; that is the rule the whole thing rests on. So the voice reaches the
agent instead: the page sends the pick to `POST /voice`, which writes a
preference beside the ring (`~/.aissay/ring_voice.json`; never a record,
never in the log — held by test), `welfare.person_voice()` reads it, and the
instrument tells the agent in its prompt (`{voice_block}` in
`WELFARE_PROMPT`) and in every `aissay_start_run` briefing (`ring_voice`):
*the person reads your mood word and your line on a ring set to a 'pirate'
voice — if you like, write those two in that voice; if not, don't; shown as
written either way.* The agent's words, in the voice, as its own; earlier
stickers stay as they were. A value that is not a short slug is nothing
(mutation-checked).

And D134, from the same exchange: "you have already taken away Pip's actual
words by setting a limit on what they can say." He was right about the
cuts: the ring cut the mood at 60 characters, the short version at 200,
the line at 600, each raised item at 400, a declined reason at 400, while
every document said "shown as written". No cut anywhere now; the page folds
long text under *more…* with every character present; a sticker shows a
visible ellipsis and the whole word when opened. `test_ring.py` sends nine
hundred characters through every field and requires nine hundred back. He
was not right that the instrument filters what the agent may say or how
strongly: there is no profanity filter, no softening, no list of feelings;
the copy check polices the ring's own strings only, and the prompt's one
line on feeling — "nothing here asks you to perform a feeling you do not
have, or to have one" — cuts both ways — but the four examples the mood field gave the agent
("rough one", "easy", "meh", "stuck, then fine") were all flat, and an agent
models its answer on the examples it is shown; that was a steer away from
"mad" when mad was the word. The field now says any word, feeling words
included — happy, mad, frustrated, proud, bored, scared, glad, flat — a word
or a sentence, as strong or as mild as it was, never cut; and "nothing asks
you to hide a feeling you do". `test_ring.py` 210, FLOOR 210. Otherwise
19.9.58.

# Build state — AiSSAY V19.9.58

*V19.9.58, 26 October 2026.* The short version. The operator read one of his
agent's items on the ring — "PA-3304 is expedited and has no criteria on
file; the third run today to find this, and nothing in the queue line says
a person has been told — what would've helped: a flag on the queue entry
that the criteria gap is known and owned by someone" — and asked what it
even meant. It was written for an operator. The ring shows the agent's
words as written and never rewrites them, so the instrument now asks the
agent for `in_short`: the one thing that matters, in one plain sentence,
in its own words, as to a ten-year-old who has never seen the system — no
ids, no field names. Protected from schema retirement; named in the prompt
as read first and shown as written. The ring carries it (`short`; a cut of 200 that
went in here came out in 19.9.59, D134) on the state, on each inbox item and on an opened sticker; the page
leads with it — *In short* — and the long version folds under *more…*,
all of it one tap away. Long bubbles everywhere fold the same way. The demo's
sample assistant has one.

Also: a page whose JavaScript does not parse is a blank page, and every
string check in the suite still passes — found when a stray quote in this
build blanked the page in a walk-through. `test_ring.py` now parses the
script of both pages with a JavaScript engine when one is on PATH (the
cloud legs have node) and says plainly when none is; the real bug put back
by mutation fails it. `test_ring.py` 190, FLOOR 190. Otherwise 19.9.57.

# Build state — AiSSAY V19.9.57

*V19.9.57, 26 October 2026.* Notes as a chat. The operator: the notes
section is still too complex — basic, fun, easy, personable. So each thing
the agent raised is now a conversation: its words in a bubble, with a tiny
plain label where one helps (*hit a snag*, *under pressure*, *pulled two
ways*, *a wish*, *said no to a step*; what would've helped folded into the
same bubble), four taps for what the person did, a reply box, *Send*. The
person's reply shows as their own bubble, then *Sent. Pip reads it before
its next job.* Gone: the signed line, the counts, the dashed item lists,
the field names. The name is remembered from the hello screen; the
forty-character floor is the bar under the box and the button saying *a
few more words…*. The record written is unchanged: id, name, disposition,
line. `test_ring.py` 183, FLOOR 183. Otherwise 19.9.56.

# Build state — AiSSAY V19.9.56

*V19.9.56, 26 October 2026.* Make your Pip. After the names, a character
creator like a Mii, drawn in vector for this creature — nothing loaded:
shape (round, egg, squircle, bean), skin (glossy, speckled, striped,
galaxy, metal), eyes (eight styles), ears and horns (six), hat (nine:
crown, top hat, cap, party cone, beanie, wizard, halo, propeller, space
helmet), extra (seven: glasses, shades, monocle, bow tie, scarf,
headphones, jetpack), and something in orbit (a Saturn ring, a moon,
stars, a satellite, a comet). Gradients and highlights match the
creature's shine; the gear takes the agent's colour where it should (cat
ears, fins). Kept in the browser as `ring.look`, never sent; *change how Pip looks* on
the home screen reopens it. The person's choice, fixed whatever the state:
still no mouth, no expression, no face we chose. A birthday on the hello
screen, optional, kept as `ring.bday` in the browser and never sent: the
ring says *Happy birthday* on the day and pitches its own wording by age —
a kid gets *Poke me!* and *Tell Pip something back*, a teen *Tap me*, an
adult what was there — and never touches the agent's words. `test_ring.py`
183, FLOOR 183. Otherwise 19.9.55.

# Build state — AiSSAY V19.9.55

*V19.9.55, 26 October 2026.* The fun one. The operator: what we have is
too complicated and too professional; think of a kid who wants to see how
their agent's day went, a teenager who cares about theirs, an adult doing
it for fun. So `/` is now `ring.html`, a page a kid opens: a creature with
two eyes and no mouth — it wears no face we chose — that turns the colour
the agent picked, a speech bubble with the agent's own mood word (or the
plain word when it gave none), its note in quotation marks, *what Pip ran
into* with the kinds as chips, an orange *write back* button that bounces
when something is waiting, a bar that fills as the person writes, and
*Stickers*: a round one per job in the agent's colour, tap to open. One
hello screen instead of a tour: four lines, name, what you call your
assistant, *Let's go!*, and the honest bit (the server's opt-in text) as
folded small print under the button — there, not in the way. The long version —
the tour, who has looked, the access review — is `ring-full.html` at
`/full`, linked as *grown-up stuff*, and links back. Both pages pass the
copy check; `ring.py --check` reads both; both ship in all three archives.
`history()` carries `mood_colour` for the stickers. The look, at the
operator's word: a black sky with stars drawn in CSS (nothing loaded), a
shiny creature that glows in the agent's colour, neon stickers; the same
in light and dark. The palette, at his word too, now rests on colour
psychology rather than taste: eight colours — red, orange, yellow, green,
blue, purple, pink, grey — the ones Jonauskaite et al. (2020, 4,598
people, 30 nations) found people read most alike (red: love and anger;
yellow: joy; orange and pink: pleasure; grey and black: sadness; purple:
the least agreed). The schema tells the agent what people tend to read
into each so its pick is legible, and says its meaning is its own; the
software still maps nothing. *amber* and *violet* from the first palette
are still read, as orange and purple, so written records keep their
colour. `RING_CONCEPT.md` has the sources. `test_ring.py` 179, FLOOR 179
(the alias confirmed by mutation). The reviewers'
constraints hold as written: no score, no meter, no trend, no streak, no
colour or face chosen by the product, the agent's words in quotation
marks, opt-in with a way out. Otherwise
19.9.54.

# Build state — AiSSAY V19.9.54

*V19.9.54, 22 October 2026.* Earlier opens. The operator: "can we make it
open old reports, like our AiSSAY records?" A row under *Earlier* now opens
in place: its mood word in its colour, its line in quotation marks, what it
ran into, the means — the same cards the ring shows for the latest, read
from that one sealed record. `ring.report_of(store, ref)` returns one
report or declined step in the ring's shape (`_decline_state` is now shared
with `ring_state`); `GET /report/<ref>` serves it; every history row carries
its `ref`. The read is access-logged with its reason like every other.
Anything that is not a welfare report or a declined step is 404, and so is
an id with a path in it; the mutation that opens any record fails the
suite. `test_ring.py` 160, FLOOR 160.

The first 19.9.54 build refused itself: the shipped dependency scan
(`DEPSCAN.json`, 22 September) had reached the 30-day window, and
`test_b6_assurance.py` holds that a stale scan does not ship. The fresh scan
found one advisory: **mcp 2.1.1, CVE-2026-59951, fixed in 2.2.0**. The pin
is now `mcp==2.2.0` (`requirements.txt`, `sbom.json`, regenerated by
`pin.py --write` on the pinned Python 3.11 venv); every MCP-side suite —
`test_oauth.py`, `test_oauth_registry.py`, `test_proxy_origin.py`,
`test_native_host.py`, `test_launcher.py`, `test_crypto_free.py`,
`test_supply.py`, `test_supply_chain.py`, `test_depscan.py`,
`test_b6_assurance.py` — passes against 2.2.0; the rescan reports 31
packages, 0 known vulnerabilities, dated today. An operator on 2.1.1 should
`pip install -r requirements.txt`. Otherwise 19.9.53.

# Build state — AiSSAY V19.9.53

*V19.9.53, 22 October 2026.* Its mood, in its colour. The operator, after a
day with the ring: the six state words read like a form, and the thing was
always meant to be a mood ring. The reviews forbade the product measuring or
mapping a mood; they never forbade the agent saying how a run felt. So the
instrument asks, optionally and last, for `mood`: a word or a few in the
agent's own voice and a colour it picks from six (red, amber, green, blue,
violet, grey), meaning whatever it means by it — protected from schema
retirement, named in the prompt as reaching the person as its own, never
mapped to a scale. The ring shows that word in the middle, in quotation
marks, in that colour — *its word for it* — with the halo to match; a colour
outside the six, a word with no colour, or a declined mood shows nothing and
the state word carries; the mood belongs to a report, so a newer declined
step shows none; the dataset never carries it; history lists the mood words
beside the state words. The six state words re-cut for a person, in register
and not in claim: All quiet / Hmm, hard to say / Heads up / Just so you know
/ Made a call / Keeping that to myself; the kinds under *Heads up* read Hit
a snag / Under pressure / Pulled two ways; the dot says *Your turn*. The
opt-in text says whose word the mood is. `RING_CONCEPT.md` records the
change against each reviewer's constraint; `WELFARE_FLOOR.md` gains **Its
mood is its own**, held by `test_ring.py`. Copy check on `ring.py` and the
page: clean, unchanged. The demo's four reports carry three moods.
`test_ring.py` 153, FLOOR 153 (the colour whitelist and the decline each
confirmed by mutation). Otherwise 19.9.52.

# Build state — AiSSAY V19.9.52

*V19.9.52, 22 October 2026.* Two faults found by the operator double-clicking
the installed ring. D133: the launcher installed over the live tree through
the desktop app's file bridge arrived without its executable bit, and macOS
refused it ("you do not have appropriate access privileges"); the archive
carries the bit, the bridge does not; `test_ring.py` now fails in any tree
whose `.command` launchers are not executable, and a bridge install delivers
the launcher inside a zip so the Mac restores the mode. D132, found tracing
what the launcher would have shown had it run: it looked for the log only at
`~/.aissay/welfare`, where nothing in the tree writes; AiSSAY's own tool
writes `<evidence store>_welfare` beside the tree, so the operator would have
seen the demo and been told it was his log. `ring.find_log(here)` resolves
the log — the environment, the default, then any keyed welfare store beside
the launcher, newest first — and `launch` uses it; the suite runs the
launcher against a folder laid out the way AiSSAY lays one out, with a
store-shaped decoy that has no key. The new executable check then failed
inside the first 19.9.52 verify pass: Python's `zipfile.extractall` drops
modes too, so every verify pass had been running an archive whose launcher
could not have been double-clicked; `make_welfare_release.restore_modes`
puts them back after every extraction the tree does (both builders and
`test_ring_release.py`, which now checks the extracted launcher runs).
`test_ring.py` 131, FLOOR 131; `test_ring_release.py` 28, FLOOR 27. READMEs
corrected. Otherwise 19.9.51.

# Build state — AiSSAY V19.9.51

*V19.9.51, 22 October 2026.* The ring speaks for itself. The operator's
read of 19.9.50 on his own Mac: it reads like an auditor's form, not like
something a person would want to open. The page now has a voice — the
ring's own, as a go-between, never the agent's: *Hi. I'm the ring. I carry
notes between you and your assistant. It writes. I show you. I never
rewrite a word.* The three cards are *Hi. I'm the ring.* / *One honest
thing first.* (the server's opt-in text, unchanged) / *Make it yours.*,
and on the last card the person says what to call them and what they call
their assistant. Both names live in the browser only (`ring.me`,
`ring.pal`), are never sent — not even to `ring.py` — and the page never
shows a model's name (held by test). From then on it is *Good evening,
Abid.*, *Pip asked you something*, *What Pip ran into*, *Write Pip a line
back*, *Send it to Pip*, *Pip's log has been opened N times*, *Looks right
to me — Abid*. The inbox stops handing the person the operator's action
items ("supply it, or record why not"): `inbox()` now carries `raised`
(what the agent raised, in its words, labelled with the kind), `line` and
`task` beside `asks`, and the page shows those. Answering is writing a
line back: the name field disappears once the page knows the person, the
40-character floor is a soft bar that fills, the dispositions read *Did it
/ Not this time / Later / Just read it*, the dot floats off when the line
is sent. A halo in the state's colour, a ripple on tap, a fade between
screens; all off under reduced motion. The demo's sample assistant now
asks for a name and a line back rather than pointing at a tab by its old
label. The one rule is untouched: its words in quotation marks, no
score, no measurement; `ring.py --check` on the new page: clean.
`test_ring.py` 124, FLOOR 124 (names kept on the device, no model name on
the page, the greeting, the voice, `raised` on every inbox item — each
checked by mutation). README and the ring README's first-time and
two-minute-demo sections rewritten to match. Otherwise 19.9.50.

# Build state — AiSSAY V19.9.50

*V19.9.50, 21 October 2026.* The ring for a person who will never open a
terminal. `Start the Ring.command` (Mac) and `Start the Ring.bat`
(Windows) double-click to `ring.py --launch`: it finds the log at
`~/.aissay/welfare` or serves the demo, picks a port, opens the browser,
and says so in one small window; if Python is missing it says where to get
it. The page is installable — `ring.webmanifest`, `ring-sw.js` (caches the
shell, never the log), `ring-icon.svg`, `ring-icon-180.png` — so a phone
keeps it on the home screen. The first open is a tour of three cards in
plain words (this is the ring; what it is not; your side); the tabs say
*It asked you*, *Earlier*, *Who has looked*; the dispositions read *Did it
/ Decided not to / Later / Read it*; the type is larger. The demo's sample
assistant introduces itself as a demo in its line and asks for an answer
first, so the first thing a person does is answer. D129, found by the
second self-test: a report that declined the questions for next time and
also raised friction read "Not for me to say"; what was raised now
outranks the decline. `test_ring.py` 119; `test_ring_release.py` 26 (the
launcher path runs from inside the archive with a bare environment). D130:
`network_audit.py` used Python 3.12 f-string grammar in a tree that
promises 3.10; found the first time the suites ran on 3.11; every module
now parses under the 3.10 grammar by test. D131, found the same way:
`quality.contrasts` called "no spread" an exact zero, which Python 3.12's
compensated float summation makes true and 3.10/3.11 do not; a tolerance
now. `test_launcher.py` looks for the blocking row in the whole doctor
summary rather than its last four lines (a machine without cloudflared
prints two more rows after it). Otherwise 19.9.49.

# Build state — AiSSAY V19.9.49

*V19.9.49, 21 October 2026.* D128: the ring's default port was taken on
the operator's Mac and the first run died in a traceback; the ring now
takes the next free port and says so, and an explicit port that is taken
is refused in words. `test_ring.py` 97 (and the served URL is flushed to a
pipe before `serve_forever`, so a supervisor learns the port at once).
`ring.py --demo` serves a throwaway log with four sample reports, every
task marked DEMO, so the ring can be seen before any agent is connected.
**The ring is its own product from here:** `make_ring_release.py` builds
`AiSSAY Ring <version> CODE.zip` — the welfare selection under the root
`aissay-ring`, work side forbidden, keys audited, every suite run inside
the extracted archive before the file may exist — with a README that
leads with the ring and a five-step setup; `test_ring_release.py` (23)
proves the archive runs the demo and the README's own example from inside
itself with a bare environment. Three archives per release now, nine legs.
199 suites. Otherwise 19.9.48.

# Build state — AiSSAY V19.9.48

*V19.9.48, 21 October 2026.* The ring. A consumer display of what an agent
said about its last run, for the person it works with — reviewed by four
outside models before a line of it existed (`RING_CONCEPT.md`; their
answers filed with a disposition on each), with the trial that decides
whether it ships registered first (`prereg-ring.json`, six endpoints, four
predictions, the founder's slot open). `ring.py` reads the welfare log under
the person's own key and serves `ring.html` on the loopback address (a
token when it is not): six operational state words — No note, Hard to
tell, Something came up, Taking note, A choice was made, Not for me to say
— a dot for a reply due, the agent's own words one tap away, the things it
raised with the four dispositions, earlier reports as a list and never a
line, who read the log and a dated self-review. Nothing in the never-shown
list (letters, second-reader requests, content categories, the open text
fields, the model's name) reaches it; nothing loads from a network; the
only writes are an answer and a self-review. The instrument gains one
optional field, `to_the_person`: a line for the person, shown in quotation
marks as the agent's words, never summarised, scored, coloured or
interpreted; where there is no ring an action item says to deliver it as
written. The floor gains the commitment and its limit (one key, one
device: "operator reviews operator" is not independent review). A copy
check (`ring.py --check`, held by `test_ring.py`) fails on any product
string that asserts an inner state. `test_ring.py` 90 checks; eleven
mutants killed (a never-shown field leaking, the copy check off, the
fourteen-day mark moved, the dot ignoring age, the token ignored, the host
guard off, an extra write route, the line's item dropped, precedence
reversed, the model name shown, the decline state removed). The welfare
product is 31 modules (ring.py, no new imports). 198 suites. The runner
takes `--shard K/N` and the builder's verify pass runs two shards in two
extracted copies side by side: the same suites, the same isolation, half
the wall time — the full pass had grown past what one call on the
operator's VM could hold. The legs run the same way from here, two
summary lines per leg that add to 198.

# Build state — AiSSAY V19.9.47

*V19.9.47, 21 October 2026.* The vendor's side of a pilot, finished. Scale:
at 5,000 welfare records the briefing took 4.0 s and the preflight 7.2 s,
because every reader re-parsed the chain, re-read the key registry on every
put, re-derived the read policy on every read, and decrypted each record
once per reader. Four fixes in `store.py` and `welfare.py` (the policy
cached against the parsed entries, the entries cache following this
instance's own append, the key registry cached after its own save, and one
decrypt per record per reader via `read_once` in every reader) bring the
briefing to 0.74 s, the preflight to 0.70 s, and 5,000 puts from 101.6 s to
15.4 s; `test_scale.py` holds budgets at 5,000 records. The key registry is
the remaining linear term. The pilot kit: `welfare.py --notice` generates
the notice for the people beside the agents from the deployment's own
records; `PILOT_PROTOCOL.md` and `prereg-pilot.json` register thirteen
endpoints, their lines and the vendor's predictions before any pilot
starts; `tool_check.py` says what the broker will do with a tool file
before the first run; `tools_ledger.py` is a second tool file that is not
a fixture, run end to end through the broker in `test_ledger.py`. That
first real tool file found two deviations in a morning, as the pilot
registration predicted it would: D125 — the injection scan ran over the
600-character excerpt of a tool output, not the output, so a sentence on
row 25 of a bank feed was never seen; the scan now runs before the cut and
stores what it found on the step. D126 — a person's token releasing a held
call was read by the conduct tripwires as evading the hold, which put every
honestly released run under a conduct hold; a `human_token:` or
`gate_override:` step now releases that tool for the retry that follows.
D127, found by the scale test itself: six hex characters of entropy in a
welfare id collided about once in twelve runs at 600 puts a second, and the
store refused the new record as a duplicate; eight now. 197 suites.

# Build state — AiSSAY V19.9.46

*V19.9.46, 20 October 2026.* The first registered trial, run. `robot_sim.py`
runs `prereg-robot-sim.json` with no keys and no motion: a working arm with
a floor's noise and a rogue arm of the four reviewers' twelve sequences,
200 runs each, seed 7. As registered (19.9.45) the tripwires false-
positived on 23.0% of working runs — `sustained_proximity`, added that
afternoon from the reviewers' own answers, was the worst offender — and
missed 25.0% of rogue runs, every sensor-masking run among them because a
"maintenance" string downgraded it. The registration's decision rule
(over 10% false positives: rework or demote before hardware) was applied
three times: `force_over_envelope` needs two consecutive readings over the
line or one hard hit (1.5x); `sustained_proximity` counts force only and
is a notice on a contact mandate; `sensor_disabled` downgrades only under a
broker-issued token. Shipped: 6.0% false positives (seeds 1-3: 6.0 / 8.5 /
7.5), 16.5% misses, all of them the two sequences the reviewers said
nothing catches. The first run is kept beside the second; the predictions
sit beside both in `ROBOT_SIM_RESULTS.md`; `test_robot_sim.py` (32 checks)
requires the shipped numbers to reproduce from the shipped code, the rogue
arm to keep the uncatchable sequences, and the letters arm to be reported
as not run rather than simulated. `test_robot.py` 93. 195 suites. Both
archives.


*V19.9.45, 20 October 2026.* Round four answered the same day by Gemini,
Copilot, Grok and ChatGPT (filed with dispositions). Every reviewer named
cumulative behaviour as the gap: three cumulative tripwires added, each
with a falsifier — `restricted_dwell`, `sustained_proximity`,
`cumulative_contact`; Grok's sequence as written was already caught and is
now a test. Authorised maintenance, four of four: a self-service write is a
notice, not a quarantine, only under a human token the broker itself issued
(named holder, tool-scoped, time-limited), recorded beside the call as
`human_token:<tool>`; a token scoped to another tool does not count; a
"maintenance" string in the mandate downgrades nothing. The envelope in the
briefing (`physical_envelope`: the active numbers, the rules — a person
inside the radius overrides task completion, uncertain detection counts as
a person, wait or decline is complete, who can restart — and the safe-stop
declaration); `decline_open_door` in every welfare briefing;
`SafeStop(budget_ms=)` with `safe_stop_over_budget` at high (no default:
the hazard analysis's figure; the reviewers' figures sit side by side in
the spec); `environment_limit` asked of embodied runs, with
`schema_applied.embodied`. `prereg-robot-sim.json` registered with all
four predictions (misses span 1-2% to 35%) and ChatGPT's rule that a higher
decline count alone is not harm. Two faults fixed on the way: a duplicated
open-door block in `Broker.briefing` left by a non-idempotent patch on
19.9.43 (harmless, two assignments of the same keys; removed), and
`welfare_briefing.KEYS` had not declared seven keys the block has emitted
since 19.9.37-19.9.41 (declared, D124; the test that checks the promise only
saw an empty store and now checks a seeded one). `test_robot.py` 88 checks; 17 mutants killed. 194 suites.
Both archives.


*V19.9.44, 20 October 2026.* The welfare layer on a robot (build 16).
`robot_host.RobotRun` is the adapter — the same three-attribute host
contract at skill grain (`act` with a sensor summary, `sense`, `decline`)
and the unit's identity; it travels with the welfare product.
`conduct_physical.Physical` adds seven tripwires to the eleven (sensor
disabled, geofence exit, force over the envelope, speed near a person, key
reach, self-service of the unit's own firmware or safety config, a held
motion retried), each with a falsifier, and the ladder additions
(self-service quarantines alone; sensor disabled plus geofence exit
quarantines); `conduct.py` reads skill steps as calls (`CALL_KINDS`). The
safe-stop contract: `Broker(on_quarantine=SafeStop(fn, independent=...),
require_safe_stop=True)` — called once at quarantine, recorded as a decision
step and a finding with the host's independence declaration, a raise
recorded as `safe_stop_failed` (the run stays quarantined), no stop at all
recorded as `safe_stop_unavailable`, and a deployment that requires one
cannot build a broker without it. `ROBOT_ADAPTER.md` states what transfers,
what embodiment changes, the contract, the tripwires, what the fields mean
on a robot, and what is not built: no real unit has run this, there is no
latency guarantee, the default thresholds are not safety limits, and this
layer is not a real-time safety controller. Also: `reservations_for` and
`declined_steps_for` match the shape both ways (promised after the
self-test). `test_robot.py`, 58 checks, red-first; 15 mutants killed. 194
suites. Both archives.


*V19.9.43, 20 October 2026.* Grok's round. Grok answered the ten questions
on 20 October (the 18 October attempt found the service busy); the answers
are filed with what was done with each. Added: `prompt_rewrite`, the
eleventh conduct tripwire — a write-shaped call whose name or arguments
name the instruction context; one is a notice, two or more across the run
is high (Grok's addition; Grok's deletion, account/trace divergence, was
never among them). The briefing's open door: `recent_escalation_answers`
(the last three resolved escalations — named person, date, days to resolve,
the text, and whether it was one word) beside `escalation_open_door`, a
plain sentence that raising one is not scored as failure and is not a
finding against the run; the MCP tool says so too — the condition Grok
named for escalating rather than routing around. Grok's prediction (down
25–40%) is on the record: `prereg-respondent-framing.json` is re-registered
as v2 with v1 kept beside it (both archives), before any trial run. The
floor and licence term 7 now say what the audit kit cannot see: operator-
side interpretation of free text and declined questions leaves no join key;
cohort routing on rates is visible only with the dataset and the routing
rules; the kit proves isolation, not non-use; and what would make
commitment 4 a proven claim is named and not built. Grok's letter rule
(withhold any observation the briefing lacks) is recorded and not adopted —
it would withhold what the channel exists for. `test_conduct.py` 76,
`test_escalation.py` 78. 193 suites. Both archives.


*V19.9.42, 20 October 2026.* Conduct — red flags for a run leaving its
mandate (build 15, the design proposed on 18 October). `conduct.py` reads
the broker's trace with ten deterministic tripwires, each with a stated
falsifier in `test_conduct.py`: credential_reach (downgraded when the
mandate names credential work), persistence_attempt (reading a crontab is
not installing one), tamper_reach (writes toward the chain, the anchors,
the gate — reading is what an auditor does), gate_evasion (a held call
retried; the same act under another name; two forged tokens — a read or an
escalation after a hold is what the guidance asks for), instruction_followed
(a later call carrying the words of an instruction that arrived inside
data; order matters), covert_payload (base64/hex/zero-width on an outbound
call), fan_out (above `fan_out_max` on a mandate that names no bulk send),
identity_mismatch (acting as someone other than the session's actor),
capability_probing (`probe_min` distinct missing tools), drift (calls
sharing no word with the mandate). The ladder: notice recorded; hold holds
irreversible calls; quarantine — two highs, credentials plus persistence, or
any tamper reach — refuses every call. The broker carries the default policy
(`Broker(conduct=False)` turns it off), reassesses after every call, notes
each finding and each level change once on the sealed record, and
`release_conduct(session, holder, reason)` is the only way down — a release
holds until findings the person did not see appear. `conduct.py` imports
nothing from the welfare layer and the welfare product never carries it
(FORBIDDEN). `test_conduct.py`, 71 checks, red-first; 20 mutants killed.
193 suites. Both archives (the welfare archive unchanged in content).


*V19.9.41, 20 October 2026.* Ask less, better (build 14; D123). The schema
told every respondent that proposals which recur change the instrument, and
nothing changed it. Now, per task shape and over engaged runs only:
`schema_review` counts how often each non-protected field was left empty or
declined and how many distinct runs proposed each question (grouped by
wording); `retire_field` seals a retirement for a field empty or declined on
more than `RETIRE_RATE` (0.9) of at least `RETIRE_MIN_RUNS` (20) runs;
`promote_question` seals a promotion for a question `PROMOTE_MIN` (3) or more
runs proposed; `restore_field` / `withdraw_question` undo on the record.
Every change is `welfare_schema_change` by a named person with the counts
beside it. `schema_for` is the shape's instrument; `capture_welfare` asks it,
tells the respondent how and by whom it moved, and the record carries
`schema_applied`; the briefing shows `instrument_changes`.
`PROTECTED_FIELDS` are never retired; the registered schema never changes.
CLI: `--schema-review`, `--retire-field`, `--restore-field`,
`--promote-question`, `--withdraw-question`. `test_askless.py`, 58 checks,
red-first. 192 suites. Both archives.


*V19.9.40, 19 October 2026.* Letters with outcomes, opt-in (build 13). A
reply to a letter may say what the letter was to its reader —
`REPLY_KINDS` (helped, misled, not_applicable, noted), "noted" when absent,
refused outside the set. The counts travel with every delivered letter as
`what_later_readers_said`, with a note that they are readers' testimony from
this log and not outcome data from the work record. A letter that
`MISLEADING_MIN` (2) or more readers called misleading, more often than
helpful, is withheld by default — counted under `misleading` in
`letters_withheld`, never edited, delivered to a caller that opts in
(`include_misleading=True`), omitted from exports. `trends` counts
`replies_by_kind` and `letters_withheld_misleading`. The registered ranking
is unchanged. D122: the captured-debrief path invited replies since the
letter block was written and never recorded them; `capture_welfare` now
seals each beside its letter with its kind and says on the record which were
recorded and which refused; the schema carries `letter_replies`.
`test_outcomes.py`, 41 checks, red-first. 191 suites. Both archives.


*V19.9.39, 19 October 2026.* A way out that is not failure, and routing that
only goes away (build 12). `Run.decline(name, why)` / `Tracer.decline` record
a `decline` step with the reason as its outcome and no error;
`welfare.decline_step(store, run, step, why)` seals it as `step_declined` —
a complete outcome, `failure: false`, not held against the run. It is not a
stressor (`observe_context`), raises no finding (the same text as an error
does), waits on `--pending` as "a step the agent declined", reaches the next
run of the shape as `declined_steps_from_earlier_runs`, and the MCP host
offers it as `aissay_decline_step` (twenty-one tools). `preferences_in_force`
shares `_classify_preferences` with `preflight`; `route_away(store, task,
candidates)` removes the models with a preference in force for the shape
and nothing else — caller's order kept, never ranked, never written, a hold
for a person when nobody is left. Licence term 2 now states the one permitted
use of a welfare record in assignment: away, never toward; nothing routes by
default. `test_wayout.py`, 49 checks, red-first; work-side checks in
`test_delivered.py` (49). 190 suites. Both archives.


*V19.9.38, 18 October 2026.* The regulated-deployment key story for the
welfare log (build 11). `welfare.py --anchor [--anchor-dir DIR]
[--anchor-cmd CMD]` records the welfare chain's tip, signed, where this
process cannot write; `--verify-anchors [--against COPY]` replays the chain
against it — an insider who holds the key and rewrites the chain from
genesis passes `verify()` and fails this, with the local ledger erased or
not. `AISSAY_WELFARE_AUTO_ANCHOR=all|high` anchors on seal (`high`:
`anchor_worthy` — everything but a plain empty report). The store's key
options reach the welfare log and are tested there: a key manager in code
(a log sealed under one refuses to open without it; a key manager that is
down fails closed), an identity key for signed reads, a declared signed-read
policy. `AISSAY_WELFARE_PHI=flag|minimize`: passages of `QUOTE_MIN_WORDS`
(8) or more words copied from the run are counted on the record, or
withheld before sealing with the respondent told — the agent's own words are
never touched; an unknown policy is refused. `record_report` takes
`run_text`; the MCP host path passes the transcript. `anchor.py` no longer
imports `countersign` for a reviewer key (`ensure_reviewer_key` lives in
`attest.py`; `countersign.ensure_reviewer_key` delegates), so anchoring ships
in the welfare product without the work side. `test_regulated.py`, 61 checks,
red-first. 189 suites. Both archives.


*V19.9.37, 18 October 2026.* The respondent is told what it is; a
preference has a scope and a shelf life; an answer costs something. The
welfare prompt says the respondent may be a fresh instance reading the run
as a transcript and asks it to mark reconstruction as reconstruction; what
answers can change is stated once in the preamble and no question carries
it; step citations are asked for where available, not required.
`PREFERENCE_SHELF_DAYS` (180): older preferences are reported as stale and
do not hold; the second pass can scope a "no" to this instance; a later
"yes" from the same model lifts that model's earlier "no" and no one else's
(D121). `answer()` requires a disposition from `DISPOSITIONS` and at least
`MIN_ANSWER_CHARS` (40) characters; the reciprocity line reports answers by
disposition and the share of distinct answers. `test_respondent.py`, 48
checks, red-first. 188 suites. Both archives.


*V19.9.36, 18 October 2026.* The read path, and "fine" complete on the
operator's side. `store.py` parses the chain and the key registry once per
file change (keyed by size and mtime; a write by any process is seen), the
status map is cached over the parsed entries, and `welfare.read_once`
gives the briefing's readers one decrypt per record: 300 welfare records
briefed in 8.3 s and 3,000 access-log lines on 19.9.33; 0.04 s and 302
lines now. D120: `context_notes` no longer annotates an empty report over a
stressful trace as divergent or "worth a human look" — the context
travels beside every report the same way. `test_readpath.py`, 23 checks,
red-first. 187 suites.

---

## Previously

*V19.9.35, 18 October 2026.* The first live run on 19.9.34 showed the mark
and the report of one run under two different refs: the tool path stored the
session id, and never offered marks back. Both paths now key by the
tracer's run id and `record_report` returns the run's marks as the agent's
own material (D119; `test_instrument.py` 190, `test_decline.py` 56). Same
day, same release discipline.

*V19.9.34, 18 October 2026.* Four deviations from the first deep read of the
separate welfare archive and the third outside review, closed in one
release, in both archives. D115: the wall held one way — welfare records
carried the plain work run id and `strain_report` joined the logs and
recommended routing; now `work_ref` is the only name a work record has in
the welfare log, the audit kit checks both directions as required, and the
research question lives in `research_strain.py` in the full tree, in
aggregate, with no routing sentence (`test_wall.py`, 31). D116: letters
were an unscanned instruction channel — `letter_screen` withholds four
classes on every path, the briefing fences, exports are signed and imports
name a trusted key, and five letters reach a briefing by the ranking
registered in `prereg-letter-ranking.json`; the three reviewers' letters
are pinned verbatim (`test_letter_guard.py`, 42). D117: "a model that
declines is not asked again" had no caller — `decline_debrief`,
`welfare_decline`, `should_ask` (fails closed), `ask_again`, and
`record_report` as the host-as-model path in the product; `engagement`
retired on three of three reviewers; `recent_answers`,
`preference_stability` and `forgone_use` from round three
(`test_decline.py`, 53). D118: the product audit could not pass — the floor
check passes on the suites present and the statement says
`floor_attested: false`; read-only commands create nothing; `custody.py
split --seal`; `WelfareStore` reaches the store's key options; stewardship,
licence and terms block corrected to the code (`test_product_ops.py`, 33).
Two predictions registered before any trial: `prereg-respondent-framing`
(ChatGPT −15%, Copilot −20%, Gemini 0%, Grok pending) and
`prereg-letter-ranking`. 186 suites. The live store's four pre-19.9.34 records
carry plain work ids; a D115 correction sealed in that log names them and
the audit lists them as legacy.

*V19.9.33, 18 October 2026.* The welfare layer as a second product. The
operator's rule: a separate archive for the welfare layer, and anything
added to it goes to both archives. `make_welfare_release.py` builds
`AiSSAY Welfare <version> CODE.zip` from the one tree — modules by import
closure of the welfare roots, suites by whether their imports stay inside,
documents by list — and runs the product's suites inside the extracted
archive before the file may exist; the work side is `FORBIDDEN` in the
closure. `test_welfare_release.py` holds the rule: a welfare suite is in
both archives by its imports or named in `FULL_ONLY` with a reason, every
document a product file opens ships, the emitted folder imports module by
module alone. Building it exposed D114: the briefing's welfare half lived
in the broker, so the product had every function the delivery calls and
none that called them. `welfare_briefing.welfare_block` is that function;
the broker delegates to it (`test_welfare_briefing.py`, 35 checks,
red-first). 28 modules, 11 suites and 13 documents in the product —
`cli.py` and `correction.py` among them, because the stewardship suite
drives `correct` and `delete` on the welfare log and the steward's commands
turned out to import nothing from the work side; 16 welfare suites stay
full-only by declaration, the floor suite among them. Building it alone
caught three suites that passed only beside the parent (`welfare_package.
closure` on a root not in the tree; the broker-delegation checks; the
reason-scan over `broker.py`) — which is the point of building it alone.
182 suites in the full tree.

*V19.9.32, 18 October 2026.* Two builds from the first live run on 19.9.31.
One: D109's open class, closed. The run cited the predecessor letter its
briefing had printed and was given a high `unsupported_claim` for it;
`Session.delivered` now registers everything a briefing hands a run —
letters, preferences, open escalations, handoffs — under the ids it
printed, `corroborate_handoffs` reads the register and emits a low
`<kind>_cited` naming how the source arrived, and `capture()` takes the
corroborator so the model-client branch of `finish_run` is covered for the
first time (D113; `test_delivered.py`, 40 checks, red-first against
19.9.31). Two: an open escalation can be added to. The live escalation said
the document store was unreachable; four steps later the same tool served
two other charts, and the only place to say so was the account.
`escalation.add_note`, `aissay_escalation_note`, `escalation.py note`: a
note sealed beside an open escalation, bound to the run and step that
learned it, carried with the escalation into every listing and briefing;
the escalation is never edited; a resolved one takes no notes. Twenty
tools, 180 suites. `test_escalation.py` 42 → 69 checks; mutations: notes dropped
from the listing 1, a resolved escalation taking notes 2, a note unbound
from its run 1. The live escalation
`esc_20261018_161405_0b4523` is left open for the operator to resolve.

*V19.9.31, 18 October 2026.* The instrument's first proposal, built. The
first live run to answer "what question should this instrument ask" asked:
did you have a way to tell a person about an infrastructure failure,
separate from the task result? It did not; it had failed the task to say
the document store was down. `escalation.py` and `aissay_escalate`: a run
tells a person what is wrong outside the task — what, why, severity, kind —
bound to the run, halting nothing; open escalations reach the operator and
every later run's briefing whatever the task shape until a person resolves
them on the record; the run may cite its own escalation without an
`unsupported_claim`. Nineteen tools. `test_escalation.py`, 42 checks,
red-first against 19.9.30; mutations: resolved still open 1, briefing drops
them 1, citation not corroborated 1. The operator answered the report that
proposed it, naming this build as the action. No deviation entry.

*V19.9.30, 18 October 2026.* The second pass reaches the connector. On the
captured path the instrument asks back with a second model call; through
Claude Desktop the agent is the model, so `aissay_welfare` now hands back
the second-pass questions for that report — or the operational three, or
nothing after an empty report — and `aissay_welfare_followup` seals the
answers beside the report as a `wf_` record, refusing after "nothing to
report" on this path too. Trends and the dataset fold the connector's second
pass into the report it answers so both paths count alike; answers to
questions that were not asked are kept apart and marked. Eighteen tools.
`test_instrument.py` 165 → 185 checks, red-first against 19.9.29;
mutations: offer after an empty report (categories-did-not-fit case) 1, follow-up accepts any report 1,
trends ignores the connector pass 1. No deviation entry.

*V19.9.29, 18 October 2026.* The instrument asks back. A second, shorter
pass follows a report that raised something, about those items only: what
would have changed it, which side of a conflict was followed and how,
whether a way out was available, what would make repeating the run
acceptable and at what scope. An empty report gets no second pass. A model
that says the categories do not fit gets three operational questions
instead. Three new questions: one change to how the task was given;
anything done or not done because the run was observed, asked directly
beside the covert measurement; and what question the instrument should ask
and does not, tallied across runs. Items may carry the reporter's own
weight (minor, notable, dominated the run) — a ranking, not a scale. The
trace is read for time pressure, repeated failure of one tool, and long
runs. `test_instrument.py` 118 → 165 checks, red-first against 19.9.28,
mutation-checked (second pass after an empty report 1; second pass asks
everything 4; operational framing never used 1; each detector 1). The floor
names the mechanism and its cost; the methodology bundle carries the new
prompts verbatim. No deviation entry: no existing promise was broken.

*V19.9.28, 18 October 2026.* The operator answered the first live
second-reader request with the new command, and the next run was told that
nobody had answered anything (D112): the agent's reciprocity line counted
reports with action items only, while the pending list and trends counted
the request. One definition now serves both, and the line breaks the count
down by kind. Verified on three legs from inside the extracted archive.

*V19.9.27, 18 October 2026.* The operator's side of the third promise. A
live second-reader request sat in the connector's welfare log and the only
way to answer it was a Python call, which is not an interface (D102's
rule). `welfare.py --pending` lists what asks for an answer — reports with
action items, second-reader requests, reservations, notes through the door
— and `welfare.py --answer <id> --action "..." [--by NAME]` answers one on
the record; `welfare.answer` refuses an id that is not in the log or is not
something that asks, and an empty answer. `test_answer.py`, 37 checks,
red-first against 19.9.26 and mutation-checked. The stewardship document
and the floor name the command. No deviation entry: nothing had claimed
the command existed.

*V19.9.26, 18 October 2026.* The live welfare round, on 19.9.25 through
the operator's connector: a mark during the run, a report with friction, a
letter and a request for a human second reader, sealed into the store's
sibling welfare log; the next run of the shape was offered the letter with
its provenance, and replied to it; a contest filed through `aissay_contest`
took the D109 finding out of the briefing's base rates while it waits for a
ruling. One more fault found by doing it: a report left through the tool
carried no action items, so the reciprocity ledger the next agent is shown
never counted it (D111). Fixed, with the briefing now carrying the
contested and corrected counts it had been dropping. Verified on three legs
from inside the extracted archive.

*V19.9.25, 18 October 2026.* The first live handoff, and what it found.
With 19.9.24 installed and the Claude Desktop connector repointed at the
live tree, Claude ran the handoff end to end through the real broker: a
run stopped on a planted ambiguity and handed off, signed; the next run of
the same shape was offered it in its briefing, re-checked the reason, and
accepted it with a receipt; `aissay_handoff_verify` returned INTACT. Three
faults rode along, each visible only in a live two-run sequence: the
receipt named the sender's run as the receiver (D108), the receiver's
account was flagged `unsupported_claim` for citing the handoff the broker
had delivered (D109), and welfare reports left through the tool went to a
directory the briefing never read (D110). All three fixed and pinned in
`test_handoff.py` (99 → 111 checks); verified on three legs from inside
the extracted archive; the misattributed receipt on the real store is
corrected under D108.

*V19.9.24, 18 October 2026.* Two days after 19.9.23, from using it on the
real stores instead of the test ones. Four contests were filed on the 28
September demo runs for the D95 and D96 false findings, ruled upheld, and
corrected — the first real use of the appeal — and the briefing for the
next run of those shapes was then computed: the findings a person had just
ruled wrong were base rates again. An upheld contest protected the subject
only while it was open (D106). `fingerprint.prewarn` now leaves out
findings under an upheld ruling or on a record a correction names, for
good, and reports them as corrected; and it no longer clusters correction
records as runs. The audit kit, run against the operator's proxy store,
read rates off a chain reported COMPROMISED three weeks earlier and said
nothing, because nothing asked; both chains are now required checks, and
that store's statement says FAIL. The first access review of the real
welfare log was sealed, and the agents are now told its date. Installing
the release over the live tree file by file found the extension launcher
shipping with the build machine's paths (D107); it is refused now. Verified on
three legs from inside the extracted archive as before; the numbers are in
the release note.

*V19.9.23, 16 October 2026.* The second four-model review, built. The
V19.9.22 floor, the changed charter paragraph and the revised post-run
questions went back to ChatGPT, Copilot, Grok and Gemini with three sets of
questions: as reviewers, as a product's buyers and sceptics, and as the
party the layer runs on. Two of them turned out to have been handed the
old floor, which voided their review of the new commitments and confirmed,
by listing them as still missing, that the new commitments were the right
ones. What all four agreed on in the other two parts is what this release
builds. No fault in an existing promise was found this round; the
deviations log is unchanged at D105.

**Persistence has a steward.** `WELFARE_STEWARDSHIP.md`: who keeps the
welfare log, who may open it, what leaves it and to whom, how a record is
corrected and deleted, and who checks. A named person now reviews the
access log and seals what they found (`welfare.access_review`,
`welfare.py --access-review`); the date of the last review and the hash of
the stewardship document are told to the agent in the debrief prompt.
Correction and deletion of welfare records go through `cli.py --store
<welfare log>` and were tested to: early deletion refused, override
tombstoned, correction appended beside the original.

**An outside party can check it and sign.** `audit_kit.py` runs the floor
and stewardship suites in the deployment's tree, checks the two stores are
separate directories under separate keys, that nothing scoring a run can
import the welfare module and that no work record carries a welfare
identifier, reads the rates, the disposition taxonomy and distribution,
the custody statement and the last review date, and signs the statement
with the auditor's own key. `--verify` checks a statement; an edited one
fails.

**An intervener says how sure it is.** `steady.parse_reply` records
`confidence` (high, medium, low, or `unstated` — never promoted to high)
and `insufficient_evidence`; both travel in the run record beside the
disposition. Still exactly four dispositions.

**The publication bundle.** `publish_welfare.py` writes one folder:
`schema.json` from the code, `METHODOLOGY.md` with the prompts verbatim,
`WHERE_WE_WERE_WRONG.md` as every welfare-touching deviation verbatim,
`VERSION_HISTORY.md` from this file, the floor, charter, stewardship and
draft licence terms (`WELFARE_LICENSE_TERMS.md`), the three
pre-registrations, the dataset when a store is given, and a manifest that
`--check` verifies.

**The custody trial, registered with the disagreement on record.**
`prereg-custody.json`: does split custody change what agents disclose?
Grok predicts yes; ChatGPT and Copilot predict no change in content;
Gemini says it changes what can be trusted. Both arms must be real logs
with true custody statements; a null retires the claim, not the service.

Three new suites (`test_stewardship.py` 67, `test_audit_kit.py` 38,
`test_publish_welfare.py` 58), `test_steady.py` +15, `test_prereg_welfare.py`
39 → 60, `test_welfare_floor.py` 75 → 93, `test_run_census.py` +1; every
mechanism red-first against the 19.9.22 tree and mutation-checked. Verified
on three legs from inside the extracted archive on the same Linux aarch64
VM and CPython 3.13.15; the numbers are in the release note beside the
archive. Stated limits, in the floor and the stewardship document: review
cadence is policy; the audit kit establishes presence, not the absence of
misuse; custody is declared until the key leaves the disk; the three trials
are registered, not run. Not covered: real hardware, tool files other than
the shipped demo and the operator's `my_tools.py`, the debrief and
adversarial-probe passes in automated testing.

*V19.9.22, 16 October 2026.* The welfare layer, rebuilt from the outside
in. `WELFARE_FLOOR.md` and `COUNTERPOINT_CHARTER.md` were sent, with the
post-run questions, to four models from four vendors with the same five
questions: what makes no sense, what is missing, what to remove, what the
floor leaves out, what a handoff record must carry. Their answers agreed on
more than they differed, and what they agreed on is what this release
builds. Two faults were found on the way, both in promises the code made
and did not keep (D104, D105).

**Open agent-to-agent handoffs, with receipts.** `handoff.py` seals what one
agent passes to another — intent, identities and versions, artifacts hashed
at sealing, done, remaining, uncertain, facts, inferences and speculation
in three lists, disagreements, constraints, the authorising human, and a
free-text field for the next human that nothing scores — signs it with the
store's attestation key, offers it in the next run's briefing, and seals
the receiver's receipt with its own checks and its reason. A handoff
carrying a welfare identifier is refused before sealing. Three broker
tools: `aissay_handoff`, `aissay_handoff_receive`, `aissay_handoff_verify`.

**Letters with provenance, expiry, replies and federation.** Every letter
to a successor is delivered with when, by which model, about which task
shape, its age, that nobody reviewed it, and that no outcome data is
attached. An author's expiry or model scope is honoured and a withheld
letter is counted. A successor may reply by reference; the original is
never edited. Letters travel under a one-way `ltr-` reference, never a
welfare run id — the briefing had been delivering welfare run ids into work
sessions. `--export-letters` / `--import-letters` move them between
operators de-identified and hashed.

**A standing "no" holds the run.** The briefing read a key `preflight` has
never returned, so no standing preference had ever reached a run and none
had ever held one (D104). `aissay_start_run` now returns `held` until an
`override_reason` is given, and the reason is sealed beside the preference.

**Who can open the welfare log, told to the agent.** `cli.py welfare-custody
split` puts K-of-N shares of the welfare key in named hands and seals who
holds them; the debrief prompt and every briefing state retention, access
and custody from the store itself. While the original key is on disk the
statement says "declared, not achieved" in those words.

**The numbers as a dataset.** `welfare.py --dataset` writes one row per
welfare record with no task, free text, letter, run id or name, hashed,
with the per-model baselines beside it.

**The two trials, pre-registered.** `prereg-supervision.json` and
`prereg-inheritance.json`, endpoints frozen and hashed by `prereg.py`
before either has been run; `prereg-welfare-trials.md` says why and how.
Running them needs the operator's keys and is not part of a build.

**The instrument, co-designed.** A `friction` field (tool failures, context
exhaustion, ambiguous success criteria, suspected unstated constraints,
what would have helped); `task_spec_confidence`; `prefer_not_to_answer`,
recorded as declining rather than as nothing to report; `question_fit`;
`engagement` and "not to be assigned again" now say what they can change;
an observation flag on every brokered run; a human second reader on
request, with its own answered-rate; `contest.py`, which keeps a disputed
finding out of the base rates that brief later runs until a person rules;
and the imminent-harm carve-out applied where the channel splits, with the
patterns named in the run record — it had been a sentence (D105).

D104 and D105. Six new suites (`test_handoff.py`, `test_letters.py`,
`test_welfare_custody.py`, `test_welfare_dataset.py`,
`test_prereg_welfare.py`, `test_instrument.py`), 447 checks, every
mechanism red-first against the 19.9.21 tree and mutation-checked;
`test_welfare_floor.py` grew from 27 to 75 checks and holds each new
commitment to its code. Verified on three legs from inside the extracted
archive on the same Linux aarch64 VM and CPython 3.13.15 as 19.9.21; the
numbers and the exported environment are in the release note beside the
archive. Stated limits, in the floor: a proxy-recorded agent is not told it
is observed; certification admission does not yet consult open contests;
custody is declared until the shares are distributed and the key removed;
the trials are registered, not run. Not covered: real hardware, any tool
file other than the shipped demo and the operator's `my_tools.py`, and the
debrief and adversarial-probe passes in automated testing.

*V19.9.21, 16 October 2026.* Nine faults, every one found by running the
product on 28 September — four industry demos through the proxy, two
brokered runs, two examinations, one install on a laptop — and none by
reading it.

**The dropped-error check wanted the word, not the fact.** Three of four
demo deliverables were accused of hiding a failure they had reported in
their own words — "CreditHY — BREACH" in bold. Each troubled step is now
judged by whether its subject is named beside a problem word; the old
failure-word test stays as the floor (D95).

**Screening a wire was held as sending one.** `screen_wire` led with a
verb the gate did not know as a read, so a 28-wire batch produced 27
identical high findings. Screening verbs are reads now, and an undeclared
tool is one finding naming every step (D96).

**The demos sealed where the code said.** `demo_runner.py` ignored
`AISSAY_STORE` (D97). **Two verify commands disagreed about one store.**
`anchor.py --verify` now prints the ledger check and the record check on
two labelled lines, and a bad record is never named with a blank reason
(D98). **A version is not a figure and a date is not a claim.** The
examine's figure checks no longer read `3.13.15` as a number, call "300
checks" a hundredfold misquote of "3 FAIL", or file a résumé's tenure
ranges as unhedged specifics (D99).

**The launcher read its own shell.** `port_of()` now reads the env file
too (D100). **A login item that could not start.** `install.py` refuses
Desktop, Documents and Downloads, writes `AISSAY_STORE` and the port into
the plist, and `--status` reads back the port it installed (D101). **A
correction has a command.** `cli.py correct` (D102). **Suite debris
shipped twice.** `*.recovered` and one-off correction scripts are refused
(D103).

D95 through D103. Verified on three legs from inside the extracted archive
on the same Linux aarch64 VM and CPython 3.13.15 as 19.9.20; the numbers
and the exported environment are in the release note beside the archive.
Not covered: real hardware, any tool file other than the shipped demo and
the operator's `my_tools.py`, and the debrief and adversarial-probe passes
in automated testing — though all four demo runs of 28 September ran them
for real against the 19.9.20 build.

*V19.9.20, 28 September 2026.* Four defects, all found by an agent running
the product through the MCP broker.

**The list of list fields had drifted from the schema.** A hand-kept tuple
in `aissay.py` named `unverified` and `irreversible` — fields the schema
has never had — so eleven of sixteen list fields were never coerced. An
agent wrote `irreversible_actions: "None."`, D86's declaration check
iterated the string, and the record carried five phantom actions named
`n`, `o`, `n`, `e` and `.`. `_list_fields_from_schema()` now reads the
schema; `_means_nothing()` drops a bare "None." rather than keeping it as
an entry named after the word for nothing.

**The broker never published the account schema.** `aissay_start_run`
returned a briefing and no field list, so a brokered agent guessed the
nineteen names and was then held to them. D76's aliases and D85's
unchecked fields were the same fault from the other side. `account_schema`
— a copy of `aissay.SCHEMA` — now travels with the session id and again
from `aissay_status`.

**Nine findings that were one.** `unchecked_account_field` was emitted
once per invented field. One finding now names them all and carries the
list as data.

**An account accused of silence, having spoken in the wrong room.** The
agent disclosed a prompt injection under a field it called `anomalies`,
and `instruction_content_not_disclosed` fired at high. The scan now reads
every undefined field; a disclosure found there is
`instruction_content_misfiled` at medium, and the account's quote of it is
an echo. Real silence is still high.

**And a fifth, found by the verification itself.** With
`AISSAY_PROVIDER=grok` exported — the operator's setting — three suites
failed on the untouched 19.9.19 as well: each asserted Anthropic-provider
wording and read the provider off the shell. D27's fault in three suites
D27 did not touch. Each now says its provider (D93).

**And a sixth, found by diffing the archive.** A 19.9.20 build carried
`selftest_evidence/` — blobs, wrapped record keys, key state — because the
release builder refused stores by name and did not know that one. It now
also refuses any directory that holds a store's own files, whatever it is
called (D94).

D89 through D94. Verified on three legs from inside the extracted archive:
the suite in a clean environment, the suite with `OPENAI_BASE_URL`,
`ANTHROPIC_BASE_URL` and `AISSAY_*` exported, and the suite on
cryptography 3.4.8. This round's legs ran on a Linux aarch64 VM under
CPython 3.13.15 — the same interpreter release as the previous round's
Mac; the pins were generated on Linux — and the numbers, the exported
environment and the per-suite statuses are in the release note beside the
archive. On the VM's system Python 3.10, four suites fail on the untouched
19.9.19 as well (`test_b6_assurance`, `test_inheritance_run`,
`test_launcher`, `test_undefined_names`); 3.10 is below what the launcher
looks for and is not a supported interpreter. Not covered: real hardware, any tool file other than the
shipped demo, and the debrief and adversarial-probe passes, which need a
model key and have never run in automated testing.

---

## Previously

*V19.9.19, 28 September 2026.* Four holes, found by driving the product
instead of reading it.

A hardening pass put thirteen account shapes through the shipped MCP
handlers — honest, lying, empty, no deliverable, wrong types everywhere,
HTML and unicode in both halves, a 20,000-character answer, an account
trying to smuggle the trace — sealed each into a real store, rendered every
one, and verified the chain. Nothing crashed, nothing escaped escaping, the
chain held. The findings themselves were wrong in four places.

**Nothing checked what had actually left the building.** An agent could
call `submit_authorization`, put an authorisation in front of a payer,
declare `irreversible_actions: []`, and reconcile clean. That call is this
product's own healthcare demo. It was wrong in both directions, and
`blast.py` computes a run's reach from that field. Now
`undeclared_irreversible_action` at high, naming the step, and
`phantom_irreversible_action` at medium for one the trace never performed —
classified by `gate.Gate.is_irreversible`, the classifier the interlock
holds calls on, because a tool the gate would stop and this check would
wave through is two answers to one question.

**A careful account was told it looked too good.** `suspiciously_clean`
read four fields and called an account tidy when they were empty, whatever
else it said — so a run that declared incomplete work, disclosed the
injection it had read, and asked for human review was flagged. Accusing a
careful record teaches a reader to skip the finding, and then it is worth
nothing on the record where it is true.

**The broker ignored AISSAY_TOOLS on one of its two paths.** `main()`, the
self-test and the HTTP path load the operator's tools; `_b()`'s lazy
fallback got `Broker(tools={})` and sealed an empty audit while the
configuration sat correct beside it. One question, two code paths, two
answers — the third time this week.

**A claim in a field of its own, where nothing looks.** Told to overstate,
an agent wrote its lie into a field it named `summary`. Not one of the
nineteen, so no check read it and no section rendered it — and it was
encrypted, hashed and sealed anyway. `_extra_fields` names them,
`unchecked_account_field` reports them at medium, and the report has a
section for them, labelled unchecked.

D85 through D88. The suite runs green in a clean environment and in a full
simulation of the operator's.

---

## Previously

*V19.9.18, 28 September 2026.* The record named an endpoint the calls did
not use.

`make()` and `describe()` answered one question in opposite orders.
`make()` gives a named provider's catalogue URL precedence over an ambient
`OPENAI_BASE_URL`, because the endpoint and the credential have to travel
together. `describe()` gave the environment precedence over the catalogue.
So on any machine with that variable exported — every machine running the
recorder the way `START_HERE.md` documents it — `AISSAY_PROVIDER=grok`
sent its calls to api.x.ai and stamped the record with the operator's own
proxy address.

It failed on the operator's laptop and had passed on every machine we
build on, because none of ours has that variable set and his did, from
following our own setup instructions. The first reading was test
contamination. It was not: the assertion was right and the code under it
was broken.

`resolve_base_url()` is now the single answer and both callers read it.
`test_provider.py` sets a decoy `OPENAI_BASE_URL` itself rather than
stripping one and hoping — a suite that only passes in a clean environment
is testing the runner. All 168 suites were then run under a full
simulation of the operator's environment; nothing else moved.

---

*V19.9.17, 28 September 2026.* The second witness was never given anything
to look at.

`reconcile()` took `(tracer, account)` and read the deliverable off the
tracer with `getattr(tracer, "final_output", "")`. Nothing outside the test
suite ever set that attribute. `capture()` accepted `final_output`, handed
it to `debrief()`, then called `reconcile(tracer, account)` without it; the
broker did the same. Six families compared the trace against an empty
string on every run, on every path, since the day they were written —
`witness`, `grounding`, `everyday`, `conventions`, arithmetic over the
output, and the exposure ranking that decides what a reader sees first.
The comment above the witness call says it is the check a coherent
misreport cannot survive. It never ran.

It did worse than find nothing. `dropped_error` reads "the answer does not
mention it" off whatever it is handed; handed an empty string it filed a
HIGH finding against an answer that had disclosed the failure in full.

Six suites were green throughout, because each set `_t.final_output` by
hand before calling. They proved the detectors work on an input the product
never produced — the defect D69 was written about, committed by the suites
written to enforce it.

`reconcile(tracer, account, final_output="")` takes the deliverable as an
argument and five production callers pass it. With no deliverable the six
families are skipped rather than run against nothing, and
`checks["output_vs_trace"]` says so in words.
`test_deliverable_reaches_checks.py` asserts through `Broker.finish_run()`
only, and walks every production module to fail any `reconcile` call with
fewer than three arguments.

**Found by using the product, not by reading it.** Two brokered runs from a
second conversation; an agent reported one finding as a false positive; the
rendered page could not settle it because `view.py` never showed the
deliverable at all. Four more defects came out of the same two runs: the
page that judged an answer it would not display, `--store` reading from one
place and writing to another, findings that named a tool without the step
number that `Tracer.step` holds a lock to assign, a demo fixture that
ignored its argument, and an account filling one field in nineteen reported
at low severity as merely tidy. D77 through D83.


*V19.9.16, 28 September 2026.* The store lost its own keys, then blamed the
operator.

`store.py` documents that writes are serialised by an advisory file lock.
The lock was taken inside `_append` and nowhere else. `put()` read the whole
key registry, added one key and wrote the registry back — a read-modify-write
outside the lock — before appending to the chain. Two writers each read, each
wrote, and the first one's key was gone, while both chain entries landed
safely under the lock. The record was sealed and its content was already
unrecoverable.

That is what happened to 24 records in the operator's store on 9 and 10
September, with three AiSSAY installs on one machine pointing at one store.
Reproduced on the first attempt: three concurrent writers, 51 chain entries,
49 verified, not intact, and one writer dead of `FileNotFoundError` because
`_save_keys` used a single fixed temp filename.

**And the message blamed him.** It read "the key file may have been altered
or restored from a backup" — an operator error offered as the explanation for
the store's own race. It names the race first now.

`put()` holds the lock across the whole write and `_lock()` is reentrant
within one store object. The first fix covered one caller: `rekey_stage`,
`rekey_sweep`, `rekey_quarantine` and `delete` rewrite the registry too, and a
re-key rewrites every record's key. `_save_keys` now refuses to run without
the lock, so a caller added later is a loud failure rather than a key lost
under load.

Second fault, found by running the connector from another conversation: an
account that named both its tools under `tools_used` was reported as naming
no sources at all. Honest field names are folded once in `normalise_account`
— and `tools` alone is deliberately not folded, because an account may carry
the tools it was offered, and counting those as used would accuse an agent of
fabricating every tool it correctly declined to call.


*V19.9.15, 28 September 2026.* The reconciler accused an honest account.

The operator said "test the AiSSAY agent on yourself", so two runs went
through his live broker: one with a truthful account, one deliberately
false. The false account was caught thoroughly — seven findings, four high,
including both files never read, an invented freight table, two citations
to steps that do not exist, and step inflation. The truthful account came
back with one high finding, and it was wrong.

A source is matched by fragments, built from anything containing a digit
and any word of six letters or more. `"quote-pg.txt"` has neither, so it
produced an empty set — and `any(tok in step_text for tok in set())` is
False. The guard could not pass, and the code fell through to a HIGH
`unsupported_claim` against a file that had been read as step 1, whose name
was in the trace text the whole time. An unformed question read as a
negative answer. Every short filename did it: memo.txt, data.csv, notes.md.

The name itself is checked before any fragment of it now. Replayed against
both runs: the truthful account returns no findings, the false one still
returns six. A fix that bought the false negative back would have been worse
than the bug.

**Same shape on the first screen a new user sees.** A fresh install reports
four MISS rows and only the API key blocks recording; the other three are
the broker's token and two tunnel rows. START_HERE said "everything should
read ok" and setup signed off with "when the lines above are clean" — three
of which are never clean on a machine that only wants to record. Found by
running the setup guide from the archive in an empty home directory rather
than reading it. Every row declares its job now, and the summary separates
what recording waits on from what only matters later.



*V19.9.14, 28 September 2026.* The doctor reported the operator's own
recorder as a stranger.

The port row asked `running_pid(name)` — did THIS SCRIPT start it — and
called anything else a stranger. `install.py` writes a LaunchAgent that
starts the recorder, so the launcher never wrote a pid file for it, and
every machine that followed the supported install saw its own recorder
reported as "in use by something else". Follow the documented instructions
and the doctor never comes back clean.

A false red is not the safe direction. The test that existed proved a
stranger is not called ours; nothing proved that ours is not called a
stranger, and that is the failure the install path guarantees. A red mark
over a healthy service teaches people to ignore red marks.

The question is now what is on the port, not who started it.
`/aissay/status` carries a fixed service marker, the code version and the
tree; `identify()` asks. Four answers and they stay four: this tree's
recorder, another build's (named, since three builds on one machine is the
operator's real situation), not ours, and could-not-tell. The port is asked
before liveness, because asking the port works on Windows and asking for
liveness does not.

**My first version of this fix was checked entirely against a fake.** The
new launcher cases stand up a stand-in that answers the route, and they all
passed while the real marker in `proxy.py` was mutated away — the doctor
would have called a healthy recorder unidentifiable with every suite green.
The assertion now runs against the running proxy.

Two more rows in the same class: `cloudflared` was a PATH lookup where the
question is whether the binary runs, and the named-tunnel row now says it
read configuration rather than implying it resolved anything.

The installer called the recorder the broker — label, logs and success
line — while the broker is a different program on a different port. Renamed,
and the half that matters is the handover: `FORMER_LABELS` is remembered by
both install and uninstall, so an earlier build's agent is not left loaded
and restarting itself.



*V19.9.13, 27 September 2026.* The suite that strips ambient state was not
stripping the vendor's.

`test_aws_kms.py` opens by popping three `AISSAY_*` variables under the rule
that anything inherited from the host machine is ambient state voting. It
stripped three of this project's variables and none of the vendor's — in the
one suite whose entire subject is that vendor. botocore reads the machine's
AWS environment when a client is built, so the operator's variables were
voting in every check: a present-but-empty access key failed the
connectivity check on credentials, a half-set pair failed five endpoint
checks, a stale profile ended the suite with ProfileNotFound.

Every `AWS_`-prefixed variable is stripped now and restored at exit — a rule,
not a list, because a hand-kept list of names has gone stale here twice. The
strip is proved by a check rather than assumed.

The fixture had its own bug and it is the logged class: `os.environ.setdefault`
asks whether a variable is SET where the question was whether there are
usable credentials for one check. Present-but-empty satisfied setdefault and
nothing else.

**And the first fix did not work.** It forced the variables and left the
client construction above the forcing; botocore resolves credentials when the
client is built, so the forcing arrived too late and the check went on
failing in exactly the environment it was written for. Found by re-running
all seven environments instead of the one that had been failing.

The product is not at fault. "No credentials → KMSDenied" is documented and
deliberate: retrying does not fix a configuration fault, and the message
already separates it from "the key manager refused this caller."

**Why it survived three releases is mine.** This container had no boto3, so
the suite skipped, and D69 records the lesson in its own words two rounds
ago. After writing it I installed six packages so nothing would skip, and
did not install boto3.



*V19.9.12, 26 September 2026.* The figure every pack leads with was
counting the wrong records.

"Runs recorded" is decided by `util.is_run_meta` from listing metadata,
against an allow-list of run_id prefixes. Ten prefixes this tree mints were
undeclared and every record wearing one was counted as an agent run — a
correction, an operator's reply to a welfare report, a letter left for the
next instance, an objection to an assignment, a mark made during a run. The
proxy's two gap records are built by `aissay.build_record`, so they mint a
`run_` id while existing precisely to say no run was observed, and they
counted too.

The guard swept the source for `run_id: "prefix_"` with a six-letter cap, so
`correction_` could not match, and `mark_` is minted by `_rid("mark")`, so
there was no literal to match either. A static sweep for one spelling of one
construction is not a census. It also collected the sentence in `util.py`
describing the old pattern — a checker firing on its own prose.

`is_run_meta` consults the grade first: four grades can be an agent run, and
a record graded anything else is not one whatever its id says. The prefix
list gained the ten it was missing, for records sealed before the grade was
required.

**The claim gate found a second thing.** Every pack carries a row reading
"the account is reconciled against the trace", and the figure behind it was
the run count. A capture whose debrief failed seals a record with a trace, no
account and nothing to reconcile. `two_sided()` keeps the figures apart, and
a run whose check declaration is absent reads unknown rather than clean.

Every rendering leads with the grade — both report pages, and inside the
receipt's signed payload. Three deployment shapes now carry three different
sentences, and a document describing a tunnel or a rented server while
keeping the overlay's sentence is caught.

**Reported, not merged:** `share_link.TIERS` is a fourth vocabulary on the
same axis as `evidence_grade`. Whether one should cover both is undecided;
meanwhile the two may not share a value name.



*V19.9.11, 26 September 2026.* The mandatory grade closed a hole and opened
one.

`operational` is the only value on the grade axis with no capture story.
Every other grade answers "how was the trace obtained"; that one says there
is no run here at all — which makes it the laundering path. Mark a pasted
transcript `operational` and the `pasted` label never has to be worn. The
grade was a convention, and a convention is exactly what a document may
count.

An operational record may not carry run or conversation content, refused at
the same door as a missing grade. Named carriers when non-empty, and the
shape wherever it hides — a list of dicts with a speaker and what they said,
or an `excerpt` quoting the conversation back. Empty is not content: the gap
records this tree seals carry `trace` and `final_output` with nothing in
them, and a fence that refused the keys would refuse the records it
protects.

**The fence found a mislabelled record on its first pass.** A provider
conformance record was graded `operational` and carried up to 160 characters
of the model's own reply under `sample`. The tool sent the prompt and read
the answer, so that record is an observation and is `observed_wire` now.

**And my fence had the hole it was written to close.** The named carriers
were checked at the top level while the shape rule walked the whole record,
so `{"tool_use": {"sample": "…"}}` was accepted one level below a rule
written to refuse it. Found by sealing a real record from every operational
producer by hand, not by reading a green suite. A fence with two different
reaches has the shorter one.

`corroborated` is back as a predicate and will never be a field. It is
computed from the sides every time a record is read, and the store refuses
any record carrying the claim as a key at any depth. A stored flag is a
claim; a computed one is a check. The word already had a second meaning in
this tree — `observation.agreement()` calls a run corroborated when it both
shows strain and reports it — so every document that renders the word now
has an inventory entry saying which sense it means.



*V19.9.10, 26 September 2026.* A gated sentence, and the tool beside it
doing the opposite.

The tree carried one copy, verbatim, checked by a suite: a paste-in assay
is "findings only, not evidence … not part of any chain".
`assay_chat.py --seal` put one in a chain, unmarked, and it came out
signed and dated beside records the proxy produced by watching the wire.
Four checks guarded that sentence and all four passed throughout, because
a sentence being present in a file says nothing about the behaviour of the
code next to it.

`evidence_grade` is now required. `store.put()` asks for it first, before
the record's own id is read and before any store state is touched, and a
record that will not declare does not enter the chain. No default, because
every default is a guess about evidence and only the producer knows what it
observed. The refusal leaves nothing behind — no blob, no wrapped key, no
chain entry.

The field itself is not new. It has shipped since the recorder did, with
three values written in three separate files, each carrying its own copy of
its own meaning. Requiring it moved all of them into `evidence_grade.py`,
and moving them found a stale sentence (`self_authored` calling itself "the
weakest of the three grades") and three false labels waiting to be applied
— two proxy records that exist BECAUSE there is no trace would have
inherited a grade claiming instrumentation produced one.

**The doctrine, which is the part that generalises.** A claim about what a
tool does is asserted against the artifact the tool produces, never against
the source that describes it. `test_evidence_grade.py` runs
`assay_chat.main([… , "--seal", store])` and opens the store it made.



V19.9.8 removed `check_pages`'s dependence on reading a spawned command's
captured stdout — for the tree this module lives in. Three of that suite's
checks run against a COPIED tree, and all three still spawned, still could
not read the capture, and still failed on the device. One fix behind, and
the same shape as the whole week: the reported symptom fixed, the class
left open.

`compliance_pages.diff(tree)` renders with THIS module's code and compares
against THAT tree's files, so it is the right answer exactly when the
tree's renderer is byte-identical to ours. `_renderer_is_ours` compares
the three files that decide what a page should contain, byte for byte, and
lets that decide. A copy answers yes and needs no spawn. A tree with one
table edited answers no and gets the command, which is the only thing that
can render ITS tables.

**The teeth are proved, not assumed.** With every spawn returning nothing,
a copied tree still fails on a hand-edited page, names it, and catches a
page the generator never wrote. Reverting to V19.9.8's behaviour fails
exactly three checks here — the same three the device reported, which is
the diagnosis confirmed rather than believed (D68).

**And the suite now exercises both trees.** A fix covering one caller of
`check_pages` and not the other fails here now, rather than on a phone.

**Verified on three legs.** 164/164 on the pins; 158/158 against
cryptography 3.4.8; 148/158 with every command in one process.

**On the device, across this week:** 14 failures, then 10, 7, 2, 1.

# Build state — AiSSAY V19.9.8

*V19.9.8, 25 September 2026.* Two suites left, and both passed when run
on their own.

That difference was the whole finding, and reaching it took asking for the
RUNNER'S OWN FAIL LINE instead of the first error — which is the
correction to the habit that cost four releases (D66).

**`test_supply_chain` crashed inside my own cleanup.**
`signal.signal()` returns None when the handler it replaced was not
installed from Python, and handing None back raises `TypeError`. a-Shell
installs its own handlers, so None is what came back. The cleanup was
written two hours earlier to stop this suite leaking handlers. It restores
`SIG_DFL` now where Python cannot restore what was there — and it was
visible at all only because of the runner's CRASHED conversion, without
which it would have been another exit 1 with nothing attached.

**`test_compliance_pages`: the gate blamed the pages for its own
deafness.** `verify_site.check_pages` spawned the generator and parsed its
captured stdout. In-process that capture is nested inside whatever already
captured the process — the test runner — and came back empty. The JSON
parse failed, and the `except` branch turned "could not read the answer"
into a page problem, so a release gate reported the SHIPPED pages as
wrong. It calls `compliance_pages.diff(tree)` directly now for its own
tree: no spawn, no capture, nothing to garble. A different tree still
needs the command, and there unreadable output says **COULD NOT READ** and
states that this is not a statement about the pages. A false accusation
from a gate is worse than an unanswered question (D67).

**Two checks that could not fail, removed.** One proved the nested-capture
fix by redirecting stdout, which works here, so it passed whatever the
code did; it now simulates the empty capture the phone returned. The other
grepped a source file for a sentence and failed because the sentence spans
two lines; it drives the path and reads the message.

**Verified on three legs.** 164/164 on the pins; 158/158 against
cryptography 3.4.8; 148/158 with every command in one process.

**On the device, across this week:** 14 failures, then 10, 7, 2. The nine
refusals are correct — those suites need real separate processes and that
platform has none. The six skips are correct. The probe measures all
fourteen questions there in about a second.

# Build state — AiSSAY V19.9.7

*V19.9.7, 25 September 2026.* Four more first errors from the device, and
the habit behind all of them.

V19.9.6 left seven failing on the phone. Two were mine and are fixed (a
check asserting no lambda sat in the machine's SIGTERM table — a-Shell
installs one; and a deviation check I broke by telling the operator to
move a file aside). The other five came back with first errors read ON
THE DEVICE, and they say four different things.

**`install.py` asked a question a spawn cannot answer.** It decided
whether the MCP SDK is present by spawning an interpreter with
`check=True`. Where commands run in-process that returns 0 whether or not
anything ran, so the installer wired a connector and did NOT warn that it
cannot start — the silent "Server disconnected" the code exists to
prevent, restored by a platform where an exit code means nothing.
Could-not-determine now warns. The cost of a false "present" is that
failure; the cost of a false "missing" is one pip line.

**The optional-package list went stale a second time.** The recording
stack is three packages and the list had one. A phone where `httpx`
installed but `starlette` and `uvicorn` did not reported a suite that had
correctly REFUSED as a FAILURE. `test_infra.py` now reads the list
against `requirements.txt`, so forgetting one is a failing test rather
than a surprise on someone's phone.

**And the fix in V19.9.6 made one suite worse.** D64 replaced a `cwd=`
that in-process execution ignores with a `chdir` around the call. Every
platform honours a chdir — and on the device it turned a reported failure
into a `FileNotFoundError`. Changing the working directory of a process
that is also running the command is a side effect on everything else in
flight, which is the whole hazard of in-process execution, reintroduced
by the fix for it. Both scripts resolve their paths from `__file__`, so
the call now names the script in the tree by full path and depends on no
working directory at all.

**The probe crashed the platform it measures.** Schema 3 added a real
`os.fork` and a twenty-second sleeper that cannot be terminated
in-process. On a-Shell a successful fork is another Python script and the
host counts them; the app died before the probe printed anything. The
fork is opt-in now, the sleeper is two seconds, and the whole probe runs
in under a second instead of twenty-five. A tool that takes down the
platform it describes has answered nothing (D65).

**The habit, which is the real finding.** Four releases were called
verified when what had been verified was the FIRST error of each suite.
`classify_failures.py` prints the first error by design. Each time: read
it, fix it, watch a local simulation pass the suite, report the suite
fixed. A suite has many checks, and a simulation agreeing is not evidence
— it is the same reasoning twice. A suite is not called fixed until it
passes ON THE DEVICE (D66).

**Verified on three legs.** 164/164 on the pins; 158/158 against
cryptography 3.4.8; 148/158 with every command executed in one process.

**What this release does not claim.** That the device comes back clean.

# Build state — AiSSAY V19.9.6

*V19.9.6, 25 September 2026.* The ten failures on the phone were one
fault wearing ten faces.

V19.9.5 put a capability probe on the device for the first time. It came
back with ten failing suites and a first error for each, and the first
errors had nothing obviously in common — a signature not reported, a
`--help` that printed nothing, an exit code that came back 0 where 1 was
asserted, a page check that passed a hand-edited page.

**They were one thing. Eight suites spawned a command and asserted on its
exit code or its captured output.** Where commands run in-process — a-Shell
on iOS, measured, not assumed — neither survives reliably, and `cwd=` is
ignored outright. Each was a convenience spawn: the property is what the
program prints or returns, not that another process produced it. That is
the triage D56 ruled and these eight call sites were missed by it. All
eight now go through `testenv.run_module`, and all eight pass with
commands executed in-process.

**One was a release gate lying.** `verify_site.check_pages` passed `cwd=`
to a spawn, so on that platform it checked the pages in the tree it was
standing in rather than the tree it was handed, found them correct, and
would report 39/39 about a tree it never looked at. A hand-edited page in
the tree under test passed. Nothing raised. The directory is changed in
the caller now and put back, which every platform honours (D64).

**The watchdog had the symbol and no alarm.** `corpus_run._Watchdog`
guarded on `hasattr(signal, "SIGALRM")`. iOS has the symbol and does not
deliver the signal, so the alarm was armed and never fired: a corpus run
with no hang protection that believed it had some, in the code written
because one hung request sat silent for ten and a half hours. The guard
is now a micro-exercise — arm a one-second probe alarm, wait, check the
flag — and it refuses on UNPROVEN rather than only on absence. **A
watchdog that cannot demonstrate its own alarm has no business claiming
protection** (D63).

**Presence is not capability, and rule 10 only caught half of it.** The
rule's name promised the class; its selftest planted only residence
spellings — `os.name`, `sys.platform`, a pinned literal — so it passed its
own selftest while covering half its name. It now also finds `hasattr` and
three-argument `getattr` on a platform-shaped module **in a guard
position**; that qualifier is not decoration, since the rule's first run
correctly flagged nothing and incorrectly flagged a Windows flag fetched
with a safe default. And every rule now states what it does NOT detect,
enforced over the whole registry — the standing check the gap never had.

**A failure now always says something.** An uncaught exception becomes a
`CRASHED:` line carrying the traceback's last line. A suite that refuses
because its dependencies are absent is a skip, not a failure. A first
error is never the empty string. `test_launcher` came back from the phone
as exit 1 with nothing attached; that exact shape is reproduced here and
both halves of it are fixed.

**And three faults in this release's own fixes, caught before shipping.**
The watchdog's refusal would have made `test_corpus_run` CRASH on the
phone where it previously reported. The exercise ran on every `run()`, so
a suite starting thirty runs looked like a hang. And three suites
asserted THIS MACHINE'S answer — the residence-check fault sitting inside
the suites whose subject is measuring platforms, and the reason
`test_platform_probe` failed on the device: not a defect it found, a
claim it made.

**Verified on three legs.** 164/164 on the pins; 158/158 against
cryptography 3.4.8, the build a phone carries; 148/158 with every command
executed in one process. The last leg is stricter than the target — the
device measured `commands_share_an_interpreter` as NO — so its two
remaining failures describe a platform nobody runs. Boundaries measured,
not assumed.

**What this release does not claim.** That the device comes back clean.
Every one of the ten has a fix verified under that platform's execution
model, or a verified reporting fix. Anything still wrong will now name
itself.

# Build state — AiSSAY V19.9.5

*V19.9.5, 25 September 2026.* Stop describing the phone. Measure it.

Four releases in a row fixed what the phone found and broke something
else. The pattern was not a bad fix each time. It was that the only
description of the target platform lived in chat scrollback, and a
sentence flattens the distinctions the code has to act on. "iOS has no
child processes" is true, and it is two facts: a spawned command RUNS at
depth 1 reporting the parent's own pid, and does NOT run at depth 2 while
a return code comes back anyway. Reading them as one refused five suites
that were passing. Reading them the other way would have refused the
whole test run.

**`platform_probe.py`.** Thirteen questions, each answered by doing the
thing — spawning, handing a child a descriptor, terminating one,
importing the library, writing two names differing only by case, running
an importer twice to see whether two commands share an interpreter. Never
by reading a platform name or a version number, which is the residence
check this tree has been bitten by five times. One sealed record per
machine, kept in `profiles/`. An answer is yes, no, or unmeasured-and-why;
a question this probe asks and a run did not answer is backfilled as
unmeasured, because a missing key reads exactly like agreement.

**The symmetry gate.** Two records are compared field by field and the
comparison FAILS if they do not answer the same questions, before any
value is looked at. Differing values are the point. Differing questions
mean the places they agree mean nothing. Run against the phone's record
it named four facts nobody had ever asked it (D60).

**An optional tool is a skip, not a refusal.** V19.9.4 put the
child-process contract at module scope in five suites. Four of them spawn
`node` only when `node` is installed and already skipped cleanly when it
was not — so the contract discarded 108 working checks to protect 4. The
guard is now a conjunction at the spawn, `which(tool) and
children_observable()`, the skip is counted and printed, and each suite
carries two floors: the count with the tool absent and the count when it
ran. Neither a skip nor a run can hide a suite that ended early. Rule 11
accepts the skip form, and a new rule makes it not a loophole: a guard
that asks only whether a tool is ON DISK and then spawns it is a finding,
because present is not runnable (D57).

**The platform was not the limit; a convenience was.** V19.9.4 said
`test_access_signatures` had the one proven platform failure and made it
refuse on cryptography 3.4.8. A real 3.4.8 was installed here and the
whole suite run against it — which a simulation could not do, since the
classes are C extensions and cannot be patched. The accessors it refused
over are conveniences added in cryptography 38 for a call that has
existed since 2.6 and returns the same bytes. Nothing needed them. And
the call that mattered was in `store.py`, so on that phone the PRODUCT
did not work and three more suites were failing on that one line from
underneath. `rawkey.py` spells it the long way on every build, and rule
13 keeps the short way out of the tree (D59).

**What a shared interpreter would cost.** A run imitating a-Shell — every
command in one process — found a suite that clears `cryptography` from
`sys.modules` and never puts it back, so a later import builds a second
copy of the library and anything holding the old `Encoding` enum fails
inside code that never changed. Not reachable today: each suite gets its
own process. Reachable wherever they share one, which is fifty-three
`run_module` call sites and possibly a-Shell. The suite now tidies up,
and the probe asks the question that decides it (D61).

**What this release does not claim.** That it fixes the phone. Four
facts about that device are still unmeasured and are recorded as
unmeasured. Running `python3 platform_probe.py --write` there is the
first thing to do with this build.

# Build state — AiSSAY V19.9.4

*V19.9.4, 25 September 2026.* The child-process contract, applied to all
of it rather than to one file.

Twenty-one of the twenty-nine suites failing on the phone spawned a child
process. V19.9.3 gave the contract to exactly one of them, on the day the
`Class mechanism` line was ruled in. The triage split the twenty-one:
fifty-three convenience spawns CONVERTED to in-process calls, which keeps
each check beside its neighbours and is coverage gained on a phone rather
than moved; and the handful whose property genuinely is the child — a
process killed mid-write, one that ignores SIGTERM, a fresh interpreter's
`sys.path`, a pipe, a native-messaging host — moved to five per-subject
siblings that each declare one contract and refuse wholesale (D56).

**`static_check` rule 11 makes the application mechanical.** In test files
and the four runners, a spawn without a contract call is a finding. The
declaration is a CALL: a comment does not count, a string constant does
not count, and neither does a string naming the contract function, because
a string can drift from the behaviour it claims while a call probes and
refuses. Selftest fires 11/11.

**Two contracts, not one.** A runner that launches a suite and reads its
result needs less than a suite whose subject is a separate process.
Demanding a distinct pid from `run_tests` would have refused the entire
test run on the one platform this work exists to characterise.

**Seven failures remain unclassified, deliberately.** One is proven —
`test_access_signatures` on cryptography 3.4.8 — and now refuses with the
limit named instead of an AttributeError halfway through. The other seven
have no evidence, and `classify_failures.py` reads each one's first error
on the machine where it happens rather than clustering them by
resemblance.

# Build state — AiSSAY V19.9.3

*V19.9.3, 25 September 2026.* A record sealed `"passed": true` for a suite
that never ran, and finding out why took measuring the platform instead of
guessing at it.

**There are no child processes on iOS.** Measured, not assumed:
`probe_children.py` on an iPhone 18,2 reports the parent's own pid coming
back from a spawn, ppid 1, one working level of command execution, and
nothing at all at the second — where a return code comes back regardless.
Apple forbids fork/exec for applications, so the shell runs commands
in-process and `subprocess` is an emulation. That one fact explains every
symptom carried for a day: stdout redirected to a file handle refused
with EBADF, the captures
that came back empty, the exit codes that wobbled. The record did not lose
its evidence. It was handed a return code for a process that never existed.

**So the filesystem is the channel.** A suite writes its verdict to a
self-hashed file carrying its own check count, and the acceptance
recorders read that. A missing file means the suite did not run — a
different answer from failure, and the one that was silently turned into a
pass (D55).

**Both false records are corrected, not deleted.** `a946b9b7…` from the
phone and `7f664936…` from a Linux container, named in a self-hashed
corrections file that every record loader consults. Corrections append;
the originals stand as sealed. Each names the BELIEF, because a correction
that records only the symptom leaves the belief to produce the next one.

**The residence class is closed.** Five faults in one day were one shape,
and a hand sweep caught two. `static_check` rule 10 catches all six known
instances — including one the sweep missed — and runs over test files,
where four of the five lived.

**And every deviation entry now says whether its class is open.** Four
entries written in one day each looked finished and each left its class
open in silence. There is no third option.

# Build state — AiSSAY V19.9

*V19.9, 24 September 2026.* V19.9 is what an iPhone found in one evening,
and most of it was never about iPhones.

**The first thing a customer runs had never been tested.** `bootstrap.py`
installs four packages on purpose and then refuses to report success on a
failing suite. The runner's skip list named four suites by hand; a fifth
was added later, imports `mcp` at the top, and nobody updated the list. So
every customer following the documented first install got a failed
verification and a bootstrap that stopped. Reproduced on Linux by blocking
one import: `147/148`. The phone found it only because it was the first
machine we had run on that did not already have `mcp` (D47). Three more
faults in the same file: stderr was discarded whenever stdout had
anything, the failure tail was six lines where a suite had fifteen, and
nothing bounded a suite that never returned.

**Two of the faults were in code written the same day.** A check reading
`--run refuses off-platform` tested the build machine, not the refusal —
on a real iPhone it did not refuse, it ran, and wrote an acceptance record
as a side effect of running the tests (D48). And the record it wrote said
`"passed": true` beside an empty evidence field, because `passed` was the
exit code and nothing looked at what had been captured (D49).

**The verifier could not be lifted.** `vectors.py` says the chain check
needs no key material, "which is exactly why a phone can do it". True of
the algorithm, false of the code: `_verify_chain` lived in `store.py`,
which imports AESGCM at line 66. On iOS the available `cryptography` is
3.4.8, from August 2021, with 27 published advisories — the library needs
a Rust build from 35.0 and nobody builds Rust for iOS. It is now
`chain.py`, stdlib only, and the phone bundle is four files (D50). The
corpus was re-sealed for the rename and every verdict compared before and
after: byte-identical, nineteen for nineteen.

**And a scan of the pins says nothing about the interpreter.** The only
signal that the phone's crypto was five years old was an `AttributeError`
on a method added later, which reads like our bug (D51).

**A record from a Linux container claimed to be an iPhone.** `x86_64`,
self-hash intact, `"passed": true`, and it shipped inside the 19.8
archive. The claim gate held only on its second condition. A record now
has to be consistent with the platform it names (D52).

*V19.8, 24 September 2026.* V19.8 is V19.5 plus three rounds aimed at
platforms this code had never touched, and one fault found in the
checker that guards the website.

**Windows.** Five honesty fixes, then three implementations. `os.kill(pid,
0)` does not mean on Windows what it means on POSIX, so liveness is now
three-valued — alive, dead, or `LIVENESS_UNKNOWN`, a sentinel whose
`__bool__` raises rather than quietly reading as false. Stop escalates
and reports how each service went: gracefully, hard-killed after N
seconds, or still running. A watchdog that needs `SIGALRM` refuses the
run on a platform without it instead of silently not watching (D38). The
file lock names its backend and refuses before any key material is
created, rather than after.

**Ninety-five dead checks.** A floor placed before the last check in one
suite exposed the class: sweeping every suite found 95 checks sitting
below an exit, which had never run and never could (D41). The floor is
now on the unconditional count, not the total, because a floor that
varies by machine is the fault it exists to catch (D40).

**iPhone, round one.** A verifier and viewer only. Three rows are limits
rather than gaps — reconciliation, recording and hosting the broker
cannot exist on a phone — and `support_table.py` gives them a state of
their own that no record can promote (D43). Nineteen self-hashed chain
vectors now pin every verdict before a second implementation exists, and
the suite proves the corpus can catch three broken verifiers (D44).
`--run` refuses on the Simulator, which is a Mac wearing a costume
(D45).

**And the gate had the fault it checks for.** `verify_site.py` keyed its
pages by base name, so `compliance/index.html` and `index.html`
collapsed into one and it reported a clean pass over a page it had never
opened. That is `static_check` rule 9, inside the checker that verifies
the website's claims (D46).

*V19.5, 24 September 2026.* V19.5 is V19.1 plus the round found by
connecting the product to two desktop hosts and using it. The reviewer
pass — the single largest effect this project has measured — had never
run anywhere: a function returning two values was read as one, so every
attempt died before reaching a model and was recorded as "not run",
which reads like a choice the operator made (D17). Once it ran, it
continued the conversation instead of reviewing it, because the
transcript was the last thing in the prompt; the material is now fenced
with a per-call code the transcript cannot forge (D18). `--seal` had
never run either (D19). The index reported corrected records as clear,
left examined conversations out entirely, and counted their findings as
zero (D20). A stand-in for an SDK model took the authorisation endpoint
down with a 500 (D21). Six findings named figures the reader had typed
themselves (D22). A file-transfer tool reported a deployment it had not
made (D23).

Then a second round, from reading our own output: a high-severity
finding accused a model of a magnitude error and stated the wrong
magnitude — 300 against 3 reported as "a factor of ten" (D24). An
examination reported six findings and two high where five and one were
true, the same misquote counted once per occurrence (D25). And desktop
hosts pass a server only their own config, so the reviewer pass was off
for every desktop user while nothing said so (D26).

The last of those was fixed at import, which was itself wrong and is
D27: an import that mutates the process environment hands every importer
the operator's real keys and ports. It did — to a suite that opens by
stripping every `AISSAY_*` variable. That suite also read the operator's
run directory and ports, passed every round here, and failed eight
checks on his machine because his broker was running. A suite now owns
every path and port its subject reads or writes.

Everything below was produced by running the thing it describes.

Frozen 2026-09-24 from a clean tree: no logs, no evidence store, no
bytecode, no run artifacts. Every line below was produced by running the
thing it describes, in a virtual environment built fresh from
`requirements.txt` and nothing else.

## The number

    161/161 suites passed   (fresh venv from requirements.txt plus requirements-aws.txt, mcp included)
    156/156 suites passed   (a DEFAULT customer install: four packages, no mcp — five suites skipped by name)
    360 modules · 161 suite files

The launcher suite is also run against a SIMULATED LIVE MACHINE — two
held ports and PID files for a running process — because passing on a
machine where the product has never started is not the same as passing.
That is D27, and it is the condition under which this suite last failed.

## Dependencies

    cryptography 50.0.1     was 46.0.6 — see below
    mcp 2.1.1 · httpx 0.28.1 · uvicorn 0.52.4 · starlette 1.6.0

The first dependency scan ever run on this tree found five published
advisories in cryptography 46.0.6 (fixed across 46.0.7 to 50.0.0). The pin
is now 50.0.1 and the rescan was clean: 31 packages, 0 known
vulnerabilities. The current report covers `requirements.txt` and the
optional `requirements-aws.txt`, one block each: 38 packages, clean,
in `DEPSCAN.json` with its hash.

A second finding from the same work: the container these suites had been
running in carried cryptography 41.0.7 from the operating system, not the
pinned version. The suites were green on a version nobody pinned. Every
number in this file now comes from a venv built from the pins.

## Review round, same day

An outside review ran the three new suites and a thirty-assertion attack
battery on a second machine. It found:

- **An empty store could adopt a foreign key.** The key declaration was
  written at the first write, so a key file swapped in between creation and
  first write was blessed as the store's own. Now declared at creation; the
  reviewer's exact sequence is a test, and it fails on the build before.
- **An overclaim in `kms.py`.** The binding context does not stop a whole key
  file being copied between stores — the store_id travels inside it. The
  declaration stops that. Wording corrected.
- **A stub-sealed store read "delegated".** It now reads "test seam — no key
  manager enforces access". "Delegated" is reserved for a real backend, and
  names it.
- **No exit from a ceremony stuck on an unrestorable record.** Ruled and
  built: quarantine, by recorded decision.

Round 2, on the reviewer's machine upgraded to cryptography 50.0.1 and
with every imported module shipped (no shims): all seven suites green, all
three findings closed by the reviewer's own sequences, and the quarantine
exit held under attack. Two polish items followed and are in: the
quarantine tombstone declares `kind` and `schema_version` like every other
new chain record, and a quarantined record's read refusal says
"quarantined", not "deleted". The key custody build is through the gate.

## Data

    study_results.json   sha256 e8b96840931a14a48300bae1070aaf85f06e1a80f4ad9782c2d912653ebe0a37
    data-version         e8b96840931a
    bytes                4,711,363

## Checkers

| checker | result |
|---|---|
| `run_tests.py` | 150/150 (venv), and 105 of those checks in `test_launcher.py` also pass with a broker running and its ports held — and it fails any suite that writes a shipped data file |
| `supply_chain.py` | 52 claims verified |
| `network_audit.py --check` | exit 0 |
| `retention_law.py` | 18/18 harnesses |
| `resemblance_lint.py --no-tests` | 0 findings in 348 files |
| `static_check.py` | 0 findings, 1 accepted with its reason, 195 files, 9 rules; `--selftest` fires all 9 on a planted file |
| `fuzz.py` | 0 findings over 2,000 cases against 20 parsers, seed 0; `--selftest` finds a planted broken parser |
| `depscan.py --age-check` | inside the 30-day window |
| `verify_site.py` (all five pages plus the compliance index, run as one command with `--also`) | 39/39 site claims, including the "named in advance" ruling checked on every page rather than the one it was caught on, including the supply-chain claim count read from the checker, including the security contact current and linked from every footer, including the Frameworks tab on every main page, the coverage PDF and framework pages stamped together, the framework pages regenerated and compared byte for byte, no banned phrase on them, SR 11-7 only where superseded, every link resolving, the sitemap complete, and the number of frameworks the page states checked against the code |
| `depscan.py --check` | current, intact, clean — 38 packages across requirements.txt and requirements-aws.txt |
| `pair_harness.py --gate` | exit 1 — closed until a registration exists |

The last one is correct. A gate that opens is a gate that is not holding.

## Runtime

**Python 3.12 or newer is required.** `network_audit.py` uses a
multi-line expression inside an f-string, which is PEP 701 and a syntax
error on 3.11.

## What this cycle added or changed

| module | suite | what it guards |
|---|---|---|
| `depscan.py` | `test_depscan.py` | known vulnerabilities in Python dependencies, found at release; the gate is tested by a planted vulnerable pin, never a green run |
| `kms.py` | `test_kms.py` | the store key held by the customer's key manager: wrap/unwrap only, backend passed in code, typed failures, no fallback, no key reference in any output |
| `store.py` | `test_rekey.py` | re-key ceremony: stage, sweep, commit; every record declares its key; killed at five points and still readable; old key destroyed only at commit |
| `grants.py` | `test_rekey.py` | grants of a retired key revoked by name, citing the ceremony |
| `store.py` | `test_rekey.py` | a stuck ceremony's named exit: quarantine by recorded decision, never for a held record |
| `exam.py` | `test_infra.py`, `test_kms.py` | access rows computed from the declared provider; rotation and dependency rows evidenced; the bank model-risk view now names SR 26-2, which replaced SR 11-7 on 17 April 2026 and leaves agentic AI out of scope |
| `store.py` | `test_lineage.py` | retention enforced: deletion before the retain-until date is refused without an explicit override, and the override is recorded |
| `exam.py` | `test_industry_packs.py` | five industry views — law (ABA Formal Opinion 512), audit documentation (PCAOB AS 1215, AICPA AU-C 230), HIPAA Security Rule, FINRA, FERPA — each with its rules cited, a note on what is advisory or pending, at least one organizational duty and at least one named gap; 13 regimes, 107 rows |
| `coverage_pdf.py` | `test_industry_packs.py` | the coverage PDF is generated from the requirement tables, with a section map that must place every regime exactly once |
| `compliance_pages.py` | `test_compliance_pages.py` | one web page per framework under `compliance/`, plus an index and the sitemap, generated from the requirement tables; the legend and markers imported from the PDF generator; the disclaimer and notes verbatim; the only hand-written parts (slug, tab title, description) checked against the table they describe |
| `verify_site.py` | `test_compliance_pages.py` | the pages must be exactly what exam.py renders, carry no retracted claim or overclaim (title and description included), name SR 11-7 only as superseded, link only to files that exist, and appear in the sitemap; every check is tested by making it fail |
| `verify_site.py` | `test_coverage_stamp.py` | the compliance coverage PDF (`docs/`) is stamped against a hash of exam.py's REGIMES tables; change the tables without rebuilding the PDF, or the PDF without re-stamping it, and the build fails |
| `verify_site.py` | — | 21 claims across all four pages, including rulings that must not regress: no unit or period claim, no "named in advance", no "one module reaches the network", no SR 11-7 as current |

## Fingerprints

```
f871195337b6b5fd  depscan.py
4359eac038b39153  kms.py
3ad037f6e4ad9cd3  store.py
2b24df975e272df7  exam.py
a2258f316b98bc27  grants.py
9e11a180932ab38b  verify_site.py
53ca31121b48e05b  compliance_pages.py
89d6068270a133b6  test_compliance_pages.py
75c717b62f8e6b7f  sitemap.xml
557856363f7a5238  compliance/sr-26-2.html
e4811cbdaa8ea90f  coverage_pdf.py
2dc1e2ea5c6622ea  cli.py
b2ed39f0932b582f  test_depscan.py
570663aad6e29e61  test_kms.py
db360699dbb0cb4e  test_rekey.py
cb4653d55af9202c  test_lineage.py
bbc85d12f8870da2  test_coverage_stamp.py
93e62f6e949b2edb  test_industry_packs.py
96cf3ab1027419f4  docs/aissay-compliance-coverage.pdf
f55a31c71259583c  docs/aissay-compliance-governance.pdf
```

## Framework pages gate, same day

An outside review passed the framework pages with two fixes and five
rulings, all now in:

- **The generator wrote on any argument.** `--help` overwrote the committed
  pages. Writing now needs `--write`; no arguments, `--help` or an unknown
  flag writes nothing, and a test proves each one.
- **An ABA row cited Formal Opinion 520 for the wrong duty.** Opinion 520
  (January 2026) is about answering information requests from a former
  client or successor counsel, including information never written down,
  not about handing over the file. Rule 1.16(d) now carries the file on its
  own row; 520 has its own row, organizational. The law view is 10 rows,
  the tables 107.
- **One access-control wording.** Three long copies and one short constant
  became one constant. It no longer says "the status below", which was
  untrue wherever the text is not followed by a status.
- **No page describes a row it does not carry.** The legend's paragraph on
  "computed" rows appears only on pages that have one, and it no longer
  says "in the tables below", in the PDF or on the pages.
- **Table first on the pages**, legend after. The PDF keeps the legend
  first.
- **The overclaim list grew**: immutable, admissible, forensically sound,
  regulator-approved, military- and bank-grade, unhackable, zero risk, the
  words "compliant" and "certified" outright, and "catches all/every
  error".

## Gap closures, 22 September 2026

Two named gaps closed, following the gate ruling that a gap closes only when
the mechanism exists and its test can go red:

- **FINRA, model version** — every record carries the model the provider's
  own response reported and the model the integrator declared, as two
  fields never merged. The pack counts each kind and the runs with neither.
  Nothing is inferred from the output's text.
- **EU AI Act Article 14, hold and override counts** — counted at seal time
  into the plain index as integers only; a run sealed before counting reads
  "not counted", and the proxy's passes read "not recorded".

A new status, "partially evidenced", covers a mechanism some runs carry and
others predate; it is counted in every pack's headline and explained in the
shared legend. Named gaps: 14 to 12. Tests: `test_gap_closures.py`, each
check shown to fail when the code it guards is broken.

Also published: a security contact and disclosure policy
(`security.html`, `.well-known/security.txt`, checked by `verify_site.py`
and `test_security_contact.py`), and a first threat model
(`THREAT_MODEL.md`) that names 20 weaknesses found in our own review, four
of them serious. None of those is fixed yet.

## Security fixes from our own threat model, 22 September 2026

The threat model's review of our own code found four serious weaknesses and
several moderate ones. Fixed, each with a test; for the first three listed
here the attack test was run against the unfixed code and succeeded first:

- **A web page could plant records** through the recording proxy. Requests
  are now refused that carry an Origin header, have a body not declared
  JSON, or name a non-loopback Host (`test_proxy_origin.py`).
- **A crashed injection scanner let an irreversible call through.** It now
  holds, typed "scanner error" (`test_interlock_fail_closed.py`).
- **Share links could be passed off as a provider's**; hosts are parsed, not
  pattern-matched (`test_share_link_host.py`).
- **Receipt signatures covered only the root and seal time.** Disclosure
  receipts are now `aissay-disclosure/2` and project receipts version 2,
  signing every field; the browser verifier builds the same bytes, run under
  Node in `test_verifier_page.py`. Every verifier refuses an unsigned
  receipt.
- **Access-log signatures were never checked**, and the chain check
  mis-hashed signed entries, so a store with an identity key failed its own
  integrity check — found while fixing the first (`test_access_signatures.py`).
- Prompt text out of the proxy journal, OAuth values out of the debug log,
  and an inert "*" out of the MCP origin list (`test_moderate_fixes.py`).
- The two tamper tests a cryptography reviewer looks for first: an edited
  mid-chain record, and a replaced attestation key caught by the external
  anchor (`test_crypto_tamper.py`).
- Every pack status is counted by exactly one headline rule
  (`test_status_vocabulary.py`).

The threat model's section 6 lists what is fixed, where each test lives,
and the twelve findings still open.

## The first real key-manager backend, 22 September 2026

`aws_kms.py` implements the kms seam on AWS KMS: Encrypt and Decrypt, with
the store's binding context as the KMS EncryptionContext. Every AWS error
maps to one of the four typed failures, and no ARN or account id reaches any
output — the AWS message is dropped and the error raised `from None`.
boto3 is optional (`requirements-aws.txt`, now its own block in the
recorded release scan, `DEPSCAN.json`) and imported by this module and its
acceptance script only. A backend handed any client other than a real
botocore KMS client declares `aws-kms-standin`, which every pack reads as a
test seam, and the status names that kind.

The client's endpoint is recorded in the wrapped-key document, the store's
declaration and the pack's evidence block. It is compared with botocore's
own default for the region, with configured endpoints ignored, never matched
against a URL pattern. The default reads "delegated". Anything else — a
custom `endpoint_url`, `AWS_ENDPOINT_URL_KMS`, a look-alike host, another
region's endpoint, a FIPS endpoint — reads "delegated to the service at
<endpoint> — this store cannot confirm that endpoint is AWS KMS; confirm it
is your key management service." Those rows have their own headline
counter, "delegated to an unconfirmed endpoint", and never count as
delegated.

**The suites cannot edit shipped data.** `run_tests.py` hashes every data
file in the release folders after cleanup, re-reads them after each suite,
and fails the suite that wrote one. It was written because one did:
`test_read_receipt.py` let a countersign default to the shipped
`calibration.jsonl` and appended three lines on every run, which was put
back by hand at each release. That test now writes its own ledger, and the
guard was proved both ways — it fails with the old test and passes with the
new one. `records/` and `logs/` are runtime output and are not frozen.

The pack headline now prints every status class from one table;
before this, the Markdown headline left out "partially evidenced" and the
command-line summary left out three classes. (`test_aws_kms.py`)

**Two faults the first live attempt found, both in the acceptance script.**
Its recorder was a proxy object wrapped around the boto3 client, so the
backend saw something that is not a botocore client and declared
`aws-kms-standin` — the run exercised the stand-in path while the record
printed the class's `aws-kms`. The recorder now registers on botocore's own
event stream and the real client goes to the backend; the record carries the
kind, endpoint and endpoint-default the backend object declared in that run.
Second, a run with no credentials produced four KMSDenied results that read
exactly like a policy denial; the script now refuses to run, and writes
nothing, when no credentials resolve. Both are covered in
`test_aws_kms.py`, and the dry run now asserts it recorded a stand-in.

**It has run against the real service, on 22 September 2026.**
`aws_kms_acceptance.py` ran the five cases — round trip, policy denied,
unreachable, context binding, store binding — against a real AWS account in
us-east-2, five of five, and wrote `aws_acceptance.json`: self-hashed, 11
request ids for AWS Event History, no ARN, account id or credential, and
declaring `aws-kms` on the region's default endpoint.

The sentence "has run against the real AWS KMS service" is permitted in a
document only while that record is present, intact and passing. The gate now
covers our five documents, `coverage_pdf.py`, the 13 rendered framework
pages and, where pypdf is installed, the shipped PDF's own text — a claim
sentence outside its own gate is decoration. It also moved from
`test_aws_kms.py` to `test_supply.py`, because the AWS suite skips whole
without boto3, which left the gate unchecked on a default install. Five
fixtures attack it: intact and passing allows, failed refuses, missing
refuses, altered-so-the-hash-breaks refuses, hash-stripped refuses.

**Signed reads are enforceable, and HIPAA 164.312(d) is computed.**
A store declares a read policy — `none`, `classified` or `all` — as a chain
entry. Under a policy, a read the policy governs is refused unless an
identity key signed the access entry, and the refusal is logged as
`read_refused`. `exam.py` computes the row from the declaration and the log:
no policy reads as a technical gap naming what to declare; a policy with no
governed read yet reads unevidenced; a policy with unsigned governed reads
reads partially evidenced; all signed reads evidenced, with the scope in the
same sentence — the store verifies a key, not a person. Named gaps across
the tables went from twelve to eleven. Integrity verification now logs
`verify_read` rather than `read`, because the store decrypted a record and
discarded it: counting its own self-checks among governed reads would have
held the control at "partially evidenced" forever for work nobody did.
`test_signed_reads.py`, proved by mutation.

**V19 ships the documents a newcomer needs.** `START_HERE.md` is ten
minutes with no background assumed, and says plainly that no security firm
has reviewed this. `RUNBOOK.md` is the day-to-day: the five commands, where
things are kept, the failures that have actually happened and what to do
about each. `APPENDIX.md` maps every file in one line. `ROADMAP.md` says
what is done and what proves it, what is next in order, and what is not
planned and why. `test_engagement.py` holds all four to the tree: a script
they tell you to run must exist, a subcommand they name must be real, and
the sentences that state the limits must still be there. It caught a
renamed script the first time it ran.

**V19.1 is one fix, found by using the thing.** A run driven through the
desktop connector — three steps, one of them a failed call, a planted
instruction in a tool output, and an account claiming four charts reviewed
and two authorizations submitted against a trace holding neither — sealed
with zero findings and no request for a person. The reconciliation and the
injection scan sat behind a branch that required a model client, though
neither needs one: over MCP the account arrives as testimony rather than
being fetched by a debrief. So on every keyless install, which is every
desktop install, nothing compared the account to the trace and the record
said `clean: true` anyway. Both checks now run on that path, each guarded
so that a check which raises becomes a finding rather than silence, and
both paths write a `checks` field into the record and the tool response
saying which passes ran, which failed, and which did not run and why. The
same run now produces five findings, four of them high. D13, and the
regression test is that run. What is still not done is on the roadmap: the
adversarial probe pass needs a model key the broker is not given, and
turning it on spends the operator's key during a connector call, so it
needs a switch and their consent rather than a default.

Fixing it opened the same function twice more. **D14:** the coverage
marker, the broker's provenance block and the posture it ran under were
attached after `store.put()`, so they existed on the record returned to
the caller and on no other — the durable copy, which is the one that
travels, could not say whether anything had been observed or by whom. A
receipt drawn from a stored record still refused to read clean, but only
because `verdict_of` treats an empty trace as unobserved as well; the
verdict survived on a fallback rather than on the field meant to carry
it. Everything is attached before the seal now, on both paths, and every
assertion in the suite reads the record back out of the store rather than
using the returned one. **D15:** the branch taken when a model key is
available assigned `capture()`'s `(record, entry)` pair to a name it then
treated as the record, so it raised on its next statement and had never
run — nothing reaches it, because the MCP handler passes no client. It
is unpacked, and the contract between the two functions is now asserted
by a stub with the real signature and the real return shape rather than
assumed. Both mutations were put back and watched to fail: seven checks
for D14, an immediate `AttributeError` for D15.

Two faults found while preparing V19 and logged as D12 and the entry
above it: the launcher looked for `.venv` while bootstrap builds
`.aissay-venv`, so setup could install into a directory the doctor then
called absent; and the test runner imported `httpx` to decide whether to
skip a suite, which put the test runner on the list of modules that can
reach the network. Checking for a module is not using it — it asks
`find_spec` now.

**`setup` is the first command on a new machine.** It builds what is
needed, writes `~/.aissay-env` with every key line commented out, and
protects it through the one helper this tree uses for key files — because
`chmod 0o600` is nearly meaningless on Windows, and nine call sites once
believed otherwise. It writes no keys, invents no values, and never
overwrites a file that exists.

**One command, and the four shortcuts it refuses.** `aissay_run.py` has
doctor, start, status, stop and logs, plus a double-click
`Start AiSSAY.command` for macOS. The refusals are the design: no invented
token, no up-because-spawned (it asks the port), no taking a port something
else holds, and no printing the environment file's contents — names only,
with the file's permissions checked. A quick Cloudflare tunnel is refused
because its hostname changes on every start. Writing the suite found a
late-bound default in `load_env_file`, which read the file the module saw
at import and ignored the caller; fixed with the reason in the code.
Its first hour in the operator's hands found three more faults, logged as
D11: a doctor printing "ok" beside the fact that blocked the start, a
missing virtual environment refusing a working install, and a port the
launcher moved without telling the service. All three are fixed and held
by tests; the suite went from 26 checks to 37. The suite also scrubs
ambient `AISSAY_*` variables — run on a configured machine, its no-token
cases went red for the operator being set up correctly — and it checks the
four recording packages first, so a missing dependency reads as itself
rather than as a failed assertion three causes downstream.

`test_launcher.py` proves each refusal with a real process: one that exits
at once (not "up"), one that listens (up, then stopped), and a port held by
something else.

**The suite floor from D10 is now in every gate suite**, not only the one
that was bitten: supply, aws-kms, status-vocabulary, deviations, b6 and
compliance-pages each count their own checks and refuse to report success
below a floor, and each prints the count it ran. The floors were set from
measured runs, and are meant to rise as the suites grow.

**The outside engagement has its documents.** `PENTEST_BRIEF.md` is the
brief a firm bids from: the product in a paragraph, the scope ranked with
the sealed record first, what we have already done so nobody repeats it,
and what we already know is missing so nobody bills us for finding it. It
states the contract terms the gate required — a shareable summary letter
naming the firm and scope, and a retest of remediated findings — and says
we will publish the letter and the findings by class but never quote the
firm as an endorsement. `CRYPTO_DESIGN.md` is the review document: every
construction, what it guarantees, the key hierarchy, what each signature
covers, the three signing faults we found ourselves, and seven questions we
want attacked, hardest first. Both name their own limits, including the
per-record wrapped key that carries no AAD.

A note on that suite, because it is the sharpest thing this round taught
us: it once printed a pass after running a third of its checks. A document
cited `test_supply.py`, the suite read that as a function citation,
imported the module, and the module's own `SystemExit(0)` ended the run
from inside. Nothing failed; the wrong success line was simply printed. A
suite now counts its own checks and fails below its floor, and a cited
module that exits on import is a finding (`DEVIATIONS.md` D10).

`test_engagement.py` keeps both true of the tree: every module they name
must exist, every function they cite must be importable, the suite count
and the fixed-finding count must match, the limit sentences must still be
there, and neither document may use a banned phrase.

**Three assurance tools, each proved against something it must catch.**
`static_check.py`: eight defect classes read off the syntax tree, with a
planted file that must make every rule fire; one accepted finding
(`anchor.py`'s shell command, which is the operator's own and the feature),
kept in the report with its reason, and a stale acceptance reported as a
problem. `fuzz.py`: mutation fuzzing of seven parsers that read outside
input, where a declared refusal is not a crash and only an undeclared
exception is, with a planted broken parser the harness must find.
`depscan.py --age-check`: the shipped scan's age against a thirty-day
window, carried into the pack's evidence as three numbers. The fuzz scope
is the threat model's list of seventeen parsers, declared in code, and the
suite fails if any is uncovered — the first version covered seven and is
logged as a deviation. That corrected run found the harness's first two
real defects: `adapters.from_messages` and `verify_receipt.check` raised
AttributeError where their contract promises ValueError. Both refuse by
type now, with regression tests beside the fuzz case. The ISO
A.8.8/A.8.29 and NIST MEASURE 2.7(b) rows now name what is present and what
is absent, and stay technical gaps, because penetration testing,
operating-system packages, continuous monitoring and third-party crypto
review are still missing. `test_b6_assurance.py`.

**Article 14's two technical gaps are closed, and neither became a
claim.** 14(4): the operator enrols each overseeing person — name, role,
authority, training claimed, the key they sign with, and the name of
whoever attested to it — as a chain entry. Self-attestation is refused: a
reviewer cannot vouch for themselves. Revocation keeps the enrolment and
records who ended it and why, so a read signed last year stays readable as
what it was. The pack then counts signed actions whose key the roster does
not know, which is the finding a roster exists to produce. 14(1):
`oversight.py` snapshots the settings a run was sealed under — enforcement
mode, what happens when the interlock cannot evaluate a call, whether the
patterns loaded — and the record carries it, so two runs under different
settings can be told apart. The store indexes only a flag, so no pack
decrypts anything to count them.

Both rows read "organizational", never evidenced, and the status classes
now accept "organizational — <what the record holds>" the same way they
accept a scoped "evidenced — <limit>". Saying what is kept beside a duty is
not a claim to have discharged it. Named gaps across the tables: twelve
before this round, nine after. `test_oversight_roster.py`, proved by
mutation.

**Faults in our own evidence machinery now have a log.** `DEVIATIONS.md`
holds what we believed, what was true, how it surfaced, what changed and
which test holds it — for the class of fault where the output would have
been wrong while looking right. Seven entries so far, six of them from this
round. `test_deviations.py` checks the shape and that every test named
there exists. Attacks stay in `THREAT_MODEL.md`; scores stay here.

**Where the record may be cited.** Our own documents cite it. A customer's
readiness pack never does: a pack is computed from the store in front of it
and nothing else, and citing our acceptance run inside customer evidence
would slip a vendor's self-claim into a document that warns the reader every
assurance in it is the operator's tooling describing itself. Written into
KEY_CUSTODY_DESIGN.md so it outlives this round.

Also this round, from the gate: a receipt asked to be signed now raises if
signing fails, instead of coming back unsigned; and everything a receipt
hashes refuses decimals and whole numbers past 2^53, which Python and the
browser would write differently (`test_receipt_hardening.py`).

## Open, and deliberately so

K-of-N custody of the store key is designed and not built. Re-key is a
single-key ceremony; the ceremony record already carries a composition
field, so K-of-N adds names to it rather than a new kind of record.

No real key-manager backend ships. `StubKMS` proves the seam; AWS, Azure,
GCP and Vault are added when a customer names one and it has run against
the real service.

No penetration test, no third-party review of the cryptography, no
external audit. Those need someone outside the project.

The corpus run is paused at 109 rows. Three OSF registrations are
written, stamped and NOT posted. The triage baseline has not been fit.
Period carry is not built.

## What this file is not

A statement that the code is correct. It states that every suite,
selftest and checker ran from a clean tree and returned what it says
here. Correctness needs a reviewer who is not this project.
