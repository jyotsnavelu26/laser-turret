# Webcam laser turret: 3D-printed parts

Pan 180 degrees (left-right) and tilt 180 degrees (straight down to straight up),
sized for a webcam 123 mm wide x 92 mm deep x 60 mm tall (on its clip),
with the webcam and the laser tilting together.

Laser: 12 mm x 45 mm focusable 650 nm module (250 mW, 3-5 V, under 350 mA).
Slide it into the clamp under the webcam platform until the knurled focus cap sticks
out about 8 mm past the front, then tighten the two M3 screws from below. The clamp
bore is 12.3 mm and open at both ends, so any 12 mm tube 34-45 mm long fits.

| Folder / file | What it is |
|---|---|
| `stl/` | The 5 parts to print, already in print orientation. Upload these to the makerspace. |
| `step/` | The same 5 parts as STEP files. Open in Fusion 360 or SolidWorks to measure or edit. |
| `turret_assembly.step` | The whole turret put together, with servos, laser and webcam stand-ins. |
| `drawings/turret_part_drawings.pdf` | Dimensioned drawings, one page per part. |
| `PRINT_NOTES.txt` | Sizes, quantities and print settings to paste into the makerspace form. |
| `renders/` | Pictures of the turret, its range of motion and the parts on the bed. |
| `webcam_turret_cad.py` | The design (CadQuery). Every size is a parameter at the top. |
| `check.py` | Sweeps the head through 180 degrees and checks nothing collides. |
| `render.py`, `drawings.py`, `wiring_svg.py` | Make the pictures, drawings and wiring diagram. |

Opening the STEP files: Fusion 360: File > Open > Open from my computer, pick the .step.
SolidWorks: File > Open, set the file type to STEP (*.step; *.stp).

To change a size: edit the number at the top of `webcam_turret_cad.py`, then run
`python webcam_turret_cad.py && python check.py` (needs `pip install cadquery trimesh`).

Movement and fit check (Dec 12, 2026): `python3 verify_motion.py` (about 45 s).
- Tilt -95..+95 deg in 5 deg steps: nothing touches. Closest gaps are the fixed side
  gaps between the head and the yoke arms (1.5 mm right, 2.0 mm to the tilt servo);
  the head clears the yoke beam by 6.2 mm at its lowest.
- Pan -90..+90 deg in 10 deg steps (at tilt -90, 0, +90): nothing touches. The yoke
  disc rides 1.8 mm above the base; the key switch (key in) is 7 mm away.
- Load: the tilting parts weigh about 276 g with the webcam (201 g); worst holding
  torque 0.29-0.36 kg-cm, 15-19% of the MG90S's 1.9 kg-cm at 5 V. The pan servo
  carries about 354 g with no gravity torque (vertical axis).
- Laser beam: clear of the turret down to 25 deg below level at every pan angle;
  the firmware stops it below 20 deg down.
