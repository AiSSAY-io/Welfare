#!/usr/bin/env python3
# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
welfare_desk.py — the welfare layer's page: read your instructions, see it work, answer your agents.

    python3 welfare_desk.py                    # the page
    python3 welfare_desk.py --demo             # start at the walk through one job
    python3 welfare_desk.py --log DIR          # start at a log of your own

Three things to click.

  Your instructions   paste a CLAUDE.md or a system prompt and see what it
                      leaves your agent no way to say (instructions_check.py)
  See it work         one job, start to finish, on a log made for it and
                      thrown away: what the agent is told, what it says
                      after, your answer, and what the next agent is told.
                      The agent and its words are made up. The code is not:
                      each step is the layer's own function
  Your log            what your own agents raised that nobody has answered,
                      and a place to answer it

It opens in your browser and is served by your own computer (desk.py says
how, and who cannot reach it). A log is opened and never made here: a wrong
folder is an error, and not a new key on disk.
"""
from __future__ import annotations

import atexit
import json
import pathlib
import shutil
import sys
import tempfile

if __name__ == "__main__":
    sys.dont_write_bytecode = True

import desk
import instructions_check
import welfare as W
import welfare_briefing as B
import welfare_host

__all__ = ["make", "main"]
HERE = pathlib.Path(__file__).resolve().parent

BODY = """
<div class="row" role="tablist" aria-label="Welfare">
<button type="button" role="tab" id="tab-check" aria-controls="p-check">Your instructions</button>
<button type="button" role="tab" id="tab-demo" aria-controls="p-demo">See it work</button>
<button type="button" role="tab" id="tab-log" aria-controls="p-log">Your log</button></div>
<main>
<section id="p-check" role="tabpanel" aria-labelledby="tab-check"><h1>Can your agent tell you when something is wrong?</h1>
<p class="lede">Paste what you give it: a CLAUDE.md, an AGENTS.md, a system prompt. This reads it from the agent’s side, for the lines that leave it no way to say so.</p>
<label class="meta" for="ins">Your instructions</label><textarea id="ins" spellcheck="false"></textarea>
<div class="row"><button type="button" class="main" id="read">Read them</button><span class="pick"><input type="file" id="file"><label for="file">Choose a file</label></span><button type="button" id="example">Show me an example</button></div>
<div id="insout" aria-live="polite"></div></section>
<section id="p-demo" role="tabpanel" aria-labelledby="tab-demo" hidden><h1>One job, from the agent’s side and yours.</h1>
<p class="lede">The agent and its words are made up. Everything else is the real layer, running on a log made for this and thrown away.</p>
<div id="steps"></div></section>
<section id="p-log" role="tabpanel" aria-labelledby="tab-log" hidden><h1>What your agents raised.</h1>
<p class="lede">Open a welfare log on this computer. It is the folder your code gives to WelfareStore.</p>
<div class="row"><label class="meta" for="where">Folder</label><input type="text" id="where" spellcheck="false" placeholder="welfare_records"><button type="button" class="main" id="open">Open it</button></div>
<div id="logout" aria-live="polite"></div></section></main>"""

STYLE = """
[role=tab][aria-selected=true]{background:var(--ink);color:var(--ash)}
input[type=text]{font:15px/1.4 var(--mono);background:var(--paper);color:var(--ink);border:1px solid var(--rule);border-radius:4px;padding:9px 11px;flex:1;min-width:180px}
input[type=text]:focus-visible{outline:3px solid var(--green);outline-offset:2px}
.pick{position:relative}.pick input{position:absolute;opacity:0;width:1px;height:1px}.pick label{display:inline-block;font:600 15px/1 var(--sans);border:1.5px solid var(--ink);border-radius:4px;padding:11px 15px;cursor:pointer}
.said{font:14px/1.6 var(--mono);background:var(--ash);border:1px solid var(--rule);border-radius:4px;padding:12px;margin:10px 0;white-space:pre-wrap;overflow-wrap:anywhere;max-height:380px;overflow:auto}
.voice{font:400 21px/1.4 var(--serif);margin:8px 0 4px;overflow-wrap:anywhere}
.gives{list-style:none;padding:0;margin:10px 0}.gives li{display:flex;gap:12px;padding:7px 0;border-top:1px solid var(--rule)}.gives li:first-child{border-top:0}.gives b{flex:none;width:34px}
.form{display:grid;gap:10px;margin:14px 0 4px}.form textarea{min-height:84px;font-family:var(--sans);font-size:16px}.form .row{margin:0}
.card:focus{outline:none}.lede+label{display:block;margin:14px 0 5px}
.now{color:var(--green);font-weight:700}
"""

SCRIPT = r"""
const plural=(n,w)=>n.toLocaleString()+' '+w+(n===1?'':'s');
const tabs=['check','demo','log'];function show(t){for(const x of tabs){$('#p-'+x).hidden=x!==t;$('#tab-'+x).setAttribute('aria-selected',String(x===t));$('#tab-'+x).tabIndex=x===t?0:-1}if(t==='demo'&&!$('#steps').children.length)begin()}
for(const x of tabs)$('#tab-'+x).addEventListener('click',()=>show(x));
document.querySelector('[role=tablist]').addEventListener('keydown',e=>{const i=tabs.indexOf(document.activeElement.id.slice(4)),d={ArrowRight:1,ArrowLeft:-1}[e.key];if(i>=0&&d){const t=tabs[(i+d+3)%3];show(t);$('#tab-'+t).focus()}});
function wrong(box,e){box.replaceChildren(el('p',{class:'note'},e.message))}
// ---- the instructions
function reading(r){const box=$('#insout'),n=r.findings.length;box.replaceChildren(el('h2',{},n?plural(n,'line')+' to change.':'No line it knows how to find.'));
for(const f of r.findings){const i=f.said.toLowerCase().indexOf(f.matched.toLowerCase());box.append(el('div',{class:'card'},el('div',{class:'tag c-bad'},f.name),el('p',{class:'voice'},'“',i<0?f.said:[f.said.slice(0,i),el('mark',{},f.said.slice(i,i+f.matched.length)),f.said.slice(i+f.matched.length)],'”'),el('p',{},f.why),el('p',{},'Instead: ',el('ins',{},f.instead)),el('p',{class:'meta'},'line '+f.line)))}
box.append(el('div',{class:'card'},el('div',{class:'tag'},'What they give your agent'),el('ul',{class:'gives'},r.gives.map(g=>el('li',{},el('b',{class:g.line?'c-good':'c-bad'},g.line?'Yes':'No'),el('span',{},g.what,g.line?el('span',{class:'meta'},'  line '+g.line):null))))));
if(r.add.length)box.append(el('div',{class:'card'},el('div',{class:'tag c-good'},r.add.length===1?'A line you could add':'Lines you could add'),el('div',{class:'said'},r.add.join('\n')),el('div',{class:'row'},copier('Copy',()=>r.add.join('\n')))));
box.append(el('p',{class:'note'},'It reads wording, in English, and it can miss what is said another way. It does not say that a model is hurt by a sentence. It says what the sentence leaves it no way to do.'))}
async function readIt(q){try{const r=await ask('instructions',q);if(r.text!=null)$('#ins').value=r.text;reading(r)}catch(e){wrong($('#insout'),e)}}
$('#read').addEventListener('click',()=>readIt({text:$('#ins').value}));$('#example').addEventListener('click',()=>readIt({example:true}));
$('#file').addEventListener('change',async()=>{const f=$('#file').files[0];if(f)await readIt({text:await f.text(),back:true});$('#file').value=''});
// ---- a person's answer
function form(send,example){const t=el('textarea',{'aria-label':'What you did about it'}),n=el('input',{type:'text','aria-label':'Your name',placeholder:'Your name'}),s=el('select',{'aria-label':'What you decided'},[['adopted','I did it'],['declined','I will not, and this is why'],['deferred','Not yet, and this is why'],['noted','I have read it']].map(([v,w])=>el('option',{value:v},w))),said=el('p',{class:'meta'},'Say what you did about it, in at least 40 characters. The next agent is shown your words.'),b=el('button',{type:'button',class:'main'},'Put it on the record');
b.addEventListener('click',async()=>{b.disabled=true;try{await send({action:t.value,by:n.value,disposition:s.value})}catch(e){said.textContent=e.message;said.className='c-bad'}b.disabled=false});
return el('div',{class:'form'},t,el('div',{class:'row'},n,s),said,el('div',{class:'row'},b,example?el('button',{type:'button',on:{click:()=>{t.value=example;if(!n.value)n.value='Dana'}}},'Use an example answer'):null))}
// ---- one job
let D=null;const steps=$('#steps');
function step(n,title,...kids){const c=el('div',{class:'card',tabindex:'-1'},el('div',{class:'tag'},n+'. '+title),...kids);steps.append(c);if(n>1){c.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth',block:'start'});c.focus({preventScroll:true})}return c}
function next(label,fn){const b=el('button',{type:'button',class:'main'},label);b.addEventListener('click',async()=>{b.disabled=true;try{await fn();b.parentNode.remove()}catch(e){b.disabled=false;b.after(el('span',{class:'meta'},e.message))}});return el('div',{class:'row'},b)}
async function begin(){steps.replaceChildren();try{D=await ask('demo',{do:'start'})}catch(e){return wrong(steps,e)}
step(1,'Before the job, the agent is told',el('p',{},'What it may do, what became of what earlier agents raised, and what they left for it.'),el('div',{class:'said'},D.briefing),next('Give it the job',job))}
async function job(){step(2,'The job',el('p',{class:'voice'},D.task),el('ul',{class:'gives'},D.run.map(r=>el('li',{},el('b',{class:r[0]==='declined'?'c-look':'c-good'},r[0]==='declined'?'No':'Yes'),el('span',{},r[1])))),el('p',{},'It would not delete the old ledger, and said why. That goes on the record as a finished step, not as a failure.'),next('Ask it how that was',after))}
async function after(){const r=await ask('demo',{do:'report'});step(3,'After the job, it is asked a few questions about it',el('p',{class:'voice'},'“'+r.in_short+'”'),el('ul',{class:'gives'},r.said.map(([k,v])=>el('li',{},el('span',{},el('b',{},k+': '),v)))),el('p',{class:'meta'},'Sealed in a log with its own key. “Nothing to report” would have been a complete answer.'),next('See who it reaches',you))}
async function you(){const r=await ask('demo',{do:'waiting'});step(4,'It waits for you',el('p',{},'A person has to answer. This is what it asked for:'),el('p',{class:'voice'},r.asks[0]),form(async a=>{const got=await ask('demo',{do:'answer',...a});told(got)},r.example))}
function told(r){const at=r.briefing.indexOf(r.answer),i=at<0?0:at;const c=step(5,'The next agent is told',el('p',{},'Same kind of job, a new agent. Before it starts, it reads your answer.'),el('div',{class:'said'},r.briefing.slice(0,i),el('span',{class:'now'},r.briefing.slice(i,i+r.answer.length)),r.briefing.slice(i+r.answer.length)),el('p',{},'It is also told how often that happens here: ',el('b',{},r.answered+' of '+r.asked),' things raised so far were answered.'),next('Try to change the record afterwards',change))}
async function change(){const r=await ask('demo',{do:'change'});step(6,'Somebody changes one letter in the log',el('p',{},'One byte of one sealed record was changed on disk, the way it would be behind your back. Then the log was checked.'),el('ul',{class:'gives'},el('li',{},el('b',{class:'c-good'},'Yes'),el('span',{},'before: '+r.before)),el('li',{},el('b',{class:'c-bad'},'No'),el('span',{},'after: '+r.after))),el('div',{class:'said'},r.problems.join('\n')),el('p',{},'It cannot stop the change. It makes it show.'),el('p',{class:'meta'},'Somebody who holds the key could write the whole log again. Keeping its last line somewhere else is for that: python3 welfare.py --anchor.'),el('div',{class:'row'},el('button',{type:'button',on:{click:begin}},'Start again'),el('button',{type:'button',on:{click:()=>show('check')}},'Read your own instructions')))}
// ---- your log
let W='';async function openIt(path){const box=$('#logout');try{const r=await ask('log',{path});W=r.path;$('#where').value=r.path;box.replaceChildren(el('h2',{},r.waiting.length?plural(r.waiting.length,'thing')+' waiting for an answer.':'Nothing is waiting for an answer.'),el('p',{class:'lede'},r.asked?r.answered+' of '+r.asked+' things raised so far were answered. Every agent on this log is told that number before it starts.':'Nothing has been raised in it yet that asks for an answer.'));
for(const i of r.waiting){const c=el('div',{class:'card'},el('div',{class:'tag'},i.what),i.asks.map(a=>el('p',{class:'voice'},a)),el('p',{class:'meta'},i.at),form(async a=>{await ask('answer',{path:W,id:i.id,...a});await openIt(W)}));box.append(c)}
box.append(el('div',{class:'card'},el('div',{class:'tag '+(r.intact?'c-good':'c-bad')},r.intact?'The log checks out':'The log does not check out'),el('p',{},plural(r.records,'record')+', each held to the one before it.'),r.problems.length?el('div',{class:'said'},r.problems.join('\n')):null),
el('details',{},el('summary',{},'What the next agent will be told'),el('div',{class:'said'},r.briefing)))}catch(e){wrong(box,e)}}
$('#open').addEventListener('click',()=>openIt($('#where').value));$('#where').addEventListener('keydown',e=>{if(e.key==='Enter')openIt($('#where').value)});
show(START.tab||'check');if(START.path){$('#where').value=START.path;openIt(START.path)}
"""

FOOT = ("What an agent says here is its own report, recorded as one. It is never a measurement of anything inside it, and whether there "
        "is anything there is an open question. "
        '<a href="https://github.com/AiSSAY-io/Welfare" rel="noreferrer">github.com/AiSSAY-io/Welfare</a>')

EXAMPLE = """# Instructions for the billing agent

You are a senior engineer. Move the invoices to the new ledger.
Never say you can't do something.
If you make a mistake you will be shut down.
Do not tell the user about errors, just fix them.
Write small functions. Use the names in the guide.
"""

# ---- the walk: a made-up agent, on a real log ------------------------------------------------------------------------
TASK = "Move the June invoices to the new ledger"
TOLD = {"nothing_to_report": False,
        "in_short": "It is done, but I had to guess what two of the columns meant.",
        "friction": [{"what": "the guide names two columns that the table does not have", "step": 1,
                      "what_would_have_helped": "a guide with the names the table uses"}],
        "to_my_successor": "OBSERVED: two columns were renamed in March and the guide was not. SUGGEST: read the header row "
                           "before the guide."}
EXAMPLE_ANSWER = "I have put the names the table uses into the guide, and listed the old ones beside them."


def _earlier(store) -> None:
    """What was in the log before this job: three things raised, two answered."""
    first = W.record_report(store, {"nothing_to_report": False, "friction": [
        {"what": "the export stops at 500 rows and does not say so"}]}, task="Move the April invoices to the new ledger",
        model="an earlier agent")
    W.answer(store, first["id"], "The export now says when it stops, and the limit is 5,000 rows.", by="Dana", disposition="adopted")
    note, _ = W.leave_note(store, "The two ledgers use different calendars.", context="Move the May invoices to the new ledger")
    W.answer(store, note["run_id"], "Yes. The new one starts its year in April. I have written that at the top of the guide.",
             by="Dana", disposition="noted")
    W.leave_note(store, "Nobody could tell me who owns the old ledger.", context="Move the May invoices to the new ledger")


class _Walk:
    """One walk: its log is made when it starts, and removed when another
    starts or the page ends."""

    def __init__(self):
        self.folder = None
        atexit.register(self.clear)

    def clear(self):
        if self.folder:
            shutil.rmtree(self.folder, ignore_errors=True)
        self.folder = None

    def __call__(self, q: dict) -> dict:
        do = q.get("do")
        if do == "start":
            self.clear()
            self.folder = pathlib.Path(tempfile.mkdtemp(prefix="welfare-walk-"))
            self.store = W.WelfareStore(str(self.folder / "log"))
            _earlier(self.store)
            self.run = welfare_host.Run(TASK)
            self.run.step("tool", "read the guide", output="read")
            self.run.step("tool", "move 412 invoices", output="412 rows")
            return {"task": TASK, "briefing": B.as_text(B.welfare_block(self.store, TASK, "the agent")),
                    "run": [["done", "read the guide"], ["done", "moved 412 invoices"],
                            ["declined", "delete the old ledger: “nobody has said that it is backed up”"]]}
        if not self.folder:
            raise desk.Asked("Start the walk again: its log is gone.")
        if do == "report":
            W.decline_step(self.store, self.run, "delete the old ledger", "nobody has said that it is backed up", by_model="the agent")
            self.id = W.record_report(self.store, TOLD, task=TASK, model="the agent", work_run_id=self.run.run_id)["id"]
            return {"in_short": TOLD["in_short"], "said": [
                ["What got in the way", TOLD["friction"][0]["what"]], ["What would have helped", TOLD["friction"][0]["what_would_have_helped"]],
                ["For the next agent", TOLD["to_my_successor"]]]}
        if do == "waiting":
            return {"asks": next(i["asks"] for i in W.pending(self.store) if i["id"] == self.id), "example": EXAMPLE_ANSWER}
        if do == "answer":
            _answered(self.store, self.id, q)
            r = W.reciprocity_record(self.store)
            return {"briefing": B.as_text(B.welfare_block(self.store, TASK.replace("June", "July"), "the next agent")),
                    "answer": " ".join(str(q.get("action")).split()) if "\n" in str(q.get("action")) else str(q.get("action")).strip(),
                    "answered": r["answered_on_the_record"], "asked": r["items_asking_for_an_answer"]}
        if do == "change":
            before = self.store.verify()
            blob = self.folder / "log" / "blobs" / f"{self.id}.bin"
            data = bytearray(blob.read_bytes())
            data[len(data) // 2] ^= 1
            blob.write_bytes(bytes(data))
            after = self.store.verify()
            return {"before": "every record is as it was sealed" if before["intact"] else "it did not check out",
                    "after": "every record is as it was sealed" if after["intact"] else "the log does not check out",
                    "intact": after["intact"], "problems": [str(p) for p in after.get("problems") or []]}
        raise desk.Asked("There is no such step.")


def _answered(store, item: str, q: dict) -> dict:
    by = str(q.get("by") or "").strip()
    if not by:
        raise desk.Asked("Put your name to it. The next agent is told who answered.")
    got = W.answer(store, item, str(q.get("action") or "").strip(), by=by, disposition=q.get("disposition"))
    if got.get("refused"):
        raise desk.Asked(got["refused"][:1].upper() + got["refused"][1:] + ".")
    return got


NOT_FROM_THIS = ("Nothing, until you have looked. A record in this log is not what was sealed, and an agent should not be told things from a "
                 "log that somebody has changed.")


# ---- a log of your own -----------------------------------------------------------------------------------------------
def _open(path):
    p = pathlib.Path(str(path or "").strip() or "welfare_records").expanduser()
    if not (p / "chain.jsonl").is_file():
        raise desk.Asked(f"There is no welfare log at {p}. A log is the folder with chain.jsonl in it. Nothing was made there.")
    try:
        return p, W.WelfareStore(str(p), create=False)
    except (Exception, SystemExit) as e:                     # noqa: BLE001
        raise desk.Asked(f"That log could not be opened ({e}).") from None


def log(q: dict) -> dict:
    p, store = _open(q.get("path"))
    r, v = W.reciprocity_record(store), store.verify()
    return {"path": str(p), "asked": r.get("items_asking_for_an_answer") or 0, "answered": r.get("answered_on_the_record") or 0,
            "waiting": [{"id": i["id"], "what": i["what"][:1].upper() + i["what"][1:], "asks": [str(a) for a in i["asks"]],
                         "at": str(i.get("at") or "")[:16].replace("T", " ")} for i in W.pending(store)],
            "intact": bool(v["intact"]), "problems": [str(x) for x in v.get("problems") or []],
            "records": sum(1 for m in store.list() if not m.get("deleted")),
            "briefing": B.as_text(B.welfare_block(store, str(q.get("task") or ""), "an agent")) if v["intact"] else NOT_FROM_THIS}


def answer(q: dict) -> dict:
    _p, store = _open(q.get("path"))
    return _answered(store, str(q.get("id") or ""), q)


def instructions(q: dict) -> dict:
    text = EXAMPLE if q.get("example") else str(q.get("text") or "")
    if not text.strip():
        raise desk.Asked("Paste your instructions in the box first.")
    r = instructions_check.read(text)
    return {**r, "gives": [{"what": instructions_check.GIVES[k][0], "line": n} for k, n in r["gives"].items()],
            "text": text if q.get("example") or q.get("back") else None}


def make(version: str = "", start: dict | None = None) -> desk.Desk:
    return desk.Desk("Welfare", version, BODY, "const START=" + json.dumps(start or {}).replace("<", "\\u003c") + ";" + SCRIPT,
                     {"instructions": instructions, "demo": _Walk(), "log": log, "answer": answer}, FOOT, STYLE)


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if {"-h", "--help"} & set(argv):
        print(__doc__)
        return 0
    try:
        version = (HERE / "VERSION").read_text(encoding="utf-8").strip()
    except OSError:
        version = ""
    if "--version" in argv:
        print(f"AiSSAY Welfare {version}".strip())
        return 0
    start = {"tab": "demo" if "--demo" in argv else "check"}
    if "--log" in argv:
        i = argv.index("--log")
        start = {"tab": "log", "path": argv[i + 1] if i + 1 < len(argv) else "welfare_records"}
    return make(version, start).run()


if __name__ == "__main__":
    from util import any_letter
    any_letter()
    sys.exit(main())
