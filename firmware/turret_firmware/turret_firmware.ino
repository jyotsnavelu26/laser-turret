// turret_firmware.ino - pan/tilt turret for Arduino Nano R4
//
// Receives lines like "90,85,1\n" over USB serial (115200 baud):
//     pan angle, tilt angle, laser (0 or 1)
//
// Wiring:
//   Pan servo signal  -> D9
//   Tilt servo signal -> D10
//   Laser module      -> D7  (see note below)
//   Servos need their OWN 5V supply (not the Nano's 5V pin).
//   Connect that supply's GND to the Nano's GND.
//
// Laser note: use a low-power (under 5 mW) module, and drive it through a
// transistor or a module with its own driver rather than straight off the pin.
// Never aim a laser at eyes.

#include <Servo.h>

const int PAN_PIN   = 9;
const int TILT_PIN  = 10;
const int LASER_PIN = 7;

const int PAN_MIN  = 20, PAN_MAX  = 160;
const int TILT_MIN = 50, TILT_MAX = 130;

// If no valid command arrives within this time, the laser shuts off.
const unsigned long TIMEOUT_MS = 500;

Servo panServo;
Servo tiltServo;

char buf[32];
uint8_t len = 0;
unsigned long lastCmd = 0;

void handleLine(const char *s) {
  int p, t, l;
  if (sscanf(s, "%d,%d,%d", &p, &t, &l) == 3) {
    p = constrain(p, PAN_MIN, PAN_MAX);
    t = constrain(t, TILT_MIN, TILT_MAX);
    panServo.write(p);
    tiltServo.write(t);
    digitalWrite(LASER_PIN, l ? HIGH : LOW);
    lastCmd = millis();
  }
}

void setup() {
  pinMode(LASER_PIN, OUTPUT);
  digitalWrite(LASER_PIN, LOW);   // laser off at boot

  Serial.begin(115200);

  panServo.attach(PAN_PIN);
  tiltServo.attach(TILT_PIN);
  panServo.write(90);
  tiltServo.write(90);

  lastCmd = millis();
}

void loop() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n') {
      buf[len] = '\0';
      handleLine(buf);
      len = 0;
    } else if (c != '\r') {
      if (len < sizeof(buf) - 1) {
        buf[len++] = c;
      } else {
        len = 0;  // line too long, discard
      }
    }
  }

  // Failsafe: laser off if the computer stops talking
  if (millis() - lastCmd > TIMEOUT_MS) {
    digitalWrite(LASER_PIN, LOW);
  }
}
