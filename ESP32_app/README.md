# ESP32-S3 N16R8 application

Offline single prediction and mix design with a 4x4 keypad and an LCD1602.
This is a decision-support tool: trial batches and crushing tests remain mandatory.

## Build and upload
Install PlatformIO in VS Code, open this folder, connect the board by USB, then click **Upload**.

## Update the models
1. Replace the files in `../model` (`seting_kfold_*.txt`, `w_kfold_*.npy`, `01table_kfold_*.npy`)
   and `../scaler`. If needed, update `reference_mixes.csv` and `TRAINING_RANGES` in `flet_app`.
2. `pip install numpy pandas joblib scikit-learn==1.6.1`
3. `python tools/export_model.py`
4. `python tests/test_against_python.py` (needs g++)
5. Upload again.

Use the scikit-learn version that created the scalers. New input variables or activation
functions require code changes.

## Wiring

| Part | ESP32-S3 |
|---|---|
| Keypad rows R1-R4 | GPIO 4, 5, 6, 7 |
| Keypad columns C1-C4 | GPIO 15, 16, 17, 18 |
| LCD RS, E | GPIO 8, 9 |
| LCD D4-D7 | GPIO 10, 11, 12, 13 |
| LCD VDD, A (through 220 ohm) | 5V |
| LCD VSS, RW, K | GND |
| LCD V0 | 10K potentiometer wiper (ends on 5V and GND) |

RW must be tied to GND so the LCD never drives 5 V into the board.

## Keys
`1` single prediction, `4` mix design, `*` decimal point, `#` OK (empty entry keeps the default),
`C` delete, `A`/`B` scroll, `D` menu.
