// Stand-in for the Arduino board, so test_firmware.cpp can run the real firmware
// on a computer. Time only moves when the test moves it.
#pragma once
#include <cstdint>
#include <cstdio>
#include <string>

enum { LOW = 0, HIGH = 1, OUTPUT = 1 };

inline unsigned long fakeMillis = 0;
inline int pinState[32] = {};

inline unsigned long millis() { return fakeMillis; }
inline void pinMode(int, int) {}
inline void digitalWrite(int pin, int value) { pinState[pin] = value; }
inline int constrain(int x, int lo, int hi) { return x < lo ? lo : x > hi ? hi : x; }
inline long map(long x, long a, long b, long c, long d) { return (x - a) * (d - c) / (b - a) + c; }

struct FakeSerial {
  std::string in;
  void begin(long) {}
  int available() { return (int)in.size(); }
  int read() { char c = in[0]; in.erase(0, 1); return c; }
};
inline FakeSerial Serial;

struct Servo {
  void attach(int, int, int) {}
  void writeMicroseconds(int) {}
};
