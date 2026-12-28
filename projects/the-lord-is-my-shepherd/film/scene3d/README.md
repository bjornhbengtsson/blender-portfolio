# Colour scene

The hillside, sky, light and final frame. Linux, Python 3.13 with `bpy==5.3.1 numpy scipy scikit-image opencv-python-headless`; about 8 GB of memory plus 10 GB of swap.

**Run everything from `film/clay`.** The Shepherd needs the clay stage's files first ([how](../clay/README.md#rebuild)): `figure_w4.npz`, the `walk_*.npy` files from `walk_sim.py`, and `ewes/` from the clay sheep.

| What | Command | Time, two CPU cores |
|---|---|---|
| Final frame | `COLOR=1 RES=1920x1080 SPP=40 python ../scene3d/final_frame.py last` | 12 min, plus about 3 min a sheep the first time |
| Quick look | `COLOR=1 RES=1280x720 SPP=16 WOOL=.6 python ../scene3d/final_frame.py last` | 5 min |
| Storyboard frames 1 to 6 (first clay sheep) | `COLOR=0 python ../scene3d/board.py 2` | a few minutes each |

Pictures land in `/tmp`.

- `nature.py`: ground, rocks, plants, insects, birds, haze. `sky_tex.py`: clouds. `glory.py`: colour materials and lens glow.
- `drape.py`, `finalfig.py`: the standing Shepherd, his clothes traced from the painting. They only work from this camera.
- `flockfit.py`: each sheep fitted to its shape on the canvas. `layout.py`: the earlier flock.
- `FINAL=1` (set by `final_frame.py`) switches on the painting's hillside and sun.
- `approved-walk/`: `board.py`, `nature.py`, `sky_tex.py` and `glory.py` as they were for the walking shot Bjorn loved.
- `painting-1200.jpg`: the painting, for its values. Blurred in use, so no brush mark carries over.
