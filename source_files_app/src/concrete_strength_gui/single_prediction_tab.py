"""Tab: predict the compressive strength of one concrete mix."""
import pandas as pd
from PySide6.QtWidgets import (QDoubleSpinBox, QFormLayout, QLabel,
                               QMessageBox, QPushButton, QVBoxLayout, QWidget)

from concrete_strength import config, predict_table

LABELS = {
    "cement": "Cement (kg/m³)",
    "slag": "Blast furnace slag (kg/m³)",
    "flyash": "Fly ash (kg/m³)",
    "water": "Water (kg/m³)",
    "superplasticizer": "Superplasticizer (kg/m³)",
    "coarseaggregate": "Coarse aggregate (kg/m³)",
    "fineaggregate": "Fine aggregate (kg/m³)",
    "age": "Age (days)",
}
DEFAULTS = dict(cement=540, slag=0, flyash=0, water=162, superplasticizer=2.5,
                coarseaggregate=1040, fineaggregate=676, age=28)


class SinglePredictionTab(QWidget):
    def __init__(self):
        super().__init__()
        form = QFormLayout()
        self.inputs = {}
        for name in config.FEATURES:
            box = QDoubleSpinBox()
            box.setRange(1 if name == "age" else 0, 5000)
            box.setDecimals(0 if name == "age" else 1)
            box.setValue(DEFAULTS[name])
            box.valueChanged.connect(self.clear_result)
            form.addRow(LABELS[name], box)
            self.inputs[name] = box

        button = QPushButton("Predict strength")
        button.clicked.connect(self.predict)

        self.result = QLabel()
        self.result.setStyleSheet("font-size: 22px; font-weight: bold;")
        self.warning = QLabel()
        self.warning.setWordWrap(True)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(button)
        layout.addWidget(self.result)
        layout.addWidget(self.warning)
        self.clear_result()

    def clear_result(self):
        self.result.setText("Predicted strength: -")
        self.warning.clear()

    def predict(self):
        values = {name: box.value() for name, box in self.inputs.items()}
        try:
            row = predict_table(pd.DataFrame([values])).iloc[0]
        except Exception as error:  # shown to the user instead of closing the app
            QMessageBox.warning(self, "Prediction failed", str(error))
            return
        self.result.setText(f"Predicted strength: {row[config.PREDICTION]:.2f} MPa")
        if row["out_of_range"]:
            self.warning.setText("Warning: at least one value is outside the training "
                                 "range, so this prediction is less reliable.")
        else:
            self.warning.clear()
