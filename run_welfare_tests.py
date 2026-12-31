#!/usr/bin/env python3
"""Run every suite in this folder, each on its own, and say what passed. Of one that did not, say what it said."""
import pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
for stream in (sys.stdout, sys.stderr):
    stream.reconfigure(errors="backslashreplace")       # a suite may print any letter, and this screen may not have it
suites = sorted(p.name for p in HERE.glob("test_*.py"))
wide = max(map(len, suites), default=0)
failed = []
for s in suites:
    r = subprocess.run([sys.executable, s], cwd=str(HERE), capture_output=True,
                       text=True, errors="replace", timeout=1200)
    last = ((r.stdout or r.stderr).strip().splitlines() or ["(no output)"])[-1]
    how = ""
    if r.returncode:
        # a suite that died without a verdict is not the same thing as a
        # suite that failed one: say which, and by what
        how = (f" [killed by signal {-r.returncode}]" if r.returncode < 0
               else f" [exit {r.returncode}]")
        if not r.stdout.strip():
            how += " [no stdout: the suite never reached a verdict]"
    print(f"{'ok  ' if r.returncode == 0 else 'FAIL'}  {s:<{wide}}  {last[:70]}{how}", flush=True)
    if r.returncode:
        failed.append(s)
        said = [x for x in r.stdout.splitlines() if "FAIL" in x][:12] or r.stdout.splitlines()[-3:]
        for x in said + r.stderr.strip().splitlines()[-8:]:
            print("          " + x[:300])
print("-" * 46)
print(f"{len(suites) - len(failed)}/{len(suites)} suites passed")
sys.exit(1 if failed else 0)
