"""Ordered dithering between adjacent steps of one ramp only (ALG-04, DTH-01..03).

Matrices are anchored to canvas coordinates, so a moving sprite keeps a stable pattern
relative to its own grid. Returns ramp *steps* (0..n-1); callers map steps to indices.
"""
import numpy as np

BAYER2 = np.array([[0, 2], [3, 1]])
BAYER4 = np.block([[4 * BAYER2, 4 * BAYER2 + 2], [4 * BAYER2 + 3, 4 * BAYER2 + 1]])
MATRICES = {"bayer2": BAYER2, "bayer4": BAYER4}


def steps(levels, n, mode="none", origin=(0, 0)):
    q = np.clip(levels, 0, 1) * (n - 1)
    if mode == "none":
        out = np.floor(q + .5).astype(int)
    else:
        matrix = MATRICES[mode]
        size = len(matrix)
        yy, xx = np.indices(q.shape)
        threshold = (matrix[(yy + origin[1]) % size, (xx + origin[0]) % size] + .5) / (size * size)
        out = np.floor(q).astype(int) + ((q % 1) > threshold)
    return np.clip(out, 0, n - 1)


def quantize(levels, ramp, mode="none"):
    return np.asarray(ramp)[steps(levels, len(ramp), mode)]
