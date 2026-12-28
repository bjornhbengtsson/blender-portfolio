"""Birds native to Israel, as one mesh posed from the time: rock doves that lift from below the brink as the sky tears
and wheel across the opening as a flock, two griffon vultures circling far down the gorge, and three white-spectacled
bulbuls in the oak beside us that flit from twig to twig and leave toward the light. Order: doves, vultures, bulbuls.

flock = Flock(); flock.faces, flock.color and flock.part are fixed; flock.at(t) gives every vertex at t seconds.
The models and their wings come from flightkit.fauna.
"""
import numpy as np

from flightkit import fauna

# twigs on the crown of the oak that the camera can see, found with probe.py
OAK = np.array([(10.62, 19.31, 44.67), (11.29, 18.92, 44.98), (10.32, 17.63, 45.12), (11.02, 17.99, 45.21), (10.93, 18.45, 44.69)])
# each bulbul: where it sits first, then (leaves at, flight time, perch it lands on); the last flight is away
BULBULS = [(0, [(10.6, 0.55, 1), (13.7, None, None)]),
           (2, [(9.4, 0.5, 4), (11.8, 0.6, 0), (14.0, None, None)]),
           (3, [(12.3, 0.5, 2), (13.3, 0.5, 3)])]


def _ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class Flock:
    def __init__(self, doves=16, seed=5, rise_at=6.15, perches=OAK):
        rng = np.random.default_rng(seed)
        self.d, self.perches, self.sway = doves, np.array(perches, float), None      # sway(t): how far the wind has moved each perch
        self.models = {"dove": fauna.Bird("dove", "far"), "vulture": fauna.Bird("vulture", "far"), "bulbul": fauna.Bird("bulbul", "close")}
        self.kinds = ["dove"] * doves + ["vulture"] * 2 + ["bulbul"] * len(BULBULS)
        self.n = len(self.kinds)
        self.t0 = rise_at + np.sort(rng.uniform(0, 1.3, doves))      # they go up one after another, not all at once
        self.out = rng.normal(0, 3.0, doves)                         # each bird's own place in the flock
        self.high = rng.normal(0, 1.8, doves)
        self.phase = rng.uniform(0, 6.28, self.n)
        self.rate = np.r_[rng.uniform(4.4, 5.2, doves), 0.0, 0.0, np.full(len(BULBULS), 7.0)]
        self.size = np.r_[rng.uniform(1.4, 1.6, doves), 1.0, 0.92, 1.3, 1.25, 1.35]     # the bulbuls a little over life size, to be seen
        faces, at, self.first = [], 0, []
        for k in self.kinds:
            m = self.models[k]
            self.first.append(at)
            faces.append(m.faces + at)
            at += m.n
        self.first.append(at)
        self.faces = np.concatenate(faces).astype(np.int32)
        self.color = np.concatenate([self.models[k].color for k in self.kinds])
        self.part = np.concatenate([self.models[k].part for k in self.kinds]).astype(np.int32)

    def _bulbul(self, i, t):
        """Place, whether it is in the air, and how far through its last flight away it is."""
        first, moves = BULBULS[i]
        perches = self.perches + self.sway(t) if self.sway else self.perches
        here = perches[first]
        for leave, takes, to in moves:
            if t < leave:
                break
            g = t - leave
            if to is None:                                           # away, toward the light, in bounds
                run = g - 0.25 * (1 - np.exp(-g / 0.25))
                return here + np.array([2.2 * run, 6.5 * run, 1.6 * run + 0.35 * np.sin(5.0 * g) * min(g, 1.0)]), True, g
            if g < takes:
                s = _ease(g / takes)
                there = perches[to]
                return here + (there - here) * s + [0, 0, 0.35 * np.sin(np.pi * s)], True, None
            here = perches[to]
        hop = 0.02 * abs(np.sin(2.2 * t + i)) * (np.sin(0.7 * t + 1 + 2 * i) > 0.6)
        return here + [0, 0, hop], False, None

    def where(self, t):
        """Position of every bird."""
        tau = np.maximum(t - self.t0, 0.0)
        a = np.radians(-126) - 0.36 * tau                            # one wide wheel, clockwise from above
        r = 24 + 0.6 * self.out * np.minimum(tau, 1.5) / 1.5 + 1.5 * np.sin(0.9 * tau + self.phase[:self.d])
        z = 33.5 + 15.0 * (1 - np.exp(-tau / 1.7)) + 0.9 * tau + self.high * np.minimum(tau, 2.0) / 2 + 0.6 * np.sin(1.3 * tau + self.phase[:self.d])
        p = [np.c_[30 + r * np.cos(a), 52 + r * np.sin(a), z]]
        for j, (cx, cy, rad, z0, turn) in enumerate(((85, 300, 46, 96, 21.0), (40, 380, 60, 124, -27.0))):
            b = 2 * np.pi * t / turn + 1.0 + 2.5 * j                 # the vultures: slow circles on the rising air
            p.append([[cx + rad * np.cos(b), cy + rad * np.sin(b), z0 + 5 * np.sin(b * 0.7)]])
        p.append([self._bulbul(i, t)[0] for i in range(len(BULBULS))])
        return np.vstack(p)

    def at(self, t):
        d, dt = self.d, 0.04
        p, before, after = self.where(t), self.where(t - dt), self.where(t + dt)
        ahead = after - before
        yaw = np.arctan2(ahead[:, 0], ahead[:, 1])
        pitch = np.arctan2(ahead[:, 2], np.hypot(ahead[:, 0], ahead[:, 1]) + 1e-9)
        y0, y1 = np.arctan2(*(p - before)[:, :2].T), np.arctan2(*(after - p)[:, :2].T)
        turn = (y1 - y0 + np.pi) % (2 * np.pi) - np.pi
        speed = np.linalg.norm(ahead, axis=1) / (2 * dt)
        bank = np.clip(-np.arctan(speed * turn / dt / 9.8), -0.9, 0.9)
        out = np.empty((self.first[-1], 3))
        for i, k in enumerate(self.kinds):
            m, ph = self.models[k], 2 * np.pi * self.rate[i] * t + self.phase[i]
            if k == "dove":
                tau = t - self.t0[i]
                if tau <= 0:                                         # not yet risen: a point below the brink, unseen
                    out[self.first[i]:self.first[i + 1]] = p[i]
                    continue
                glide = _ease((np.sin(0.85 * tau + self.phase[i]) - 0.35) / 0.3) * _ease((tau - 2.2) / 0.8)    # beats, then a held glide
                v = m.pose(inner=(1 - glide) * 0.75 * np.sin(ph) + glide * 0.14, outer=(1 - glide) * 1.0 * np.sin(ph - 0.9) + glide * 0.24,
                           spread=0.35 + 0.5 * glide + 0.5 * min(abs(bank[i]), 0.6))
            elif k == "vulture":
                rock = 0.05 * np.sin(0.8 * t + self.phase[i])
                v = m.pose(inner=0.11 + 0.025 * np.sin(0.6 * t + self.phase[i]), outer=0.24 + 0.05 * np.sin(0.9 * t + 2 * self.phase[i]), spread=0.8)
                bank[i] += rock
            else:
                b = i - d - 2
                _, flying, away = self._bulbul(b, t)
                if flying:
                    bound = 0.0 if away is None else _ease((np.sin(9.0 * away) - 0.2) / 0.3) * _ease((away - 0.5) / 0.3)   # beats, then a closed-wing bound
                    v = m.pose(inner=0.8 * np.sin(ph) * (1 - bound), outer=1.0 * np.sin(ph - 0.9) * (1 - bound), fold=0.75 * bound, spread=0.6)
                    bank[i] = 0.0
                else:
                    shake = np.exp(-((t - 13.2 - 0.25 * b) / 0.16) ** 2)       # each shakes out its wings once, as it is lit
                    look = np.floor(t * 0.9 + 2.3 * b)                         # quick turns of the whole bird, then stillness
                    turn_to = 0.4 + 1.1 * np.sin(look * 2.4 + b)
                    was = 0.4 + 1.1 * np.sin((look - 1) * 2.4 + b)
                    yaw[i] = was + (turn_to - was) * _ease(((t * 0.9 + 2.3 * b) % 1) / 0.12)
                    pitch[i], bank[i] = 0.42, 0.0
                    flick = max(np.sin(5.0 * t + 2 * b), 0) ** 6
                    v = m.pose(inner=0.9 * shake * abs(np.sin(30 * t)), outer=0.9 * shake * abs(np.sin(30 * t)), fold=1 - shake, spread=0.1 + 0.4 * flick,
                               legs=1.0, tail=0.35 * flick - 0.25)
                    v = v + [0, 0, 0.207 * m.length]
            x, y, z = (v * self.size[i]).T
            x, z = x * np.cos(bank[i]) - z * np.sin(bank[i]), x * np.sin(bank[i]) + z * np.cos(bank[i])
            y, z = y * np.cos(pitch[i]) - z * np.sin(pitch[i]), y * np.sin(pitch[i]) + z * np.cos(pitch[i])
            x, y = x * np.cos(yaw[i]) + y * np.sin(yaw[i]), -x * np.sin(yaw[i]) + y * np.cos(yaw[i])
            out[self.first[i]:self.first[i + 1]] = np.stack([x, y, z], 1) + p[i]
        return out
