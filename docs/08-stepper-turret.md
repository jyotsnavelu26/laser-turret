> **Older design, not used.** The final build (webcam on the turret, two 180° MG90S servos,
> 5 V 4 A supply) is in [Hardware build](07-hardware-build.md).

# 8. Stepper turret: 3D-printed parts, parts list, assembly

Two NEMA 17
stepper motors move the head; a USB webcam and a 200 mW laser ride on it. The laser
is Class 3B: read the safety section before wiring it.

![Assembled](../cad/renders/assembly.png)

## Files (in `cad/`)

| File | What it is |
|---|---|
| `stl/base.stl` | Holds the pan motor, screws to a board |
| `stl/hub_x2.stl` | Clamps onto a motor shaft. **Print 2** |
| `stl/yoke.stl` | U-bracket that pans; holds the tilt motor |
| `stl/tilt_head.stl` | Camera platform that tilts |
| `stl/laser_holder.stl` | Hangs the laser module under the platform |
| `turret_assembly.step` | Whole turret, open in any CAD viewer |
| `turret_cad.py` | The design. Every size is a setting at the top |
| `check.py`, `balance.py`, `render.py` | Collision check, balance check, pictures |

To change a size (for example a different laser or webcam), edit the setting in
`turret_cad.py` and run `python turret_cad.py` (needs `pip install cadquery`).

The design was checked in software: the head clears the yoke from −45° to +45° of tilt
(the code limits it to ±40°), the yoke clears the base all the way round, and the
pan axis sits at the balance point of everything that pans.

![Printed parts](../cad/renders/parts.png)

## Printing

| Setting | Value |
|---|---|
| Material | **PETG** for the tilt head and laser holder (the laser body gets warm; PLA softens near 55 °C). PLA is fine for the rest |
| Layer height | 0.2 mm |
| Walls | 4 (hubs: 5) |
| Infill | 30-40 % (hubs: 100 %) |
| Supports | None |
| Orientation | As the STL files are saved; they already sit flat on the bed |

About 200 g of filament and 12-15 hours in total. The base top bridges a 45 mm gap;
if your printer sags there, turn on supports for that part only.

## Parts to buy

Prices checked 23 Nov 2026; they change, so check before ordering.

