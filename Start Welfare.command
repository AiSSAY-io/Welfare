#!/bin/bash
# AiSSAY Welfare: double-click to start. Nothing to type.
cd "$(dirname "$0")" || exit 1
# A Python that can run it (3.9 or newer). The ones this window knows of first, then the usual places a Python from
# python.org or Homebrew lands: a window opened by a double-click does not always list them.
PLACES="${AISSAY_START_PLACES-/usr/local/bin/python3 /opt/homebrew/bin/python3 /Library/Frameworks/Python.framework/Versions/3.*/bin/python3}"
PY=""
for c in python3 python $PLACES; do
  p="$(command -v "$c" 2>/dev/null)" || continue
  [ -x "$p" ] || continue
  # On a Mac, /usr/bin/python3 is a stand-in until Apple's developer tools are installed, and running it only brings up
  # an offer to install them. So ask about the tools first: never run the stand-in.
  case "$p" in /usr/bin/python*) if [ "$(uname)" = "Darwin" ] && ! xcode-select -p >/dev/null 2>&1; then continue; fi ;; esac
  if "$p" -c 'import sys; sys.exit(0 if sys.version_info >= (3,9) else 1)' 2>/dev/null; then PY="$p"; break; fi
done
if [ -z "$PY" ]; then
  cat <<'MSG'

  Welfare needs Python to run, and this computer does not have a new enough one yet.
  Python is a free program from python.org. Welfare needs version 3.9 or newer.

    1. Go to https://www.python.org/downloads/
    2. Press the Download button and open the file it gives you.
    3. Follow its steps to the end.
    4. Come back and double-click this again.

MSG
  if [ -z "$AISSAY_DESK_NO_BROWSER" ]; then
    read -r -p "  Press Return to open that page now, or close this window. " _
    command -v open >/dev/null 2>&1 && open "https://www.python.org/downloads/"
  fi
  exit 1
fi
exec "$PY" welfare_start.py "$@"
