// turret_firmware.ino - pan/tilt laser turret for Arduino Nano 33 BLE Sense Rev2
//
// Receives lines like "90,85,1\n" over USB serial (115200 baud):
//     pan angle, tilt angle, laser (0 or 1)
//
//   pan  : 0..180   90 = straight ahead, 180 = full LEFT, 0 = full RIGHT
//   tilt : 0..180   90 = level, 180 = straight UP, 0 = straight DOWN
//
// The same numbers always mean the same direction. If your build moves the
// wrong way, flip PAN_REVERSED / TILT_REVERSED below (see the guide, step
// "Check the directions"), not the Python code.
//
// Servos: two 180-degree MG90S. They get 500-2400 microsecond pulses, which
// is their full 180 degrees (the usual 1000-2000 only gives about 90).
//
// Wiring (see docs/images/breadboard-wiring.svg):
//   Pan servo signal  -> D9
//   Tilt servo signal -> D10
//   Laser switch board "In" (white wire) -> D7, with a 10k resistor from D7 to GND
//   Servos and laser are powered from the 5 V wall supply, never from the Nano.
//   That supply's GND must be connected to the Nano's GND.
//
// Safety limits built in here:
//   - laser off if no command arrives for 0.5 s
//   - laser off when tilted more than 20 degrees down (it would hit the
//     turret's own base or the table)
//   - laser forced off after 10 s on in total, then kept off for 5 s. Short
//     breaks don't restart the 10 s; only a full 5 s off does (the laser is
//     rated 60 s on / 5 s off, and a balloon should pop in a few seconds)
// Never aim a laser at eyes. Everyone in the room wears OD4+ 650 nm goggles.

#include <Servo.h>

const int PAN_PIN   = 9;
const int TILT_PIN  = 10;
const int LASER_PIN = 7;

// ---- set these once, after assembly ----------------------------------------
const bool PAN_REVERSED  = false;  // true if "120,90,0" turns the head RIGHT
const bool TILT_REVERSED = false;  // true if "90,120,0" tips the head DOWN
const int  PAN_TRIM  = 0;          // degrees: makes 90 point exactly straight ahead
const int  TILT_TRIM = 0;          // degrees: makes 90 exactly level
const int  SERVO_MIN_US = 500;     // pulse for 0 degrees
const int  SERVO_MAX_US = 2400;    // pulse for 180 degrees
                                   // (if a servo buzzes at an end, move these 50 inward)

const int NO_FIRE_BELOW = 70;      // tilt below this = aimed more than 20 degrees down

// If no valid command arrives within this time, the laser shuts off.
const unsigned long TIMEOUT_MS = 500;
// Most firing time allowed between full rests, and how long a full rest is.
const unsigned long MAX_ON_MS = 10000;
const unsigned long COOLDOWN_MS = 5000;

Servo panServo;
Servo tiltServo;

char buf[32];
uint8_t len = 0;
unsigned long lastCmd = 0;
bool laserOn = false;
unsigned long laserOnSince = 0;
unsigned long laserOffSince = 0;
unsigned long firedMs = 0;         // firing time since the last full rest (finished bursts)
int tiltNow = 90;

// Angle 0..180 (in the direction convention above) -> servo pulse
void moveServo(Servo &s, int angle, bool reversed, int trim) {
  angle = constrain(angle, 0, 180);
  int a = reversed ? 180 - angle : angle;
  a = constrain(a + trim, 0, 180);
  s.writeMicroseconds(map(a, 0, 180, SERVO_MIN_US, SERVO_MAX_US));
}

// Firing time since the last full rest, counting the burst going on now.
unsigned long firedSoFar(unsigned long now) {
  return firedMs + (laserOn ? now - laserOnSince : 0);
}

void setLaser(bool want) {
  unsigned long now = millis();
  if (want && !laserOn && now - laserOffSince >= COOLDOWN_MS) firedMs = 0;   // fully rested
  if (want && firedSoFar(now) >= MAX_ON_MS) want = false;      // needs a full rest first
  if (want && tiltNow < NO_FIRE_BELOW) want = false;           // aimed into the turret/table
  if (want && !laserOn) laserOnSince = now;
  if (!want && laserOn) {
    firedMs = firedSoFar(now);
    laserOffSince = now;
  }
  laserOn = want;
  digitalWrite(LASER_PIN, laserOn ? HIGH : LOW);
}

void handleLine(const char *s) {
  int p, t, l;
  if (sscanf(s, "%d,%d,%d", &p, &t, &l) == 3) {
    p = constrain(p, 0, 180);
    t = constrain(t, 0, 180);
    tiltNow = t;
    moveServo(panServo, p, PAN_REVERSED, PAN_TRIM);
    moveServo(tiltServo, t, TILT_REVERSED, TILT_TRIM);
    setLaser(l != 0);
    lastCmd = millis();
  }
}

void setup() {
  pinMode(LASER_PIN, OUTPUT);
  digitalWrite(LASER_PIN, LOW);   // laser off at boot

  Serial.begin(115200);

  panServo.attach(PAN_PIN, SERVO_MIN_US, SERVO_MAX_US);
  tiltServo.attach(TILT_PIN, SERVO_MIN_US, SERVO_MAX_US);
  moveServo(panServo, 90, PAN_REVERSED, PAN_TRIM);     // straight ahead, level:
  moveServo(tiltServo, 90, TILT_REVERSED, TILT_TRIM);  // the position to fit the horns in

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
    setLaser(false);
  }
  // Failsafe: no more than MAX_ON_MS of firing without a full rest
  if (laserOn && firedSoFar(millis()) >= MAX_ON_MS) {
    setLaser(false);
  }
}
