"""Flet interface: single prediction, batch prediction and model evaluation."""
import asyncio
import io
import sys
import tempfile
import zipfile
from pathlib import Path

import flet as ft
import pandas as pd

from concrete_strength import config, predict_table
from concrete_strength.data_io import read_bytes, validate
from concrete_strength.inverse import design_mix
from concrete_strength.report import generate_report

LABELS = ["Cement (kg/m³)", "Blast furnace slag (kg/m³)", "Fly ash (kg/m³)",
          "Water (kg/m³)", "Superplasticizer (kg/m³)", "Coarse aggregate (kg/m³)",
          "Fine aggregate (kg/m³)", "Age (days)"]
DEFAULTS = [540, 0, 0, 162, 2.5, 1040, 676, 28]
# Defaults defined in config.py, used when the user leaves a field empty.
DEFAULT_TOLERANCE = config.TOLERANCE_MPA
DEFAULT_SHARE_PERCENT = round(100 * config.MIN_SHARE, 2)
# The thresholds are module globals: one evaluation at a time (web sessions share them).
EVALUATION_LOCK = asyncio.Lock()


def read_threshold(field, default, maximum, name):
    """Return the typed value, or the default if the field is empty."""
    text = (field.value or "").strip().replace(",", ".")
    if not text:
        return default
    try:
        value = float(text)
    except ValueError:
        raise ValueError(f"{name} must be a number.") from None
    if not 0 < value <= maximum:
        raise ValueError(f"{name} must be greater than 0 and at most {maximum:g}.")
    return value


async def run(function, *args):
    """Keep the window responsive (the browser build has no threads)."""
    if sys.platform == "emscripten":
        return function(*args)
    return await asyncio.to_thread(function, *args)


