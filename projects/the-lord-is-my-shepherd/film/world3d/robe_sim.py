"""Cloth simulation of tunic and mantle over the walking body (walking on the spot). Saves cloth.npz at 24 fps."""
import sys, struct, time; sys.path.insert(0, ".")
import bpy, numpy as np, shepherd as S
from env import mesh
from nz import sm
SEC, FPS, PRE, CYC = 8.2, 24, 48, 2.35; N = int(SEC * FPS) + 1; TOT = PRE + N
H = S.load(); ang = lambda f: S.walk(2 * np.pi * max(f - PRE + 24, 0) / FPS / CYC, float(sm(np.array(f), PRE - 26, PRE - 2)))
P0, T = S.skin(H, S.walk(0., 0.)); G, c = S.garments(P0, T, H)
bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True); sc = bpy.context.scene; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, TOT
B = np.stack([S.skin(H, ang(f))[0] for f in range(1, TOT + 1)]).astype(np.float32)
B[:, :, 2] -= np.percentile(B[:, :, 2], .3, axis=1)[:, None]                                       # keep the lower foot on the ground
P0[:, 2] += 0
with open("/tmp/body.pc2", "wb") as fh: fh.write(b"POINTCACHE2\0" + struct.pack("<iiffi", 1, B.shape[1], 1., 1., TOT)); fh.write(B.astype("<f4").tobytes())
hand = H["W"][:, [i for i, k in enumerate(H["order"]) if k.startswith(("finger", "toe", "metacarpal", "head", "neck03"))]].sum(1); keep = (hand[H["F"]] < .5).all(1)
b = mesh("body", B[0], H["F"][keep]); md = b.modifiers.new("mc", "MESH_CACHE"); md.cache_format = "PC2"; md.filepath = "/tmp/body.pc2"; md.frame_start = 1; b.modifiers.new("c", "COLLISION"); b.collision.thickness_outer = .010; b.collision.thickness_inner = .03; b.collision.damping = .4; b.collision.cloth_friction = 12
obs = {}
for nm, stiff, bend, mass in (("tunic", 14, .15, .12), ("mantle", 16, .35, .20)):
    V, F, pin = G[nm]
    nn = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); F = F if (nn[:, :2] * (V[F].mean(1)[:, :2] - c)).sum() > 0 else F[:, ::-1]      # cloth collides on the outside only, so faces must look outward
    G[nm] = (V, F, pin); o = mesh(nm, V, F); obs[nm] = o; vg = o.vertex_groups.new(name="pin"); [vg.add([i], float(p), "REPLACE") for i, p in enumerate(pin) if p > 0]
    # pinned cloth must follow the shoulders and hips, not float: bind it to the nearest body point through the cache
    from scipy.spatial import cKDTree
    d, k = cKDTree(B[0]).query(V, k=6); w = 1 / (d + .02) ** 2; w /= w.sum(1, keepdims=True); A = np.stack([V + ((q[k] - B[0][k]) * w[..., None]).sum(1) for q in B]).astype(np.float32)
    with open(f"/tmp/{nm}.pc2", "wb") as fh: fh.write(b"POINTCACHE2\0" + struct.pack("<iiffi", 1, len(V), 1., 1., TOT)); fh.write(A.astype("<f4").tobytes())
    md = o.modifiers.new("mc", "MESH_CACHE"); md.cache_format = "PC2"; md.filepath = f"/tmp/{nm}.pc2"; md.frame_start = 1
    m = o.modifiers.new("cloth", "CLOTH"); s = m.settings; s.quality = 5; s.mass = mass; s.air_damping = 1.; s.tension_stiffness = s.compression_stiffness = stiff; s.shear_stiffness = 4; s.bending_stiffness = bend; s.tension_damping = s.compression_damping = 5; s.shear_damping = 4; s.bending_damping = .5; s.vertex_group_mass = "pin"; s.pin_stiffness = 1.
    m.point_cache.frame_start, m.point_cache.frame_end = 1, TOT; q = m.collision_settings; q.use_collision = True; q.distance_min = .008 if nm == "tunic" else .012; q.collision_quality = 2; q.use_self_collision = False
    if nm == "tunic": o.modifiers.new("c", "COLLISION"); o.collision.thickness_outer = .008; o.collision.thickness_inner = .02; o.collision.cloth_friction = 6
from mathutils import Vector
bpy.ops.object.effector_add(type="WIND", location=(-3, 5, 1)); w = bpy.context.object; w.rotation_euler = Vector((.62, -.78, .08)).to_track_quat("Z", "Y").to_euler(); w.field.noise = 1.5; w.field.seed = 3
from motion3 import gust
for f in range(1, TOT + 1, 3): w.field.strength = 1500 * float(gust((f - PRE) / FPS)) ** 1.5 * float(sm(np.array(f), 30, PRE)); w.field.keyframe_insert("strength", frame=f)
t0 = time.time(); out = {k: np.zeros((N, len(G[k][0]), 3), np.float32) for k in obs}
for f in range(1, TOT + 1):
    sc.frame_set(f)
    if f % 10 == 0: print(f, round(time.time() - t0), flush=True)
    dg = bpy.context.evaluated_depsgraph_get()
    if f > PRE:
        for k, o in obs.items(): a = np.zeros(out[k].shape[1] * 3, np.float32); o.evaluated_get(dg).data.vertices.foreach_get("co", a); out[k][f - PRE - 1] = a.reshape(-1, 3)
print("sim", round(time.time() - t0), "s", {k: (v.min((0, 1)).round(2).tolist(), v.max((0, 1)).round(2).tolist()) for k, v in out.items()})
h = S.hair(B[PRE], H); bd = S.beard(B[PRE], H); h = [np.concatenate([h[0], bd[0]]), np.concatenate([h[1], bd[1] + len(h[0])]), np.r_[h[2], bd[2]], np.r_[h[3], bd[3] * .25]]; np.savez("figure.npz", body=B[PRE:], bf=H["F"], tunic=out["tunic"], tf=G["tunic"][1], mantle=out["mantle"], mf=G["mantle"][1], hair=h[0], hf=h[1], hs=h[2], ht=h[3], up=H["W"][:, [i for i, k in enumerate(H["order"]) if k.startswith(("spine", "clavicle", "shoulder", "upperarm", "lowerarm01", "breast", "neck01"))]].sum(1), hw=H["W"][:, H["order"].index("head")], cyc=CYC, fps=FPS)
