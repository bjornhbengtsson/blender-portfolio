# SPDX-License-Identifier: GPL-3.0-or-later
"""Flightkit demo: two shots built from primitives, no imported assets.

    blender -b -P demo.py -- --shot assemble --still 0 0.5 1 --tier storyboard --out out
    blender -b -P demo.py -- --shot attitude --frames --tier grey --out out/attitude

With the bpy wheel, use `python demo.py --shot ...` instead.
attitude_synthetic.csv is made up by make_csv() below. It is not flight data.
"""
import csv
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from flightkit import attitude, explode, scene  # noqa: E402
from flightkit.curves import Keys, ease, lerp  # noqa: E402
from flightkit.film import Film  # noqa: E402

CSV = HERE / "attitude_synthetic.csv"
film = Film(fps=24)


def make_csv(path=CSV, seconds=5.0, rate=50):
    """A nose-up body that rolls while its nose cones slowly over."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(attitude.COLUMNS)
        for i in range(int(seconds * rate) + 1):
            t = i / rate
            tilt = math.radians(-90 + 35 * ease(t / seconds))   # pitch about Y: -90 is nose up
            cone, roll = math.radians(50 * t), math.radians(120 * t)
            q = (1.0, 0.0, 0.0, 0.0)
            for angle, axis in ((cone, (0, 0, 1)), (tilt, (0, 1, 0)), (roll, (1, 0, 0))):
                s = math.sin(angle / 2)
                q = attitude.multiply(q, (math.cos(angle / 2), *(s * a for a in axis)))
            out.writerow([f"{t:.3f}", *(f"{c:.7f}" for c in q)])


def add(name, op, mat, loc=(0, 0, 0), scale=(1, 1, 1), rot=None, **kw):
    getattr(bpy.ops.mesh, f"primitive_{op}_add")(**kw)
    o = bpy.context.object
    o.name = name
    o.matrix_world = Matrix.LocRotScale(Vector(loc), rot, Vector(scale))
    o.data.materials.append(mat)
    return o


@film.shot(seconds=4)
def assemble():
    """A small instrument box comes together, lid and screws last."""
    dark = scene.material("anodised", (0.05, 0.055, 0.065), 0.4, 0.4)
    steel = scene.material("steel", (0.5, 0.5, 0.52), 0.25, 1.0)
    green = scene.material("board", (0.01, 0.05, 0.035), 0.4)
    chip = scene.material("chip", (0.012, 0.012, 0.014), 0.45)
    lens = scene.material("amber", (1.0, 0.42, 0.06), 0.3, emit=2.0)

    parts, lift = [], {}

    def part(height, *args, **kw):
        o = add(*args, **kw)
        parts.append(o)
        lift[o] = height

    add("tray", "cube", dark, (0, 0, -0.5), (6, 4, 0.3), size=1)
    for y in (-1.9, 1.9):
        add("wall", "cube", dark, (0, y, 0), (6, 0.2, 0.9), size=1)
    part(1.2, "board", "cube", green, (0, 0, -0.1), (5.4, 3.4, 0.12), size=1)
    for x, y, w in ((-1.6, 0.5, 1.1), (0.2, -0.4, 1.5), (1.8, 0.7, 0.8)):
        part(2.2, "chip", "cube", chip, (x, y, 0.06), (w, w, 0.2), size=1)
    for i in range(6):
        part(1.8, "cap", "cylinder", steel, (-2.2 + i * 0.5, -1.35, 0.1), (1, 1, 1),
             radius=0.13, depth=0.3, vertices=32)
    part(3.6, "lid", "cube", dark, (0, 0, 0.55), (6, 4, 0.2), size=1)
    part(4.0, "lamp", "cylinder", lens, (2.4, 1.4, 0.68), (1, 1, 1), radius=0.15, depth=0.1, vertices=32)
    for x in (-2.7, 2.7):
        for y in (-1.7, 1.7):
            part(5.0, "screw", "cylinder", steel, (x, y, 0.68), (1, 1, 1), radius=0.14, depth=0.12, vertices=6)

    rig = explode.Exploded(parts, lift.get)
    scene.area("key", (-6, -5, 9), (0, 0, 1), 5, 2200)
    scene.area("rim", (7, 6, 4), (0, 0, 1), 1, 1200, 8)
    scene.area("top", (1, 7, 9), (0, 0, 0), 8, 1800, 3)
    orbit = Keys([(0, -118.0), (1, -62.0)])
    distance = Keys([(0, 21.0), (0.8, 14.0), (1, 13.5)])
    aim_z = Keys([(0, 2.2), (0.8, 0.1), (1, 0.0)])

    def pose(u):
        rig.pose(1 - min(u / 0.85, 1.0))
        a, d = math.radians(orbit(u)), distance(u)
        scene.camera((d * math.cos(a), d * math.sin(a), 0.5 * d), (0, 0, aim_z(u)), lens=50, fstop=2.8,
                     roll=math.radians(lerp(6, 0, ease(u))))

    return pose


@film.shot(seconds=5, name="attitude")
def attitude_shot():
    """A finned dart follows a quaternion log."""
    white = scene.material("white", (0.6, 0.6, 0.6), 0.35)
    amber = scene.material("fin", (1.0, 0.32, 0.03), 0.4)
    stripe = scene.material("stripe", (0.02, 0.03, 0.06), 0.4)
    x_up = Matrix.Rotation(math.pi / 2, 3, "Y").to_quaternion()     # cylinder axis to body X
    root = bpy.data.objects.new("body", None)
    bpy.context.collection.objects.link(root)
    pieces = [
        add("tube", "cylinder", white, rot=x_up, radius=0.4, depth=5, vertices=64),
        add("nose", "cone", white, (3.1, 0, 0), rot=x_up, radius1=0.4, radius2=0.02, depth=1.2, vertices=64),
        add("stripe", "cube", stripe, (0.5, 0, 0.36), (3, 0.16, 0.12), size=1),   # makes the roll visible
    ]
    for i in range(4):
        r = Matrix.Rotation(i * math.pi / 2, 3, "X")
        pieces.append(add("fin", "cube", amber, r @ Vector((-2, 0, 0.8)), (0.9, 0.06, 0.8),
                          r.to_quaternion(), size=1))
    for o in pieces:
        o.parent = root
    root.rotation_mode = "QUATERNION"

    track = attitude.load_csv(CSV)
    scene.area("key", (-6, -8, 7), (0, 0, 0), 5, 2400)
    scene.area("rim", (6, 7, 3), (0, 0, 0), 1, 1800, 8)

    def pose(u):
        root.rotation_quaternion = track(track.t[0] + u * track.duration)
        scene.camera((0, -20, 3), (0, 0, 0), lens=50)

    return pose


if __name__ == "__main__":
    film.main()
