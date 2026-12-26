"""Keeps every real sculpting stage for the making-of film."""
import numpy as np, json, os, time
def keep(tag, note, **parts):
    """parts: name=(V, F). Numbered in the order they were made."""
    d = "stages/"; n = len([f for f in os.listdir(d) if f.endswith(".npz")]); a = {}
    for k, (V, F) in parts.items(): a[k + "_v"] = np.asarray(V, np.float32); a[k + "_f"] = np.asarray(F, np.int32)
    np.savez_compressed(f"{d}{n:03d}_{tag}.npz", note=note, **a)
