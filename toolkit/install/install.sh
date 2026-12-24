#!/bin/sh
# Find Blender 5 and run install.py with it. macOS and Linux.
#   ./install.sh [--blender PATH] [install.py options]
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)

blender=${BLENDER:-}
if [ "${1:-}" = "--blender" ]; then
    [ $# -ge 2 ] || { echo "--blender needs a path" >&2; exit 2; }
    blender=$2
    shift 2
fi

if [ -z "$blender" ]; then
    # later matches win, so the newest numbered folder is used
    for c in "$(command -v blender || true)" /snap/bin/blender \
             /opt/blender*/blender "$HOME"/blender*/blender "$HOME"/Downloads/blender-5*/blender \
             "$HOME/Applications/Blender.app" /Applications/Blender.app; do
        if [ -x "$c" ]; then blender=$c; fi
    done
fi
case $blender in *.app) blender=$blender/Contents/MacOS/Blender ;; esac
if [ -z "$blender" ] || [ ! -f "$blender" ] || [ ! -x "$blender" ]; then
    echo "Blender not found${blender:+ at $blender}. Pass its path: ./install.sh --blender /path/to/blender" >&2
    exit 1
fi

echo "Using $blender"
exec "$blender" -b --python-exit-code 1 -P "$here/install.py" -- "$@"
