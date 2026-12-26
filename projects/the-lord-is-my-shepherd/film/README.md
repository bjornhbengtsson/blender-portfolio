# Rebuild

Needs the TIFF, Python 3.13 with `bpy==5.3.1 opencv-contrib-python-headless scipy pillow onnxruntime`, and gcc.

1. Scale the TIFF to 4200x2520 as `SRC/p4k.png`. Masks are already in `scene/masks.npz`: copy them to `SRC/` (or remake them with `1_segment.py`, which needs the SAM ViT-L ONNX files from labelme's releases).
2. `gcc -O3 -march=native -ffast-math -shared -fPIC scene/fill.c -o SRC/fill.so -lm`
3. `python scene/2_layers.py SRC layers`, then `python scene/3_robe.py layers`
4. `LAYERS=layers python scene/film.py final`, then `video final`
5. `python scene/4_sound.py SOUNDS layers sound.wav`, where SOUNDS is `public/sounds` from github.com/remvze/moodist
