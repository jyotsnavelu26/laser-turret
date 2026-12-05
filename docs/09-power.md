> **Older design, not used.** The final build (webcam on the turret, two 180° MG90S servos,
> 5 V 4 A supply) is in [Hardware build](07-hardware-build.md).

# 9. Power map (servo turret, Nano 33 BLE Sense Rev2)

How power reaches every part when the turret uses two hobby servos and a
Nano 33 BLE Sense Rev2. (The stepper version in [Stepper turret](08-stepper-turret.md)
needs A4988 drivers instead and is wired differently.)

![Power map](images/power-map.svg)

## Where each voltage comes from

| Source | Voltage | Powers |
|---|---|---|
| Wall adapter | 12 V, 3 A | the laser (through the key switch and switch board), and the 5 V converter |
| 5 V converter (buck, 5 A) | 5.0 V, set with a multimeter | both servos' red wires, nothing else |
| Mac's USB cable | 5 V into the Nano | the Nano only (also carries the vision code's commands) |
| Nano's 3V3 pin | 3.3 V | the buzzer module only |

Every ground is joined: wall adapter −, converter OUT−, Nano GND, servos' brown
wires, switch board DC−, buzzer GND.

## Signal wires (carry no power)

| Nano pin | Goes to |
|---|---|
| D9 | pan servo signal (orange/yellow/white wire) |
| D10 | tilt servo signal |
| D7 | switch board signal (laser on/off), plus 10 kΩ from D7 to ground |
| D6 | buzzer I/O |

The servo pins match the existing `turret_firmware.ino`.

## Breadboard rails

| Rail | Carries |
|---|---|
| Top red | 12 V |
| Top blue | ground |
| Bottom blue | ground, joined to the top ground rail with a jumper |
| Bottom red | 5 V for the servos (label it with tape) |

Put a large capacitor (470–1000 µF, rated 10 V or more) across the 5 V servo rail and
ground, stripe to ground. It stops the servos jittering and the voltage dipping when
they start moving.

## Extra parts for the servo version

| Part | Why |
|---|---|
| 5 A adjustable buck converter (XL4015 type) | makes 5 V for the servos from the 12 V adapter |
| 470–1000 µF capacitor, 10 V or more | smooths the servo supply |

The A4988 drivers and their 100 µF capacitors are no longer needed.

## How much power

| Part | Current |
|---|---|
| Two servos, moving | up to about 2 A at 5 V; more if a servo is blocked |
| Laser | about 0.3 A at 12 V |
| Nano, buzzer | from the Mac's USB |

The 3 A adapter covers normal use. If the servos are large (MG996R size) and the
turret stutters or the laser flickers when both move at once, use a 12 V 5 A adapter.

## Order of plugging in

1. Before the first use: power the converter from 12 V with **nothing** on its output,
   and turn its screw until a multimeter reads 5.0 V. It can output up to 36 V.
2. USB from the Mac to the Nano.
3. Key switch **off**, then plug in the 12 V adapter.
4. Goggles on, then key switch on only when testing the laser.

Unplug in reverse: key off, 12 V out, then USB.
