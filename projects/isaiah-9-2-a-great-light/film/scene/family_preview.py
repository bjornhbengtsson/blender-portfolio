"""The family alone, close up, to check their build and what they do. Not part of the film.

  blender -b -P scene/family_preview.py -- 5 9 12.3 14.3        -> stills/family/back_05.00.png, front_05.00.png, ...

back is the film's side (we stand behind them, they face the light); front is what the light sees.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bpy  # noqa: E402
import numpy as np  # noqa: E402

import film  # noqa: E402
from flightkit import scene  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
clip = "clip" in args                       # clip: the whole 15 s from behind at 12 fps -> stills/family/clip/00000.png ...
times = [i / 12 for i in range(180)] if clip else [float(a) for a in args] or [5, 9, 12.3, 14.3]
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.device = "GPU" if scene.use_gpu() else "CPU"
s.cycles.samples, s.cycles.use_denoising = (16, True) if clip else (48, True)
s.render.resolution_x, s.render.resolution_y = (854, 480) if clip else (1280, 720)
s.render.use_persistent_data = True
s.world = bpy.data.worlds.new("w")
s.world.use_nodes = True
s.world.node_tree.nodes["Background"].inputs[0].default_value = (.35, .40, .48, 1)
bpy.ops.mesh.primitive_plane_add(size=60, location=(2, 24, 0))
bpy.context.object.data.materials.append(scene.material("ground", (.30, .27, .22), 0.9))
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.data.angle = 4.0, math.radians(3)
sun.rotation_euler = (math.radians(55), 0, math.radians(-110))            # from ahead and to the right, as in the film
s.collection.objects.link(sun)

cloth = film.cloth_material()
family = []
for name, x, y, turn, tint in (("father", 2.6, 25.0, -0.25, (.50, .42, .30)), ("mother", 1.55, 24.7, -0.42, (.42, .075, .045)),
                               ("son", 3.45, 24.5, 0.05, (.26, .25, .22)), ("daughter", 0.95, 24.1, -0.45, (.58, .46, .26))):
    v, f, part, limb, joints = film.sculpt(name)
    me = film.make_mesh(name, v, f)
    me.attributes.new("part", "INT", "POINT").data.foreach_set("value", part.astype(np.int32))
    me.materials.append(cloth)
    o = bpy.data.objects.new(name, me)
    o.rotation_euler, o.color = (0, 0, turn), (*tint, 1)
    s.collection.objects.link(o)
    family.append((name, o, film.Body(v, part, limb, joints, film.people.FAMILY[name].get("head", 1.0)), turn, (x, y)))

out = film.FILM / "stills" / "family"
views = {"back": ((2.6, 19.6, 1.9), (2.1, 24.7, 0.95)), "front": ((0.2, 29.2, 1.5), (2.2, 24.7, 0.95)),
         "faces": ((1.4, 27.6, 1.45), (2.2, 24.8, 1.25))}
if clip:
    views = {"back": views["back"]}
for n, t in enumerate(times):
    gust = 0.05 + 0.20 * float(film.smooth(6.0, 7.2, t)) * (1 - 0.55 * float(film.smooth(10.5, 15, t)))
    for name, o, body, turn_z, (x, y) in family:
        act, (dx, dy, dz) = film.acting(name, t)
        o.location = (x + dx, y + dy, dz)
        o.data.vertices.foreach_set("co", body.at(t, gust, turn_z, **act).astype(np.float32).ravel())
        o.data.update()
    for view, (eye, look) in views.items():
        s.camera = scene.camera(eye, look, 50)
        s.render.filepath = str(out / "clip" / f"{n:05d}.png") if clip else str(out / f"{view}_{t:05.2f}.png")
        bpy.ops.render.render(write_still=True)
