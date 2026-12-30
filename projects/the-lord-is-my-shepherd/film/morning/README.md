# The film: "A morning with him"

The scripts behind [final.mp4](../../final.mp4): 27 seconds, one shot, 1280x720. Python 3.13 with `bpy==5.3.1 numpy scipy opencv-python-headless`, ffmpeg, two CPU cores, 8 GB of memory and 10 GB of swap.

`bash setup.sh work` lays everything out in `work/`. Then, from `work/figure`:

| Step | Command | Time |
|---|---|---|
| Sheep poses, one library per sheep, 0 to 11 | `LIBDIR=ewelib2 LIB=.07 python ewe_poses.py 0` | about 4 min each |
| His cloth, standing then walking | `python act3_sim.py` | 25 min |
| Test frames, by second | `LIBDIR=ewelib2 RES=1280x720 SPP=8 OUT=final python film.py test 12 20` | about 2 min a frame |
| All frames in a list | `... python film.py list order.txt`, run again until it prints `done` | about 11 h for every second frame |
| Lift the still birds out | `python birds2.py clean` | 2 min |
| Fill between frames, fly the birds, encode | `python assemble.py out.mp4` | 3 min |
| Sound | `python sound.py out.wav 26.96` | 1 min |

It also needs the files the [clay stage](../clay/README.md#rebuild) makes or downloads: `mh/`, `gnm/`, `figure_w4.npz`, `ewes/`, `walk_tunic.npy`, `walk_mantle.npy`.

- `act3.py`: his performance. `crawl.py`: the caterpillar. `tree.py`: the lone tree. `life.py`: plants on the slope.
- `flow4.py`: how the flock gets up and follows. Every sheep, rock and bush, his robe and his staff have a real outline, and `python flowv.py` prints the smallest gaps, so nothing walks through anything.
- `film.py`: scene, camera, light from blue hour to gold.
- `sound.py`: wind, grass, crickets, birds, sheep and steps, all synthesised. The steps use his real footfall times (`steps.json`).

Checked from a clean copy on 30 December: one frame renders. The cloth and sheep steps start, but were not rerun to the end.
