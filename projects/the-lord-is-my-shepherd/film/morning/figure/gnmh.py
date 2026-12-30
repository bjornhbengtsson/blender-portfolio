"""Google GNM Head v3 (Apache-2.0): scan-derived statistical head. Converted to metres, Z up, facing -Y."""
import numpy as np, functools
D = "/home/claude/figure/gnm/"
@functools.lru_cache(None)
def M(): z = np.load(D + "gnm_head.npz"); return {k: z[k] for k in z.files}
@functools.lru_cache(None)
def DEC(): z = np.load(D + "identity_decoder_model.npz"); return {k: z[k] for k in z.files}
def ident(z, gender=(0, 1), eth=(1, 0, 0, 0)):
    d = DEC(); x = np.r_[z, gender, eth].astype(np.float32)
    for i in range(5):
        x = x @ d[f"kernel_{i}"] + d[f"bias_{i}"]
        if i < 4: x = np.maximum(x, 0)
    return x
def verts(idc, ex=None):
    m = M(); v = m["template_vertex_positions"] + np.tensordot(idc, m["vertex_identity_basis"], 1)
    if ex is not None: v = v + np.tensordot(ex, m["expression_basis"], 1)
    return np.stack([v[:, 0], -v[:, 2], v[:, 1]], -1).astype(float)
def group(n): m = M(); return m["vertex_groups"][m["vertex_group_names"].tolist().index(n)]
def faces(*names):
    q = M()["quads"]; w = sum(group(n) for n in names) > .5; return q[w[q].all(1)]
