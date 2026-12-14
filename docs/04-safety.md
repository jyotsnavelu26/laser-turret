# 4. Safety

The laser is **250 mW at 650 nm: Class 3B**. A direct hit or a mirror-like reflection can
damage an eye faster than you can blink.

- **Everyone in the room wears OD4+ 650 nm goggles** whenever the laser has power.
- **Key switch OFF** while wiring, assembling, testing directions or adjusting anything.
  Turn it on only to fire; take the key out afterwards.
- **Matte, non-flammable backstop** behind the balloon (cardboard, painted wall). No windows,
  mirrors, glossy surfaces or people in the beam's direction. A glossy balloon can reflect.
- **Nobody holds the balloon.** Tie it to a weight or a stand.
- Person detection is a **backup, not a guarantee**. It catches full bodies, faces
  (front and side), upper bodies, and a hand on or next to the balloon. It can miss, for
  example, just an arm or legs at the edge of the frame, people in poor light, or very
  close-ups. Test only in a room where nobody can walk into the beam.
- **"HUMAN TOO CLOSE"** means a hand or person is inside the keep-out zone around the
  balloon. The hand check looks for skin color, so it **cannot see a hand in front of a
  beige wall, wood or cardboard**, and gloves hide a hand completely. Use a white or
  gray background, and never rely on the warning: let go and step away before arming.
- **Dim light makes people harder to detect.** The balloon is still tracked, but below
  `TOO_DARK_V` the laser is blocked ("TOO DARK"). Don't lower that setting; add light.
- **Fix the base to the table** so the turret can't tip and aim somewhere else.
- The laser starts **disarmed**. Press `a` only when the area is clear, and
  press `q` to quit; quitting always turns the laser off.
- The firmware turns the laser off if the computer stops talking for 0.5 s, when the head
  is aimed more than 20° down, and after 10 s of firing in total
  (only a full 5 s off resets the count).
- Keep the countdown (`COUNTDOWN_S`) at 3 seconds or more, so there's time to react.
- Unplug the wall supply when you're done.
