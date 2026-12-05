import io, os, tempfile
import numpy as np, trimesh, cadquery as cq
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.colors import to_rgb
import turret_cad as T

def mesh(shape, tol=0.4):
    with tempfile.NamedTemporaryFile(suffix=".stl", delete=False) as f: p = f.name
    cq.exporters.export(shape, p, tolerance=tol, angularTolerance=0.3)
    m = trimesh.load(p); os.unlink(p); return m

LIGHT = np.array([0.4, -0.6, 0.75]); LIGHT /= np.linalg.norm(LIGHT)
def draw(ax, items, elev, azim):
    for name, m, col in items:
        tris = m.vertices[m.faces]; n = m.face_normals
        shade = 0.45 + 0.55 * np.clip(n @ LIGHT, 0, 1)
        base = np.array(to_rgb(col))
        fc = np.clip(base[None, :] * shade[:, None] + 0.08, 0, 1)
        pc = Poly3DCollection(tris, facecolors=fc, edgecolors="none", linewidths=0)
        ax.add_collection3d(pc)
    allv = np.vstack([m.vertices for _, m, _ in items])
    lo, hi = allv.min(0), allv.max(0); c = (lo + hi) / 2; r = (hi - lo).max() / 2
    ax.set_xlim(c[0]-r, c[0]+r); ax.set_ylim(c[1]-r, c[1]+r); ax.set_zlim(c[2]-r, c[2]+r)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=elev, azim=azim); ax.set_axis_off()

def sheet(items, views, path, title, size=(14, 5.2)):
    fig = plt.figure(figsize=size, dpi=110)
    for i, (elev, azim, sub) in enumerate(views):
        ax = fig.add_subplot(1, len(views), i + 1, projection="3d")
        draw(ax, items, elev, azim); ax.set_title(sub, fontsize=11)
    fig.suptitle(title, fontsize=14, fontweight="bold")
    plt.subplots_adjust(left=0, right=1, bottom=0, top=0.9, wspace=0)
    fig.savefig(path, facecolor="white"); plt.close(fig)

R = "renders"
asm = [(n, mesh(s), c) for n, s, c in T.assembly(tilt_deg=-10, pan_deg=0)]
sheet(asm, [(18, 120, "front left"), (6, 90, "front"), (25, -40, "back right")],
      f"{R}/assembly.png", "Laser turret, assembled (orange/black = printed, grey = bought)")
tilted = [(n, mesh(s), c) for n, s, c in T.assembly(tilt_deg=30, pan_deg=35)]
sheet(tilted, [(15, 120, "panned 35°, tilted up 30°"), (0, 180, "side view, tilted up 30°")], f"{R}/assembly_moving.png",
      "Moving", size=(10, 5.2))
names = {"base": "base", "hub_x2": "hub (print 2)", "yoke": "yoke", "tilt_head": "tilt head", "laser_holder": "laser holder"}
fig = plt.figure(figsize=(15, 3.6), dpi=110)
for i, (k, fn) in enumerate(T.PRINTED.items()):
    s = fn()
    if k == "laser_holder": s = s.rotate((0,0,0),(1,0,0),180)
    ax = fig.add_subplot(1, 5, i + 1, projection="3d")
    draw(ax, [(k, mesh(s, 0.2), "#d9822b")], 25, -55); ax.set_title(names[k], fontsize=11)
fig.suptitle("The 5 printed parts (6 prints), shown as they sit on the print bed", fontsize=13, fontweight="bold")
plt.subplots_adjust(left=0, right=1, bottom=0, top=0.86, wspace=0)
fig.savefig(f"{R}/parts.png", facecolor="white"); plt.close(fig)

EXP = {"pan motor": (0, 0, -60), "pan hub": (0, 0, 25), "yoke": (0, 0, 55), "tilt motor": (95, 0, 55),
       "M8 bolt": (-90, 0, 55), "head": (0, 0, 100), "webcam": (0, 0, 150), "lens": (0, 0, 150),
       "laser holder": (0, 0, 55), "laser": (0, 90, 55), "tilt hub": (45, 0, 100), "bearing": (-40, 0, 100)}
exp = []
for n, s_, c in T.assembly(tilt_deg=0, pan_deg=0):
    d = EXP.get(n, (0, 0, 0))
    exp.append((n, mesh(s_.translate(d)), c))
fig = plt.figure(figsize=(9, 9), dpi=110)
ax = fig.add_subplot(1, 1, 1, projection="3d"); draw(ax, exp, 12, 115)
fig.suptitle("Exploded view", fontsize=14, fontweight="bold")
plt.subplots_adjust(left=0, right=1, bottom=0, top=0.95)
fig.savefig(f"{R}/exploded.png", facecolor="white"); plt.close(fig)
print("done")
