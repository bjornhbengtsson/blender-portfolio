"""The build section (stack, wires, frame, panels, finished satellite), scored the way Bjorn's own SquidSat build short is.

It runs the short's own code (squidsat-showcase: film/shorts/music.py and film_music.py, on film/audio/build.py) at the
film's speed instead of 1.2x, and gives it an ending: the short loops, the film resolves and rings out before the cut to black.
Nothing clicks. Every part that seats is played where it lands by a skin drum and tuned metal.

    python build_section.py INSPO_DIR OUT_DIR      -> OUT_DIR/section_build.wav (film 50.7 s on) and deploy_hits.wav (film 94.4 s on)
"""
import sys, os, json, tempfile, re
INSPO, OUTD = sys.argv[1:3]
T0, HERO, CUT = 50.7, 66.6, 71.2                      # film seconds: where the section starts, the finished satellite, the cut to black
K = (HERO - T0) / 12.8                                # the short reaches the satellite after 12.8 s (6 bars); the film takes this much longer
WHO = "build"; LEN = CUT - T0 + 0.3; TAIL = 0
src = open(os.path.join(INSPO, "src", "music.py")).read(); fm = open(os.path.join(INSPO, "src", "film_music.py")).read().split("\n")
d = tempfile.mkdtemp(); json.dump(dict(name=WHO, end=LEN, bpm=112.5 / K, go=HERO - T0, grid=4, events=[]), open(d + "/events.json", "w"))
os.environ["AUDIO"] = os.path.join(INSPO, "audio"); sys.argv = ["x", d, "unused.wav"]
a, b, c = src.index("# ---- landings"), src.index("def groove"), src.index("if NM=='BATT':")
exec(compile(src[:a] + src[b:c], "music.py", "exec"))                                  # the instruments of the board shorts
HERE = os.path.join(INSPO, "src")

i0 = next(i for i, l in enumerate(fm) if l.startswith("if WHO=='build':")); i1 = next(i for i, l in enumerate(fm) if "# a breath of nothing" in l)
blk = "\n".join(l[4:] for l in fm[i0 + 1:i1])
def rep(a_, b_):
    global blk
    assert blk.count(a_) == 1, a_; blk = blk.replace(a_, b_)
s = lambda x: repr(round(x * K, 3))                                                    # the short's seconds, at the film's speed
rep("f=lambda t:(t-50.1)/1.2-.5", "f=lambda t:t-%r" % T0)
rep("[R-12,R-5,R],3.3,fc=430,a=.5,r=.7),0,.30", "[R-12,R-5,R],%s,fc=430,a=.6,r=.8),0,.30" % s(3.3))
rep("B.glass(rng,R+19,2.9,a=1.4,r=.8),.1,.05", "B.glass(rng,R+19,%s,a=1.7,r=1.),.12,.05" % s(2.9))
rep("B.choir(rng,R+7,2.6,k=4,a=1.3,r=.5,v0='oo',v1='oh'),.5,.10", "B.choir(rng,R+7,%s,k=4,a=1.6,r=.6,v0='oo',v1='oh'),.6,.10" % s(2.6))
rep("n_=int(2.0*SR)", "n_=int(%s*SR)" % s(2.0)); rep(",1.0,.13);put('drum',boom(),3.0,.30)", ",%s,.13);put('drum',boom(),%s,.30)" % (s(1.0), s(3.0)))
rep("range(int(3.0/S+.999),int(12.45/S))", "range(int(%s/S+.999),int(%s/S))" % (s(3.0), s(12.45))); rep("u=(t-3)/9.3", "u=(t-%s)/%s" % (s(3.0), s(9.3)))
rep("riser(go-bar*.9,go-.30,.20)", "riser(go-bar*.9,go-.34,.20)")
exec(compile(blk, "film_music.py:build", "exec"))

# ---- the finished satellite (1:06.6 to the cut at 1:11.2). Three endings; SQUIDSAT_HERO picks one.
V = os.environ.get("SQUIDSAT_HERO", "C")              # C is the one Bjorn chose
def horns_(q, t, dd, g=1.):
    put('lead', B.horn(rng, R + q, dd, fc=1300, a=.05, r=.35), t, .30 * g); put('lead', B.horn(rng, R + 12 + q, dd, fc=1500, a=.07, r=.35), t, .13 * g)
    put('vox', B.choir(rng, R + 12 + q, dd + .1, k=4, a=.09, r=.35, v0='oh', v1='ah'), t, .15 * g)
