# ANN for Concrete Strength Prediction

Estimate the compressive strength of concrete (MPa) from mix quantities and age, using an ensemble of 10 neural networks.

> **Warning:** this is a decision-support tool. Trial batches and crushing tests remain mandatory.

## Step 1: run the reference notebook first

Run `notebooks/ann-for-concrete-strength-prediction-v1.ipynb` before anything else. It creates `notebooks/output/submission.csv`, the **reference predictions** used by:

- the non-regression tests in `source_files_app/tests/`;
- the verification section of `notebooks/prediction_beton.ipynb`.

```
cd notebooks
pip install -r requirements_1.txt
pip install xgboost seaborn
```

Open the notebook in VS Code or Jupyter, restart the kernel and select **Run All**. Keep the repository structure, because the notebook reads `../data`, `../model` and `../scaler`.

A copy of `submission.csv` is already in the repository. Running the notebook overwrites it.

## Step 2: choose what to use

| Folder | Content | Documentation |
|---|---|---|
| `flet_app/` | Windows desktop application and installer files | [README](flet_app/README.md) |
| `source_files_app/` | Python package and tests | [README](source_files_app/README.md) |
| `notebooks/` | Evaluation and prediction notebooks | [README](notebooks/README.md) |
| `model/`, `scaler/` | Trained models and scalers | |
| `data/` | Datasets and evaluation results | |

To test the Python package:

```
cd source_files_app
pip install -r requirements.txt
python -m pytest
```

## Windows installer

Download `ConcreteStrength_Setup.exe` from [Releases](https://github.com/demain31/ANN-for-Concrete-Strength-Prediction/releases). Python is not required. The installer is not digitally signed, so Windows may show a warning.

## License

[MIT](LICENSE)
