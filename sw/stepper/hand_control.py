"""Track hand openness and send percentages to the Arduino."""
import argparse
import math
import sys
import time
from pathlib import Path

import cv2
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision
from stepper_mapping import connect, send_percent


def openness(points, width, height):
    def dist(a, b):
        return math.hypot((points[a].x - points[b].x) * width,
                          (points[a].y - points[b].y) * height)
    palm = dist(5, 17)
    if palm < 1:
        return None
    return sum(dist(tip, 0) / palm for tip in (8, 12, 16, 20)) / 4


def open_camera(index):
    # Match the earlier tracker: never probe other indexes (Continuity Camera).
    print(f"Requested camera index: {index}", flush=True)
    backend = (cv2.CAP_AVFOUNDATION if sys.platform == "darwin"
               else cv2.CAP_DSHOW if sys.platform == "win32" else cv2.CAP_ANY)
    cap = cv2.VideoCapture(index, backend)
    print(f"isOpened(): {cap.isOpened()}", flush=True)
    hint = ("Check camera permission for this terminal and close other camera apps. "
            + ("On iPhone, consider disabling Continuity Camera under Settings > General > AirPlay & Continuity."
               if sys.platform == "darwin" else "On Windows, enable desktop app camera access in Settings > Privacy & security > Camera."
               if sys.platform == "win32" else ""))
    if not cap.isOpened():
        cap.release()
        raise RuntimeError(f"Camera index {index} failed to open. " + hint)
    print(f"Backend: {cap.getBackendName()}", flush=True)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    deadline = time.monotonic() + 4.0
    consecutive = 0
    while time.monotonic() < deadline:
        ok, frame = cap.read()
        if ok and frame is not None and frame.size:
            consecutive += 1
            if consecutive >= 3:
                print(f"Camera ready: {frame.shape[1]}x{frame.shape[0]}", flush=True)
                return cap, frame
        else:
            consecutive = 0
        time.sleep(0.04)
    cap.release()
    raise RuntimeError(f"Camera index {index} opened but produced no stable frames within 4 seconds. " + hint)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", help="serial device if auto-detection fails")
    parser.add_argument("--camera", "--camera-index", type=int, default=0)
    args = parser.parse_args()
    cap = ser = None
    try:
        cap, frame = open_camera(args.camera)
        ser = connect(args.port)
        closed, opened = 1.15, 2.35
        smooth = last_value = None
        last_send = 0.0
        failures = 0
        print("Show palm to camera. C = calibrate fist, O = calibrate open hand, Q = quit.")
        model = Path(__file__).resolve().parent.parent / "hand_landmarker.task"
        options = mp_vision.HandLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=str(model), delegate=mp_python.BaseOptions.Delegate.CPU),
            running_mode=mp_vision.RunningMode.VIDEO, num_hands=1,
            min_hand_detection_confidence=0.7, min_tracking_confidence=0.6)
        timestamp = 0
        with mp_vision.HandLandmarker.create_from_options(options) as hands:
            while True:
                if frame is None:
                    ok, frame = cap.read()
                    if not ok or frame is None or not frame.size:
                        frame = None
                        failures += 1
                        if failures >= 20:
                            print("Camera interrupted; reopening...")
                            cap.release()
                            cap, frame = open_camera(args.camera)
                            failures = 0
                        else:
                            time.sleep(0.05)
                        continue
                failures = 0
                frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                timestamp = max(timestamp + 1, int(time.monotonic() * 1000))
                result = hands.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), timestamp)
                metric = None
                label = "No hand: holding last target"
                if result.hand_landmarks:
                    hand = result.hand_landmarks[0]
                    metric = openness(hand, frame.shape[1], frame.shape[0])
                    pts = [(int(p.x * frame.shape[1]), int(p.y * frame.shape[0])) for p in hand]
                    for edge in mp_vision.HandLandmarksConnections.HAND_CONNECTIONS:
                        cv2.line(frame, pts[edge.start], pts[edge.end], (255, 200, 120), 2)
                    for point in pts:
                        cv2.circle(frame, point, 3, (255, 200, 120), -1)
                    if metric is not None and opened > closed + 0.1:
                        raw = max(0.0, min(100.0, (metric - closed) * 100 / (opened - closed)))
                        smooth = raw if smooth is None else 0.25 * raw + 0.75 * smooth
                        now = time.monotonic()
                        if now - last_send >= 0.1 and (last_value is None or abs(smooth - last_value) >= 1):
                            send_percent(ser, smooth)
                            last_value, last_send = smooth, now
                        label = f"Open: {smooth:.0f}% | C: fist  O: open  Q: quit"
                    else:
                        label = "Invalid calibration: calibrate fist then open hand"
                else:
                    smooth = None
                cv2.putText(frame, label, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                cv2.imshow("Hand stepper control", frame)
                key = cv2.waitKey(1) & 0xff
                if key in (ord("q"), 27):
                    break
                if metric is not None and key == ord("c"):
                    closed = metric
                    print(f"Fist calibrated: {closed:.2f}")
                if metric is not None and key == ord("o"):
                    opened = metric
                    print(f"Open calibrated: {opened:.2f}")
                frame = None
    finally:
        if cap is not None:
            cap.release()
        if ser is not None:
            ser.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
