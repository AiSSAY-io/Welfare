#!/usr/bin/env python3
"""Run every suite in this package, in isolation, and say what passed."""
import pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent
suites = sorted(p.name for p in HERE.glob("test_*.py"))
failed = []
for s in suites:
    r = subprocess.run([sys.executable, s], cwd=str(HERE), capture_output=True,
                       text=True, timeout=600)
    last = ((r.stdout or r.stderr).strip().splitlines() or ["(no output)"])[-1]
    how = ""
    if r.returncode:
        # a suite that died without a verdict is not the same thing as a
        # suite that failed one: say which, and by what
        how = (f" [killed by signal {-r.returncode}]" if r.returncode < 0
               else f" [exit {r.returncode}]")
        if not r.stdout.strip():
            how += " [no stdout: the suite never reached a verdict]"
    print(f"{'ok  ' if r.returncode == 0 else 'FAIL'}  {s:<32} {last[:70]}{how}")
    if r.returncode:
        failed.append(s)
print("-" * 46)
print(f"{len(suites) - len(failed)}/{len(suites)} suites passed")
sys.exit(1 if failed else 0)
