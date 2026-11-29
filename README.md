# SmartMart Prediction Engine — Backend API

Flask API serving the PyCaret gradient boosting model (`gbr_item_sales.pkl`) for predicting SmartMart item outlet sales.

## Prerequisites

- Python 3.11+
- `pip`
- Trained model file `gbr_item_sales.pkl` located in this directory (`backend/`)

## Setup

From the `backend/` directory, create and activate a virtual environment, then install dependencies:

```bash
python -m venv .venv
```

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

> **Note:** `requirements.txt` pins `pycaret==4.0.0a8` (pre-release) and `scikit-learn==1.9.1` to match the environment used to serialize `gbr_item_sales.pkl`.

## Running the App

Make sure you are in the `backend/` directory (so `load_model("gbr_item_sales")` can find `gbr_item_sales.pkl`) with your virtual environment activated, then start the Flask server:

```bash
flask --app app run
```

By default, the API listens on `http://127.0.0.1:5000`.

To specify a custom host, port, or debug mode:

```bash
flask --app app run --host 0.0.0.0 --port 5000 --debug
```

## API Reference

### `POST /predict`

Predicts `Item_Outlet_Sales` for a single item and outlet configuration.

- **URL:** `/predict`
- **Method:** `POST`
- **Headers:** `Content-Type: application/json`

#### Request Body

All fields below are required.

| Field | Type | Validation / Allowed Values |
| --- | --- | --- |
| `Item_Weight` | number | `>= 0` |
| `Item_Visibility` | number | `0` to `1` (inclusive) |
| `Item_MRP` | number | `>= 0` |
| `Outlet_Establishment_Year` | integer | `1900` to current year (inclusive) |
| `Item_Fat_Content` | string | `Low Fat`, `Non-Edible`, `Regular` |
| `Item_Type` | string | `Baking Goods`, `Breads`, `Breakfast`, `Canned`, `Dairy`, `Frozen Foods`, `Fruits and Vegetables`, `Hard Drinks`, `Health and Hygiene`, `Household`, `Meat`, `Others`, `Seafood`, `Snack Foods`, `Soft Drinks`, `Starchy Foods` |
| `Item_Category` | string | `Drinks`, `Food`, `Non-Consumable` |
| `Outlet_Size` | string | `High`, `Medium`, `Small` |
| `Outlet_Location_Type` | string | `Tier 1`, `Tier 2`, `Tier 3` |
| `Outlet_Type` | string | `Grocery Store`, `Supermarket Type1`, `Supermarket Type2`, `Supermarket Type3` |

Before passing the input to the model, the endpoint automatically computes three derived features:
- `Outlet_Age`: `current_year - Outlet_Establishment_Year`
- `Visibility_Zero`: `1` if `Item_Visibility == 0`, otherwise `0`
- `MRP_Bins`: `Low` (`<= 70`), `Medium` (`<= 140`), `High` (`<= 200`), or `Very High` (`> 200`)

#### Example Request

```bash
curl -X POST http://127.0.0.1:5000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "Item_Weight": 9.3,
    "Item_Fat_Content": "Low Fat",
    "Item_Visibility": 0.016,
    "Item_Type": "Dairy",
    "Item_MRP": 249.81,
    "Item_Category": "Food",
    "Outlet_Size": "Medium",
    "Outlet_Location_Type": "Tier 1",
    "Outlet_Type": "Supermarket Type1",
    "Outlet_Establishment_Year": 1999
  }'
```

#### Responses

**`200 OK`** — Returns the predicted sales figure rounded to 2 decimal places:

```json
{
  "Item_Outlet_Sales": 3735.14
}
```

**`400 Bad Request`** — Request body is missing, invalid JSON, or not a JSON object:

```json
{
  "error": "Request body must be a JSON object"
}
```

**`422 Unprocessable Entity`** — One or more fields failed validation:

```json
{
  "error": "Invalid input",
  "details": {
    "Item_MRP": "must be >= 0",
    "Outlet_Size": "must be one of ['High', 'Medium', 'Small']"
  }
}
```

**`4xx` (e.g., `404 Not Found`, `405 Method Not Allowed`)** — Handled HTTP errors:

```json
{
  "error": "Method Not Allowed",
  "details": "The method is not allowed for the requested URL."
}
```

**`500 Internal Server Error`** — Model inference failure or unhandled exception:

```json
{
  "error": "Prediction failed"
}
```