CH['home'] = (-12, 0, 4, 7)                                                            # D major
if V == "A":                                                                           # the short's own ending, note for note, at the short's own speed
    i2 = next(i for i, l in enumerate(fm) if l.strip() == "TG=-14.")
    _k = (bt, bar, S); bt = 60 / 112.5; bar = 4 * bt; S = bt / 4
    exec(compile("\n".join(l[4:] for l in fm[i1 + 1:i2]), "film_music.py:go", "exec")); bt, bar, S = _k
elif V == "B":                                                                         # no drums at all: one warm D major chord opens like a sunrise and holds
    put('drum', boom(), go, .45)
    put('sus', B.pad(rng, [R - 12, R - 5, R, R + 4, R + 7, R + 12], 4.4, fc=1500, a=1.3, r=1.3), go, .34)
    for n_, g_ in ((0, .10), (4, .09), (7, .09), (12, .08)): put('vox', B.choir(rng, R + 12 + n_, 4.3, k=4, a=1.2, r=1.2, v0='oo', v1='ah'), go, g_)
    put('bass', B.horn(rng, R - 12, 4.2, fc=420, a=.6, r=1.2), go, .34); put('sus', B.horn(rng, R, 4.2, fc=620, a=.8, r=1.2), go, .13)
    horns_(7, go + .7, 1.3, .8); horns_(12, go + 2.0, 2.4, .9)                         # one horn call: A, then home to D
else:                                                                                  # C: home arrives with the picture: one great D major chord and the film's five-note theme on horns
    put('drum', boom(), go, 1.1); drum(go, 1.4); put('drum', B.metal(rng, float(mt(R - 12)), 3.0, 1.2), go, .42)
    dark('home', go, 3.2, 1.45, ('oh', 'ah')); low('home', go, 3.4, 1.45)
    for k_, q in enumerate((7, 12, 14, 16, 19)): horns_(q, go + k_ * .42, .42 if k_ < 4 else 2.4, .9 + .05 * k_)
TG = -14.
exec(compile("\n".join(fm[66:76]), "film_music.py:mix", "exec"))                       # the short's own mix: buses, room, the breath before the satellite
n = int(round(LEN * SR)); u = np.arange(n) / SR + T0
o = mix[:n] * (1 - np.clip((u - (CUT - 0.75)) / 0.70, 0, 1) ** 1.5)[:, None]             # the last chord dies away by itself; this only makes sure the black is silent
_lg = B.limiter_gain; B.limiter_gain = lambda x, c=-2.7: _lg(x, c); B.N = n; y, _ = B.master(o, TG); B.wav24(os.path.join(OUTD, os.environ.get("SQUIDSAT_SECTION_OUT", "section_build.wav")), y)
m = y.mean(1); print('loud per s', [int(round(20 * np.log10(np.sqrt((m[int(k * SR):int((k + 1) * SR)] ** 2).mean()) + 1e-9))) for k in range(int(LEN))])

# ---- deployment in orbit, in the same hand: no clicks and no bass. A tick of grain and tuned metal for each antenna,
# a slap of skin (no low thump) and metal for each panel reaching its stop.
D0 = 94.4; B.N = int(6.0 * SR); dep = B.buf(); slap = lambda: B.filt(rng.standard_normal(int(.22 * SR)), 'band', [180, 900], 1) * np.exp(-np.arange(int(.22 * SR)) / SR / .035) * B.env_ar(int(.22 * SR), .001, .05)
for i in range(4):
    t = 94.633 - D0 + (0.0, 0.05, 0.11, 0.17)[i]; p = (-.6, .6, -.3, .3)[i]
    B.add(dep, B.grain(rng, 1300 + 150 * i, .006, .4), t, .34, p); B.add(dep, B.metal(rng, float(mt(R + 12 + (0, 7, 12, 7)[i])), .5, .10), t, .15, p)
for i in range(4):
    t = 97.7 - D0 + (-0.03, 0.0, 0.025, 0.05)[i]; p = (-.5, .5, -.2, .2)[i]
    B.add(dep, slap(), t, .34, p); B.add(dep, B.grain(rng, 900 + 80 * i, .006, .4), t, .22, p); B.add(dep, B.metal(rng, float(mt(R + (0, 7, 0, 12)[i])), .8, .2), t, .16, p)
B.wav24(os.path.join(OUTD, "deploy_hits.wav"), dep.astype(np.float64)); print("deploy peak %.3f" % np.abs(dep).max())
