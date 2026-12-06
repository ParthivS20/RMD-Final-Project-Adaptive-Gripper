# Wiring guide: Arduino, L298N and stepper

This describes an Arduino Uno or **classic ATmega328P Nano**, a typical L298N module with IN1–IN4, ENA/ENB and a 5 V regulator jumper, and a four-wire bipolar stepper. Module labels and regulator circuits vary; verify the markings and your module's schematic before applying power.

## Motor power and current

**Do not connect a 12 V supply to this motor and rely on the sketch's PWM percentage or the supply's current rating to limit winding current.** The LDO-42STH47-1684 series is rated 2.8 V, 1.68 A and 1.65 Ω per phase ([LDO specifications](https://ldomotors.com/products/show/42mm-hybrid-stepper-series)). A standard L298N module does not actively regulate each winding's current; a fixed PWM duty is not a measured current limit. The bridge and motor can overheat or be damaged, including when stationary.

For a 12 V source, use a stepper driver with **per-phase current regulation** set to the motor's rating or lower; that requires different wiring and firmware than this L298N sketch. Otherwise, use a verified, appropriately current-limited motor drive arrangement and measure winding current under operating and holding conditions before connecting the mechanism. The L298 chip's sense pins require an external current-control circuit; see the [ST datasheet](https://www.st.com/resource/en/datasheet/l298.pdf). A bench supply's overall input current reading or current limit alone does not establish the instantaneous current in each winding.

## Connections

Turn off and disconnect USB and motor power while wiring. The arrows show electrical connections, not direction of current.

| Arduino / source | L298N module | Purpose |
| --- | --- | --- |
| Arduino D8 | IN1 | Coil A direction input 1 |
| Arduino D5 | IN2 | Coil A direction input 2 |
| Arduino D6 | IN3 | Coil B direction input 1 |
| Arduino D11 | IN4 | Coil B direction input 2 |
| Arduino D9 | ENA | Coil A enable / PWM |
| Arduino D10 | ENB | Coil B enable / PWM |
| Arduino GND | GND | Shared logic reference |
| Regulated motor supply positive, up to 12 V **only with suitable current regulation** | `12V`, `+12V`, or `VS` | Motor power input |
| Motor supply negative | GND | Motor power return; common with Arduino GND |
| Computer USB | Arduino USB | Arduino power, serial communication and sketch upload |

Remove the **ENA and ENB jumpers** so pins D9 and D10 can control those inputs. Do not connect 12 V to Arduino 5V, any Arduino I/O pin, or the module's 5 V logic terminal.

### L298N logic power

Use the module's own documented 5 V regulator arrangement. On common modules, a jumper marked `5V-EN` enables the onboard regulator and makes the module 5 V terminal an output; with that jumper fitted, **leave the module 5 V terminal unconnected** when the Arduino is USB powered. Do not connect two 5 V sources together. If the module's regulator is disabled or absent, its 5 V logic must instead be supplied as specified for that exact board, with common ground. Do not assume a jumper position or regulator input limit from appearance alone.

### Motor coils

The following picture is the supplied six-pin LDO connector diagram. Orient the connector to match the picture before using its numbering:

![Six-pin stepper connector: 1 A+, 2 NC, 3 B+, 4 A−, 5 NC, 6 B−](images/ldo-stepper-pinout.png)

| Motor connector pin in picture | Signal | L298N connection |
| --- | --- | --- |
| 1 | A+ | OUT1 |
| 2 | NC | Leave unconnected |
| 3 | B+ | OUT3 |
| 4 | A− | OUT2 |
| 5 | NC | Leave unconnected |
| 6 | B− | OUT4 |

This assigns the two coils to the outputs used by the Arduino sequence. The picture's viewing direction and the exact connector numbering have not been independently verified against the motor or cable: with power disconnected, confirm that pins 1–4 and 3–6 are the two low-resistance pairs before wiring. Reversing the connector view can reverse the apparent pin order.

| L298N output | Connect to |
| --- | --- |
| OUT1, OUT2 | Opposite ends of one motor winding (coil A) |
| OUT3, OUT4 | Opposite ends of the other motor winding (coil B) |

With all power disconnected and the motor unplugged, use a multimeter to identify the two pairs with low resistance; wires from different coils should not have continuity. The earlier project notes listed **black–green** and **red–blue** as the coil pairs, but colors and the 6-pin JST-PH connector numbering have not been verified for this exact cable. Confirm them by measurement; do not guess from connector position. Only four coil wires connect; do not connect unused connector positions without identifying them.

## First power-up

1. Verify connections and jumper positions with power off. Keep fingers clear and disconnect the linkage for initial tests.
2. Put the motor at the intended zero position. Connect USB and upload the desired sketch.
3. Use a properly current-controlled motor supply/driver arrangement. Power on, check winding current and temperature, then test a small movement. If the shaft vibrates, stops, or moves the wrong way, switch off and check coil pairing, direction, current, and wiring.
4. Turn off motor power before changing connections. The sketches energize the motor while holding; quitting Python does not release the coils.
