# Concrete Strength Prediction: desktop application

Flet application for Windows, built on the 10-network ensemble.

## Tabs

1. **Single prediction:** strength of one mix.
2. **Batch prediction:** strengths for an Excel or CSV file.
3. **Model evaluation:** comparison with your measured strengths (more than 30 rows), with a report.
4. **Mix design:** up to 3 mixes that reach a desired strength.

Input columns: `cement`, `slag`, `flyash`, `water`, `superplasticizer`, `coarseaggregate`, `fineaggregate`, `age` (quantities in kg/m³, age in days). Evaluation also needs `csMPa`.

## Mix design

### Method

The networks stay frozen. Only the 7 quantities are adjusted, by gradient descent (400 steps), starting from the 12 real mixes in `reference_mixes.csv` that are closest in strength, age and, if given, cement.

### Inputs

- **Age:** 1 to 365 days.
- **Desired strength** and **volume:** greater than 0.
- **Cement** (optional): if given, it stays fixed. Per m³, it must be between 102 and 540 kg.

### Quantity limits (kg/m³, training range)

| Material | Minimum | Maximum |
|---|---|---|
| Cement | 102 | 540 |
| Slag | 0 | 359.4 |
| Fly ash | 0 | 200 |
| Water | 121.8 | 247 |
| Superplasticizer | 0 | 32.2 |
| Coarse aggregate | 801 | 1134.3 |
| Fine aggregate | 594 | 992.6 |
In the Mix design tab, these per-m³ limits scale with the chosen volume. The proposed quantities are already given for the whole volume, and the optional cement value must also be entered for the whole volume.

### Rules for accepting a proposal

- Predicted strength within **±1 MPa** of the desired strength.
- **Water/binder ratio** from 0.27 to 0.90 (±0.01). Binder = cement + slag + fly ash.
- **Absolute volume** of 1 m³ (±0.02), including 2% entrapped air.

Densities used (kg/m³): cement 3150, slag 2900, fly ash 2300, water 1000, superplasticizer 1100, coarse aggregate 2650, fine aggregate 2600. Replace them in `inverse.py` with the values of your materials.

### How the 3 proposals are chosen

- Valid mixes are ranked by closeness to the desired strength.
- A mix is kept only if at least one quantity differs from each mix already kept by more than 8% of its training range.
- The search is penalized for moving away from its real starting mix.
- Fewer than 3 proposals may be shown. If none is valid, an error message appears.

**Not checked:** workability, durability, cost, carbon footprint and local standards. Every proposal must be verified with a trial batch.

## Run from source

```
py -3.10 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest
flet run src/main.py
```

## Build the Windows application

```
pip install pyinstaller
flet pack src/main.py -D --name ConcreteStrength --add-data "src/model:model" "src/scaler:scaler" "src/concrete_strength/reference_mixes.csv:concrete_strength" --hidden-import sklearn.preprocessing sklearn.pipeline openpyxl -i installers/concrete_strength_predictor.ico
```

## Build the installer

Open `installers/script.iss` in Inno Setup, check that the file paths match your computer, then select **Build > Compile**.
