# Heart Risk Predictor

A Flask web app that connects an HTML/CSS/JavaScript frontend to your saved KNN heart prediction model.

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

If you only have Python 3.14 installed locally, use:

```bash
pip install -r requirements-local-python314.txt
python app.py
```

The deployed app should use Python 3.11 from `runtime.txt`, because the model was trained with scikit-learn 1.6.1.

## Deploy on Render

1. Push this folder to a GitHub repository.
2. Create a new Render Web Service from that repository.
3. Use these settings:
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn app:app`
   - Runtime: Python 3
4. Deploy.

The `model/` folder must be included because it contains `KNN_heart.pkl`, `scaler.pkl`, and `columns.pkl`.
