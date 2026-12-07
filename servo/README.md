# Servo hand tracker

Uses the same hand-openness camera tracking as the stepper version, adapted for the positional hobby servo used in the earlier 4-bar tracker. Arduino Uno/classic Nano signal pin **D9** connects directly to the servo signal wire. The L298N is not used.

## Wiring and setup

1. Disconnect power. Connect the servo signal to Arduino D9. Connect servo power and ground to a separate, regulated supply matching your servo's voltage and current specifications; connect its ground to Arduino GND. Power the Arduino from USB. Check the servo label or datasheet for wire colors and voltage; do not connect a 12 V motor supply to the servo or Arduino 5 V. Avoid powering a loaded servo from the Arduino's 5 V pin.
2. Keep the linkage clear and disconnected for the first test. Upload `servo_controller/servo_controller.ino` with Arduino IDE. Like the previous tracker, the servo is commanded to **90° immediately on reset** and may move when USB opens.
3. Set `MIN_DEGREES` and `MAX_DEGREES` in `servo_mapping.py` for safe linkage travel. Defaults are 10° and 170°; 0% maps to the minimum and 100% to the maximum. Verify the range before connecting the linkage. Swap the physical direction or change the mapping if needed.
4. From the repository root, create an environment and install dependencies, then run the servo program:

   ```sh
   python3 -m venv .venv
   source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   cd servo
   python hand_control.py
   ```

The camera and Arduino are detected automatically; use `--camera 1` or `--port COM3` (Windows example) if needed. Close Arduino Serial Monitor before starting. Make a fist and press **C**, then open your hand and press **O**. Press **Q** or Escape to quit. The servo remains at its last commanded position when the hand is lost or the program exits; disconnect servo power when finished.

For a camera-free manual test, run `python servo_mapping.py` and enter a percentage, or `q` to quit. The program uses a handshake distinct from the stepper firmware. Python sends `RANGE` then `P` percentage commands at 115200 baud; no movement occurs until a valid range and percentage are received, except the 90° startup command.

## Standalone Arduino test

Upload `servo_test/servo_test.ino` to sweep the servo back and forth without Python or a camera. The servo moves to `MIN_ANGLE` as soon as it is powered and the sketch starts, then sweeps to `MAX_ANGLE` and back. Disconnect the linkage and keep clear during the first test. Edit `MIN_ANGLE`, `MAX_ANGLE`, `STEP_DELAY_MS`, and `PAUSE_MS` at the top of the sketch to suit your servo and mechanism. Remove servo power to stop; re-upload `servo_controller/servo_controller.ino` to use hand tracking again. Install the Arduino **Servo** library through Library Manager if needed.
