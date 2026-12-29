#!/bin/sh
# the final render in short runs, so a crash or a stop costs little. Run it again and it goes on where it stopped.
cd "$(dirname "$0")/scene"; B="${BLENDER:-blender}"
"$B" -b -P film.py -- track > ../track.log 2>&1
for try in 1 2 3; do
  a=0
  while [ $a -lt 2580 ]; do
    z=$((a + 180)); [ $a -ge 300 ] && [ $z -le 540 ] && { a=$z; continue; }                 # 10 to 18 s is the painting alone, laid on afterwards
    need=0; i=$a; while [ $i -lt $z ] && [ $i -lt 2580 ]; do { [ $i -lt 300 ] || [ $i -ge 540 ]; } && [ ! -e ../renders/final/$(printf %05d $i).png ] && need=1 && break; i=$((i + 1)); done
    e=$z; [ $a -lt 300 ] && [ $z -gt 300 ] && e=300; [ $e -gt 2580 ] && e=2580
    [ $need = 1 ] && "$B" -b -P film.py -- part final $a $e > ../renders/final-$a.log 2>&1
    a=$e; [ $a = 300 ] && a=540
  done
done
echo "frames: $(ls ../renders/final | grep -c png) of 2340"
