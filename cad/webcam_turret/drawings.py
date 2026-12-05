"""Dimensioned drawings of the printed parts -> drawings/turret_part_drawings.pdf

Three views per part (top, front, right side), as the part sits on the print bed,
with the overall sizes and the important hole/pocket sizes. Units: mm.
"""
import os

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from OCP.BRepAdaptor import BRepAdaptor_Curve  # noqa: E402
from OCP.GCPnts import GCPnts_QuasiUniformDeflection  # noqa: E402
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt  # noqa: E402
from OCP.HLRAlgo import HLRAlgo_Projector  # noqa: E402
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape  # noqa: E402
from OCP.TopAbs import TopAbs_EDGE  # noqa: E402
from OCP.TopExp import TopExp_Explorer  # noqa: E402
from OCP.TopoDS import TopoDS  # noqa: E402

import webcam_turret_cad as T  # noqa: E402

VIEWS = {"top": ((0, 0, 1), (1, 0, 0)), "front": ((0, -1, 0), (1, 0, 0)), "right side": ((1, 0, 0), (0, 1, 0))}


def project(shape, n, xdir):
    """Visible and hidden edges of a shape seen along n, as lists of 2D polylines."""
    algo = HLRBRep_Algo()
    algo.Add(shape.wrapped)
    algo.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*n), gp_Dir(*xdir))))
    algo.Update()
    algo.Hide()
    out = HLRBRep_HLRToShape(algo)
    res = {}
    for kind, comps in (("vis", [out.VCompound(), out.OutLineVCompound()]),
                        ("hid", [out.HCompound()])):
        lines = []
        for c in comps:
            if c.IsNull():
                continue
            ex = TopExp_Explorer(c, TopAbs_EDGE)
            while ex.More():
                e = TopoDS.Edge_s(ex.Current())
                crv = BRepAdaptor_Curve(e)
                d = GCPnts_QuasiUniformDeflection(crv, 0.05)
                if d.IsDone() and d.NbPoints() > 1:
                    pts = [d.Value(i) for i in range(1, d.NbPoints() + 1)]
                    lines.append(np.array([(p.X(), p.Y()) for p in pts]))
                ex.Next()
        res[kind] = lines
    return res


def dim(ax, p0, p1, offset, text, horiz):
    """Dimension line with arrows between p0 and p1, pushed out by offset."""
    (x0, y0), (x1, y1) = p0, p1
    kw = dict(color="#1f4fa3", lw=0.6)
    if horiz:
        y = y0 + offset
        ax.plot([x0, x0], [y0, y], **kw)
        ax.plot([x1, x1], [y1, y], **kw)
        ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", color="#1f4fa3", lw=0.6))
        ax.text((x0 + x1) / 2, y + (1.5 if offset > 0 else -1.5), text, ha="center",
                va="bottom" if offset > 0 else "top", fontsize=7, color="#1f4fa3")
    else:
        x = x0 + offset
        ax.plot([x0, x], [y0, y0], **kw)
        ax.plot([x1, x], [y1, y1], **kw)
        ax.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="<->", color="#1f4fa3", lw=0.6))
        ax.text(x + (1.5 if offset > 0 else -1.5), (y0 + y1) / 2, text, ha="left" if offset > 0 else "right",
                va="center", fontsize=7, color="#1f4fa3", rotation=90)


