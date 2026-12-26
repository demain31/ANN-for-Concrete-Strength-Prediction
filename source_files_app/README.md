# Application source files

The `concrete_strength` Python package holds the prediction logic shared by the future applications. It has no user interface yet.

## Structure

| File | Role |
|---|---|
| `src/concrete_strength/config.py` | Paths, columns, verdict criteria, training domain |
| `src/concrete_strength/activations.py` | Activation functions |
| `src/concrete_strength/model_loader.py` | Loads settings, weights, masks and scalers |
| `src/concrete_strength/features.py` | Engineered features |
| `src/concrete_strength/data_io.py` | Excel/CSV reading, validation, saving |
| `src/concrete_strength/predictor.py` | Forward pass and 10-model average |
| `src/concrete_strength/evaluation.py` | Metrics, robustness, verdict |
| `src/concrete_strength/report.py` | PDF, Excel and JSON report |
| `tests/` | PyTest suite |
| `test_run.py` | Runs the test suite and prints a summary |

The package reads `model/` and `scaler/` from the repository root and writes reports to `source_files_app/output/`.

## Install and test

```bash
cd source_files_app
pip install -r requirements.txt
python -m pytest
```

The 18 tests include a non-regression check: the first 20 predictions must match `notebooks/output/submission.csv` within 0.001 MPa.

## Use from Python

Run from `source_files_app/`:

```python
import sys
sys.path.insert(0, "src")

from concrete_strength import predict_one, predict_table
from concrete_strength.data_io import read_table
from concrete_strength.report import generate_report

mix = dict(cement=540, slag=0, flyash=0, water=162, superplasticizer=2.5,
           coarseaggregate=1040, fineaggregate=676, age=28)
print(predict_one(mix))

table = predict_table(read_table("my_mixes.xlsx"))
generate_report(read_table("my_measured_mixes.xlsx"), "my_measured_mixes.xlsx")
```

## Limitations

- Passing tests shows the package reproduces the model, not that the model is accurate on your materials.
- Predictions support decisions; they do not replace crushing tests.
- Keep `scikit-learn==1.6.1`, the version used to create the scalers.
