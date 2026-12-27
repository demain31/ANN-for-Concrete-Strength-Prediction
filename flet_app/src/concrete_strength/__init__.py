"""Concrete compressive strength prediction with an ensemble of 10 neural networks."""
from .predictor import predict, predict_one, predict_table

__all__ = ["predict", "predict_one", "predict_table"]
