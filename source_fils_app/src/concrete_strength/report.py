"""PDF report, detailed Excel file and verdict.json."""
import io
import json
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

import pandas as pd
from matplotlib.figure import Figure
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table

from . import config
from .data_io import save_table
from .evaluation import evaluate


def _table(df):
    rows = [[f"{v:.2f}" if isinstance(v, float) else str(v) for v in row]
            for row in df.itertuples(index=False)]
    return Table([list(df.columns)] + rows, repeatRows=1, style=[
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("FONTSIZE", (0, 0), (-1, -1), 8)])


def _plot(y, p):
    fig = Figure(figsize=(5, 4))
    ax = fig.subplots()
    ax.scatter(y, p, s=12)
    limits = [min(y.min(), p.min()), max(y.max(), p.max())]
    ax.plot(limits, limits, "r--")
    ax.set(xlabel="Measured (MPa)", ylabel="Predicted (MPa)", title="Predicted vs measured")
    png = io.BytesIO()
    fig.savefig(png, format="png", dpi=150, bbox_inches="tight")
    png.seek(0)
    return png


def write_pdf(result, source, path):
    s = getSampleStyleSheet()

    def head(text):
        return Paragraph(text, s["Heading2"])

    def text(value):
        return Paragraph(value, s["Normal"])

    m = result["metrics"]
    metric_table = pd.DataFrame({
        "metric": list(m),
        "value": [str(v) if isinstance(v, int) else f"{v:.3f}" for v in m.values()]})
    data, v = result["table"], result["verdict"]
    story = [
        Paragraph("Compressive strength evaluation report", s["Title"]),
        text(f"Date: {date.today().isoformat()}. File: {escape(source)}"),
        text(f"Mixes outside the training domain: {result['out_of_range']} of {len(data)}."),
        head("Metrics"), _table(metric_table), Spacer(1, 10),
        Image(_plot(data[config.TARGET], data[config.PREDICTION]), width=350, height=285),
        head("Error by age"), _table(result["by_age"]),
        head("10 largest errors"), _table(result["worst"]),
        head("Robustness to dosage deviations"), _table(result["robustness"]),
        text("Robustness measures the stability of predictions, not their accuracy. "
             "It is not part of the verdict criterion."),
        head("Conclusion"), Paragraph(v.title, s["Heading1"]), text(v.detail),
        text("This verdict only applies to mixes and materials comparable to those evaluated. "
             "The criteria are practical choices, not a standard."),
    ]
    SimpleDocTemplate(str(path), title="Evaluation report").build(story)


def generate_report(df, source="data", output_dir=config.RESULTS_DIR):
    """Evaluate, then write the PDF, the Excel file and verdict.json."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    result = evaluate(df)
    write_pdf(result, source, output_dir / "evaluation_report.pdf")
    save_table(result["table"], output_dir / "detailed_evaluation.xlsx")
    v = result["verdict"]
    (output_dir / "verdict.json").write_text(json.dumps(
        {"code": v.code, "verdict": v.title, "detail": v.detail,
         "file": source, "date": date.today().isoformat()}, indent=2), encoding="utf-8")
    return result