def main(page: ft.Page):
    page.title = "Concrete Strength Prediction"
    page.theme = ft.Theme(color_scheme_seed=ft.Colors.BLUE_GREY)
    picker = ft.FilePicker()

    def file_chooser():
        """A file field, its Browse button and the chosen file."""
        chosen = {}
        field = ft.TextField(label="Data file (.xlsx or .csv)", read_only=True, expand=True)

        async def browse(e):
            files = await picker.pick_files(
                file_type=ft.FilePickerFileType.CUSTOM,
                allowed_extensions=["xlsx", "xlsm", "csv"], with_data=True)
            if files:
                chosen.update(name=files[0].name, data=files[0].bytes)
                field.value = files[0].name
                page.update()

        return chosen, ft.Row([field, ft.OutlinedButton("Browse", on_click=browse)])

    def load(chosen):
        if not chosen:
            raise ValueError("Choose a data file first.")
        # The extension tells whether the file is Excel or CSV.
        return read_bytes(chosen["name"], chosen["data"])

    def action(label, status, work):
        """A button that runs `work` and shows its message or error."""
        async def click(e):
            button.disabled, status.value = True, "Working..."
            page.update()
            try:
                status.value = await work()
            except Exception as error:
                status.value = f"Error: {error}"
            button.disabled = False
            page.update()

        button = ft.FilledButton(label, on_click=click)
        return button

    def note(extra):
        return ft.Text("Note: the file must contain these column names: "
                       + ", ".join(config.FEATURES + extra) + ".", italic=True)

    # Tab 1: single prediction
    inputs = [ft.TextField(label=label, value=str(value),
                           keyboard_type=ft.KeyboardType.NUMBER)
              for label, value in zip(LABELS, DEFAULTS)]
    single_status = ft.Text(size=18)

    async def predict_single():
        values = {n: float(f.value.replace(",", ".")) for n, f in zip(config.FEATURES, inputs)}
        row = (await run(predict_table, pd.DataFrame([values]))).iloc[0]
        text = f"Predicted strength: {row[config.PREDICTION]:.2f} MPa"
        if row["out_of_range"]:
            text += "\nWarning: a value is outside the training range."
        return text

    # Tab 2: batch prediction
    batch_file, batch_row = file_chooser()
    batch_status = ft.Text()

    async def predict_batch():
        table = await run(predict_table, load(batch_file))
        source = Path(batch_file["name"])
        suffix = ".csv" if source.suffix.lower() == ".csv" else ".xlsx"
        buffer = io.BytesIO()
        if suffix == ".csv":
            table.to_csv(buffer, index=False)
        else:
            table.to_excel(buffer, index=False)
        saved = await picker.save_file(file_name=f"{source.stem}_predictions{suffix}",
                                       src_bytes=buffer.getvalue())
        if not page.web and not saved:
            return "Saving was cancelled."
        return f"{len(table)} rows predicted and saved."

    # Tab 3: model evaluation
    test_file, test_row = file_chooser()
    folder = ft.TextField(label="Report folder", read_only=True, expand=True)
    eval_status = ft.Text()
    tolerance = ft.TextField(label="Error tolerance (MPa)",
                             hint_text=f"Default: {DEFAULT_TOLERANCE:g}",
                             keyboard_type=ft.KeyboardType.NUMBER)
    share = ft.TextField(label="Required share of mixes within tolerance (%)",
                         hint_text=f"Default: {DEFAULT_SHARE_PERCENT:g}",
                         keyboard_type=ft.KeyboardType.NUMBER)

    async def report(df, output):
        """Run the report with the thresholds chosen by the user."""
        limit = read_threshold(tolerance, DEFAULT_TOLERANCE, 1000, "Error tolerance")
        percent = read_threshold(share, DEFAULT_SHARE_PERCENT, 100, "Required share")
        async with EVALUATION_LOCK:
            config.TOLERANCE_MPA, config.MIN_SHARE = limit, percent / 100
            return await run(generate_report, df, test_file["name"], output)

    async def choose_folder(e):
        folder.value = await picker.get_directory_path() or folder.value
        page.update()

    async def evaluate_model():
        df = validate(load(test_file), require_target=True)
        if len(df) <= config.MIN_SAMPLES:
            raise ValueError(f"The test file needs more than {config.MIN_SAMPLES} rows "
                             f"(found {len(df)}).")
        if page.web:  # browsers cannot write to a folder: download a ZIP instead
            with tempfile.TemporaryDirectory() as temp:
                result = await report(df, temp)
                buffer = io.BytesIO()
                with zipfile.ZipFile(buffer, "w") as archive:
                    for path in Path(temp).iterdir():
                        archive.write(path, path.name)
            await picker.save_file(file_name="evaluation_report.zip",
                                   src_bytes=buffer.getvalue())
            where = "Report downloaded as a ZIP file."
        else:
            if not folder.value:
                raise ValueError("Choose the report folder first.")
            result = await report(df, folder.value)
            where = f"Report saved in {folder.value}"
        verdict = result["verdict"]
        return f"{verdict.title}\n{verdict.detail}\n{where}"

    folder_row = ft.Row([folder, ft.OutlinedButton("Choose folder", on_click=choose_folder)],
                        visible=not page.web)

    # Tab 4: mix design (inverse calculation)
    design = {key: ft.TextField(label=label, value=value,
                                keyboard_type=ft.KeyboardType.NUMBER)
              for key, label, value in [
                  ("age", "Age (days)", "28"),
                  ("target", "Desired compressive strength (MPa)", "40"),
                  ("volume", "Concrete volume (m³)", "1"),
                  ("cement", "Cement for this volume (kg), optional", "")]}
    design_status = ft.Text(selectable=True)

    async def find_mixes():
        values = {key: float(f.value.replace(",", ".")) if f.value.strip() else None
                  for key, f in design.items()}
        if None in (values["age"], values["target"], values["volume"]):
            raise ValueError("Age, strength and volume are required.")
        mixes = await run(design_mix, values["age"], values["target"],
                          values["volume"], values["cement"])
        blocks = []
        for number, mix in enumerate(mixes, 1):
            lines = [f"{label.split(' (')[0]}: {mix['quantities'][name]:.1f} kg"
                     for name, label in zip(config.DOSAGES, LABELS)]
            blocks.append("\n".join(
                [f"Proposal {number}: {mix['strength']:.1f} MPa predicted, "
                 f"water/binder {mix['wb']:.2f}", *lines]))
        return "\n\n".join(blocks) + "\n\nTrial batches and crushing tests are mandatory."

    tabs = {
        "Single prediction": [*inputs, action("Predict strength", single_status, predict_single),
                              single_status],
        "Batch prediction": [note([]), batch_row,
                             action("Run prediction", batch_status, predict_batch), batch_status],
        "Model evaluation": [
            ft.Text(f"Check whether the model suits your concrete. Use a test file with "
                    f"more than {config.MIN_SAMPLES} rows of measured strengths."),
            note([config.TARGET]), test_row, folder_row, tolerance, share,
            action("Start evaluation", eval_status, evaluate_model), eval_status],
        "Mix design": [
            ft.Text("Find quantities for a desired strength. Leave cement empty to "
                    "calculate all 7 quantities."),
            *design.values(), action("Find mixes", design_status, find_mixes), design_status],
    }
    views = [ft.Container(ft.Column(c, scroll=ft.ScrollMode.AUTO, spacing=12), padding=16)
             for c in tabs.values()]
    page.add(ft.SafeArea(expand=True, content=ft.Tabs(
        length=len(tabs), expand=True, content=ft.Column(expand=True, controls=[
            ft.TabBar(tabs=[ft.Tab(label=name) for name in tabs]),
            ft.TabBarView(expand=True, controls=views)]))))


ft.run(main)
