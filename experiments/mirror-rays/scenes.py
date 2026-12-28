"""Synthetic scenes. 'pair' denotes two simulated direct sources.

The 'side' and 'surface' panels each have one simulated source and its image.
Rays and delays are generated independently of the forecasting code.
"""
from itertools import product
import numpy as np

HORIZONTAL = (-4, -2, -1, 0, 1, 2, 4)
VERTICAL = (-1, -.5, 0, .5, 1)
GRID = tuple(v for v in product(HORIZONTAL, HORIZONTAL, VERTICAL) if any(v))
PANELS = ("side", "surface", "pair")
T = np.arange(5., 60., 10.)
SENSORS = np.array([[0., 0., 0.], [280., 0., 0.]])


def points(panel, v):
    p = np.array([500., 800., 350.]) + np.outer(T-15, v)
    if panel == "side":
        q = p.copy()
        q[:, 0] = -800-p[:, 0]
    elif panel == "surface":
        q = p.copy()
        q[:, 2] = 1736-p[:, 2]
    elif panel == "pair":
        q = np.array([-1300., 800., 350.]) + np.outer(T-15, (1, 3, -1))
    elif panel == "parallel":
        q = p - np.array([1800., 0., 0.])
    else:
        raise ValueError(panel)
    return np.stack((p, q), axis=1)


def observations(panel, v):
    raw = points(panel, v)[:, :, None, :] - SENSORS
    dist = np.sqrt(np.sum(raw*raw, axis=-1))
    return raw/dist[..., None], (dist[..., 0]-dist[..., 1])/1.5+100
