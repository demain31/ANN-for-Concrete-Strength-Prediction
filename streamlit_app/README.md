# Concrete Strength Prediction: web application

Streamlit interface with four tabs: single prediction, batch prediction,
model evaluation and mix design.

It imports the calculation code and the model files from `../flet_app/src`,
so keep both folders in the same repository.

## Run locally

From the repository root:

```
pip install -r streamlit_app/requirements.txt
streamlit run streamlit_app/streamlit_app.py
```

## Deploy on Streamlit Community Cloud

1. Push this folder to GitHub.
2. Open https://share.streamlit.io and create an app.
3. Select the repository, the `main` branch and the file `streamlit_app/streamlit_app.py`.
4. In the advanced settings, select Python 3.12.
5. Deploy.

Uploaded files are processed on the hosting server. Do not upload confidential data
unless this is acceptable to you.
