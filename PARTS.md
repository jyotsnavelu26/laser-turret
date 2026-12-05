# Parts list (final webcam build)

Everything for the turret in [docs/07-hardware-build.md](docs/07-hardware-build.md): an
Arduino Nano 33 BLE Sense Rev2, two 180° servos, a 250 mW laser and a USB webcam on a
3D-printed pan/tilt head.

Prices checked Nov 29, 2026 (laser Dec 1). They change, so check before ordering.

## 1. Buy: $53.92 + shipping

| # | Part | Qty | Store | Price | What it does |
|---|---|---|---|---|---|
| 1 | [5 V 4 A wall power supply (#1466)](https://www.adafruit.com/product/1466) | 1 | Adafruit | $14.95 | Powers the servos, and the laser through the 3.3 V converter |
| 2 | [Breadboard barrel jack (#373)](https://www.adafruit.com/product/373) | 1 | Adafruit | $0.95 | Brings the 5 V supply onto the breadboard |
| 3 | [MPM3610 3.3 V converter (#4683)](https://www.adafruit.com/product/4683) | 1 | Adafruit | $5.95 | 5 V → 3.3 V for the laser (rated 3–5 V). Solder on its header |
| 4 | [4700 µF capacitor (#1589)](https://www.adafruit.com/product/1589) | 1 | Adafruit | $1.95 | Keeps the 5 V rail steady when the servos start |
| 5 | [MOSFET laser switch board (#5648)](https://www.adafruit.com/product/5648) | 1 | Adafruit | $3.95 | Lets pin D7 switch the laser on and off |
| 6 | [JST PH 3-pin to header cable (#3893)](https://www.adafruit.com/product/3893) | 1 | Adafruit | $1.25 | Switch board to breadboard, no soldering |
| 7 | [Key lock switch (#5926)](https://www.adafruit.com/product/5926) | 1 | Adafruit | $1.95 | Physical laser cut-off, mounted in the base |
| 8 | [MG90S 180° servo](https://protosupplies.com/product/servo-motor-micro-mg90s/) | 2 | ProtoSupplies | $10.98 | Pan and tilt, 180° each |
| 9 | [10K resistor 25-pack](https://protosupplies.com/product/resistor-10k-5/) | 1 | ProtoSupplies | $0.59 | Holds the laser off while the Nano starts |
| 10 | [250 mW 650 nm focusable laser, 12 × 45 mm](https://www.ebay.com/itm/234443630480) | 1 | eBay | $11.40 | Pops the balloon. Rated 3–5 V, under 350 mA |

Shipping: ProtoSupplies is a flat $9.95, the laser ships from China for $5.00, Adafruit is
added at checkout.

Only if needed: a USB-C to USB-A adapter (Micro Center, Inland 2-pack, $4.99) if the webcam
plug is USB-A and the Mac has only USB-C.

Why MG90S and not MG90D: the MG90D only turns about 160° (90° with standard pulses), so it
can't reach a full 180°.

## 2. Already have

| Part | Notes |
|---|---|
| Arduino Nano 33 BLE Sense Rev2 | + micro-USB **data** cable to the Mac |
| Breadboard and jumper wires | |
| NexiGo USB webcam | 123 × 92 × 60 mm on its clip; the head is sized for it |
| Buzzer | Wired to the laser switch board, so it sounds whenever the laser is on |
| 2 × M3 screws, 8–10 mm | Clamp the laser in its tube |
| **OD4+ 650 nm laser goggles** | **One pair per person in the room** |
| Mac | Runs the vision code |

## 3. Print: about 170 g PLA, no supports

Files are in [`cad/webcam_turret/stl/`](cad/webcam_turret/stl/), already in print orientation.
STEP copies (for Fusion 360 / SolidWorks) are in [`cad/webcam_turret/step/`](cad/webcam_turret/step/),
dimensioned drawings in [`cad/webcam_turret/drawings/turret_part_drawings.pdf`](cad/webcam_turret/drawings/turret_part_drawings.pdf),
and print settings to paste into a makerspace form in
[`cad/webcam_turret/PRINT_NOTES.txt`](cad/webcam_turret/PRINT_NOTES.txt).

| Part | File | Qty | Size (mm) | Infill | On the bed |
|---|---|---|---|---|---|
| Base | `base.stl` | 1 | 110 × 110 × 33.4 | 20% | upside down, flat top on the bed |
| Pan yoke | `pan_yoke.stl` | 1 | 173.2 × 64 × 77.1 | 25% | round disc down, arms up |
| Tilt head | `tilt_head.stl` | 1 | 142 × 64 × 44 | 25% | on its long back edge |
| Tilt pin | `tilt_pin.stl` | 1 | 13.9 × 11 × 7.9 | 100% | flat side down |
| Tripod thumbscrew | `tripod_thumbscrew.stl` | 1 | 21.7 × 21.7 × 17.5 | 100% | knob down, 0.12–0.16 mm layers |

PLA, 0.2 mm layers, 3 walls. Largest part 173 mm, so it fits a 180 × 180 mm bed. If the
printed 1/4"-20 thread on the thumbscrew won't catch, use a metal 1/4"-20 × 1/2" bolt instead.

![Printed parts](cad/webcam_turret/renders/parts.png)

## Older designs

The stepper-motor version (NEMA 17 + A4988, about $150) has its own parts list in
[docs/08-stepper-turret.md](docs/08-stepper-turret.md). It is not used.
