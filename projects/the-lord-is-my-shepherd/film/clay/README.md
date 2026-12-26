# Clay stage

Form and movement only, in grey clay. No colour, texture or final light yet.

## Open it

- `shepherd.blend`: the Shepherd, standing, with hair, tunic, mantle, hem lettering, fringes and staff.
- `flock.blend`: the twelve sheep, each under an empty with its name. Fleece is thinned to keep the file small.

Blender 5.x. The hem reads מלך המלכים ואדני האדנים, "King of kings and Lord of lords" (Revelation 19:16).

## Stills

On the [stills page](../../stills.md), with the motion tests.

## The twelve

Awassi, the breed native to Israel, with the faces warmed toward Bjorn's own sheep painting. Matriarch, Newborn, Ram, Sleeper, Mop, Curious, Chubby, Shy, Cheeky, the Lost one, John (loving, leans into him) and Peter (stubborn, stands out in front). Their traits are the `FLOCK` list at the end of `ewes.py`.

## Rebuild

Python 3.13 with `bpy==5.3.1 numpy scipy scikit-image opencv-python-headless`. Run everything from this folder. Times are for two CPU cores and no GPU.

| What | Command | Time |
|---|---|---|
| The sheep, with portraits | `python sheep_portraits.py` | 4 min |
| Sheep clips: `face`, `wind`, `walk`, `eat`, `john`, `peter` | `python sheep_film.py face 0 150` | 25 to 40 min each |
| Cloth for his walk | `python walk_sim.py` | 13 min |
| Him walking alone in the grass | `BEAT=solo python walk_film.py 0 180` | about 1 hour |
| Him with the twelve, one still | `BEAT=all NAME=twelve.jpg python walk_film.py still 47` | 2 min |

The sheep need nothing else. The Shepherd's scripts also need two downloads that are too large to keep here:

1. MakeHuman's `makehuman/data` in `mh/makehuman/data/` (github.com/makehumancommunity/makehuman)
2. Google's GNM head weights in `gnm/`

and `figure_w4.npz`, the finished figure, which `man_all.py` (`build(wool=4)`) writes from them. If that is too much, start from `shepherd.blend`.

## How the walk works

`walk.py` poses him; `gaitdata.py` drives it with two real slow walks, so no two steps are alike. Feet are planted exactly, and the staff lands with the left foot. `LOOK` and `NOD` set where he looks and when. `walk_sim.py` then drops the tunic and mantle on the moving body, with wind that swells and eases.

## Where things came from

- Body: MakeHuman base mesh and rig, CC0
- Head: Google GNM head, Apache-2.0, then sculpted by script
- Walk: CMU Graphics Lab Motion Capture Database, subject 7, trials 4 and 5 (`mocap/`, BVH conversion by Bruce Hahne), free to use. CMU asks for this credit: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."
- Sheep, cloth, hair, lettering, grass and hills: made for this film
