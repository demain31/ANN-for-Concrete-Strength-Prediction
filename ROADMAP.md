# Roadmap

Goal: a practical decision-support tool for concrete plants and precast producers.

## Done
- [x] 10-fold ANN ensemble and original notebook
- [x] Lean prediction and evaluation notebook with PDF report
- [x] Modular Python package (`source_files_app/`)
- [x] PyTest suite (18 tests), including non-regression on 20 predictions

## Phase 1: Consolidation
- [x] Run the tests automatically with GitHub Actions (Windows, Linux, macOS)

## Phase 2: Desktop interface (PySide6)
- [x] Single prediction tab, with out-of-range warning
- [x] Batch prediction tab: Excel/CSV input and results export
- [x] Evaluation tab: verdict, errors by age, PDF report, Excel file and `verdict.json`
- [ ] Automated interface tests (`pytest-qt`)


## Phase 3: Applications (Flet)
- [ ] Windows application and `.exe`, tested on a PC without Python
- [ ] Show the verdict in the interface
- [ ] Linux and macOS builds
- [ ] Check library compatibility, then build for Android, iOS and the web

## Phase 5: Arduino Uno prototype
- [ ] Export weights, masks and scaler parameters to an SD card
- [ ] C++ forward pass reading weights in small blocks (2 KB SRAM)
- [ ] Single-value prediction, compared with the PC results

## Later research
- [ ] Ultrasonic pulse velocity and acoustic signals
- [ ] Image-based crack and porosity analysis
