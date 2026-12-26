"""Pass 1, primary form. MakeHuman targets and weights."""
MACRO = {"macrodetails/caucasian-male-young": .66, "macrodetails/caucasian-male-old": .16, "macrodetails/african-male-young": .10, "macrodetails/asian-male-young": .08,
 "macrodetails/universal-male-young-averagemuscle-minweight": .42, "macrodetails/universal-male-young-maxmuscle-averageweight": .22}
HEAD = {"head/head-oval": .35, "head/head-fat-decr": .30, "head/head-scale-vert-decr": .10, "forehead/forehead-temple-decr": .25,
 "nose/nose-hump-incr": .30, "nose/nose-curve-convex": .30, "nose/nose-scale-vert-incr": .12, "nose/nose-point-down": .18, "nose/nose-width1-incr": .10, "nose/nose-nostrils-width-incr": .15, "nose/nose-volume-incr": .15,
 "cheek/*-cheek-bones-incr": .55, "cheek/*-cheek-volume-decr": .28, "cheek/*-cheek-inner-decr": .20, "cheek/*-cheek-trans-up": .25,
 "eyebrows/eyebrows-trans-forward": .08, "eyebrows/eyebrows-trans-up": .12, "eyebrows/eyebrows-angle-up": .18,
 "eyes/*-eye-scale-incr": .75, "eyes/*-eye-push2-out": .10, "eyes/*-eye-eyefold-down": .30, "eyes/*-eye-corner2-down": .15, "eyes/*-eye-bag-incr": .20, "eyes/*-eye-height2-incr": .55,
 "mouth/mouth-lowerlip-volume-incr": .65, "mouth/mouth-upperlip-volume-incr": .50, "mouth/mouth-cupidsbow-incr": .30, "mouth/mouth-philtrum-volume-incr": .20, "mouth/mouth-scale-horiz-decr": .22, "mouth/mouth-angles-up": .22,
 "chin/chin-prominent-incr": .15, "chin/chin-bones-incr": .25, "chin/chin-width-incr": .10, "neck/neck-scale-horiz-decr": .10}
ASYM = {"asym/asym-nose-1-l": .18, "asym/asym-eye-1-r": .15, "asym/asym-mouth-1-l": .15, "asym/asym-brown-1-r": .2, "asym/asym-jaw-1-l": .12}
