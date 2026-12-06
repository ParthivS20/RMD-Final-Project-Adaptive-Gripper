#include <Servo.h>
#include <math.h>
#include <stdlib.h>
#include <string.h>

// Classic Uno/Nano, same signal pin as the earlier 4-bar tracker.
const int SERVO_PIN = 9;
Servo servo;
float minimum = 10, maximum = 170;
bool configured = false;
char line[48];
byte used = 0;
bool overflow = false;

void command(char *s) {
  if (!strcmp(s, "HELLO")) { Serial.println(F("RMD_SERVO_V1")); return; }
  if (!strncmp(s, "RANGE ", 6)) {
    char *end, *last;
    float lo = strtod(s + 6, &end);
    if (end == s + 6 || *end != ' ') return;
    float hi = strtod(end + 1, &last);
    if (last == end + 1 || *last || !isfinite(lo) || !isfinite(hi)) return;
    if (lo < 0 || hi > 180 || lo >= hi) return;
    minimum = lo; maximum = hi; configured = true;
    Serial.println(F("OK"));
  } else if (!strncmp(s, "P ", 2) && configured) {
    char *end;
    float percent = strtod(s + 2, &end);
    if (end == s + 2 || *end || !isfinite(percent) || percent < 0 || percent > 100) return;
    servo.write((int)round(minimum + percent * (maximum - minimum) / 100));
  }
}
void setup() {
  Serial.begin(115200);
  // Match previous tracker: attaching the servo moves it to 90 degrees.
  servo.attach(SERVO_PIN);
  servo.write(90);
}
void loop() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n') {
      if (!overflow) { line[used] = 0; command(line); }
      used = 0; overflow = false;
    } else if (c != '\r') {
      if (used < sizeof(line) - 1 && !overflow) line[used++] = c;
      else overflow = true;
    }
  }
}
