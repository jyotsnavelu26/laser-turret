"""Coping with dim rooms.

"Black" really means "much darker than the walls", not "below a fixed number".
So each frame we measure how bright the scene is and, in a dim room, shrink the
brightness limits to match. In a brightly lit room nothing changes.
"""

import numpy as np

from . import config as cfg


def scene_brightness(hsv):
    """Brightness (0-255) of the ordinary lit surfaces in view (walls, ceiling).

    Uses the 75th percentile, so a dark balloon, dark furniture or one bright
    lamp doesn't throw it off.
    """
    return float(np.percentile(hsv[::4, ::4, 2], 75))


def limits(scene_v, vmax):
    """Return (dark_max, gloss_max, core_max) to use for this scene.

    These are the config values, or a fraction of the scene brightness if that
    is lower. They only ever get stricter, never looser.
    """
    return (min(vmax, cfg.DARK_REL * scene_v),
            min(cfg.GLOSS_V_MAX, cfg.GLOSS_REL * scene_v),
            min(cfg.CORE_DARK_V, cfg.CORE_REL * scene_v))
