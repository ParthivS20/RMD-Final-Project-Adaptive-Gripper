// Standalone back-and-forth motor test. Upload to an Arduino Uno/Nano.
// Use the same L298N connections as stepper_controller.
#include <math.h>
const int pins[] = {8, 5, 6, 11};
const int ENA = 9, ENB = 10;
const float ANGLE = 50.0;
const unsigned long MOVE_TIME = 1000; // ms each way
const unsigned long PAUSE_TIME = 500; // ms
const float PWM_PERCENT = 30.0;      // matches the original working test
const long PWM_FREQ = 1000;
const int STEPS_PER_REV = 400;
const int sequence[8][4] = {
  {1,0,0,0}, {1,0,1,0}, {0,0,1,0}, {0,1,1,0},
  {0,1,0,0}, {0,1,0,1}, {0,0,0,1}, {1,0,0,1}
};
int phase = 0;
void applyPhase() {
  for (int i = 0; i < 4; ++i) digitalWrite(pins[i], sequence[phase][i]);
}
void moveMotor(float degrees) {
  int steps = round(fabs(degrees) * STEPS_PER_REV / 360.0);
  if (!steps) return;
  int direction = degrees > 0 ? 1 : -1;
  unsigned long start = micros();
  for (int i = 1; i <= steps; ++i) {
    float progress = float(i) / steps;
    float t = acos(1.0 - 2.0 * progress) / PI;
    unsigned long target = t * MOVE_TIME * 1000.0;
    while (micros() - start < target) {}
    phase = (phase + direction + 8) % 8;
    applyPhase();
  }
}
void setup() {
  for (int i = 0; i < 4; ++i) pinMode(pins[i], OUTPUT);
  pinMode(ENA, OUTPUT); pinMode(ENB, OUTPUT);
  applyPhase();
  TCCR1A = 0; TCCR1B = 0; TCNT1 = 0;
  ICR1 = F_CPU / PWM_FREQ - 1;
  OCR1A = (ICR1 + 1) * PWM_PERCENT / 100.0;
  OCR1B = OCR1A;
  TCCR1A = _BV(COM1A1) | _BV(COM1B1) | _BV(WGM11);
  TCCR1B = _BV(WGM13) | _BV(WGM12) | _BV(CS10);
  delay(500);
}
void loop() {
  moveMotor(ANGLE);
  delay(PAUSE_TIME);
  moveMotor(-ANGLE);
  delay(PAUSE_TIME);
}
