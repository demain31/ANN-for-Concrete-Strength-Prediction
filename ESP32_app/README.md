# Concrete Strength Predictor on ESP32-S3

Offline prediction of concrete compressive strength and mix design on a single microcontroller.
Ten neural networks (11-64-32-16-1) run on the ESP32-S3. No computer, cloud or Internet is needed
once the program is uploaded.

> Decision-support tool only. Trial batches and crushing tests remain mandatory.

## Features
- **Single prediction:** enter seven dosages (kg/m3) and the age, get the strength in MPa,
  with a warning when a value is outside the training range.
- **Mix design:** enter age, target strength, volume and an optional cement quantity,
  get up to three candidate mixes.

## Hardware
ESP32-S3 N16R8 DevKit (44 pins), LCD1602 with I2C module (address `0x27`), 4x4 membrane keypad,
two PN2222 transistors, four 10 kohm resistors, breadboard and jumper wires.
See [WIRING.md](WIRING.md) before connecting anything.

## Build and upload
1. Install VS Code and the PlatformIO IDE extension.
2. Open the `ESP32_app` folder.
3. Connect the board with a USB data cable.
4. Build with `Ctrl+Alt+B`, then upload with `Ctrl+Alt+U`.

If Windows blocks writing to `.pio`, add this at the top of `platformio.ini`:

```ini
[platformio]
workspace_dir = C:/pio/concrete
```

## Usage

| Key | Action |
|---|---|
| `1` / `4` | Main menu: single prediction / mix design |
| `0`-`9`, `*` | Digits, decimal point |
| `#` | Confirm (an empty entry keeps the proposed value) |
| `C` | Delete |
| `A` / `B` | Scroll results up / down |
| `D` | Back to the menu |

## Update the models
Run these commands from the `ESP32_app` folder inside the full repository.

1. Replace the files in `../model` and `../scaler`.
2. `pip install numpy pandas joblib scikit-learn==1.6.1`
3. `python tools/export_model.py`
4. `python tests/test_against_python.py` (requires g++)
5. Build and upload again.

New input variables or activation functions require code changes.

## Validation
On a PC, the C++ prediction matched the Python package on 721 reference mixes
(maximum difference below 0.001 MPa). Mix design results from four test cases gave the target
strength when re-evaluated in Python.

## Project layout

```
include/   core.h, model_data.h (generated)
src/       core.cpp (models and mix design), main.cpp (keypad and LCD)
tools/     export_model.py
tests/     PC comparison with Python
```
