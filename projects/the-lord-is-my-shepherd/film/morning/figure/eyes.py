import numpy as np, man
def centres(V):
    """Eyeball centre and radius the lids were built around."""
    G = man.base()[1]; o = {}
    for s in "lr": e = V[np.unique(G[f"helper-{s}-eye"])]; o[s] = ((e.min(0) + e.max(0)) / 2, np.ptp(e, 0)[0] / 2)
    return o
def ball(c, r, look=(0, -1, 0), nr=72, na=96):
    """Eyeball with a raised cornea, a sunk iris and a pupil, so clay reads as an eye."""
    a = np.concatenate([np.linspace(0, .62, 44), np.linspace(.64, np.pi, nr - 44)]); th = np.arange(na) * 2 * np.pi / na; A, T = np.meshgrid(a, th, indexing="ij"); iris = .50; R = np.ones_like(A)
    dep = np.where(A < iris, .055 * (1 - (A / iris) ** 4) + .012 * np.sin(T * 40) * (A > .2) * (A < .45) * .12, 0); R = R - dep + .010 * np.exp(-((A - iris) / .03) ** 2); R = np.where(A < .19, R - .10 * (1 - (A / .19) ** 8), R)
    f = np.array(look, float); f /= np.linalg.norm(f); u = np.cross(f, [0, 0, 1]); u /= np.linalg.norm(u); w = np.cross(u, f); V = np.array(c) + r * (R * np.cos(A))[..., None] * f + r * (R * np.sin(A) * np.cos(T))[..., None] * u + r * (R * np.sin(A) * np.sin(T))[..., None] * w
    j, i = np.meshgrid(np.arange(len(a) - 1), np.arange(na), indexing="ij"); q = j * na + i; k = j * na + (i + 1) % na; return V.reshape(-1, 3), np.stack([q, k, k + na, q + na], -1).reshape(-1, 4)
