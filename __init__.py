# Copyright © 2026 AiSSAY, Inc. All rights reserved.
# Use is governed by the LICENSE file that ships with this copy.
"""
aissay_welfare — the welfare layer, installed.

    import aissay_welfare                   # once: the layer's own files can then be imported
    from welfare_easy import Floor

The layer is a folder of files that import each other by their own names
and open the documents beside them. Installed, it is still that folder.
Importing this puts it where Python looks, after everything of yours. If a
module of yours has a name one of its files has (`util`, `store`), yours
stays yours, and this says so instead of half-working.
"""
import importlib.util
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.append(_HERE)


def _in_the_way() -> list:
    """Where the layer's own names are already taken by something else."""
    out = []
    for f in sorted(os.listdir(_HERE)):
        name = f[:-3]
        if f.endswith(".py") and not f.startswith(("test_", "__", "run_")):
            spec = importlib.util.find_spec(name)
            if spec is None or os.path.dirname(os.path.abspath(spec.origin or "")) != _HERE:
                out.append(f"{name} ({getattr(spec, 'origin', None) or 'a folder of that name'})")
    return out


if _in_the_way():
    raise ImportError("the welfare layer cannot be used here: these names are already taken by other modules: "
                      + ", ".join(_in_the_way()) + ". Run it from a folder of its own, as its README.md shows.")


def main() -> int:
    """The command `aissay-welfare`: the page, or your instructions read."""
    argv = sys.argv[1:]
    if argv[:1] == ["read"]:
        import instructions_check
        return instructions_check.main(argv[1:])
    import welfare_desk
    return welfare_desk.main(argv)
