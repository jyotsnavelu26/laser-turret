import turret_cad as T
fill = 1.24 * 0.5   # g/cm3 at roughly 40% infill with walls
items = [("yoke plastic", T.make_yoke().val(), None)]
def cx(s): return s.Center().x
m = []
y = T.make_yoke().val(); m.append(("yoke", y.Volume()/1000*fill, y.Center().x))
h = T.make_head().val(); m.append(("head", h.Volume()/1000*fill, 0.0))
l = T.make_laser_holder().val(); m.append(("laser holder", l.Volume()/1000*fill, 0.0))
m += [("tilt motor", 240, T.ARM_R_OUT + T.NEMA_LEN/2), ("tilt hub", 4, T.CR_OUT + 8),
      ("webcam", 80, 0.0), ("laser module", 90, 0.0), ("bolt+bearing", 25, T.ARM_L_OUT + 6)]
tot = sum(w for _, w, _ in m); com = sum(w*x for _, w, x in m)/tot
for n, w, x in m: print(f"{n:18s} {w:6.0f} g at x={x:6.1f}")
print(f"total {tot:.0f} g, centre of mass x = {com:.1f} mm (pan axis set at {T.PAN_X})")
