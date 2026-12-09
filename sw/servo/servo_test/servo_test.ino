#include <Servo.h>

// Disconnect the linkage and verify these limits for your servo and mechanism.
const int SERVO_PIN = 9;
const int MIN_ANGLE = 10;
const int MAX_ANGLE = 170;
const unsigned long STEP_DELAY_MS = 20;
const unsigned long PAUSE_MS = 500;
Servo servo;

void setup() {
  servo.write(MIN_ANGLE); // Set the initial command before enabling pulses.
  servo.attach(SERVO_PIN);
  delay(1000);
}

void loop() {
  for (int angle = MIN_ANGLE; angle <= MAX_ANGLE; ++angle) {
    servo.write(angle);
    delay(STEP_DELAY_MS);
  }
  delay(PAUSE_MS);
  for (int angle = MAX_ANGLE; angle >= MIN_ANGLE; --angle) {
    servo.write(angle);
    delay(STEP_DELAY_MS);
  }
  delay(PAUSE_MS);
}
