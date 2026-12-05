import os
os.environ["TURRET_CAMERA"] = "laptop"
import servo_turret_cad as T
from render import mesh, draw
import matplotlib.pyplot as plt
EXP = {"pan servo": (0,0,-45), "pan horn": (0,0,-12), "pan yoke": (0,0,25), "tilt servo": (-40,0,25), "tilt horn": (-22,0,55),
       "tilt pin": (30,0,25), "tilt head": (0,0,55), "laser": (0,60,55)}
exp = [(n, mesh(s.translate(EXP.get(n,(0,0,0)))), c) for n, s, c in T.assembly(0, 0)]
fig = plt.figure(figsize=(9, 9), dpi=110); ax = fig.add_subplot(1, 1, 1, projection="3d"); draw(ax, exp, 12, 125)
fig.suptitle("Exploded view (laptop-camera version)", fontsize=14, fontweight="bold"); plt.subplots_adjust(left=0, right=1, bottom=0, top=0.95)
fig.savefig("renders/laptop_camera_exploded.png", facecolor="white"); plt.close(fig)
