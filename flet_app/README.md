# Concrete Strength Prediction

Estimate the compressive strength of concrete (MPa) from mix quantities and age. Predictions are the average of 10 neural network models.

> **Warning:** this is a decision-support tool. It does not replace laboratory testing. Trial batches and crushing tests remain mandatory.

## Download (Windows, 64-bit)

1. Open [Releases](https://github.com/demain31/ANN-for-Concrete-Strength-Prediction/releases).
2. Download `ConcreteStrength_Setup.exe`.
3. Run it. Python does not need to be installed.

The installer is not digitally signed, so Windows may show an "Unknown publisher" or SmartScreen warning.

## Features

- **Single prediction** from 8 input values
- **Batch prediction** from an Excel or CSV file
- **Model evaluation** against measured strengths (more than 30 rows), with a PDF report, a detailed Excel file and `verdict.json`
- **Mix design** for a desired strength

## Input columns

`cement`, `slag`, `flyash`, `water`, `superplasticizer`, `coarseaggregate`, `fineaggregate`, `age`

Quantities are in kg/m³ and age is in days. For model evaluation, also add `csMPa` (measured strength).

## Repository structure

| Folder | Content |
|---|---|
| `flet_app/` | Flet application and Windows installer files |
| `source_files_app/` | Modular Python package |
| `notebooks/` | Jupyter notebooks |
| `model/`, `scaler/` | Trained models and scalers |
| `data/` | Datasets and evaluation results |

## Run from source

From the `flet_app` folder:

```
py -3.10 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest
flet run src/main.py
```

## Build the Windows application

From `flet_app`, with the virtual environment activated:

```
pip install pyinstaller
flet pack src/main.py -D --name ConcreteStrength --add-data "src/model:model" "src/scaler:scaler" "src/concrete_strength/reference_mixes.csv:concrete_strength" --hidden-import sklearn.preprocessing sklearn.pipeline openpyxl -i installers/concrete_strength_predictor.ico
```

The application is created in `flet_app/dist/ConcreteStrength/`.

## Build the installer

Open the `.iss` script in `flet_app/installers/` with [Inno Setup](https://jrsoftware.org/isinfo.php), update the file paths for your computer, then select **Build > Compile**.

## License

[MIT](LICENSE)
