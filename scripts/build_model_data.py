"""Rebuild the model numbers shown on the site from the saved model.

Writes the model sections of content_data.json and api/error_bands.json.
train.csv is not kept on this branch. To get it from Git history (Git Bash):

    git show 209ca06:train.csv > train.csv

Then, with api/requirements.txt installed:

    python scripts/build_model_data.py train.csv

The cleaning below repeats the model notebook
(DATA440_Grp1.Phase3_BigMart_Modeling_FINAL.ipynb, commit 209ca06).
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from pycaret import load_model
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "api"))

from rules import DATA_YEAR, OUTLETS  # noqa: E402

BAND_EDGES = (1000, 2000, 3000, 4000)
SAMPLE_OUTLET = "OUT049"


def prepare(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["Item_Fat_Content"] = df["Item_Fat_Content"].replace(
        {"LF": "Low Fat", "low fat": "Low Fat", "reg": "Regular"}
    )
    mean_weight = df.groupby("Item_Identifier")["Item_Weight"].transform("mean")
    df["Item_Weight"] = df["Item_Weight"].fillna(mean_weight)
    df["Item_Weight"] = df["Item_Weight"].fillna(df["Item_Weight"].median())
    size_mode = df.groupby("Outlet_Type")["Outlet_Size"].agg(
        lambda x: x.mode()[0] if not x.mode().empty else "Medium"
    )
    df["Outlet_Size"] = df["Outlet_Size"].fillna(df["Outlet_Type"].map(size_mode))
    df["Outlet_Age"] = DATA_YEAR - df["Outlet_Establishment_Year"]
    df["Item_Category"] = df["Item_Identifier"].str[:2].map(
        {"FD": "Food", "DR": "Drinks", "NC": "Non-Consumable"}
    )
    df["Visibility_Zero"] = (df["Item_Visibility"] == 0).astype(int)
    df["MRP_Bins"] = pd.cut(
        df["Item_MRP"], bins=[0, 70, 140, 200, 300], labels=["Low", "Medium", "High", "Very High"]
    ).astype(str)
    return df


def error_bands(actual: np.ndarray, predicted: np.ndarray) -> list[dict]:
    errors = actual - predicted
    bands = []
    lower = -np.inf
    for upper in (*BAND_EDGES, np.inf):
        inside = errors[(predicted >= lower) & (predicted < upper)]
        low, high = np.quantile(inside, [0.05, 0.95])
        bands.append(
            {
                "below": None if np.isinf(upper) else upper,
                "rows": int(inside.size),
                "low_error": round(float(low), 2),
                "high_error": round(float(high), 2),
            }
        )
        lower = upper
    return bands


def importances(model) -> list[dict]:
    """Add the one-hot columns of each input back together."""
    names = model.named_steps["prep"].get_feature_names_out()
    values = model.named_steps["model"].feature_importances_
    inputs = sorted(model.feature_names_in_, key=len, reverse=True)
    totals = dict.fromkeys(inputs, 0.0)
    for name, value in zip(names, values):
        column = name.split("__", 1)[1]
        source = next(i for i in inputs if column == i or column.startswith(i + "_"))
        totals[source] += float(value)
    ranked = sorted(totals.items(), key=lambda item: item[1], reverse=True)
    return [{"name": str(name), "value": round(value, 5)} for name, value in ranked]


def spread(series: pd.Series) -> dict:
    return {
        "min": round(float(series.min()), 3),
        "max": round(float(series.max()), 3),
        "mean": round(float(series.mean()), 3),
        "median": round(float(series.median()), 3),
    }


def main(train_path: str) -> None:
    df = prepare(pd.read_csv(train_path))
    model = load_model(ROOT / "api" / "gbr_item_sales")
    columns = [str(name) for name in model.feature_names_in_]
    x_train, x_test, _, y_test = train_test_split(
        df[columns], df["Item_Outlet_Sales"], test_size=0.2, random_state=42
    )
    actual = y_test.to_numpy()
    predicted = model.predict(x_test)
    # The API never returns a negative figure, so score what users actually see.
    shown = np.clip(predicted, 0, None)

    data_path = ROOT / "content_data.json"
    data = json.loads(data_path.read_text(encoding="utf-8"))
    # Metrics use the unclipped model output so they match the notebook.
    r_squared = round(float(r2_score(actual, predicted)), 3)
    mae = round(float(mean_absolute_error(actual, predicted)), 2)
    rmse = round(float(mean_squared_error(actual, predicted) ** 0.5), 2)
    points = [
        {"actual": round(float(a), 2), "predicted": round(float(p), 2)}
        for a, p in zip(actual, shown)
    ]
    axis_max = round(float(max(actual.max(), shown.max())), 2)

    booster = model.named_steps["model"]
    kept = (
        "rows", "products", "outlets", "columns", "fat_labels", "weight_missing",
        "weight_gaps", "size_missing", "size_gaps", "visibility_zeros",
    )
    data["model"] = {
        **{key: data["model"][key] for key in kept},
        "train_rows": len(x_train),
        "holdout_rows": len(x_test),
        "holdout_fraction": 0.2,
        "r_squared": r_squared,
        "mae": mae,
        "rmse": rmse,
        "features": columns,
        "encoded_columns": len(model.named_steps["prep"].get_feature_names_out()),
        "trees": int(booster.n_estimators),
        "max_depth": int(booster.max_depth),
        "learning_rate": float(booster.learning_rate),
        "importances": importances(model),
    }
    data["actual_vs_predicted"] = {
        "r_squared": r_squared,
        "mae": mae,
        "rmse": rmse,
        "holdout_rows": len(x_test),
        "axis_max": axis_max,
        "points": points,
    }
    data["predict_options"] = {
        name: spread(df[name]) for name in ("Item_Weight", "Item_Visibility", "Item_MRP")
    }

    outlet_type, size, tier, year = OUTLETS[SAMPLE_OUTLET]
    sample = {
        "Item_Weight": data["predict_options"]["Item_Weight"]["median"],
        "Item_Fat_Content": "Low Fat",
        "Item_Visibility": data["predict_options"]["Item_Visibility"]["median"],
        "Item_Type": "Fruits and Vegetables",
        "Item_MRP": data["predict_options"]["Item_MRP"]["median"],
        "Outlet_Size": size,
        "Outlet_Location_Type": tier,
        "Outlet_Type": outlet_type,
        "Outlet_Age": DATA_YEAR - year,
        "Item_Category": "Food",
        "Visibility_Zero": 0,
        "MRP_Bins": "High",
    }
    order = np.argsort(actual)
    picks = order[np.linspace(0, len(order) - 1, 12).astype(int)]
    data["home"].update(
        {
            "r_squared": r_squared,
            "rmse": rmse,
            "predicted_sales": round(float(model.predict(pd.DataFrame([sample]))[0]), 2),
            "outlet_location_type": tier,
            "outlet_size": size,
            "preview_points": [
                {"x": points[i]["actual"], "y": points[i]["predicted"]} for i in picks
            ],
        }
    )
    data.pop("coefficients", None)

    data_path.write_text(json.dumps(data, separators=(",", ":")) + "\n", encoding="utf-8")
    bands = {"coverage": 0.9, "bands": error_bands(actual, shown)}
    (ROOT / "api" / "error_bands.json").write_text(
        json.dumps(bands, indent=2) + "\n", encoding="utf-8"
    )
    print(f"R2 {r_squared}  MAE {mae}  RMSE {rmse}  test rows {len(x_test)}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
