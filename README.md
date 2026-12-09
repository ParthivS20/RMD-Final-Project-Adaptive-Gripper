# Adaptive gripper hand tracking

Choose the motor connected to your mechanism:

- [Servo version](sw/servo/README.md): Arduino D9 drives a standard positional hobby servo, like the earlier 4-bar tracker.
- [Stepper version](sw/stepper/README.md): Arduino drives a bipolar stepper through an L298N. See its [wiring guide](sw/stepper/WIRING.md).

The versions have different Arduino sketches and serial protocols. Upload the matching sketch and run the Python program from that version's folder. Both share the hand model and Python requirements in the sw folder.

The latest assembly CAD is in [hw/Team14_Adaptive_Gripper_Assembly.STEP](hw/Team14_Adaptive_Gripper_Assembly.STEP).
