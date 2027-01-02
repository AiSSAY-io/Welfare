# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
desk.py — a tool's page, in your own browser, served by your own computer to nobody else.

Tally and Trial Plate each have a page for people who would rather click
than type. This is what stands behind it: a very small server that starts
with the tool, hands one page to the browser on this computer, answers what
that page asks, and ends when the window is closed.

WHO CAN REACH IT. It listens on 127.0.0.1, which only this computer can
reach, on a port the system picks. Other pages open in the same browser are
kept out three ways. The page is handed over only with a key that is made
new each time, and every question has to carry it. A request has to name
this server as the place it was sent (an outside page that points its own
name at 127.0.0.1 names itself). And the page may load nothing from
anywhere: its Content-Security-Policy allows its own script, its own style,
and questions to this server.

WHETHER THERE IS A NEWER ONE (20.17.0). No tool asks by itself. At the foot
of its page is the version, and a link the person can press: it opens
aissay.io/new, and the version goes with it after the #, which is the part of
an address that a browser sends to nobody.

WHAT IT KEEPS. Nothing. A file dropped on the page is held in a temporary
folder while it is read, and the folder is removed before the answer is
sent. It writes no log. (The button that adds a tool to another app is the
tools' own, and what that writes is in tools_apps.py.)

Standard library only.
"""
from __future__ import annotations

import base64
import http.server
import json
import os
import pathlib
import re
import secrets
import shutil
import sys
import tempfile
import threading
import time
import webbrowser

from local_server import LocalServer

MAX_BODY = 200 * 1024 * 1024
QUIET_FOR = 30 * 60            # seconds with no word from the page before the server ends by itself

# The look both tools share. Paper, ink, and one green: the assay office's own.
STYLE = """
:root{--ash:#E6E7E1;--paper:#F4F5F0;--ink:#171B1A;--lead:#5F6763;--rule:#C6C9C0;--green:#245D52;--red:#97351F;--amber:#7F5A0B;--blue:#38506B;
--serif:"Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;--sans:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
@media (prefers-color-scheme:dark){:root{--ash:#161A19;--paper:#1F2423;--ink:#E9EBE5;--lead:#9BA39E;--rule:#39403D;--green:#7FC2B2;--red:#EE9A82;--amber:#E0B457;--blue:#9DBBDC}}
*{box-sizing:border-box;margin:0}html{color-scheme:light dark}
body{background:var(--ash);color:var(--ink);font:16px/1.55 var(--sans);-webkit-font-smoothing:antialiased}
.wrap{max-width:900px;margin:0 auto;padding:0 24px 80px}
header{display:flex;align-items:center;gap:12px;padding:22px 0;flex-wrap:wrap}
.mk{width:26px;height:26px;border:2.5px solid var(--ink);border-radius:3px;background:linear-gradient(var(--ink) 50%,transparent 50%);flex:none}
header b{font-size:19px}header .grow{flex:1}
h1{font:400 clamp(28px,5vw,44px)/1.14 var(--serif);letter-spacing:-.01em;margin:26px 0 12px;max-width:24ch;text-wrap:balance}
h2{font:400 24px/1.25 var(--serif);margin:44px 0 12px}
.lede{color:var(--lead);max-width:60ch}
button,.btn,select{font:600 15px/1 var(--sans);border:1.5px solid var(--ink);background:transparent;color:var(--ink);border-radius:4px;padding:11px 15px;cursor:pointer}
button.main{background:var(--ink);color:var(--ash)}button.link{border:0;padding:4px 0;text-decoration:underline;text-underline-offset:3px;font-weight:500}
button:focus-visible,select:focus-visible,textarea:focus-visible,a:focus-visible,label:focus-within,summary:focus-visible{outline:3px solid var(--green);outline-offset:2px}
button[aria-pressed=true]{background:var(--ink);color:var(--ash)}button:disabled{opacity:.45;cursor:default}
select{appearance:auto;padding:9px}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:18px 0}
.card{background:var(--paper);border:1px solid var(--rule);border-radius:6px;padding:20px 22px;margin:14px 0}.card>.row:last-child{margin-bottom:2px}
.tag{font-weight:700;font-size:14px}.c-contradicted,.c-bad{color:var(--red)}.c-never_run{color:var(--red)}.c-stale,.c-look{color:var(--amber)}.c-unverifiable{color:var(--blue)}.c-witnessed,.c-good{color:var(--green)}
.meta{color:var(--lead);font-size:14px}
.tag+p{margin-top:6px}.fact+.fact{margin-top:8px}
.quote{font:400 21px/1.4 var(--serif);margin:8px 0 10px;overflow-wrap:anywhere}
pre{font:13px/1.5 var(--mono);background:var(--ash);border:1px solid var(--rule);border-radius:4px;padding:12px;margin:10px 0;max-height:320px;overflow:auto;white-space:pre-wrap;overflow-wrap:anywhere}
code{font:.88em/1.5 var(--mono);background:var(--ash);border:1px solid var(--rule);border-radius:3px;padding:1px 5px;overflow-wrap:anywhere}
details summary{cursor:pointer;color:var(--lead);font-size:15px;padding:4px 0}
textarea{width:100%;min-height:150px;font:14px/1.5 var(--mono);background:var(--paper);color:var(--ink);border:1px solid var(--rule);border-radius:4px;padding:12px;resize:vertical}
.drop{border:2px dashed var(--rule);border-radius:8px;padding:34px 22px;text-align:center;margin:18px 0;background:var(--paper)}.drop.over{border-color:var(--green)}
.drop input{position:absolute;opacity:0;width:1px;height:1px}.drop label{font-weight:600;text-decoration:underline;text-underline-offset:3px;cursor:pointer}
.bar{display:flex;height:16px;gap:3px;margin:22px 0 10px}.bar i{border-radius:2px;min-width:5px}
.bg-witnessed{background:var(--green)}.bg-contradicted,.bg-never_run{background:var(--red)}.bg-stale{background:var(--amber)}.bg-unverifiable{background:var(--blue)}
mark{background:none;color:var(--red);font-weight:700;text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:3px}
ins{text-decoration:none;color:var(--green);font-weight:700}
.note{border-left:3px solid var(--rule);padding:2px 0 2px 14px;color:var(--lead);margin:16px 0;max-width:66ch;font-size:15px}
footer{margin-top:56px;padding-top:18px;border-top:1px solid var(--rule);color:var(--lead);font-size:14px}footer a{color:inherit}footer .newer{margin-top:10px}
[hidden]{display:none!important}
@media (max-width:560px){.wrap{padding:0 16px 60px}.card{padding:16px}}
"""

# What both pages' scripts share. Text goes in as text, never as markup.
SCRIPT = """
'use strict';
const KEY=location.hash.slice(1);history.replaceState(null,'',location.pathname);
const $=s=>document.querySelector(s);
function el(t,a,...kids){const e=document.createElement(t);for(const k in a||{}){if(k==='on')for(const n in a.on)e.addEventListener(n,a.on[n]);else if(a[k]===true)e.setAttribute(k,'');else if(a[k]!==false&&a[k]!=null)e.setAttribute(k,a[k])}for(const c of kids.flat())if(c!=null&&c!==false)e.append(c);return e}
// a finding quotes commands between back-ticks: shown as commands
function told(t){return String(t).split('`').map((x,i)=>i%2?el('code',{},x):x)}
async function ask(path,body){const r=await fetch('/api/'+path,{method:'POST',headers:{'X-Key':KEY,'Content-Type':'application/json'},body:JSON.stringify(body||{})});const j=await r.json().catch(()=>({error:'The answer could not be read.'}));if(!r.ok||j.error)throw new Error(j.error||'It did not answer.');return j}
async function packed(files){const out=[];for(const f of files){const b=new Uint8Array(await f.arrayBuffer());let s='';for(let i=0;i<b.length;i+=32768)s+=String.fromCharCode.apply(null,b.subarray(i,i+32768));out.push({name:f.name,data:btoa(s)})}return out}
function copier(label,text){const b=el('button',{type:'button'},label);b.addEventListener('click',async()=>{let ok=true;try{await navigator.clipboard.writeText(text())}catch(e){const t=el('textarea',{});t.value=text();document.body.append(t);t.select();ok=document.execCommand('copy');t.remove()}b.textContent=ok?'Copied':'Could not copy';setTimeout(()=>b.textContent=label,1800)});return b}
function dropper(box,input,got){box.addEventListener('dragover',e=>{e.preventDefault();box.classList.add('over')});box.addEventListener('dragleave',()=>box.classList.remove('over'));box.addEventListener('drop',e=>{e.preventDefault();box.classList.remove('over');if(e.dataTransfer.files.length)got([...e.dataTransfer.files])});input.addEventListener('change',()=>{if(input.files.length)got([...input.files]);input.value=''})}
addEventListener('dragover',e=>e.preventDefault());addEventListener('drop',e=>e.preventDefault());
let away=0;setInterval(async()=>{try{await ask('here');away=0;$('#gone').hidden=true}catch(e){if(++away>1)$('#gone').hidden=false}},20000);
function save(name,text){const a=el('a',{download:name,href:URL.createObjectURL(new Blob([text],{type:'text/plain'}))});a.click();setTimeout(()=>URL.revokeObjectURL(a.href),4000)}
"""

SHELL = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(title)s</title><link rel="icon" href="data:,"><style nonce="%(nonce)s">%(style)s</style>
<div class="wrap"><header><span class="mk" aria-hidden="true"></span><b>%(title)s</b><span class="meta">%(version)s</span><span class="grow"></span><span class="meta">On this computer only. Nothing is sent.</span>%(top)s</header>
<div id="gone" class="card" role="status" hidden><b>%(title)s has stopped.</b> Its window was closed. Start it again to go on.</div>
%(body)s
<footer>%(foot)s%(newer)s</footer></div><script nonce="%(nonce)s">%(script)s</script></html>"""


NEWEST = "https://aissay.io/new.html"


def newer(title: str, version: str) -> str:
    """The last line of a tool's page: which version this is, and where to see
    whether there is a newer one. Nothing where the version is not known."""
    if not re.fullmatch(r"\d+\.\d+\.\d+", version or ""):
        return ""
    return (f'<p class="newer">This is {title} {version}. <a href="{NEWEST}#{title.lower().replace(" ", "-")}={version}" '
            f'target="_blank" rel="noopener noreferrer">Is there a newer one?</a></p>')


class Asked(ValueError):
    """Something the person has to put right, in words meant for them. Shown
    as it is, and not as a fault of the page."""


def held(files) -> tuple:
    """(folder, [paths]) for files the page sent, each under its own bare
    name. The caller removes the folder."""
    d = pathlib.Path(tempfile.mkdtemp(prefix="aissay-desk-"))
    out = []
    try:
        for n, f in enumerate(files or []):
            name = pathlib.PurePosixPath(str(f.get("name") or "file").replace("\\", "/")).name.lstrip(".") or "file"
            sub = d / str(n)
            sub.mkdir()
            p = sub / name[-120:]
            p.write_bytes(base64.b64decode(f.get("data") or ""))
            out.append(p)
    except Exception:
        shutil.rmtree(d, ignore_errors=True)
        raise
    return d, out


class Desk:
    """One page and its server. `api` is {name: function of the question,
    returning something JSON can hold}."""

    def __init__(self, title: str, version: str, body: str, script: str, api: dict, foot: str = "", style: str = "", top: str = ""):
        self.key, self.last = secrets.token_urlsafe(24), time.monotonic()
        self.title, self.version, self.body, self.foot, self.top = title, version, body, foot, top
        self.script, self.style, self.api = SCRIPT + script, STYLE + style, {"here": lambda q: {"ok": True}, **api}
        desk = self

        class Handler(http.server.BaseHTTPRequestHandler):
            server_version, sys_version = "desk", ""

            def log_message(self, *a):
                pass

            def answer(self, code, kind, data: bytes, csp="default-src 'none'"):
                self.send_response(code)
                for k, v in (("Content-Type", kind), ("Content-Length", str(len(data))), ("Cache-Control", "no-store"),
                             ("Content-Security-Policy", csp + "; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"),
                             ("X-Content-Type-Options", "nosniff"), ("Referrer-Policy", "no-referrer"),
                             ("Cross-Origin-Resource-Policy", "same-origin")):
                    self.send_header(k, v)
                self.end_headers()
                if self.command != "HEAD":
                    self.wfile.write(data)

            def meant_for_us(self) -> bool:
                return self.headers.get("Host") in (f"127.0.0.1:{desk.port}", f"localhost:{desk.port}")

            def do_GET(self):
                if not self.meant_for_us():
                    return self.answer(403, "text/plain", b"not here")
                if self.path.split("?")[0] != "/":
                    return self.answer(404, "text/plain", b"nothing here")
                nonce = secrets.token_urlsafe(16)
                page = SHELL % {"title": desk.title, "version": desk.version, "body": desk.body, "foot": desk.foot, "newer": newer(desk.title, desk.version),
                                "top": desk.top, "style": desk.style, "script": desk.script, "nonce": nonce}
                self.answer(200, "text/html; charset=utf-8", page.encode("utf-8"),
                            f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'nonce-{nonce}'; "
                            f"connect-src 'self'; img-src data:")

            def do_POST(self):
                def say(code, obj):
                    self.answer(code, "application/json", json.dumps(obj, default=str).encode("utf-8"))
                if not self.meant_for_us() or not secrets.compare_digest(
                        (self.headers.get("X-Key") or "").encode("latin-1", "replace"), desk.key.encode()):
                    self.close_connection = True
                    return say(403, {"error": "This page is from an earlier start. Close it, and use the one that opened last."})
                fn = desk.api.get(self.path[len("/api/"):] if self.path.startswith("/api/") else "")
                try:
                    n = int(self.headers.get("Content-Length") or 0)
                except ValueError:
                    n = -1
                if not fn or n < 0 or n > MAX_BODY:
                    self.close_connection = True
                    return say(404 if not fn else 413, {"error": "That is more than this page can take at once."
                                                        if fn else "nothing here"})
                desk.last = time.monotonic()
                try:
                    say(200, fn(json.loads(self.rfile.read(n) or b"{}")))
                except Asked as e:
                    say(200, {"error": str(e)})
                except Exception as e:                       # noqa: BLE001
                    say(500, {"error": f"It could not do that ({type(e).__name__}: {e})."})
                desk.last = time.monotonic()

        self.http = LocalServer(("127.0.0.1", 0), Handler)
        self.port = self.http.server_address[1]
        # the key is after the #, which a browser never sends to any server and leaves out of what it tells other pages
        self.url = f"http://127.0.0.1:{self.port}/#{self.key}"

    def run(self, show=True, quiet_for: float = QUIET_FOR) -> int:
        """Serve until the window is closed, Ctrl-C, or a long silence."""
        quiet_for = float(os.environ.get("AISSAY_DESK_QUIET") or quiet_for)       # how a machine with no person ends it
        threading.Thread(target=self.http.serve_forever, daemon=True).start()
        print(f"\n  {self.title} is open in your browser.\n  If it is not, go to  {self.url}\n\n"
              f"  Keep this window open while you use it. Closing it stops {self.title}.\n", flush=True)
        if show and not os.environ.get("AISSAY_DESK_NO_BROWSER"):
            try:
                webbrowser.open(self.url)
            except Exception:                                # noqa: BLE001
                pass
        try:
            while time.monotonic() - self.last < quiet_for:
                time.sleep(0.5)
            print(f"  {self.title} stopped: its page has been closed for a while.")
        except KeyboardInterrupt:
            print(f"\n  {self.title} stopped.")
        finally:
            self.http.shutdown()
            self.http.server_close()
        return 0


if __name__ == "__main__":
    print(__doc__)
    sys.exit(0)