NOTES = {
    "base": [
        "Print upside down (flat top on the bed). No supports.",
        f"Outside {T.BASE:.0f} x {T.BASE:.0f} mm, {T.PLATE_TOP - T.BASE_BOT:.1f} mm tall, walls {T.BASE_WALL:.0f} mm, top plate {T.PLATE_T:.0f} mm.",
        f"Pan servo opening {T.SV_L + 2 * T.CLR:.1f} x {T.SV_W + 2 * T.CLR:.1f} mm; servo screw pilots Ø{T.M2_PILOT} mm, {T.SV_HOLE_SPAN} mm apart.",
        "Horn hub hole Ø12 mm through the top plate.",
        f"Key switch hole Ø{T.KEY_HOLE} mm in the right wall; cable slot 18 x 12 mm in the back wall.",
        "4 corner holes Ø3.6 mm (screw or clamp the base down).",
    ],
    "pan_yoke": [
        "Print as shown (round disc on the bed). No supports.",
        f"Horn pocket under the disc: cross {T.HORN_LEN:.0f} x {T.HORN_W} mm, {T.HORN_DEPTH} mm deep; screw hole Ø5 mm.",
        f"Tilt axis {T.TILT_Z - T.DISC_BOT:.1f} mm above the bottom of the disc.",
        f"Left arm: servo window {T.SV_L + 2 * T.CLR:.1f} x {T.SV_W + 2 * T.CLR:.1f} mm; screw pilots Ø{T.M2_PILOT} mm, {T.SV_HOLE_SPAN} mm apart.",
        f"Right arm: pin hole Ø{T.PIN_HOLE} mm (pointed top so it prints cleanly).",
        f"Inside gap between the arms: {T.ARM_R_IN - T.ARM_L_IN:.1f} mm.",
    ],
    "tilt_head": [
        "Print standing on its back edge (long flat edge of the platform on the bed), as shown. No supports.",
        f"Webcam platform {2 * T.HEAD_X:.0f} x {2 * T.PLAT_Y:.0f} mm, {T.PLAT_T:.0f} mm thick; room for a webcam up to {2 * T.CHEEK_IN:.0f} mm wide.",
        f"Thumbscrew slot {T.SLOT_W} mm wide, {2 * T.SLOT_Y + T.SLOT_W:.1f} mm long.",
        f"Laser bore Ø{T.LASER_D + 0.3:.1f} mm x {T.CLAMP_Y1 - T.CLAMP_Y0:.0f} mm long; two M3 pilot holes Ø{T.M3_PILOT} mm from below.",
        f"Holds a Ø{T.LASER_D:.0f} x {T.LASER_L:.0f} mm laser module (bore open at both ends); focus cap sticks out {T.LASER_Y0 + T.LASER_L - T.CLAMP_Y1:.0f} mm at the front.",
        f"Left side: horn pocket {T.HORN_LEN:.0f} x {T.HORN_W} mm cross, {T.HORN_DEPTH} mm deep, screw hole Ø5 mm.",
        f"Right side: pin hole Ø{T.PIN_PRESS} mm (pin is a press fit).",
    ],
    "tilt_pin": [
        "Print lying on its flat side, as shown.",
        f"Pin Ø{T.PIN_D:.0f} mm x {T.PIN_LEN:.1f} mm, cap Ø11 x 2.5 mm.",
    ],
    "tripod_thumbscrew": [
        "Print knob down, thread pointing straight up. Use 0.12-0.16 mm layers.",
        f'Thread: 1/4"-20 UNC (camera tripod), printed major Ø{T.THREAD_MAJOR} mm, pitch {T.THREAD_PITCH:.2f} mm.',
        f"Thread length {T.STUD_LEN:.1f} mm: {T.PLAT_T:.0f} mm through the platform + {T.TRIPOD_PROTRUDE} mm into the webcam.",
        f"Knob Ø{T.KNOB_D:.0f} x {T.KNOB_H:.0f} mm.",
        'If the printed thread won\'t catch: use a metal 1/4"-20 x 1/2" bolt or thumbscrew instead.',
    ],
}

TITLES = {"base": "Base", "pan_yoke": "Pan yoke", "tilt_head": "Tilt head",
          "tilt_pin": "Tilt pin", "tripod_thumbscrew": "Tripod thumbscrew"}


def page(pdf, name):
    s = T.for_printing(name).val()
    bb = s.BoundingBox()
    fig = plt.figure(figsize=(11, 8.5))
    fig.text(0.04, 0.95, f"{TITLES[name]}  ({name}.stl / {name}.step)", fontsize=16, fontweight="bold")
    fig.text(0.04, 0.92, f"Overall {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm (X x Y x Z, as it sits on the print bed)   "
                         f"Volume {s.Volume() / 1000:.1f} cm³   Units: mm   Material: PLA   Qty: 1",
             fontsize=10, color="#333")
    pos = {"top": [0.04, 0.42, 0.44, 0.46], "front": [0.04, 0.06, 0.44, 0.34], "right side": [0.52, 0.06, 0.44, 0.34]}
    for vname, (n, xd) in VIEWS.items():
        ax = fig.add_axes(pos[vname])
        pr = project(s, n, xd)
        for ln in pr["hid"]:
            ax.plot(ln[:, 0], ln[:, 1], color="#bbbbbb", lw=0.4, ls=(0, (3, 2)))
        for ln in pr["vis"]:
            ax.plot(ln[:, 0], ln[:, 1], color="#111", lw=0.7)
        allp = np.vstack(pr["vis"])
        (xmin, ymin), (xmax, ymax) = allp.min(0), allp.max(0)
        span = max(xmax - xmin, ymax - ymin)
        off = 0.08 * span + 3
        dim(ax, (xmin, ymin), (xmax, ymin), -off, f"{xmax - xmin:.1f}", True)
        dim(ax, (xmax, ymin), (xmax, ymax), off, f"{ymax - ymin:.1f}", False)
        pad = off + 0.12 * span
        ax.set_xlim(xmin - pad, xmax + pad)
        ax.set_ylim(ymin - pad, ymax + pad)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(f"{vname} view", fontsize=10)
    tx = fig.add_axes([0.52, 0.42, 0.44, 0.46])
    tx.axis("off")
    tx.text(0, 1, "Key sizes", fontsize=12, fontweight="bold", va="top")
    y = 0.92
    for line in NOTES[name]:
        tx.text(0, y, "• " + line, fontsize=9.5, va="top", wrap=True)
        y -= 0.1
    fig.text(0.96, 0.02, "Laser turret, webcam version. Grey dashed = hidden edges.", ha="right", fontsize=8, color="#666")
    pdf.savefig(fig)
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs(os.path.join(T.HERE, "drawings"), exist_ok=True)
    path = os.path.join(T.HERE, "drawings", "turret_part_drawings.pdf")
    with PdfPages(path) as pdf:
        for name in T.PRINTED:
            page(pdf, name)
            print("drew", name)
    print(path)
