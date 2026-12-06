#include <math.h>
#include <stdlib.h>
#include <string.h>

// Same pins, sequence and Timer1 PWM as your working Uno/Nano program.
const int pins[] = {8, 5, 6, 11};
const int ENA = 9, ENB = 10;
const float PWM_PERCENT = 30.0;
const long PWM_FREQ = 1000;
const int STEPS_PER_REV = 400;
const unsigned long STEP_INTERVAL_US = 10000;
const int DIRECTION = 1; // Flip to -1 to reverse travel.
const int sequence[8][4] = {
  {1,0,0,0}, {1,0,1,0}, {0,0,1,0}, {0,1,1,0},
  {0,1,0,0}, {0,1,0,1}, {0,0,0,1}, {1,0,0,1}
};
long position = 0, target = 0;
int phase = 0;
float maxDegrees = 170;
bool configured = false;
unsigned long lastStep = 0;
char line[40];
byte used = 0;
bool overflow = false;

void applyPhase() {
  for (int i = 0; i < 4; i++) digitalWrite(pins[i], sequence[phase][i]);
}
void setupPWM() {
  pinMode(ENA, OUTPUT); pinMode(ENB, OUTPUT);
  TCCR1A = 0; TCCR1B = 0; TCNT1 = 0;
  ICR1 = F_CPU / PWM_FREQ - 1;
  OCR1A = (ICR1 + 1) * PWM_PERCENT / 100.0;
  OCR1B = OCR1A;
  TCCR1A = _BV(COM1A1) | _BV(COM1B1) | _BV(WGM11);
  TCCR1B = _BV(WGM13) | _BV(WGM12) | _BV(CS10);
}
void command(char *s) {
  if (!strcmp(s, "HELLO")) { Serial.println(F("RMD_STEPPER_V1")); return; }
  bool isMax = strncmp(s, "MAX ", 4) == 0;
  if (!isMax && strncmp(s, "P ", 2) != 0) return;
  char *start = s + (isMax ? 4 : 2), *end;
  float value = strtod(start, &end);
  if (end == start || *end != '\0' || !isfinite(value)) return;
  if (isMax && value > 0 && value <= 360) {
    maxDegrees = value; configured = true;
    long limit = lround(maxDegrees * STEPS_PER_REV / 360.0);
    if (target > limit) target = limit;
    Serial.println(F("OK"));
  } else if (!isMax && configured && value >= 0 && value <= 100) {
    target = lround(value * maxDegrees * STEPS_PER_REV / 36000.0);
  }
}
void setup() {
  for (int i = 0; i < 4; i++) pinMode(pins[i], OUTPUT);
  applyPhase();
  setupPWM();
  Serial.begin(115200);
}
void loop() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n') {
      if (!overflow) { line[used] = 0; command(line); }
      used = 0; overflow = false;
    } else if (c != '\r') {
      if (used < sizeof(line)-1 && !overflow) line[used++] = c;
      else overflow = true;
    }
  }
  unsigned long now = micros();
  if (position != target && now - lastStep >= STEP_INTERVAL_US) {
    lastStep = now;
    int direction = target > position ? 1 : -1;
    position += direction;
    phase = (phase + direction * DIRECTION + 8) % 8;
    applyPhase();
  }
}
