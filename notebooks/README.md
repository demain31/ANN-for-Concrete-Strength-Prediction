# Notebooks

| Notebook | Purpose |
|---|---|
| `ann-for-concrete-strength-prediction-v1.ipynb` | Original evaluation notebook (10-fold ANN ensemble) |
| `prediction_beton.ipynb` | Lean notebook: prediction and evaluation on your own results (interface in French) |

## How to run locally

Keep the repository structure: the notebooks read `../data`, `../model` and `../scaler`.

```bash
cd notebooks
pip install -r requirements_1.txt
```

Open a notebook in VS Code or Jupyter, restart the kernel and run all cells.

## Using `prediction_beton.ipynb`

- **One mix:** fill in the form and click the prediction button.
- **Many mixes:** upload an Excel or CSV file.
- **Is it useful for you?** Upload a file that also contains measured strengths. You get metrics, a robustness check, a verdict, a PDF report and `verdict.json`.

Input columns (kg/m³, age in days): `cement, slag, flyash, water, superplasticizer, coarseaggregate, fineaggregate, age`. Measured strength: `csMPa` (MPa).

## Verdict criteria

This notebook currently uses **87% of mixes within ±6 MPa**, on at least 30 mixes. The Python package uses a stricter rule (90% within ±5 MPa). These are practical choices, not a standard. Set your criteria **before** looking at the results. Crushing tests remain mandatory.

## Original notebook

The sample files in `data/` serve metric validation and reproducibility; inference only needs the weights and scalers.

[![Open In Kaggle](https://kaggle.com/static/images/open-in-kaggle.svg)](https://www.kaggle.com/code/noureddinebelmokhtar/ann-for-concrete-strength-prediction-v1)
