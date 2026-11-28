# SmartMart Prediction Engine

Streamlit front end and Flask prediction API for the SmartMart Prediction Engine, built by AI Experts Extreme (AIEE) for SAIT ARTI404. The site has four pages: Home, Explore, Predict, and Model & About. Estimates come from a gradient boosting model served by the Flask API in `api/`, which loads it with PyCaret. See [CHANGELOG.md](CHANGELOG.md) for recent changes.

The site logo lives in `images/` (`logo.svg`, `logo.png`, and `favicon.png` for the browser tab).

## Requirements

- Python 3.11 or newer
- pip

## Setup

From this folder, create a virtual environment and install dependencies:

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
pip install -r requirements.txt -r api/requirements.txt
```

macOS / Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt -r api/requirements.txt
```

## Run

The site and the API are two programs. Start each in its own terminal, from this folder, with the virtual environment active.

Terminal 1, the API:

```bash
python api/app.py
```

Terminal 2, the site:

```bash
streamlit run app.py
```

The site opens in your browser, usually at http://localhost:8501. It calls the API at `http://127.0.0.1:5000/predict`. To use a different address, copy `.env.example` to `.env` and edit `API_URL`.

## API

`POST /predict` takes a JSON object:

```json
{
  "Item_Weight": 9.3,
  "Item_Fat_Content": "Low Fat",
  "Item_Visibility": 0.016,
  "Item_Type": "Dairy",
  "Item_MRP": 249.81,
  "Item_Category": "Food",
  "Outlet_Type": "Supermarket Type1",
  "Outlet_Size": "Medium",
  "Outlet_Location_Type": "Tier 1",
  "Outlet_Establishment_Year": 1999
}
```

It returns `Item_Outlet_Sales`, `range_low`, and `range_high`. Invalid input returns status 422 with the reason for each field. Allowed item combinations are in `api/rules.py`; numeric limits are in `api/app.py`.

## Tests

```bash
python -m unittest discover tests
```

## Replacing the model

Save the new pipeline as `api/gbr_item_sales.pkl`, match the `scikit-learn` version in `api/requirements.txt`, then run `scripts/build_model_data.py` (instructions are at the top of that file). Check the wording in `content.py`, the metrics for the other models, and the expected figure in `tests/test_api.py`.
