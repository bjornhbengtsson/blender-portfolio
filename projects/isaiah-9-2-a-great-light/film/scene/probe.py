"""Where in the world is a pixel of a frame? Not part of the film.

  blender -b -P scene/probe.py -- 14.3 1390,835 560,690       (time in seconds, then x,y pixels of a 1920x1080 frame)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import film  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:]
pose = film.take.build("film", "storyboard")
pose(float(args[0]) / film.take.seconds)
s = bpy.context.scene
cam = s.camera
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
tr, br, bl, tl = (Vector(c) for c in cam.data.view_frame(scene=s))
for a in args[1:]:
    if a.startswith("at:"):
        continue
    px, py = (float(v) for v in a.split(","))
    u, v = px / 1920, py / 1080
    local = tl + (tr - tl) * u + (bl - tl) * v
    origin = cam.matrix_world.translation
    way = (cam.matrix_world.to_3x3() @ local).normalized()
    p = origin + way * 0.2
    for _ in range(6):                                   # pass through leaves, air and water to the ground
        hit, loc, nrm, _, obj, _ = s.ray_cast(dg, p, way)
        if not hit:
            print(f"PROBE {a}: nothing")
            break
        print(f"PROBE {a}: {obj.name:14s} at ({loc.x:8.2f}, {loc.y:8.2f}, {loc.z:7.2f})  up {nrm.z:5.2f}")
        if obj.name.startswith(("gorge", "ledge", "cleft", "far")):
            break
        p = loc + way * 0.05

from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
for name in ("ibex", "sheep", "shepherd", "birds"):
    o = bpy.data.objects.get(name)
    if o is None:
        print("PROBE no object", name)
        continue
    co = [o.matrix_world @ v.co for v in list(o.data.vertices)[::max(1, len(o.data.vertices) // 400)]]
    px = [world_to_camera_view(s, cam, c) for c in co]
    xs, ys = [p.x * 1920 for p in px], [(1 - p.y) * 1080 for p in px]
    print(f"PROBE {name}: {len(o.data.vertices)} verts, pixels x {min(xs):.0f}..{max(xs):.0f}  y {min(ys):.0f}..{max(ys):.0f}, "
          f"z {min(c.z for c in co):.1f}..{max(c.z for c in co):.1f}, hidden {o.hide_render}")

# where the camera is, and where world points land in the frame:  ... -- 14.3 at:6.3,13.5,46.0
print(f"PROBE camera at {tuple(round(c, 2) for c in cam.matrix_world.translation)}, lens {cam.data.lens:.1f}")
for a in args[1:]:
    if a.startswith("at:"):
        q = world_to_camera_view(s, cam, Vector([float(c) for c in a[3:].split(",")]))
        print(f"PROBE {a} -> pixel ({q.x * 1920:.0f}, {(1 - q.y) * 1080:.0f}), {q.z:.1f} m away")
