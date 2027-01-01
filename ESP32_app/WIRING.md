# Wiring

Disconnect all power (USB and 9 V adapter) before changing any wire.

## Important
- ESP32-S3 GPIO pins accept **3.3 V only**.
- The LCD needs **5 V** to be readable, so SDA and SCL must go through the two transistors.
  Never connect them directly to the GPIO pins while the LCD is powered with 5 V.

## 5 V pin
On some boards the 5V pin gives no voltage because the `IN-OUT` solder pads are open.
Measure GND to 5V first (about 4.6 V expected). If it reads 0 V, bridge the `IN-OUT` pads with solder. After that, do not feed an external 5 V into this pin while USB is connected.

## Standalone power (Power Supply Module)
Use the kit's Power Supply Module with the 9 V adapter, as the 5 V source and as the 3.3 V source for the level shifter.

| Power Supply Module | Connects to |
|---|---|
| 5 V output (+) | ESP32-S3 5V pin |
| 3.3 V output (+) | The four 10 kohm resistors of the level shifter |
| GND (-) | ESP32-S3 GND and LCD GND |

1. Set one yellow jumper to **5V** and the other to **3.3V**.
2. Never let the 5 V line touch the 3.3 V line. Do **not** connect the module 3.3 V output to the ESP32-S3 3V3 pin.
3. Before connecting the board, measure both outputs: 4.8 to 5.1 V and about 3.3 V.
4. The LCD takes its 5 V from the same line as the ESP32-S3 5V pin.

**Never connect the module and the USB cable at the same time** (the `IN-OUT` pads are bridged).
To upload a program, disconnect the module first, then plug in USB. The LCD stays unusable during that time because the level shifter has no 3.3 V. Never apply 9 V to any pin of the board.

## LCD power

| LCD module | ESP32-S3 |
|---|---|
| VCC | 5V |
| GND | GND |

## I2C level shifter
PN2222, flat face toward you, legs down: **E, B, C** from left to right.
Check the marking: a `P2N2222` has a different pin order.

| Transistor leg | SDA channel | SCL channel |
|---|---|---|
| Emitter (E) | GPIO 8 | GPIO 9 |
| Emitter, through 10 kohm | Module 3.3 V | Module 3.3 V |
| Base (B), through 10 kohm | Module 3.3 V | Module 3.3 V |
| Collector (C) | LCD SDA | LCD SCL |

```
       Module 3.3 V      Module 3.3 V
            |                 |
          [10k]             [10k]
            |                 |
GPIO 8 -----E     PN2222      B
                  C ------------------- LCD SDA
```

The I2C bus runs at the default speed (100 kHz). `src/main.cpp` keeps an optional line, commented out:

```cpp
// Wire.setClock(10000);  // Optional: uncomment only if strange characters appear on the LCD
```

It slows the bus to 10 kHz, which only adds a safety margin. Uncomment it, then upload again,
if you see strange characters or the screen freezes.

## Keypad
Keys facing you, ribbon cable downward, wires counted from left to right.

| Wire | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| GPIO | 4 | 5 | 6 | 7 | 15 | 16 | 17 | 18 |

## Final checks
- GPIO 8 and GPIO 9 to GND: about 3.25 V, never above 3.3 V.
- Adjust the contrast with the screw on the back of the LCD module.
