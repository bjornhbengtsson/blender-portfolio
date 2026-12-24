# Mahony short, source

Vertical 1080x1920, 26.7 s, 30 fps. Cycles frames at 720x1280, scaled up in the compositor.

Needs a clone of [Mahony-Attitude-Filter-Maiden-Flight](https://github.com/bjornhbengtsson/Mahony-Attitude-Filter-Maiden-Flight) for the board, flight log and onboard video, the `bpy` wheel, ffmpeg, and `pip install opencv-python-headless cairocffi scipy pandas`. Fonts, all open licence: Barlow, IBM Plex Mono, Inter Display, B612 Mono.

```bash
export REPO=/path/to/Mahony-Attitude-Filter-Maiden-Flight
cd scene
for r in 0-80 80-200 200-280 400-480 560-640 720-800; do python cold.py $r fr2; done
python cold_music.py $REPO/media/onboard_raw.mp4 cold.wav
python cold_comp.py short.mp4 cold.wav
```

| File | |
|---|---|
| `tl2.py` | Timing: output frame to flight time |
| `cold.py` | Blender shots, on top of the film's scene |
| `cold_comp.py` | Footage, titles and flight data over the frames |
| `cold_music.py` | The score, synthesised, with the real launch audio |
| `short.py`, `comp.py`, `music.py`, `tl.py` | Shared parts from an earlier cut |

The flight path is integrated from logged velocity. The rocket on it is drawn larger than scale.
