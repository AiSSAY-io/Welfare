# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
cli.py — operate the evidence store.

    python cli.py list
    python cli.py verify [--tip <hash>]
    python cli.py anchor
    python cli.py show <run_id>
    python cli.py hold <run_id> "reason"
    python cli.py release <run_id> "reason"
    python cli.py delete <run_id> "reason" [--override-retention]
    python cli.py retention            # dry run
    python cli.py retention --apply
    python cli.py access [run_id]
    python cli.py export [dir]
    python cli.py correct --fault D75 --why "what was wrong" [--remedy "..."] [--by name] <run_id> [<run_id> ...]
    python cli.py welfare-custody status
    python cli.py welfare-custody split --shares 3 --threshold 2 --out DIR --holder NAME --holder NAME --holder NAME
"""

import sys, json
from store import SecureStore, store_path


def _welfare_dir():
    import os, pathlib, sys
    # --store names the welfare log for welfare-custody (D118: the error
    # text said it did, and it did not)
    if "--store" in sys.argv:
        i = sys.argv.index("--store")
        if i + 1 < len(sys.argv):
            return pathlib.Path(sys.argv[i + 1])
    w = os.environ.get("AISSAY_WELFARE_STORE")
    if w:
        return pathlib.Path(w)
    return pathlib.Path(str(store_path()) + "_welfare")


def _welfare_custody(args):
    """Give the welfare log's key a second holder.

    `split` writes K-of-N shares to a folder OUTSIDE the store, one per
    named holder, and seals a custody record in the log so every agent
    briefed from it is told who can open it. The key on disk is not removed
    by this command; that is a deliberate second act after the holders
    confirm a restore (see custody.py). `status` prints the statement the
    agents see.
    """
    import os, pathlib
    import welfare
    wdir = _welfare_dir()
    if not wdir.exists():
        return (f"no welfare store at {wdir}. Set AISSAY_WELFARE_STORE or "
                f"--store; nothing was created.")
    ws = welfare.WelfareStore(str(wdir))
    sub = args[0] if args else "status"
    if sub == "status":
        st = welfare.custody_statement(ws)
        print(f"welfare log     : {wdir}")
        print(f"who can open it : {st['who_can_open_this_log']}")
        print(f"independence    : {st['independence']}")
        print(f"retention       : {st['retention']}")
        print(f"access          : {st['access']}")
        return 0
    if sub != "split":
        return "welfare-custody takes `status` or `split`"

    def opt(flag, default=None):
        if flag in args:
            i = args.index(flag) + 1
            if i < len(args) and not args[i].startswith("--"):
                return args[i]
            return "__missing__"
        return default
    shares, threshold, out = opt("--shares", "3"), opt("--threshold", "2"), opt("--out")
    holders = [args[i + 1] for i, a in enumerate(args)
               if a == "--holder" and i + 1 < len(args)]
    if "__missing__" in (shares, threshold, out):
        return "welfare-custody split: a flag is missing its value"
    try:
        shares, threshold = int(shares), int(threshold)
    except ValueError:
        return "--shares and --threshold take whole numbers"
    if not out:
        return ("welfare-custody split needs --out DIR, a folder outside the "
                "store. Shares beside the store share every backup and "
                "stolen laptop with it, which is one key with extra files.")
    out_p = pathlib.Path(out).resolve()
    if out_p == wdir.resolve() or wdir.resolve() in out_p.parents:
        return (f"refused: {out} is inside the welfare store. Shares there "
                f"travel with the store; put them where the holders are.")
    if len(holders) != shares:
        return (f"refused: {shares} shares need {shares} --holder names; "
                f"{len(holders)} given. A share with no holder is a file on "
                f"this disk.")
    if threshold < 2 or threshold > shares:
        return "refused: threshold must be at least 2 and at most --shares"
    import custody
    try:
        written = custody.split_master_key(str(wdir), shares=shares,
                                           threshold=threshold,
                                           out_dir=str(out_p), holders=holders)
    except FileNotFoundError as e:
        return str(e)
    rec = welfare.record_custody(ws, shares, threshold, holders, str(out_p),
                                 by=os.environ.get("USER", "operator"))
    if rec.get("refused"):
        return f"refused: {rec['refused']}"
    print(f"{len(written)} share(s) written under {out_p}; any {threshold} "
          f"reconstruct the welfare key.")
    for w, h in zip(written, holders):
        print(f"  {pathlib.Path(w).name}  ->  {h}")
    print(f"custody record {rec['recorded']} sealed in the welfare log.")
    print("The original key is still on disk. Give each holder their share, "
          "confirm a restore with custody.py, then remove the key "
          "deliberately — until then custody is declared, not achieved, "
          "and the statement the agents see says so.")
    return 0


def main():
    if len(sys.argv) < 2:
        print(__doc__); return
    argv = list(sys.argv[1:])
    if "--store" in argv:                    # consumed by store_path()
        i = argv.index("--store")
        del argv[i:i + 2]
    if not argv:
        print(__doc__); return
    cmd, args = argv[0], argv[1:]

    # Validate the command line BEFORE touching the store. A flag missing its
    # value is a mistake in the command, and reporting "no store here" for it
    # would send the operator looking in the wrong place entirely.
    if cmd == "verify" and "--tip" in args and \
            args.index("--tip") == len(args) - 1:
        raise SystemExit(
            "--tip needs the hash to check against: the chain tip you expect, "
            "from a previous verification or an external anchor.\n"
            "  python3 cli.py verify --tip <hash>\n"
            "Without one, `verify` alone checks the chain against itself.")

    if cmd == "welfare-custody":
        # The welfare log's key, not the evidence store's. Handled before the
        # evidence store is opened: this command is about the other one.
        raise SystemExit(_welfare_custody(args))

    try:
        s = SecureStore(store_path(), create=False)
    except FileNotFoundError as e:
        raise SystemExit(str(e))

    if cmd == "list":
        rows = s.list()
        if not rows:
            print("No records."); return
        print(f'{"RUN":38} {"STEPS":>5} {"FLAGS":>5} {"REVIEW":>6}  STATUS')
        for r in rows:
            status = "DELETED" if r["deleted"] else ("HOLD" if r["legal_hold"] else "active")
            print(f'{r["run_id"]:38} {r["steps"]:>5} {r["finding_count"]:>5} '
                  f'{str(r["needs_human_review"]):>6}  {status}')

    elif cmd == "verify":
        # A flag whose value the user forgot is a mistake to explain, not a
        # traceback. An integrity tool that crashes on its own CLI teaches
        # people the integrity check is flaky.
        tip = None
        if "--tip" in args:
            i = args.index("--tip") + 1
            if i >= len(args) or args[i].startswith("--"):
                sys.exit("verify --tip needs the hash to check against, e.g.\n"
                         "  python3 cli.py verify --tip 09307358b335b999...\n"
                         "Run 'python3 cli.py verify' with no --tip to see the "
                         "current tip.")
            tip = args[i]
        v = s.verify(expected_tip=tip)
        print(f'Chain entries : {v["entries"]}')
        print(f'Records read  : {v["records_verified"]}')
        print(f'Integrity     : {"INTACT" if v["intact"] else "COMPROMISED"}')
        print(f'Chain tip     : {v["chain_tip"]}')
        for p in v["problems"]:
            print("  !", p)
        # what a computer did not finish writing, once the store has gone on
        # past it: a fact about that moment, and no fault (D245)
        for w in v.get("interrupted_writes") or []:
            print(f'  i  a write was cut off ({w["log"]} log, before entry {w["entry"]}): {w["bytes"]} bytes, kept in '
                  f'{w["log"]}.torn.jsonl. What was being written then was not saved; nothing else is missing.')
        if v.get("joined_lines"):
            print(f'  i  {v["joined_lines"]} line(s) of the chain hold a cut-off write and a whole entry; the entry is read.')
        if v["intact"]:
            print("Record this tip somewhere this machine cannot write, and verify")
            print("against it next time:  python cli.py verify --tip", v["chain_tip"][:16] + "...")
        sys.exit(0 if v["intact"] else 1)

    elif cmd == "anchor":
        a = s.anchor()
        print(json.dumps(a, indent=2))
        print("\n# Record chain_tip somewhere outside this store — a ticket, an email,")
        print("# object-lock storage. That is what makes a wholesale rewrite detectable.")

    elif cmd == "show":
        try:
            print(json.dumps(s.get(args[0], reason="cli show"), indent=2, default=str))
        except KeyError as e:
            print("Not found:", e); sys.exit(1)
        except ValueError as e:
            print(e); sys.exit(1)

    elif cmd == "hold":
        try:
            s.set_hold(args[0], True, args[1] if len(args) > 1 else "")
            print(f"{args[0]} placed under legal hold — deletion is now blocked.")
        except KeyError as e:
            print("Not found:", e); sys.exit(1)

    elif cmd == "release":
        try:
            s.set_hold(args[0], False, args[1] if len(args) > 1 else "")
            print(f"{args[0]} released from legal hold.")
        except KeyError as e:
            print("Not found:", e); sys.exit(1)

    elif cmd == "delete":
        try:
            ov = "--override-retention" in args
            rest = [a for a in args if a != "--override-retention"]
            s.delete(rest[0], rest[1] if len(rest) > 1 else "manual deletion",
                     override_retention=ov)
            print(f"{args[0]} content destroyed. Tombstone retained permanently.")
        except PermissionError as e:
            print("Refused:", e); sys.exit(1)
        except KeyError as e:
            print("Not found:", e); sys.exit(1)

    elif cmd == "retention":
        apply = "--apply" in args
        due = s.apply_retention(dry_run=not apply)
        if not due:
            print("Nothing past retention.")
        for r in due:
            print(("DELETED " if apply else "DUE     ") + r)
        if due and not apply:
            print("\nRe-run with --apply to erase these.")

    elif cmd == "access":
        rid = args[0] if args else None
        for r in s.access_log(rid):
            print(f'{r["at"]}  {r["actor"]:12} {r["action"]:10} {r["run_id"]:38} {r["note"]}')

    elif cmd == "export":
        d, n = s.export(args[0] if args else "export")
        print(f"Exported {n} records to {d}/")

    elif cmd == "correct":
        # A correction is the one honest answer to a sealed record that was
        # wrong, and until now it needed a Python session: `correction.issue`
        # had no command. The D75 correction was a script written by hand.
        def _opt(flag, default=""):
            if flag in args:
                i = args.index(flag)
                if i + 1 >= len(args):
                    raise SystemExit(f"{flag} needs a value")
                v = args[i + 1]
                del args[i:i + 2]
                return v
            return default
        fault = _opt("--fault")
        why = _opt("--why")
        remedy = _opt("--remedy")
        by = _opt("--by", s.actor if hasattr(s, "actor") else "")
        ids = [a for a in args if not a.startswith("--")]
        if not fault or not why or not ids:
            raise SystemExit(
                "correct needs --fault <id>, --why \"what was wrong\" and at "
                "least one run id:\n  python3 cli.py correct --fault D75 "
                "--why \"...\" run_2026... [run_2026...]")
        present = {r["run_id"] for r in s.list()}
        missing = [i for i in ids if i not in present]
        if missing:
            raise SystemExit(f"not in this store: {', '.join(missing)} — a "
                             f"correction names records that exist")
        from correction import issue
        rec = issue(s, ids, fault=fault, what_was_wrong=why,
                    issued_by=by, remedy=remedy)
        print(f"sealed {rec['run_id']} correcting {len(ids)} record(s) "
              f"under {fault}")

    else:
        print(__doc__)


if __name__ == "__main__":
    from util import any_letter
    any_letter()
    try:
        main()
    except BrokenPipeError:
        # downstream closed the pipe (cli.py | head) — exit quietly like any Unix tool
        import os
        os._exit(0)
