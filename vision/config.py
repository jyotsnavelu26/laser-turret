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

# ---- People / safety --------------------------------------------------------
HAND_SKIN_FRAC = 0.04     # skin covering more than 4% of the target = hand on target
PERSON_EVERY_N = 3        # run the (slow) people detectors every N frames; raise if laggy
PERSON_HOLD_FRAMES = 10   # keep "PERSON IN VIEW" on this many frames after last seen

# ---- Aiming and firing ------------------------------------------------------
PAN_MIN, PAN_MAX = 20, 160      # servo angle limits (degrees)
TILT_MIN, TILT_MAX = 50, 130
DEADZONE_PX = 12          # ignore tiny errors so the turret doesn't jitter
LOCK_PX = 30              # target must be this close to center to count as locked
COUNTDOWN_S = 3.0         # seconds of countdown (3-2-1) before the laser may fire
LOCK_GRACE_S = 0.3        # brief wobble off-center doesn't restart the countdown

# ---- Camera -----------------------------------------------------------------
FRAME_W, FRAME_H = 640, 480

# ---- Colors (BGR) -----------------------------------------------------------
YELLOW = (0, 255, 255)
GREEN = (0, 220, 0)
RED = (0, 0, 255)
ORANGE = (0, 140, 255)
WHITE = (255, 255, 255)
GRAY = (180, 180, 180)
