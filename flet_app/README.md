# Concrete Strength Prediction (Flet)

## Setup (Windows)
1. Install Python 3.12 (64-bit) from python.org and tick "Add python.exe to PATH".
2. Open a terminal in this folder:

       py -3.12 -m venv .venv
       .venv\Scripts\activate
       pip install -r requirements.txt

## Run
    pytest
    flet run src/main.py          (desktop window)
    flet run --web src/main.py    (browser)

On macOS/Linux use `python3 -m venv .venv` and `source .venv/bin/activate`.

## Status of other targets
Only desktop and server-side web are expected to work. Android, iOS and static web
builds depend on scikit-learn 1.6.1 being available for Flet and are not verified.
