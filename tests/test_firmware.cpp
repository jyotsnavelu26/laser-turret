// Checks the firmware's laser safety limits on a computer, no Arduino needed.
//
// Run from the project folder:
//     c++ -std=c++17 -Itests/arduino_stub tests/test_firmware.cpp -o /tmp/test_firmware && /tmp/test_firmware

#include "../firmware/turret_firmware/turret_firmware.ino"

int failures = 0;

void check(const char *name, bool ok) {
  printf("%s  %s\n", ok ? "PASS" : "FAIL", name);
  if (!ok) failures++;
}

bool laser() { return pinState[LASER_PIN] == HIGH; }

// Run for `ms`, sending the same command every 50 ms (cmd = nullptr: send nothing).
// Returns how many milliseconds the laser was on.
unsigned long run(const char *cmd, unsigned long ms) {
  unsigned long on = 0;
  for (unsigned long i = 0; i < ms; i++) {
    if (cmd && i % 50 == 0) Serial.in += cmd;
    loop();
    if (laser()) on++;
    fakeMillis++;
  }
  return on;
}

const char *FIRE = "90,90,1\n";
const char *HOLD = "90,90,0\n";

int main() {
  setup();
  loop();
  check("laser starts off", !laser());

  unsigned long on = run(FIRE, 14000);
  check("steady firing stops after 10 s", on >= 9900 && on <= 10100 && !laser());
  run(FIRE, 2000);
  check("fires again after the 5 s rest", laser());
  run(HOLD, 6000);

  on = 0;                                   // balloon drifts off-centre for a moment, again and again
  for (int i = 0; i < 14; i++) on += run(FIRE, 900) + run(HOLD, 100);
  check("short breaks don't restart the 10 s limit", on <= 10100);
  run(HOLD, 6000);

  on = run(FIRE, 6000) + run(HOLD, 4000) + run(FIRE, 6000);
  check("a 4 s break is not a full rest", on <= 10100);
  run(HOLD, 6000);

  on = run(FIRE, 6000) + run(HOLD, 5100) + run(FIRE, 6000);
  check("a 5 s break is a full rest", on >= 11900);
  run(HOLD, 6000);

  run(FIRE, 1000);
  bool wasOn = laser();
  run(nullptr, 600);
  check("laser off after 0.5 s without commands", wasOn && !laser());
  run(HOLD, 6000);

  check("no firing more than 20 degrees down", run("90,69,1\n", 1000) == 0);
  check("fires at exactly 20 degrees down", run("90,70,1\n", 1000) > 0);

  printf("\n%s\n", failures ? "SOME CHECKS FAILED" : "ALL PASSED");
  return failures ? 1 : 0;
}
