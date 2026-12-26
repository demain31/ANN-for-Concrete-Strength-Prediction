"""Tab: predict every mix of an Excel or CSV file and export the results."""
from PySide6.QtWidgets import (QFileDialog, QLabel, QMessageBox, QPushButton,
                               QTableWidget, QVBoxLayout, QWidget)

from concrete_strength import predict_table
from concrete_strength.data_io import read_table, save_table
from table_view import fill_table
from worker import Worker

FILTER = "Data files (*.xlsx *.xlsm *.csv)"


class BatchPredictionTab(QWidget):
    def __init__(self):
        super().__init__()
        self.results = None
        self.open_button = QPushButton("Open data file and predict")
        self.open_button.clicked.connect(self.open_file)
        self.export_button = QPushButton("Export results")
        self.export_button.clicked.connect(self.export)
        self.export_button.setEnabled(False)
        self.status = QLabel("Choose a file containing the 8 input columns.")
        self.table = QTableWidget()

        layout = QVBoxLayout(self)
        for widget in (self.open_button, self.status, self.table, self.export_button):
            layout.addWidget(widget)

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open data file", "", FILTER)
        if not path:
            return
        self.results = None
        self.table.setRowCount(0)
        self.open_button.setEnabled(False)
        self.export_button.setEnabled(False)
        self.status.setText("Predicting...")
        self.worker = Worker(lambda: predict_table(read_table(path)))
        self.worker.succeeded.connect(self.show_results)
        self.worker.failed.connect(self.show_error)
        self.worker.start()

    def show_results(self, results):
        self.results = results
        fill_table(self.table, results)
        self.status.setText(
            f"{len(results)} mixes predicted, {int(results['out_of_range'].sum())} outside "
            "the training range. The table shows up to 500 rows.")
        self.open_button.setEnabled(True)
        self.export_button.setEnabled(True)

    def show_error(self, message):
        self.status.setText("No results.")
        self.open_button.setEnabled(True)
        QMessageBox.warning(self, "Prediction failed", message)

    def export(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Export results", "predictions.xlsx", "Excel (*.xlsx);;CSV (*.csv)")
        if not path:
            return
        try:
            save_table(self.results, path)
        except Exception as error:  # for example, the file is open in Excel
            QMessageBox.warning(self, "Export failed", str(error))
            return
        self.status.setText(f"Results saved to {path}")
