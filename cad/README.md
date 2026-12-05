# 3D models

Three turret designs were made. **Only `webcam_turret/` is the final build**; the other two
are kept for reference.

| Folder | Design | Status |
|---|---|---|
| [`webcam_turret/`](webcam_turret/) | 2 × MG90S 180° servos, NexiGo webcam on its tripod thread, 12 × 45 mm 250 mW laser. Pans 180°, tilts 180°. | **Final build.** See [docs/07-hardware-build.md](../docs/07-hardware-build.md) and [PARTS.md](../PARTS.md) |
| [`servo/`](servo/) | 2 × micro servos, webcam strapped to the head, 12 × 34 mm laser. `stl_laptop_camera/` is a variant where the laptop's own camera stays still. | Earlier version, not used |
| this folder (`turret_cad.py`, `stl/`, `renders/`, `turret_assembly.step`) | 2 × NEMA 17 steppers, 33 × 33 mm 200 mW laser module | Older version, not used. See [docs/08-stepper-turret.md](../docs/08-stepper-turret.md) |

![Final build](webcam_turret/renders/assembly.png)

## File types

- **`.stl`**: send these to the printer or makerspace. Already in print orientation.
- **`.step`**: open in Fusion 360 (File → Open → Open from my computer) or SolidWorks
  (File → Open, file type STEP) to measure or edit.
- **`*_cad.py`**: the design itself, written in [CadQuery](https://cadquery.readthedocs.io/).
  Every size is a setting at the top of the file.
- **`check.py`**: collision check through the range of motion. **`render.py`**,
  **`drawings.py`**, **`wiring_svg.py`**: make the pictures, drawings and wiring diagram.

## Changing a size

```
pip install cadquery trimesh matplotlib
cd cad/webcam_turret
python webcam_turret_cad.py && python check.py
```
