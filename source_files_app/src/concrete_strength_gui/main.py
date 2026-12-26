"""Entry point: the main window and its three tabs."""
import sys
from pathlib import Path

# Lets this file run directly from the source tree
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from PySide6.QtWidgets import QApplication, QTabWidget  # noqa: E402

from batch_prediction_tab import BatchPredictionTab  # noqa: E402
from evaluation_tab import EvaluationTab  # noqa: E402
from single_prediction_tab import SinglePredictionTab  # noqa: E402


def create_window():
    window = QTabWidget()
    window.setWindowTitle("Concrete Strength Predictor")
    window.resize(800, 600)
    window.addTab(SinglePredictionTab(), "Single prediction")
    window.addTab(BatchPredictionTab(), "Batch prediction")
    window.addTab(EvaluationTab(), "Evaluation")
    return window


def main():
    app = QApplication(sys.argv)
    window = create_window()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
