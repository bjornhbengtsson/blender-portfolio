"""Blender cloth simulation of the robe. Saves robe.npz: vertex positions per frame, with the walk taken out.
python 3_robe.py LAYERS_FOLDER"""
import sys; L = sys.argv[1]; sys.path.insert(0, __file__.rsplit("/", 1)[0] if "/" in __file__ else ".")
import bpy, numpy as np, cv2, json, time
from motion import *
FPS, PRE = 24, 50
info = json.load(open(f"{L}/layers.json"))["shepherd"]; x0, y0, x1, y1 = info["box"]; D0 = info["depth"]
al = cv2.imread(f"{L}/shepherd.png", -1)[..., 3]; al = cv2.resize(al, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
bul = np.load(f"{L}/bulge.npz")["shepherd"]; al = (al > 8).astype(np.uint8); al = cv2.dilate(al, np.ones((7, 7), np.uint8))
S = 8; gx, gy = np.arange(0, x1 - x0, S), np.arange(0, y1 - y0, S); X, Y = np.meshgrid(gx, gy); w = len(gx)
cell = (cv2.dilate(al, np.ones((S, S), np.uint8), anchor=(0, 0)) > 0)
quads = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(len(gy) - 1) for i in range(w - 1) if al[gy[j]:gy[j] + S, gx[i]:gx[i] + S].any()]
used = np.unique(quads); re = -np.ones(X.size, int); re[used] = np.arange(len(used)); quads = re[np.array(quads)]
px, py = X.ravel()[used] + x0, Y.ravel()[used] + y0; d = D0 - info["bulge"] * bul[Y.ravel()[used], X.ravel()[used]]
P0 = world(px.astype(float), py.astype(float), d); print(len(P0), "vertices")

bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True); sc = bpy.context.scene; sc.render.fps = FPS
N = int(SECONDS * FPS) + 1; sc.frame_start, sc.frame_end = 1, PRE + N; gr = Ground(L)
me = bpy.data.meshes.new("robe"); me.from_pydata(P0.tolist(), [], quads.tolist()); o = bpy.data.objects.new("robe", me); sc.collection.objects.link(o)
# held firmly at head and shoulders, loose at the hem and at the open right edge of the cloak
hold = 1 - ease((py - 250) / 330); hold = np.maximum(hold, .0)
hold = np.clip(hold, 0, 1) ** 1.5
hand = np.exp(-(((px - 520) / 45) ** 2 + ((py - 500) / 60) ** 2)); hold = np.maximum(hold, .9 * hand)
vg = o.vertex_groups.new(name="hold")
for i, v in enumerate(hold): vg.add([i], float(v), "REPLACE")
m = o.modifiers.new("cloth", "CLOTH"); c = m.settings; c.quality = 8; c.mass = .28; c.air_damping = 1.0
c.tension_stiffness = c.compression_stiffness = 22; c.shear_stiffness = 8; c.bending_stiffness = .35; c.tension_damping = c.compression_damping = 8; c.shear_damping = 6; c.bending_damping = .8
c.vertex_group_mass = "hold"; c.pin_stiffness = 1.2; m.point_cache.frame_start, m.point_cache.frame_end = 1, PRE + N
m.collision_settings.use_collision = True; m.collision_settings.distance_min = .012; m.collision_settings.use_self_collision = False; c.effector_weights.gravity = .55
# legs and body under the robe
def cap(name, r, L_):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=1); b = bpy.context.object; b.name = name; b.scale = (r, r, L_ / 2); b.modifiers.new("c", "COLLISION")
    b.collision.thickness_outer = .012; b.collision.damping = .6; b.collision.cloth_friction = 3; return b
HIP = world(np.array([315., 440.]), np.array([640., 640.]), np.array([D0 + .04, D0 + .04])); FT = world(np.array([285., 440.]), np.array([1030., 1020.]), np.array([D0 + .05, D0 + .05]))
legs = [cap("legL", .062, .72), cap("legR", .062, .72)]
from mathutils import Vector
def poses(t): 
    off, roll = body(gr, t); ft = feet(gr, t); r = []
    for k in (0, 1):
        hip = HIP[k] + off; f = FT[k] + ft[k][0]; knee = (hip + f) / 2 + np.array([0, .04 * ft[k][1], 0]); r.append((knee, f - hip))
    return off, roll, r
o.rotation_mode = "XYZ"; piv = FOOT0
for f in range(1, PRE + N + 1):
    t = max(f - PRE - 1, 0) / FPS; off, roll, lg = poses(t)
    R = np.array([[np.cos(roll), 0, np.sin(roll)], [0, 1, 0], [-np.sin(roll), 0, np.cos(roll)]])
    o.rotation_euler = (0, roll, 0); o.location = piv - R @ piv + off
    o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    for b, (mid, dirn) in zip(legs, lg):
        b.location = mid; b.rotation_euler = Vector(dirn).to_track_quat("-Z", "Y").to_euler(); b.keyframe_insert("location", frame=f); b.keyframe_insert("rotation_euler", frame=f)
# breeze from ahead and to his left, so the robe streams back and to the right, following the shared gusts
bpy.ops.object.effector_add(type="WIND", location=(-2, 6, 0)); wd = bpy.context.object; wd.rotation_euler = Vector((.70, -.70, .12)).to_track_quat("Z", "Y").to_euler(); wd.field.noise = 1.2; wd.field.seed = 4; wd.field.flow = 0
bpy.ops.object.effector_add(type="TURBULENCE", location=(0, 3, 0)); tb = bpy.context.object; tb.field.size = .45; tb.field.noise = .5
for f in range(1, PRE + N + 1, 2):
    t = max(f - PRE - 1, 0) / FPS; k = min(1, max(0, (f - PRE + 8) / 26)); g = float(gust(t, -1.))
    wd.field.strength = 7000 * g * k; wd.field.keyframe_insert("strength", frame=f); tb.field.strength = 45 * g * k; tb.field.keyframe_insert("strength", frame=f)
out, t0 = np.zeros((N, len(P0), 3), np.float32), time.time(); rest = None; co = np.zeros(len(P0) * 3, np.float32)
for f in range(1, PRE + N + 1):
    sc.frame_set(f); ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); ev.data.vertices.foreach_get("co", co); q = co.reshape(-1, 3).copy()   # local: walk removed
    if f == PRE - 2: rest = q
    if f > PRE: out[f - PRE - 1] = q - rest
k = ease(np.arange(N) / FPS / .5)[:, None, None]; out *= k                                     # first frame is exactly the painting
print("sim", round(time.time() - t0, 1), "s; settle", np.abs(rest - P0).max().round(3), "swing per s", [np.linalg.norm(out[i], axis=1).max().round(3) for i in range(0, N, 24)], "mean", np.linalg.norm(out, axis=2).mean().round(4))
np.savez_compressed(f"{L}/robe.npz", move=out, rest=P0, faces=quads, px=px, py=py, fps=FPS)
