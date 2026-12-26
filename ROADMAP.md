# Roadmap

Goal: a practical decision-support tool for concrete plants and precast producers.

## Done
- [x] 10-fold ANN ensemble and original notebook
- [x] Lean prediction and evaluation notebook with PDF report
- [x] Modular Python package (`source_files_app/`)
- [x] PyTest suite (18 tests), including non-regression on 20 predictions

## Phase 1: Consolidation
- [ ] Use the same verdict criteria in the notebook and the package
- [ ] Run the tests automatically with GitHub Actions (Windows, Linux, macOS)

## Phase 2: Model reliability
- [ ] Analyze the largest errors and the sensitivity to small dosage changes
- [ ] Remove overlaps between evaluation files and training data
- [ ] Fix acceptance criteria before testing, then validate on unseen laboratory data

## Phase 3: Applications (Flet)
- [ ] Windows application and `.exe`, tested on a PC without Python
- [ ] Show the verdict in the interface
- [ ] Linux and macOS builds
- [ ] Check library compatibility, then build for Android, iOS and the web

## Phase 4: Laboratory pilots
- [ ] Demonstrate to engineers and collect feedback
- [ ] Agree in writing on data ownership and confidentiality
- [ ] Retrain and validate on each laboratory's data (never commit that data)

## Phase 5: Arduino Uno prototype
- [ ] Export weights, masks and scaler parameters to an SD card
- [ ] C++ forward pass reading weights in small blocks (2 KB SRAM)
- [ ] Single-value prediction, compared with the PC results

## Later research
- [ ] Ultrasonic pulse velocity and acoustic signals
- [ ] Image-based crack and porosity analysis
