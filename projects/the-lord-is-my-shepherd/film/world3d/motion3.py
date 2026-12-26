import numpy as np
def gust(t, x=0.):
    """Wind strength, travelling left to right so grass, robe and sound swell together."""
    u = t - np.asarray(x) * .16; return .55 + .27 * np.sin(2 * np.pi * u / 4.3 - .9) + .14 * np.sin(2 * np.pi * u / 2.3 + 1.1) + .06 * np.sin(2 * np.pi * u / 1.1)
