"""Tab: compare predictions with measured strengths and write the report."""
from pathlib import Path

from PySide6.QtWidgets import (QFileDialog, QLabel, QMessageBox, QPushButton,
                               QTableWidget, QVBoxLayout, QWidget)

from concrete_strength.data_io import read_table
from concrete_strength.report import generate_report
from table_view import fill_table
from worker import Worker


def run_evaluation(data_path, output_dir):
    return generate_report(read_table(data_path), Path(data_path).name, output_dir)


class EvaluationTab(QWidget):
    def __init__(self):
        super().__init__()
        self.button = QPushButton("Evaluate a file with measured strengths")
        self.button.clicked.connect(self.evaluate)
        self.verdict = QLabel("The file needs the 8 inputs and a csMPa column.")
        self.verdict.setWordWrap(True)
        self.table = QTableWidget()

        layout = QVBoxLayout(self)
        for widget in (self.button, self.verdict, self.table):
            layout.addWidget(widget)

    def evaluate(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open measured data", "", "Data files (*.xlsx *.xlsm *.csv)")
        if not path:
            return
        folder = QFileDialog.getExistingDirectory(self, "Choose the report folder")
        if not folder:
            return
        self.button.setEnabled(False)
        self.table.setRowCount(0)
        self.verdict.setText("Evaluating, please wait...")
        self.worker = Worker(run_evaluation, path, folder)
        self.worker.succeeded.connect(lambda result: self.show_result(result, folder))
        self.worker.failed.connect(self.show_error)
        self.worker.start()

    def show_result(self, result, folder):
        verdict = result["verdict"]
        self.verdict.setText(f"{verdict.title}\n{verdict.detail}\nReport saved in {folder}")
        fill_table(self.table, result["by_age"])
        self.button.setEnabled(True)

    def show_error(self, message):
        self.verdict.setText("No results.")
        self.button.setEnabled(True)
        QMessageBox.warning(self, "Evaluation failed", message)
