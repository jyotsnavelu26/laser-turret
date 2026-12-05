# 7. Hardware build: parts, wiring, 3D prints, assembly

The turret turns 180° left-right and 180° up-down (straight down to straight up), with
the NexiGo webcam and the 250 mW laser riding together on the head. The code steers
until the balloon is in the middle of the picture; because the camera turns with the
laser, that aims the laser at the balloon.

Checked Nov 29, 2026 (laser Dec 1). The same guide, with pictures, is the Claude Doc
"Laser Turret – Final Build Guide (Webcam Version)". Prices and links are also in the
"Final BOM (Nov 29)" tab of the Google Sheet "Laser Turret – Parts Check".

## Parts to buy: $53.92 + shipping

| Part | Store | Price | What it does |
|---|---|---|---|
| [5 V 4 A wall power supply (#1466)](https://www.adafruit.com/product/1466) | Adafruit | $14.95 | Powers the servos, and the laser through the 3.3 V converter |
| [Breadboard barrel jack (#373)](https://www.adafruit.com/product/373) | Adafruit | $0.95 | Brings the 5 V supply onto the breadboard |
| [MPM3610 3.3 V converter (#4683)](https://www.adafruit.com/product/4683) | Adafruit | $5.95 | 5 V → 3.3 V for the laser (rated 3–5 V). Solder on its header |
| [4700 µF capacitor (#1589)](https://www.adafruit.com/product/1589) | Adafruit | $1.95 | Keeps the 5 V rail steady when the servos start |
| [MOSFET laser switch board (#5648)](https://www.adafruit.com/product/5648) | Adafruit | $3.95 | Lets D7 switch the laser |
| [JST PH 3-pin to header cable (#3893)](https://www.adafruit.com/product/3893) | Adafruit | $1.25 | Switch board to breadboard, no soldering |
| [Key lock switch (#5926)](https://www.adafruit.com/product/5926) | Adafruit | $1.95 | Physical laser cut-off, in the base |
| [MG90S 180° servo](https://protosupplies.com/product/servo-motor-micro-mg90s/) × 2 | ProtoSupplies | $10.98 | Pan and tilt, 180° each |
| [10K resistor 25-pack](https://protosupplies.com/product/resistor-10k-5/) | ProtoSupplies | $0.59 | Holds the laser off while the Nano starts |
| [250 mW 650 nm focusable laser, 12 × 45 mm](https://www.ebay.com/itm/234443630480) | eBay | $11.40 | Pops the balloon. Rated 3–5 V, under 350 mA; runs on the 3.3 V converter |

ProtoSupplies ships for a flat $9.95, the laser ships from China for $5.00, and Adafruit
shipping is added at checkout.
Only if needed: a USB-C to USB-A adapter (Micro Center, Inland 2-pack, $4.99) if the webcam
plug is USB-A and the Mac has only USB-C.

Why MG90S and not MG90D: the MG90D only turns about 160° (90° with standard pulses), so it
can't reach a full 180°.

Already have: Nano 33 BLE Sense Rev2, breadboard, jumper wires,
OD4+ 650 nm goggles, NexiGo webcam (123 × 92 × 60 mm), buzzer, 2 M3 screws (8–10 mm), micro-USB
data cable, Mac.

## Breadboard wiring

![Breadboard wiring](images/breadboard-wiring.svg)

Wall supply unplugged and key OFF while wiring.

1. Barrel jack: + to the top +5 V rail, − to the top GND rail.
2. Capacitor across the top rails: long leg to +5 V, striped leg to GND.
3. Jumper from the top GND rail to the bottom GND rail.
4. Nano across the centre channel; a Nano GND pin to the top GND rail.
5. Pan servo: brown GND, red +5 V, orange D9. Tilt servo: brown GND, red +5 V, orange D10.
6. 3.3 V converter: VIN to +5 V, GND to the bottom GND rail.
7. Key switch: converter VOUT → key switch → bottom +3.3 V laser rail.
8. 10K resistor from D7 to GND.
9. Switch board (JST cable): red V+ to the +3.3 V laser rail, black to GND, white In to D7.
10. Laser on the switch board terminals (red +, black −); cut off its white plug and strip
    the ends first, and don't swap the wires. Buzzer on the same terminals.
11. Check everything against the picture before plugging in the wall supply.

## 3D-printed parts

Files: `cad/webcam_turret/` (`stl/` to print, `step/` and `turret_assembly.step` for
Fusion 360 / SolidWorks, `drawings/turret_part_drawings.pdf`, `PRINT_NOTES.txt`).

![Assembled turret](../cad/webcam_turret/renders/assembly.png)
![Range of motion](../cad/webcam_turret/renders/range_of_motion.png)

| Part | File | Size (mm) | Infill | On the bed |
|---|---|---|---|---|
| Base | base.stl | 110 × 110 × 33.4 | 20% | upside down |
| Pan yoke | pan_yoke.stl | 173.2 × 64 × 77.1 | 25% | disc down |
| Tilt head | tilt_head.stl | 142 × 64 × 44 | 25% | on its long back edge |
| Tilt pin | tilt_pin.stl | 13.9 × 11 × 7.9 | 100% | flat side down |
| Tripod thumbscrew | tripod_thumbscrew.stl | 21.7 × 21.7 × 17.5 | 100% | knob down, 0.12–0.16 mm layers |

PLA, about 170 g, no supports. Sized for your webcam as measured: 123 mm wide, 92 mm deep,
60 mm tall on its clip (the head has 132 mm of room). The laser tube is 12.3 mm across and
open at both ends, so the 12 × 45 mm laser slides through. The largest part is 173 mm long. The CAD was swept through the full 180° of tilt (5° steps)
and checked at pan −90°, 0° and +90° with the 45 mm laser fitted: no collisions, 6.2 mm
clearance at the closest point.

UIC makerspace (Digital Fabrication Lab): This project is for → Personal; Process →
3D Printing; upload the 5 files from `stl/`; paste `PRINT_NOTES.txt` into the notes.
If the printed thread won't catch, use a metal 1/4"-20 × 1/2" bolt.

## Assembly

![Exploded view](../cad/webcam_turret/renders/exploded.png)

1. Wire the breadboard, upload the firmware, plug in the wall supply (key OFF). Both
   servos go to 90; leave them powered while fitting the horns.
2. Pan servo into the base from below, shaft up; screw the tabs to the two blocks. Cable out
   the back slot.
3. Key switch into the 12 mm hole in the base's right wall; solder a wire to each tab.
4. Press a horn into the pocket under the yoke disc; push the yoke onto the pan servo with
   the arms left and right; fit the horn screw through the hole in the beam.
5. Tilt servo through the window in the left arm from outside, shaft inward, body toward the
   back; screw the tabs to the arm.
6. Measure the laser first: the tube's hole is 12.3 mm. Slide it in from the back until the
   knurled focus cap sticks out the front (about 8 mm), so you can still focus it; two M3
   screws up from below until it can't move (snug, not hard).
7. Horn into the pocket on the head's left cheek; hold the head level and push it onto the
   tilt servo; tighten the horn screw through the right arm's pin hole; press in the pin.
8. Webcam clip folded flat on the platform; thumbscrew up through the slot into the tripod
   hole; lens pointing the same way as the laser; slide until the head balances; tighten.
9. Extend the laser wires to the switch board; zip-tie cables to the yoke holes with a
   loose loop so the head can turn 90° each way.
10. Fix the base to the table.
11. Key still OFF: send `0,90,0`, `180,90,0`, `90,0,0`, `90,180,0` from the Serial Monitor
    and watch for rubbing or tight cables.

Then do the direction check in [Firmware and wiring](03-firmware-and-wiring.md), and read
[Safety](04-safety.md) before turning the key on.
