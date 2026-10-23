# 4. Safety

- Use a **low-power laser module, under 5 mW** (Class 2 / 3R). Never anything stronger.
- **Never point it at eyes**, people, pets, windows, mirrors or shiny surfaces.
  Reflections off a glossy balloon can bounce.
- Person detection is a **backup, not a guarantee**. It catches full bodies, faces
  (front and side), upper bodies, and a hand on the balloon. It can miss, for example,
  just an arm or legs at the edge of the frame, people in poor light, or very
  close-ups. Test only in a room where nobody can walk into the beam.
- The laser starts **disarmed**. Press `a` only when the area is clear, and
  press `q` to quit; quitting always turns the laser off.
- The firmware turns the laser off if the computer stops talking for 0.5 s.
- Keep the countdown (`COUNTDOWN_S`) at 3 seconds or more, so there's time to react.
