import json

from concrete_strength import config
from concrete_strength.report import generate_report


def test_report_files(tmp_path, inputs, expected):
    df = inputs.assign(**{config.TARGET: expected[config.TARGET].to_numpy()})
    result = generate_report(df, "a<b>&.xlsx", tmp_path)
    assert (tmp_path / "evaluation_report.pdf").read_bytes().startswith(b"%PDF")
    assert (tmp_path / "detailed_evaluation.xlsx").exists()
    saved = json.loads((tmp_path / "verdict.json").read_text(encoding="utf-8"))
    assert saved["code"] == result["verdict"].code == "inconclusive"
