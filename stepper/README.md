# Adaptive gripper hand tracker

Control a stepper-driven gripper with a webcam and an Arduino Uno or classic Nano. The Python program estimates how open your hand is and sends a percentage over USB serial. The Arduino converts it to a stepper position and drives an L298N module.

**Read [WIRING.md](WIRING.md) before connecting motor power.** The L298N does not regulate coil current; its 12 V supply and the software PWM setting alone do not make 12 V safe for this low-voltage motor.

## Files

- `hand_control.py`: webcam and hand tracking.
- `stepper_mapping.py`: travel setting, serial connection, and manual percentage test.
- `stepper_controller/stepper_controller.ino`: Arduino serial-controlled motor firmware.
- `stepper_test/stepper_test.ino`: standalone back-and-forth motor test, no Python or camera required.
- `hand_landmarker.task`: MediaPipe hand model used locally.

## Setup

1. Wire the system using [WIRING.md](WIRING.md), with power off. Set the mechanism at its intended 0° position. There is no homing switch or position feedback: every reset assumes the present position is zero. The motor can move slightly when energized, and opening a serial port may reset the Arduino.
2. Open `stepper_controller/stepper_controller.ino` in Arduino IDE, select the Uno or classic Nano and correct port, then upload. Close Serial Monitor.
3. Edit `MAX_DEGREES` in `stepper_mapping.py` to the safe motor travel; the default is 50°. The minimum is 0°. The controller currently uses 30% PWM at 1 kHz and `DIRECTION = 1`; these match the requested settings. PWM is not current regulation. To reverse motion, change `DIRECTION` to -1 and upload again.
4. In a terminal in this folder, install the dependencies in a virtual environment and run:

   ```sh
   python3 -m venv .venv
   source .venv/bin/activate  # macOS/Linux; Windows PowerShell: .venv\Scripts\Activate.ps1
   python -m pip install -r ../requirements.txt
   python hand_control.py
   ```

   Or use an existing compatible Python environment. The program was developed with Python 3.13, MediaPipe 0.10.35, and OpenCV 4.11 on macOS. Grant camera access to the terminal/editor when asked.
5. Face your palm toward the camera. Make a fist and press **C**, then open your hand fully and press **O**. Calibration resets each run. **Q** or Escape quits. The motor may move during calibration; keep the mechanism clear. When the hand is lost, the last target remains; the motor continues holding after the program exits until power is removed.

If automatic detection fails, use `python hand_control.py --port /dev/cu.usbmodemXXXX --camera 0`. Only the chosen camera is opened. The program uses AVFoundation on macOS and DirectShow on Windows, waits for three consecutive frames, and reopens the camera after repeated failures. On Windows, enable desktop app access under Settings → Privacy & security → Camera. Close other camera apps and, if needed, disable Continuity Camera on the iPhone.

## Testing

For the standalone test, upload `stepper_test/stepper_test.ino`: the motor moves approximately 50° in one direction and back repeatedly. Edit `ANGLE`, `MOVE_TIME`, and `PAUSE_TIME` at the top of the sketch to suit your mechanism. It uses the original 30% PWM test setting; check current as described in the wiring guide. Remove motor power to stop, and re-upload the controller sketch before using Python.

With the controller sketch uploaded, use `python stepper_mapping.py` to send manual percentages without the camera. Enter a value from 0 to 100 or `q` to quit. Start with small movements and the linkage disconnected. Only one program can use the serial port at a time.

The motor is controlled in half-steps (400 steps per revolution, 0.9° per step), so requested positions round to the nearest step: 50° becomes 50.4°. The Arduino uses a slow fixed step interval and accepts updated targets while moving. If it stalls or misses steps, its internal position will no longer match the actual shaft; switch off and reset the mechanism to zero.

## Serial protocol

At 115200 baud, the PC sends newline-terminated ASCII `HELLO`, waits for `RMD_STEPPER_V1`, sends `MAX 50.000` and waits for `OK`, then sends percentages such as `P 50.00`. The maximum is sent from Python; it is not stored across resets. No commands are sent when tracking is lost.
