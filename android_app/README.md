# Concrete Strength Prediction: Android application

Flet version of `flet_app` for Android. Same models and the same four tabs, with scikit-learn replaced by NumPy (`scaler.py`, parameters in `src/scaler/scalers.json`).

## Storage
The app asks for no storage permission. Data files are chosen in the Android file picker, and results are saved through the system "Save as" window.

## Test on a PC
```
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest
flet run src/main.py
```

## Build a test APK
Enable Windows Developer Mode, install Git, then run `flet build apk -v` in this folder. Flet downloads Flutter, the JDK and the Android SDK if they are missing. Copy the APK from `build/apk` to the phone and open it.

Check on the phone: the four tabs, CSV and Excel import, saving the batch file, saving the PDF and the ZIP.

## Build for Google Play
Create an upload key once. Keep it and its password private and backed up, outside the repository.
```
keytool -genkey -v -keystore $env:USERPROFILE\upload-keystore.jks -storetype JKS -keyalg RSA -keysize 2048 -validity 10000 -alias upload
$env:FLET_ANDROID_SIGNING_KEY_STORE="$env:USERPROFILE\upload-keystore.jks"
$env:FLET_ANDROID_SIGNING_KEY_STORE_PASSWORD="your password"
flet build aab
```
The app bundle is written to `build/aab`. Increase `build_number` in `pyproject.toml` before each new upload.

## Updating the models
Copy the new files to `src/model`. New scalers must be exported to `src/scaler/scalers.json`.
