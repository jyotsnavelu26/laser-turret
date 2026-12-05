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
