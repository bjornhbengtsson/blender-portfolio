#!/usr/bin/env bash
# Lays the scripts out the way they expect to be run: bash setup.sh [folder]
set -e
R=$(realpath -m "${1:-./work}"); H=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$R"; cp -r "$H/figure" "$H/flock3" "$H/world" "$R/"; mkdir -p "$R/flock3/cache" "$R/figure/ewes"
cp -n "$H"/../clay/*.py "$H"/../clay/*.np[yz] "$R/figure/" 2>/dev/null || true; cp -rn "$H/../clay/mocap" "$R/figure/"
grep -rl "/home/claude" "$R" --include=*.py | xargs sed -i "s#/home/claude#$R#g"
echo "ready: cd $R/figure"