| # | Part | Link | Price |
|---|---|---|---|
| 1 | NEMA 17 stepper, 42 Ncm, 42×42×38 mm, **3-pack** (1 spare) | [StepperOnline](https://www.omc-stepperonline.com/3-pcs-e-series-nema-17-bipolar-42ncm-59-49oz-in-1-5a-42x42x38mm-4-wires-w-1m-cable-connector-3-17he15-1504s) | $13.03 |
| 2 | A4988 stepper drivers with heatsinks, 5-pack | [StepperOnline](https://www.omc-stepperonline.com/a4988-stepper-motor-driver-module-with-heat-sink-for-3d-printer-reprap-pack-of-5-pcs.html) | $4.59 |
| 3 | 200 mW 650 nm laser, 33×33×50 mm, 12 V, TTL input | [eBay](https://www.ebay.com/itm/364050624916) (pick 200mW, Dot) | $24.90 + $14 shipping |
| 4 | Laser goggles, OD4+ at 650 nm (**one per person in the room**) | [Lilly Electronics](https://www.lillyelectronicsllc.com/red-650nm-660nm-laser-protection-goggles-safety-glasses) | $16.99 |
| 5 | 12 V 3 A power supply, 5.5×2.1 mm plug | [Pololu](https://www.pololu.com/product/1774) | $14.95 |
| 6 | DC plug to breadboard adapter | [ProtoSupplies](https://protosupplies.com/product/dc-power-adapter-module/) | $0.75 |
| 7 | 100 µF 25 V capacitors, 10-pack | [ProtoSupplies](https://protosupplies.com/product/capacitor-electrolytic-100uf-25v/) | $1.75 |
| 8 | Buzzer module with driver | [ProtoSupplies](https://protosupplies.com/product/buzzer-alarm-with-driver-module/) | $0.95 |
| 9 | Key switch, 2-position (laser power) | [Walmart, 12 mm key switch 2-pack](https://www.walmart.com/c/kp/keyed-switch) | $8.99 |
| 10 | 608ZZ bearings, 10-pack (need 1) | [3DJake](https://www.3djake.com/e3d/ball-bearing) | $5.77 |
| 11 | M3 socket screws + nuts kit | [Home Depot, 550 pcs](https://www.homedepot.com/p/337777102) | $17.73 |
| 12 | M8×20 hex bolt (1), 10 kΩ resistor (1), 4 wood screws | hardware store / ProtoSupplies | ~$1 |

From the earlier list you still need: Arduino Nano R4 ($9.97), breadboard, jumper
wires and the USB webcam. A sheet of plywood (~30 × 30 cm) to screw everything to.

**Total: about $150** plus shipping, filament and tax.

Notes:

- The laser listing doesn't say what its TTL input does when nothing is connected. Some
  modules turn **on** when it floats. The 10 kΩ resistor below holds it off; run the
  unplug test in Laser safety below before every session.
- If your webcam has a tripod thread underneath, a 1/4"-20 screw through the platform
  holds it. Otherwise use strong double-sided tape plus a zip tie through the slots.

## Screws

| Where | What | How many |
|---|---|---|
| Pan motor to base | M3×10 | 4 |
| Tilt motor to yoke | M3×10 | 4 |
| Hubs to yoke / head | M3×10 + nut | 6 + 6 |
| Laser holder to head | M3×8 + nut | 4 + 4 |
| Hub set screws | M3×8 + nut | 2 + 2 |
| Laser clamp | M3×10 (cuts its own thread) | 4 |
| Left axle | M8×20 (cuts its own thread in the arm) | 1 |

## Assembly

![Exploded view](../cad/renders/exploded.png)

1. **Nuts in first.** Press M3 nuts into the hex pockets: 3 on top of the yoke plate,
   3 inside the head's right wall, 4 on top of the camera platform, 1 in each hub's slot.
   If one won't go in, pull it in by tightening a screw from the other side.
2. **Bearing.** Press the 608 bearing into the pocket on the outside of the head's left
   wall until it sits flat.
3. **Pan motor.** Push the motor up into the base from below, shaft up, cable toward the
   window. Four M3×10 from the top.
4. **Base to board.** Four wood screws through the corners.
5. **Pan hub to yoke.** Hub under the yoke plate, boss pointing down, lined up with the
   three nuts. Three M3×10 from below.
6. **Yoke onto the pan motor.** Lower the hub over the shaft until it is about 3 mm above
   the base. Turn the shaft flat toward the set screw and tighten it.
7. **Laser holder and laser.** Holder under the platform, four M3×8 from below. Slide the
   laser in with its window at the front (the side without the back lip). Two M3×10
   from below and two from the side push it square against the top and the far wall.
8. **Tilt hub to head.** Hub on the outside of the head's right wall, boss pointing out.
   Three M3×10.
9. **Head into the yoke.** Set the head level between the arms. Screw the M8 bolt from
   outside through the left arm (it cuts its own thread) into the bearing. Then push the
   tilt motor's shaft through the right arm into the hub, and screw the motor on with four
   M3×10. Tilt the head so the hub's set screw faces up, line the shaft flat up with it,
   and tighten.
10. **Webcam.** Sit it on the platform against the back lip, lens forward, cable down
    through the notch at the back.

![Moving](../cad/renders/assembly_moving.png)

## Wiring

| From | To |
|---|---|
| Pan A4988 STEP / DIR | Nano **D2** / **D3** |
| Tilt A4988 STEP / DIR | Nano **D4** / **D5** |
| Both A4988 EN | Nano **D8** (LOW = motors on) |
| Both A4988 MS1, MS2, MS3 | 5 V (1/16 microstepping) |
| Each A4988 RESET | its own SLEEP pin (jumper) |
| Each A4988 VDD / GND | Nano 5 V / GND |
| Each A4988 VMOT / GND | 12 V / GND, with a **100 µF capacitor** right at the pins (stripe to GND) |
| Motor wires | 1A 1B 2A 2B (swap one pair if a motor turns the wrong way) |
| Laser + (red) | 12 V **through the key switch** |
| Laser − | GND |
| Laser TTL | Nano **D7**, plus 10 kΩ from TTL to GND |
| Buzzer VCC / GND / I/O | 5 V / GND / Nano **D6** |
| All grounds | joined: Nano, 12 V supply, drivers, laser |

The Nano still runs from your Mac's USB. 12 V never goes to the Nano.

**Set the motor current before connecting motors.** With 12 V on and motors unplugged,
measure between the small trimmer screw and GND on each driver and turn it to
**0.8 V** (about 1 A on boards whose resistors are marked R100). Never plug or unplug a
motor while the 12 V is on.

**The firmware needs changing for steppers.** The current `turret_firmware.ino`
drives servos. A stepper version (same `pan,tilt,laser` commands from Python, so the
vision code doesn't change) is the next step.

## Laser safety at 200 mW

The final build's 250 mW laser is covered in [Safety](04-safety.md); the same rules apply here.

- **Goggles on everyone in the room** whenever the key is turned on. OD4+ at 650 nm,
  checked on the label.
- **Key switch off** unless you are testing. Take the key out when you leave.
- **Something matte and dark behind the balloon** (cardboard). The beam keeps going after
  the pop. No windows, mirrors or shiny objects in the area the turret can point at.
- **Nobody holds the balloon.** Hang it from a string. The person warning is a backup, not
  a guarantee.
- **The laser must be off when the Nano resets or the USB unplugs.** Check this before
  every session: key on, unplug the USB, the laser must stay dark.

## Do I need an NVIDIA graphics card?

Not for this project. Your detection code runs on the Mac. An NVIDIA card only matters
for the seller's code or for training the YOLO model quickly; to check a Linux PC, run
`lspci | grep -i nvidia` (no output = no NVIDIA card).
