#!/usr/bin/env python3
# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""test_desk.py — the suite: the page's server, and who it answers.

It starts the server for real, on this computer, and talks to it the way a
browser would, the way another page in the same browser would, and the way
a page that points its own name at 127.0.0.1 would.
"""
import base64
import contextlib
import http.client
import http.server
import io
import json
import os
import pathlib
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import desk                                                     # noqa: E402

FLOOR = 41
RAN, fails = [], []


def check(name, got, want=True):
    RAN.append(name)
    ok = (got == want) if want is not True else bool(got)
    print(("  ok  " if ok else " FAIL ") + name + ("" if ok else f": got {got!r} want {want!r}"))
    if not ok:
        fails.append(name)


def boom(q):
    raise ValueError("no such thing")


def ask_again(q):
    raise desk.Asked("Give me two.")


D = desk.Desk("A Tool", "1.2", "<main>hello</main>", "/*own*/", {"echo": lambda q: {"got": q}, "boom": boom, "again": ask_again}, "foot", ".own{}")
threading.Thread(target=D.http.serve_forever, daemon=True).start()
KEY, HOST = D.key, f"127.0.0.1:{D.port}"


def ask(method, path, body=None, headers=None, host=HOST):
    c = http.client.HTTPConnection("127.0.0.1", D.port, timeout=20)
    c.putrequest(method, path, skip_host=True)
    if host is not None:
        c.putheader("Host", host)
    data = body.encode() if isinstance(body, str) else body
    hs = dict(headers or {})
    if data is not None and "Content-Length" not in hs:
        hs["Content-Length"] = str(len(data))
    for k, v in hs.items():
        c.putheader(k, v)
    c.endheaders()
    if data:
        with contextlib.suppress(OSError):
            c.send(data)
    r = c.getresponse()
    out = r.status, {k.lower(): v for k, v in r.getheaders()}, r.read()
    c.close()
    return out


# ---- the page
st, h, page = ask("GET", "/")
text = page.decode()
check("the page is handed over", (st, "<main>hello</main>" in text, "A Tool" in text), (200, True, True))
check("it carries the tool's own script and style, after the shared ones", "/*own*/" in text and ".own{}" in text)
csp = h["content-security-policy"]
nonce = re.search(r"script-src 'nonce-([^']+)'", csp).group(1)
check("nothing may load from anywhere, but its own script and style by their nonce",
      "default-src 'none'" in csp and f'<script nonce="{nonce}">' in text and f'<style nonce="{nonce}">' in text)
check("  no script or style in it goes without the nonce", len(re.findall(r"<(?:script|style)\b", text)),
      len(re.findall(rf'<(?:script|style) nonce="{re.escape(nonce)}"', text)))
check("  no line of it is an inline handler or an inline style, which the policy would stop",
      re.findall(r"<[^>]+\s(?:on\w+|style)=", text.split("<script")[0]), [])
check("  it may talk only to its own server, and be framed by nobody",
      "connect-src 'self'" in csp and "frame-ancestors 'none'" in csp and "form-action 'none'" in csp)
check("  the nonce is new each time", re.search(r"nonce-([^']+)", ask("GET", "/")[1]["content-security-policy"]).group(1) != nonce)
check("  it is not kept by the browser, and tells no other site where it came from",
      (h["cache-control"], h["referrer-policy"], h["x-content-type-options"]), ("no-store", "no-referrer", "nosniff"))
check("the key is not in the page it hands over", KEY not in text)
check("  it is in the address after the #, which a browser does not send", D.url, f"http://{HOST}/#{KEY}")
check("  and it is long enough not to be guessed", len(KEY) >= 32)
check("anything else is not there", ask("GET", "/etc/passwd")[0], 404)
check("  whatever dots are in it", ask("GET", "/../../etc/passwd")[0], 404)

# ---- who is answered
J = {"X-Key": KEY, "Content-Type": "application/json"}
check("a question with the key is answered", json.loads(ask("POST", "/api/echo", '{"a": 1}', J)[2]), {"got": {"a": 1}})
for name, hs in (("no key", {}), ("another key", {"X-Key": "x" * 32}), ("an empty key", {"X-Key": ""}),
                 ("a key that is not even ASCII", {"X-Key": "\u00e9" * 8})):
    st, _, b = ask("POST", "/api/echo", '{"a": 1}', hs)
    check(f"with {name} it is not", (st, "got" in json.loads(b)), (403, False))
for name, host in (("a page that points its own name here", f"evil.example:{D.port}"), ("no host at all", None),
                   ("the right name and another port", "127.0.0.1:1")):
    check(f"{name} gets nothing, with the key or without",
          (ask("GET", "/", host=host)[0], ask("POST", "/api/echo", "{}", J, host=host)[0]), (403, 403))
check("a name that is not a question is not there", ask("POST", "/api/nope", "{}", J)[0], 404)
check("  nor is a question asked as an address", ask("GET", "/api/echo")[0], 404)
check("more than it can take is refused before it is read",
      ask("POST", "/api/echo", b"{}", {**J, "Content-Length": str(desk.MAX_BODY + 1)})[0], 413)
check("  and so is a length that is not a number", ask("POST", "/api/echo", b"{}", {**J, "Content-Length": "x"})[0], 413)
st, _, b = ask("POST", "/api/boom", "{}", J)
check("what goes wrong is said in words, and the server is still there",
      (st, "no such thing" in json.loads(b)["error"], ask("POST", "/api/here", "{}", J)[0]), (500, True, 200))
check("  and so is a question that is not JSON", ask("POST", "/api/echo", "{oops", J)[0], 500)
st, _, b = ask("POST", "/api/again", "{}", J)
check("what the person has to put right is said to them as it was written, and is not a fault of the page",
      (st, json.loads(b)), (200, {"error": "Give me two."}))
check("it listens on this computer alone", D.http.server_address[0], "127.0.0.1")

# ---- files dropped on the page
folder, paths = desk.held([{"name": "../../etc/a.jsonl", "data": base64.b64encode(b"one").decode()},
                           {"name": "C:\\x\\a.jsonl", "data": base64.b64encode(b"two").decode()}, {"name": "..", "data": ""}])
check("a file is held under its own bare name, inside the folder made for it, whatever its name says",
      ([p.name for p in paths[:2]], all(folder in p.resolve().parents or folder.resolve() in p.resolve().parents for p in paths)),
      (["a.jsonl", "a.jsonl"], True))
check("  two with one name are both kept", [p.read_bytes() for p in paths[:2]], [b"one", b"two"])
shutil.rmtree(folder)
alone = tempfile.mkdtemp(prefix="aissay-desk-alone-")            # (a page open on this computer makes such folders too: look where only this does)
usual, tempfile.tempdir = tempfile.tempdir, alone
try:
    desk.held([{"name": "a", "data": "not base64 at all!"}, {"name": "b", "data": 5}])
    raised = False
except Exception:
    raised = True
finally:
    tempfile.tempdir = usual
check("  one that cannot be read leaves no folder behind", (raised, os.listdir(alone)), (True, []))
os.rmdir(alone)
D.http.shutdown()
D.http.server_close()

# ---- it ends
os.environ["AISSAY_DESK_NO_BROWSER"] = "1"
said = io.StringIO()
E = desk.Desk("A Tool", "1", "", "", {})
t0 = time.monotonic()
with contextlib.redirect_stdout(said):
    rc = E.run(quiet_for=0.6)
check("with no word from its page for long enough, it ends by itself", (rc, 0.5 < time.monotonic() - t0 < 10), (0, True))
check("  it said where it was, and that closing the window stops it", E.url in said.getvalue() and "Closing it stops" in said.getvalue())

# ---- the server under it (local_server.py)
import local_server                                              # noqa: E402
_asked, socket_getfqdn = [], socket.getfqdn
socket.getfqdn = lambda *a: _asked.append(a) or "asked"
try:
    S = local_server.LocalServer(("127.0.0.1", 0), http.server.BaseHTTPRequestHandler)
finally:
    socket.getfqdn = socket_getfqdn
check("it does not ask the network what this computer is called before it answers: on a Mac with nobody to say, that is half a minute (D227)",
      (_asked, S.server_name, S.server_port == S.socket.getsockname()[1]), ([], "127.0.0.1", True))
_second = socket.socket()
_second.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
try:
    _second.bind(S.server_address)
    _took = True
except OSError:
    _took = False
finally:
    _second.close()
check("  and while it is open no second program can take its port, however it asks", _took, False)
S.server_close()

# ---- what a double-click runs, taken out of the zip alone (D228)
# Windows shows a zip as if it were a folder, and a double-click in it takes that one file out and runs it with nothing beside it.
_bats = sorted(p for p in HERE.glob("Start *.bat") if b"rem AiSSAY Ring" not in p.read_bytes())
_needs = {b.name: re.findall(r'^if not exist "([^"]+)" \(\r?$', b.read_bytes().decode("ascii"), re.M) for b in _bats}
check("each thing to double-click on Windows looks first for what it needs beside it, and that is a file which is there",
      [n for n, w in _needs.items() if len(w) != 1 or not (HERE / w[0]).is_file()], [])
check("  and Windows can read it: every line ends the way a line does there", [b.name for b in _bats if b.read_bytes().count(b"\n") != b.read_bytes().count(b"\r\n")], [])


def children_observable() -> bool:
    """Whether a program started here is seen to have run. Asked by starting one: a phone has none, and does not say so."""
    try:
        return subprocess.run([sys.executable, "-c", "print('here')"], capture_output=True, text=True, timeout=60).stdout.strip() == "here"
    except (OSError, subprocess.SubprocessError):
        return False


if shutil.which("cmd.exe") and children_observable():
    for b in _bats:
        _alone = pathlib.Path(tempfile.mkdtemp(prefix="Temp1_"))
        shutil.copy(b, _alone)
        _r = subprocess.run([shutil.which("cmd.exe"), "/d", "/c", b.name], cwd=str(_alone), stdin=subprocess.DEVNULL, capture_output=True,
                            text=True, errors="replace", timeout=60, env={**os.environ, "CUPEL_START_NO_OPEN": "1"})
        check(f"  {b.name}, on its own, says it is still in the zip and what to do, and starts nothing",
              ("Extract All" in _r.stdout, "Errno" in _r.stdout + _r.stderr, len(_r.stdout.splitlines()) < 12), (True, False, True))
        shutil.rmtree(_alone, ignore_errors=True)

# --- which version this is, and where to see whether there is a newer one (20.17.0) ------------------------------------------
N = desk.Desk("Trial Plate", "20.17.0", "<main>x</main>", "", {}, "What it is.")
threading.Thread(target=N.http.serve_forever, daemon=True).start()
with urllib.request.urlopen(f"http://127.0.0.1:{N.port}/", timeout=20) as _r:
    _page, _csp = _r.read().decode("utf-8"), _r.headers["Content-Security-Policy"]
N.http.shutdown(); N.http.server_close()
check("the last line of a tool's page says which version it is, and has a link to where the newest is said",
      '<footer>What it is.<p class="newer">This is Trial Plate 20.17.0. <a href="https://aissay.io/new.html#trial-plate=20.17.0" target="_blank" rel="noopener noreferrer">Is there a newer one?</a></p></footer>' in _page)
check("  that is a link a person presses, and the only address on the page that is not its own: nothing is loaded from it, and the policy would not let it",
      (re.findall(r"https?://[^\"' )<]+", _page), "aissay" in _csp), (["https://aissay.io/new.html#trial-plate=20.17.0"], False))
check("  where the version is not known, nothing is said of a newer one", [desk.newer("Tally", v) for v in ("", "1.2", "20.17", "a word", '1.2.3"><b>')], [""] * 5)

if len(RAN) < FLOOR:
    fails.append(f"only {len(RAN)} checks ran; this suite has at least {FLOOR}")
print(f"ALL DESK TESTS PASS ({len(RAN)} checks)" if not fails else f"FAIL: {len(fails)} {fails}")
sys.exit(1 if fails else 0)
