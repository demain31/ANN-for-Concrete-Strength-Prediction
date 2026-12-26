"""Run a slow function in the background so the window stays responsive."""
from PySide6.QtCore import QThread, Signal


class Worker(QThread):
    succeeded = Signal(object)
    failed = Signal(str)

    def __init__(self, function, *args):
        super().__init__()
        self.function, self.args = function, args

    def run(self):
        try:
            self.succeeded.emit(self.function(*self.args))
        except Exception as error:  # sent back to the window
            self.failed.emit(str(error))
