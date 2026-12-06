# Adaptive gripper hand tracking

Choose the motor connected to your mechanism:

- [Servo version](servo/README.md): Arduino D9 drives a standard positional hobby servo, like the earlier 4-bar tracker.
- [Stepper version](stepper/README.md): Arduino drives a bipolar stepper through an L298N. See its [wiring guide](stepper/WIRING.md).

The versions have different Arduino sketches and serial protocols. Upload the matching sketch and run the Python program from that version's folder. Both share the hand model and Python requirements in this root folder.
