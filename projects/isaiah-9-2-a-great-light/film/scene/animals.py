"""The sheep and the ibex of the film, alive: they graze and nibble, walk a few steps, flick their tails, and lift their
heads when the sky tears open. One mesh per herd, posed from the time. The models come from flightkit.fauna.

herd = Herd("sheep", placed, ground); herd.faces, herd.color, herd.part are fixed; herd.at(t) gives every vertex.
placed: dicts with at (x, y, z), heading (radians, 0 facing +y, positive to the right), size, and does: "graze", "walk"
or "watch". ground(x, y) gives the height under a walker, or None to keep it level.
"""
import numpy as np

from flightkit import fauna

LIGHT = np.radians(8.0)                                              # the heading of the opening in the sky


def _ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class Herd:
    def __init__(self, kind, placed, ground=None, seed=3, startle=6.7):
        rng = np.random.default_rng(seed)
        self.model, self.placed, self.ground = fauna.Quadruped(kind, "far"), placed, ground
        n, m = len(placed), self.model
        self.faces = np.concatenate([m.faces + i * len(m.v) for i in range(n)]).astype(np.int32)
        self.color, self.part = np.tile(m.color, (n, 1)), np.tile(m.part, n).astype(np.int32)
        self.phase = rng.uniform(0, 6.28, n)
        self.lifts = startle + rng.uniform(0, 1.6, n)                # when each one looks up
        self.back = np.where(rng.random(n) < 0.45, self.lifts + rng.uniform(2.5, 5.0, n), 99.0)   # some go back to the grass
        self.pace = rng.uniform(0.30, 0.45, n)

    def at(self, t):
        m, out = self.model, []
        for i, a in enumerate(self.placed):
            ph, size, does = self.phase[i], a["size"], a.get("does", "graze")
            up = _ease((t - self.lifts[i]) / 0.55) * (1 - _ease((t - self.back[i]) / 1.2))       # head up, watching the light
            aside = (LIGHT - a["heading"] + np.pi) % (2 * np.pi) - np.pi
            look = -np.clip(aside, -1.3, 1.3) * up + 0.25 * np.sin(0.5 * t + ph) * (1 - up)
            tail = 0.5 * np.sin(11 * t + ph) * max(np.sin(0.9 * t + ph), 0) ** 4
            walk, gone = None, 0.0
            if does == "walk":                                       # ambles until the light stops it, then on again
                def far(s):
                    return self.pace[i] * size * (min(s, self.lifts[i] - 0.4) + max(s - self.lifts[i] - 3.5, 0.0))
                gone = far(t)
                if far(t + 0.05) > gone:
                    walk = gone / (m.stride * size)
            if does == "watch":
                neck, head = -0.12 + 0.06 * np.sin(0.7 * t + ph), 0.05 * np.sin(0.9 * t + ph)
                look = -np.clip(aside, -1.3, 1.3) * up + (0.7 * np.sin(0.45 * t + ph)) * (1 - up)
            elif does == "walk":
                neck, head = -0.45 * (1 - up) - 0.05, 0.1 * (1 - up)
            else:
                nibble = 0.05 * np.sin(3.1 * t + ph) + 0.03 * np.sin(7.3 * t + ph)
                neck = (m.rig["graze"] + nibble) * (1 - up) - 0.08 * up
                head = (0.35 + 2 * nibble) * (1 - up)
            v = m.pose(neck=neck, head=head, look=look, walk=walk, tail=tail) * size
            c, s = np.cos(a["heading"]), np.sin(a["heading"])
            x, y = a["at"][0] + gone * s, a["at"][1] + gone * c
            z = self.ground(x, y) if self.ground and does == "walk" else a["at"][2]
            out.append(np.stack([v[:, 0] * c + v[:, 1] * s + x, -v[:, 0] * s + v[:, 1] * c + y, v[:, 2] + z], 1))
        return np.concatenate(out)
