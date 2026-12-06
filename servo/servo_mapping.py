"""Servo angle settings and serial protocol."""
import math
import time

MIN_DEGREES = 10.0  # Set safe limits for your linkage.
MAX_DEGREES = 170.0
BAUD = 115200


def percent_to_degrees(percent):
    value = float(percent)
    if not math.isfinite(value):
        raise ValueError("Percentage must be finite")
    if not 0 <= MIN_DEGREES < MAX_DEGREES <= 180:
        raise ValueError("Servo limits must satisfy 0 <= min < max <= 180")
    return MIN_DEGREES + max(0.0, min(100.0, value)) * (MAX_DEGREES - MIN_DEGREES) / 100.0


def connect(port=None):
    import serial
    from serial.tools import list_ports
    # Only probe recognizable USB serial devices, then verify our sketch.
    known = {0x2341, 0x2A03, 0x1A86, 0x10C4, 0x0403}
    candidates = [port] if port else [p.device for p in list_ports.comports() if p.vid in known]
    percent_to_degrees(0)  # Validate travel before connecting.
    for device in candidates:
        ser = None
        try:
            ser = serial.Serial(device, BAUD, timeout=0.2, write_timeout=0.5)
            time.sleep(2)  # Opening the port resets many Arduino boards.
            ser.reset_input_buffer()
            ser.write(b"HELLO\n")
            deadline = time.monotonic() + 2
            while time.monotonic() < deadline:
                if ser.readline().strip() == b"RMD_SERVO_V1":
                    ser.write(f"RANGE {MIN_DEGREES:.3f} {MAX_DEGREES:.3f}\n".encode("ascii"))
                    if ser.readline().strip() != b"OK":
                        raise serial.SerialException("Configuration not acknowledged")
                    print(f"Connected to {device}; range {MIN_DEGREES:g}–{MAX_DEGREES:g} degrees")
                    return ser
        except (serial.SerialException, OSError) as exc:
            print(f"Could not connect to {device}: {exc}")
        if ser is not None:
            ser.close()
    raise RuntimeError("Controller not found. Upload the sketch or specify --port.")


def send_percent(ser, percent):
    degrees = percent_to_degrees(percent)
    clamped = 100 * (degrees - MIN_DEGREES) / (MAX_DEGREES - MIN_DEGREES)
    ser.write(f"P {clamped:.2f}\n".encode("ascii"))
    return degrees


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Send a manual openness percentage.")
    parser.add_argument("--port", help="serial device if auto-detection fails")
    args = parser.parse_args()
    ser = connect(args.port)
    try:
        while True:
            entry = input("Percentage 0–100 (q to quit): ").strip()
            if entry.lower() == "q":
                break
            try:
                degrees = send_percent(ser, float(entry))
                print(f"Target: {degrees:.2f} degrees")
            except ValueError as exc:
                print(f"Invalid percentage: {exc}")
    except (EOFError, KeyboardInterrupt):
        print()
    finally:
        ser.close()


if __name__ == "__main__":
    main()
