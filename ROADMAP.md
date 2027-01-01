# Roadmap: From Notebooks to ESP32-S3 N16R8

## Phase 1: Research
- [x] Build the original notebook
- [x] Engineer the input features and apply Yeo-Johnson scaling
- [x] Use the trained 10-fold ensemble
- [x] Export reference predictions

## Phase 2: Python Package
- [x] Refactor the notebooks into modules
- [x] Add data import and export
- [x] Add evaluation and reporting
- [x] Add non-regression tests

## Phase 3: Applications
- [x] Build the Flet app: single, batch, evaluation and mix design tabs
- [x] Build and install the Windows application
- [x] Run automated tests on Linux, Windows and macOS (Intel)
- [ ] Build the Linux and macOS applications

## Phase 4: ESP32-S3 N16R8 Port
- [x] Get and test the board (44 pins, 16 MB Flash, 8 MB PSRAM)
- [x] Export the models and scaling parameters
- [x] Port single prediction and mix design to C++
- [x] Compare the results with Python

## Phase 5: Device Interface
- [x] Wire the keypad and LCD1602
- [x] Build the input and result menus
- [x] Display out-of-range warnings
- [x] Test the complete device