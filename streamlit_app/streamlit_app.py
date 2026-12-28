"""Web interface for the concrete strength ensemble (Streamlit)."""
import hashlib
import io
import sys
import tempfile
import threading
import zipfile
from pathlib import Path

import pandas as pd
import streamlit as st

# Reuse the calculation code and the model files of the Flet app.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "flet_app" / "src"))

from concrete_strength import config, predict_table  # noqa: E402
from concrete_strength.data_io import read_bytes, validate  # noqa: E402
from concrete_strength.inverse import design_mix  # noqa: E402
from concrete_strength.report import generate_report  # noqa: E402

LABELS = ["Cement (kg/m³)", "Blast furnace slag (kg/m³)", "Fly ash (kg/m³)",
          "Water (kg/m³)", "Superplasticizer (kg/m³)", "Coarse aggregate (kg/m³)",
          "Fine aggregate (kg/m³)", "Age (days)"]
DEFAULTS = [540.0, 0.0, 0.0, 162.0, 2.5, 1040.0, 676.0, 28.0]
DEFAULT_TOLERANCE = 6.0
DEFAULT_SHARE_PERCENT = 87.0


@st.cache_resource
def evaluation_lock():
    """One lock for all visitors: the verdict thresholds are module globals."""
    return threading.Lock()


def load(upload):
    return read_bytes(upload.name, upload.getvalue())


def signature(upload, *options):
    """Identify the inputs, so that outdated results are never shown."""
    return hashlib.sha256(upload.getvalue()).hexdigest(), upload.name, options


def columns_note(columns):
    st.caption("The file must contain these columns: " + ", ".join(columns) + ".")


def single_tab():
    columns = st.columns(2)
    values = {}
    for i, (name, label, default) in enumerate(zip(config.FEATURES, LABELS, DEFAULTS)):
        values[name] = columns[i % 2].number_input(label, min_value=0.0, value=default)
    if st.button("Predict strength", type="primary"):
        row = predict_table(pd.DataFrame([values])).iloc[0]
        st.metric("Predicted compressive strength", f"{row[config.PREDICTION]:.2f} MPa")
        if row["out_of_range"]:
            st.warning("A value is outside the training range.")


def batch_tab():
    columns_note(config.FEATURES)
    upload = st.file_uploader("Data file", type=["xlsx", "csv"], key="batch_file")
    if upload is None:
        return
    key = signature(upload)
    if st.button("Run prediction", type="primary"):
        st.session_state.batch = key, predict_table(load(upload))
    saved_key, table = st.session_state.get("batch", (None, None))
    if saved_key != key:
        return
    st.success(f"{len(table)} rows predicted.")
    st.dataframe(table)
    source = Path(upload.name)
    buffer = io.BytesIO()
    if source.suffix.lower() == ".csv":
        suffix = ".csv"
        table.to_csv(buffer, index=False)
    else:
        suffix = ".xlsx"
        table.to_excel(buffer, index=False)
    st.download_button("Download predictions", buffer.getvalue(),
                       file_name=f"{source.stem}_predictions{suffix}")


def build_report(data, source, tolerance, share_percent):
    """Return the verdict and the report files as a ZIP archive."""
    with evaluation_lock(), tempfile.TemporaryDirectory() as folder:
        previous = config.TOLERANCE_MPA, config.MIN_SHARE
        config.TOLERANCE_MPA, config.MIN_SHARE = tolerance, share_percent / 100
        try:
            result = generate_report(data, source, folder)
        finally:
            config.TOLERANCE_MPA, config.MIN_SHARE = previous
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            for path in Path(folder).iterdir():
                archive.write(path, path.name)
    return result["verdict"], buffer.getvalue()


def evaluation_tab():
    st.write("Check whether the model suits your concrete, using a file with more than "
             f"{config.MIN_SAMPLES} rows of measured strengths.")
    columns_note(config.FEATURES + [config.TARGET])
    upload = st.file_uploader("Test file", type=["xlsx", "csv"], key="test_file")
    tolerance = st.number_input("Error tolerance (MPa)", min_value=0.1,
                                max_value=1000.0, value=DEFAULT_TOLERANCE)
    share = st.number_input("Required share of mixes within tolerance (%)",
                            min_value=0.1, max_value=100.0, value=DEFAULT_SHARE_PERCENT)
    if upload is None:
        return
    key = signature(upload, tolerance, share)
    if st.button("Start evaluation", type="primary"):
        data = validate(load(upload), require_target=True)
        if len(data) <= config.MIN_SAMPLES:
            raise ValueError(f"The test file needs more than {config.MIN_SAMPLES} rows "
                             f"(found {len(data)}).")
        st.session_state.report = key, build_report(data, upload.name, tolerance, share)
    saved_key, saved = st.session_state.get("report", (None, None))
    if saved_key != key:
        return
    verdict, archive = saved
    st.subheader(verdict.title)
    st.write(verdict.detail)
    st.download_button("Download report (ZIP)", archive,
                       file_name="evaluation_report.zip", mime="application/zip")


def design_tab():
    st.write("Find quantities for a desired strength. Leave cement empty to calculate "
             "all 7 quantities.")
    age = st.number_input("Age (days)", min_value=1.0, max_value=365.0, value=28.0)
    target = st.number_input("Desired compressive strength (MPa)",
                             min_value=1.0, value=40.0)
    volume = st.number_input("Concrete volume (m³)", min_value=0.001, value=1.0,
                             format="%.3f")
    cement = st.number_input("Cement for this volume (kg), optional",
                             min_value=0.0, value=None)
    if not st.button("Find mixes", type="primary"):
        return
    with st.spinner("Searching for mixes..."):
        mixes = design_mix(age, target, volume, cement)
    for number, mix in enumerate(mixes, 1):
        st.subheader(f"Proposal {number}: {mix['strength']:.1f} MPa predicted")
        st.write(f"Water/binder ratio: {mix['wb']:.2f}")
        st.table(pd.DataFrame(
            {"Material": [label.split(" (")[0] for label in LABELS[:-1]],
             "Quantity (kg)": [f"{mix['quantities'][n]:.1f}" for n in config.DOSAGES]}
        ).set_index("Material"))
    st.warning("Trial batches and crushing tests are mandatory.")


def main():
    st.set_page_config(page_title="Concrete Strength Prediction", page_icon="🧱")
    st.title("Concrete Strength Prediction")
    st.caption("Ensemble of 10 neural networks. Decision support only.")
    tabs = {"Single prediction": single_tab, "Batch prediction": batch_tab,
            "Model evaluation": evaluation_tab, "Mix design": design_tab}
    for container, render in zip(st.tabs(list(tabs)), tabs.values()):
        with container:
            try:
                render()
            except Exception as error:  # show the message instead of a traceback
                st.error(f"Error: {error}")


main()
