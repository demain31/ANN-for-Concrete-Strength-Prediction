"""Metrics, robustness and decision-support verdict."""
from typing import NamedTuple

import numpy as np
import pandas as pd

from . import config
from .data_io import validate
from .predictor import predict, predict_table


class Verdict(NamedTuple):
    code: str  # "usable", "not_usable" or "inconclusive"
    title: str
    detail: str


def metrics(y, p):
    y, p = np.asarray(y, float), np.asarray(p, float)
    e = p - y
    ss = np.sum((y - y.mean()) ** 2)
    return {
        "samples": len(y),
        "MAE_MPa": float(np.mean(np.abs(e))),
        "RMSE_MPa": float(np.sqrt(np.mean(e ** 2))),
        "R2": float(1 - np.sum(e ** 2) / ss) if ss > 0 else float("nan"),
        "bias_MPa": float(np.mean(e)),
        "max_abs_error_MPa": float(np.max(np.abs(e))),
        "share_within_tolerance": float(np.mean(np.abs(e) <= config.TOLERANCE_MPA)),
    }


def verdict(y, p):
    y, p = np.asarray(y, float), np.asarray(p, float)
    share = np.mean(np.abs(p - y) <= config.TOLERANCE_MPA)
    detail = (f"{100 * share:.1f}% of {len(y)} mixes are within {config.TOLERANCE_MPA:g} MPa "
              f"(required: {100 * config.MIN_SHARE:g}% on at least {config.MIN_SAMPLES} mixes).")
    if len(y) < config.MIN_SAMPLES:
        return Verdict("inconclusive", "INCONCLUSIVE", "Not enough data. " + detail)
    if share >= config.MIN_SHARE:
        return Verdict("usable", "USABLE as a decision-support tool",
                       detail + " Crushing tests remain mandatory.")
    return Verdict("not_usable", "NOT USABLE as a decision-support tool", detail)


def robustness(df, sigmas=(1, 2, 5), n_rep=30, seed=2025):
    """Change in predictions when dosages are slightly perturbed (zeros stay zero)."""
    base = predict(df)
    v = df[config.DOSAGES].to_numpy(float)
    rng, rows = np.random.default_rng(seed), []
    for sigma in sigmas:
        changes = []
        for _ in range(n_rep):
            noisy = df.copy()
            noisy[config.DOSAGES] = np.where(
                v > 0, np.clip(v + sigma * rng.standard_normal(v.shape), 0, None), 0)
            changes.append(np.abs(predict(noisy) - base))
        d = np.array(changes)
        rows.append({"noise_std_kg_m3": sigma, "mean_change_MPa": d.mean(),
                     "p95_change_MPa": np.percentile(d, 95), "max_change_MPa": d.max()})
    return pd.DataFrame(rows)


def errors_by_age(table, limit=25):
    out = (table.assign(abs_error=table["error_MPa"].abs()).groupby("age")["abs_error"]
           .agg(["count", "mean", "max"]).reset_index())
    out.columns = ["age_days", "samples", "MAE_MPa", "max_error_MPa"]
    if len(out) > limit:
        out = out.nlargest(limit, "samples").sort_values("age_days")
    return out


def worst_errors(table, n=10):
    worst = table.loc[table["error_MPa"].abs().nlargest(n).index]
    return pd.DataFrame({"data_row": worst.index + 2, "age_days": worst["age"],
                         "measured_MPa": worst[config.TARGET],
                         "predicted_MPa": worst[config.PREDICTION],
                         "error_MPa": worst["error_MPa"]})


def evaluate(df):
    """Evaluate the model against measured strengths."""
    table = predict_table(validate(df, require_target=True))
    y, p = table[config.TARGET], table[config.PREDICTION]
    table["error_MPa"] = p - y
    return {
        "table": table,
        "metrics": metrics(y, p),
        "by_age": errors_by_age(table),
        "worst": worst_errors(table),
        "robustness": robustness(table),
        "verdict": verdict(y, p),
        "out_of_range": int(table["out_of_range"].sum()),
    }
