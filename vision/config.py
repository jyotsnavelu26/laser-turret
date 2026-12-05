"""
All the settings you might want to tune, in one place.

A pixel counts as part of the balloon if it is EITHER truly dark, OR a
colorless gray (shiny black reflects the room and looks gray on camera,
while walls, wood and skin have some color).
"""

# ---- Balloon detection ------------------------------------------------------
DARK_V_MAX = 60           # truly black: brightness (0-255) at or below this
                          #   too much background detected -> lower it (try 40)
                          #   balloon not detected         -> raise it (try 80)
                          #   (the slider in the window changes this live)
NEUTRAL_S_MAX = 30        # "colorless": saturation at or below this (0-255)
                          #   beige wall / curtains picked up -> lower it (try 20)
                          #   shiny balloon missed           -> raise it (try 40)
GLOSS_V_MAX = 180         # colorless pixels brighter than this are ignored (white walls)
CORE_DARK_V = 125         # the darkest 10% of a target must be at or below this.
                          #   Real black objects always have dark parts (shadow side,
                          #   rim); white blinds / gray walls don't.
                          #   white things still circled -> lower it (try 100)
                          #   shiny balloon missed       -> raise it (try 140)
GLARE_CLOSE_PX = 15       # bridge shiny streaks this wide; raise if glare splits the object
SPLIT_PX = 15             # cut links thinner than ~2x this (balloon touching a gray shirt)
MIN_AREA = 2500           # smallest blob (pixels); raise to ignore specks
MAX_AREA_FRAC = 0.4       # ignore blobs bigger than 40% of the frame (gray wall, dark room)
MIN_CIRCULARITY = 0.70    # roundness of the outline (1.0 = circle); lower if missed
MIN_SOLIDITY = 0.55       # how "filled in" the shape is; lower if glare cuts deep notches
MAX_ASPECT = 2.0          # allow ovals up to 2:1 (long side / short side)
EDGE_PENALTY = 0.3        # blobs touching the frame edge (clothes, furniture) score lower

# ---- Dim light ---------------------------------------------------------------
# "Scene brightness" is how bright the walls look to the camera (0-255). It is
# shown at the bottom of the window as "scene". In a dim room the limits above
# shrink to these fractions of it (see vision/lighting.py).
DARK_REL = 0.5            # truly black = also darker than half the scene brightness
GLOSS_REL = 0.85          # shiny-gray pixels must be darker than 85% of the scene
                          #   dim wall circled / balloon lost on a dim wall -> lower it (try 0.75)
CORE_REL = 0.6            # same idea for CORE_DARK_V
TOO_DARK_V = 50           # scene darker than this: people can't be seen reliably, so
                          #   the laser is blocked ("TOO DARK"). Don't lower this; add light.

# ---- People / safety --------------------------------------------------------
HAND_SKIN_FRAC = 0.04     # skin covering more than 4% of the target = hand on target
KEEP_OUT_SCALE = 1.6      # keep-out zone around the balloon, as a multiple of its size.
                          #   A hand or person inside it = "HUMAN TOO CLOSE".
NEAR_SKIN_FRAC = 0.04     # skin covering more than 4% of the zone = hand next to the balloon
                          #   (holding the knot or string). Set to 1.0 to switch this check off.
NEAR_SKIN_MAX = 0.6       # ...but a zone that is mostly "skin" is a beige wall or wood, not a hand
PERSON_EVERY_N = 3        # run the (slow) people detectors every N frames; raise if laggy
PERSON_HOLD_FRAMES = 10   # keep "PERSON IN VIEW" on this many frames after last seen

# ---- Aiming and firing ------------------------------------------------------
# Angles sent to the Arduino (degrees). The firmware turns these into servo
# positions, so the same numbers mean the same direction on every build:
#   pan  : 90 = straight ahead, 180 = full LEFT, 0 = full RIGHT  (180 degrees)
#   tilt : 90 = level, 180 = straight UP, 0 = straight DOWN       (180 degrees)
PAN_MIN, PAN_MAX = 0, 180
TILT_MIN, TILT_MAX = 0, 180
FIRE_TILT_MIN = 70        # below this (aiming more than 20 degrees down) the laser
                          #   could hit the turret's own base or the table: laser off.
                          #   The firmware has the same limit.
AIM_DX, AIM_DY = 0, 0     # where the laser dot lands in the picture, in pixels from
                          #   the centre (+x right, +y down). The laser sits below and
                          #   left of the lens; set these if it hits off-centre.
DEADZONE_PX = 12          # ignore tiny errors so the turret doesn't jitter
LOCK_PX = 30              # target must be this close to center to count as locked
COUNTDOWN_S = 3.0         # seconds of countdown (3-2-1) before the laser may fire
LOCK_GRACE_S = 0.3        # brief wobble off-center doesn't restart the countdown

# ---- Searching for the balloon ----------------------------------------------
# When no balloon has been seen for SEARCH_AFTER_S seconds, the turret sweeps
# left-right, one row at a time, until it finds one. The laser is always off
# while searching. Press s in the window to switch searching on/off.
SEARCH_AFTER_S = 1.5
SEARCH_SPEED = 25         # degrees per second (slower = sharper picture while moving)
SEARCH_PAN = (10, 170)    # pan range swept
SEARCH_TILTS = (95, 110, 125)   # tilt of each row (90 = level)

# ---- Camera -----------------------------------------------------------------
CAMERA_INDEX = 1          # the USB webcam. On a Mac the built-in camera is usually 0.
                          #   Not sure? Run: python turret_vision.py --list-cameras
FRAME_W, FRAME_H = 640, 480     # small frames keep the tracking fast

# ---- Colors (BGR) -----------------------------------------------------------
YELLOW = (0, 255, 255)
GREEN = (0, 220, 0)
RED = (0, 0, 255)
ORANGE = (0, 140, 255)
WHITE = (255, 255, 255)
GRAY = (180, 180, 180)
