import turret_cad as T
fixed_names = {"yoke", "tilt motor", "M8 bolt", "pan hub"}
head_names = {"head", "laser holder", "tilt hub", "bearing", "webcam", "lens", "laser"}
for tilt in (-45, -30, -15, 0, 15, 30, 45):
    parts = dict((n, s) for n, s, c in T.assembly(tilt_deg=tilt))
    hits = []
    for h in head_names:
        for f in fixed_names:
            if h == "bearing" and f == "M8 bolt":
                continue
            v = parts[h].intersect(parts[f]).val().Volume() if True else 0
            if v > 1:
                hits.append(f"{h}~{f}:{v:.0f}")
    print(f"tilt {tilt:+d}: {'clear' if not hits else hits}")
for pan in (0, 90, 180, 270):
    parts = dict((n, s) for n, s, c in T.assembly(pan_deg=pan))
    hits = []
    for n, s in parts.items():
        if n in ("base", "pan motor"):
            continue
        for b in ("base", "pan motor"):
            if n == "pan hub" and b == "pan motor":
                continue
            v = s.intersect(parts[b]).val().Volume()
            if v > 1:
                hits.append(f"{n}~{b}:{v:.0f}")
    print(f"pan {pan}: {'clear' if not hits else hits}")
