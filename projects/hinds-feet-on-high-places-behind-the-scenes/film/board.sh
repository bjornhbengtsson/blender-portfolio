#!/bin/sh
# storyboard frames, then the painting and words over them:  sh board.sh 5 6 7   (no numbers: all)
cd "$(dirname "$0")/scene"; B="${BLENDER:-blender}"
"$B" -b -P film.py -- track > ../track.log 2>&1 &
"$B" -b -P film.py -- storyboard ${1:+--only "$@"} 2>&1 | grep -i "error\|Trace\|storyboard:"; wait
mkdir -p ../storyboard/raw
for n in ${@:-$(seq 1 27)}; do f=$(printf %02d $n).jpg; mv ../storyboard/$f ../storyboard/raw/$f; done
python words.py storyboard
