"""Display a pandas DataFrame in a Qt table."""
from PySide6.QtWidgets import QTableWidget, QTableWidgetItem


def fill_table(widget: QTableWidget, df, limit=500):
    df = df.head(limit)
    widget.setColumnCount(len(df.columns))
    widget.setRowCount(len(df))
    widget.setHorizontalHeaderLabels([str(c) for c in df.columns])
    for r, row in enumerate(df.itertuples(index=False)):
        for c, value in enumerate(row):
            text = f"{value:.2f}" if isinstance(value, float) else str(value)
            widget.setItem(r, c, QTableWidgetItem(text))
