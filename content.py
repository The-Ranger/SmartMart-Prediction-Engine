"""Page content. Sentences stay here. Numbers come from content_data.json."""

from __future__ import annotations

import json
from pathlib import Path

_DATA_PATH = Path(__file__).with_name("content_data.json")
_data = json.loads(_DATA_PATH.read_text(encoding="utf-8"))

_home = _data["home"]
_header = _data["explore_header"]
_sales = _data["sales_histogram"]
_preview = _data["sales_preview"]
_mrp = _data["mrp_scatter"]
_outlets = _data["outlet_type_bars"]
_totals = _data["item_type_totals"]
_averages = _data["item_type_averages"]
_quality = _data["quality"]
_predict = _data["predict_options"]
_model = _data["model"]
_fit = _data["actual_vs_predicted"]


def _money(value: float, *, approx: bool = False) -> str:
    number = abs(float(value))
    if number >= 1_000_000:
        body = f"${number / 1_000_000:.2f}M"
    elif number >= 100:
        body = f"${number:,.0f}"
    else:
        body = f"${number:,.2f}"
    return f"~{body}" if approx else body


def _share(value: float, peak: float) -> str:
    share = float(value) / peak * 100
    if abs(share - 100) < 0.05:
        return "100%"
    return f"{share:.1f}%"


def _gap_text(gaps: list[dict]) -> str:
    parts = []
    for gap in gaps:
        if gap["missing"] == gap["total"]:
            parts.append(f"{gap['outlet']} (every row)")
        else:
            parts.append(f"{gap['outlet']} ({gap['missing']:,} of {gap['total']:,})")
    return ", ".join(parts)


def _outlet_rows(rows: list[dict]) -> list[dict]:
    peak = rows[0]["value"] if rows else 1
    built = []
    last = len(rows) - 1
    for index, row in enumerate(rows):
        outlets = row["outlets"]
        if index == 0:
            note, tone = f"Highest ({', '.join(outlets)})", "positive"
        elif index == last:
            note, tone = f"Lowest ({', '.join(outlets)})", "negative"
        else:
            note = f"{len(outlets)} outlets" if len(outlets) > 1 else outlets[0]
            tone = "primary"
        built.append(
            {
                "name": row["name"],
                "value": row["value"],
                "display": _money(row["value"], approx=True),
                "note": note,
                "share": _share(row["value"], peak),
                "tone": tone,
            }
        )
    return built


def _ranked(rows: list[dict]) -> list[dict]:
    return [
        {"name": row["name"], "value": row["value"], "display": _money(row["value"])}
        for row in rows
    ]


def _quality_block(quality: dict) -> dict:
    rows = quality["rows"]
    issues = []
    notes = []
    if quality["weight_missing"]:
        where = _gap_text(quality["weight_gaps"])
        issues.append(
            {
                "feature": "Item_Weight",
                "badge": f"{quality['weight_missing'] / rows:.1%} Missing",
                "headline": f"{quality['weight_missing']:,} missing",
                "detail": f"Missing in {where}.",
                "remediation": "Filled with the mean weight of the same product, then the overall median.",
            }
        )
        notes.append(f"Item weight is missing in {where}.")
    if quality["size_missing"]:
        where = _gap_text(quality["size_gaps"])
        issues.append(
            {
                "feature": "Outlet_Size",
                "badge": f"{quality['size_missing'] / rows:.1%} Missing",
                "headline": f"{quality['size_missing']:,} missing",
                "detail": f"Missing in {where}.",
                "remediation": "Filled with the most common size for the same store type.",
            }
        )
        notes.append(f"Outlet size is missing in {where}.")
    if quality["visibility_zeros"]:
        issues.append(
            {
                "feature": "Item_Visibility",
                "badge": f"{quality['visibility_zeros'] / rows:.1%} Zero",
                "headline": f"{quality['visibility_zeros']:,} zero values",
                "detail": f"{quality['visibility_zeros']:,} of {rows:,} rows have visibility 0.",
                "remediation": "Kept as recorded, and flagged with an added Visibility_Zero input.",
            }
        )
    return {
        "issues": issues,
        "note_title": "Missingness by outlet" if notes else "",
        "note": " ".join(notes),
    }


def _cleaning(model: dict) -> list[dict]:
    labels = [item for item in model["fat_labels"] if item["mapped_to"]]
    mapped = sum(item["count"] for item in labels)
    steps = [
        {
            "kind": "Categorical",
            "title": "Fat content labels",
            "problem": f"{mapped:,} rows use LF, low fat, or reg.",
            "treatment": ". ".join(
                f"{item['label']} ({item['count']:,}) mapped to {item['mapped_to']}" for item in labels
            ) + ".",
            "result": "Two values remain: Low Fat and Regular.",
        },
        {
            "kind": "Missing values",
            "title": "Item weight",
            "problem": f"{model['weight_missing']:,} rows have no weight.",
            "treatment": "Filled with the mean weight of the same Item_Identifier, then the overall median.",
            "result": f"{model['weight_missing']:,} weights filled.",
        },
        {
            "kind": "Missing values",
            "title": "Outlet size",
            "problem": f"{model['size_missing']:,} sizes are missing: {_gap_text(model['size_gaps'])}.",
            "treatment": "Filled with the most common size for the same Outlet_Type.",
            "result": "All three affected stores were filled as Small.",
        },
        {
            "kind": "Numeric zero",
            "title": "Visibility zeros",
            "problem": f"{model['visibility_zeros']:,} rows have visibility 0.",
            "treatment": "The zero is kept and a Visibility_Zero flag is added.",
            "result": f"{model['visibility_zeros']:,} rows flagged.",
        },
        {
            "kind": "New inputs",
            "title": "Engineered features",
            "problem": "Some useful signals are not columns in the raw file.",
            "treatment": (
                "Outlet_Age is 2013 minus the establishment year. Item_Category comes from the "
                "item ID prefix. MRP_Bins groups price into four bands."
            ),
            "result": "Outlet_Age replaces the establishment year.",
        },
    ]
    for index, step in enumerate(steps, start=1):
        step["step"] = f"{index:02d}"
    return steps


def _importance_rows(importances: list[dict]) -> list[dict]:
    return [
        {
            "name": row["name"],
            "value": row["value"],
            "display": "<0.1%" if row["value"] < 0.001 else f"{row['value']:.1%}",
        }
        for row in importances
    ]


_r2 = _home["r_squared"]
_outlet_rows = _outlet_rows(_outlets)
_importances = _importance_rows(_model["importances"])
_share_of = {row["name"]: row["value"] for row in _model["importances"]}
_store_share = _share_of["Outlet_Type"] + _share_of["Outlet_Size"] + _share_of["Outlet_Age"]

HOME = {
    "hero_eyebrow": "Regression Analytics Platform",
    "hero_subtitle": (
        "Pick a product and a store, get a sales estimate from a gradient boosting model "
        f"built on {_home['rows']:,} historical records."
    ),
    "stats": [
        {"label": "Target Variable", "value": "Item_Outlet_Sales ($)"},
        {"label": "Dataset", "value": f"{_home['rows']:,} Rows ({_home['products']:,} Products)"},
        {"label": "Algorithm", "value": "Gradient Boosting"},
        {
            "label": "Test Fit",
            "value": f"R²: {_r2:.2f}",
            "tone": "positive" if _r2 > 0 else "negative" if _r2 < 0 else "neutral",
        },
    ],
    "explore_preview": {"mean_label": f"μ = {_money(_preview['mean'])}", "bins": _preview["bins"]},
    "predict_preview": {
        "predicted_sales": _home["predicted_sales"],
        "badge": f"{_home['outlet_location_type']} {_home['outlet_size']}",
    },
    "model_preview": {"rmse_label": f"RMSE: {_home['rmse']:,.0f}", "points": _home["preview_points"]},
    "steps": [
        {
            "title": "Describe the item and store",
            "body": "Enter the product type, fat content, weight, shelf visibility, and price, then pick one of the stores in the data.",
        },
        {
            "title": "Boosted decision trees",
            "body": (
                f"{_model['trees']} small decision trees add up to the estimate. In training, each "
                "new tree was built to correct the errors left by the ones before it."
            ),
        },
        {
            "title": "Estimate and range",
            "body": "A dollar sales estimate, with the range that held 90% of actual sales for similar estimates in testing.",
        },
    ],
}

EXPLORE = {
    "eyebrow": "Exploratory Data Analysis",
    "title": "What the training data shows",
    "subtitle": (
        f"{_header['products']:,} products in {_header['rows']:,} rows across "
        f"{_header['outlets']} outlets in train.csv."
    ),
    "dataset_note": f"train.csv ({_header['rows']:,} observations)",
    "pills": [
        {"label": f"{_header['columns']} Columns"},
        {"label": f"{_header['outlets']} Outlets"},
        {"label": "Target: Item_Outlet_Sales"},
    ],
    "sales_shape": {
        "mean": _sales["mean"],
        "median": _sales["median"],
        "minimum": _sales["minimum"],
        "maximum": _sales["maximum"],
        "skew_note": f"Skew {_sales['skew']:+.2f}",
        "min_note": f"{_sales['minimum_item_type']} · {_sales['minimum_outlet_type']}",
        "max_note": f"{_sales['maximum_item_type']} · {_sales['maximum_outlet_type']}",
        "insight": (
            f"Mean {_money(_sales['mean'])}, median {_money(_sales['median'])}, "
            f"with a maximum of {_money(_sales['maximum'])}."
        ),
        "histogram": _sales["histogram"],
    },
    "mrp_scatter": {
        "correlation": _mrp["correlation"],
        "subtitle": f"Linear correlation is {_mrp['correlation']:+.2f}.",
        "footnote": f"Correlation: {_mrp['correlation']:+.2f}.",
        "points": _mrp["points"],
    },
    "outlet_types": {
        "subtitle": (
            f"{_outlet_rows[0]['name']} averages {_outlet_rows[0]['display']} per item. "
            f"{_outlet_rows[-1]['name']} averages {_outlet_rows[-1]['display']}."
        ),
        "footnote": "Shares compare each outlet type's average with the highest average.",
        "rows": _outlet_rows,
    },
    "category_note": "Totals favor categories with more rows. Average sales show what a typical product in that category sells.",
    "item_type_totals": {
        "badge": f"Top {len(_totals)}",
        "subtitle": "Item types with the largest total sales.",
        "rows": _ranked(_totals),
    },
    "item_type_averages": {
        "badge": "Per-product mean",
        "subtitle": "Item types with the highest average sales per row.",
        "rows": _ranked(_averages),
    },
    "quality": _quality_block(_quality),
}

PREDICT_OPTIONS = {
    "model_name": "Gradient Boosting Regressor",
    "r_squared": _fit["r_squared"],
    "mean_sales": _home["mean"],
    "numeric": _predict,
}

MODEL = {
    "eyebrow": "Production model spec",
    "updated": "Gradient boosting · train.csv",
    "title": "About the model",
    "subtitle": "How the model was trained, how well it does, and how the data was prepared.",
    "validation_status": f"Holdout {_model['holdout_fraction']:.0%}",
    "diagnostics_note": f"Held-out test slice (N = {_model['holdout_rows']:,})",
    "setup": {
        "library": "scikit-learn",
        "algorithm": "Gradient Boosting Regressor",
        "algorithm_note": (
            f"{_model['trees']} trees, depth {_model['max_depth']}, learning rate "
            f"{_model['learning_rate']}. Chosen over linear regression (test R² 0.578) "
            "and random forest (0.560)."
        ),
        "training_records": f"{_model['train_rows']:,} Records",
        "training_note": (
            f"80% of the {_model['rows']:,} rows in train.csv, random seed 42. "
            f"The other {_model['holdout_rows']:,} rows are for testing."
        ),
        "target": "Item_Outlet_Sales",
        "target_note": "Sales column in train.csv.",
        "loss": "Squared error",
        "loss_note": (
            "Numbers are standardized and categories one-hot encoded, giving "
            f"{_model['encoded_columns']} columns."
        ),
        "features": [
            {"name": name, **({"primary": True} if name == "Item_MRP" else {})}
            for name in _model["features"]
        ],
        "excluded_badge": "Left out",
        "excluded": [
            {
                "name": "Item_Identifier",
                "detail": f"{_model['products']:,} unique keys",
                "reason": "Only its two-letter prefix is used, to set Item_Category.",
            },
            {
                "name": "Outlet_Identifier",
                "detail": f"{_model['outlets']} stores",
                "reason": "Stores are described by their type, size, location, and age.",
            },
            {
                "name": "Outlet_Establishment_Year",
                "detail": "Replaced",
                "reason": "The model uses Outlet_Age instead.",
            },
        ],
        "exclusion_note": "An ID only labels a row. The model learns from the attributes behind it.",
    },
    "metrics": [
        {
            "label": "Coefficient of Determination",
            "value": f"{_fit['r_squared']:.3f}",
            "badge": "R²",
            "tone": "positive" if _fit["r_squared"] > 0 else "negative" if _fit["r_squared"] < 0 else "neutral",
            "subtitle": f"{_fit['r_squared'] * 100:.1f}% of holdout variance explained",
            "note": f"Holdout R² is {_fit['r_squared']:.3f}.",
        },
        {
            "label": "Mean Absolute Error (MAE)",
            "value": _money(_fit["mae"]),
            "badge": "MAE",
            "tone": "neutral",
            "subtitle": "Average absolute error on the holdout",
            "note": f"Holdout MAE is {_money(_fit['mae'])}.",
        },
        {
            "label": "Root Mean Squared Error (RMSE)",
            "value": _money(_fit["rmse"]),
            "badge": "RMSE",
            "tone": "neutral",
            "subtitle": f"{_fit['rmse'] / _fit['mae']:.2f} times MAE",
            "note": f"Holdout RMSE is {_money(_fit['rmse'])}.",
        },
    ],
    "scatter": {
        "title": "Actual sales vs. predicted sales",
        "subtitle": f"Held-out rows (N = {_fit['holdout_rows']:,}).",
        "axis_max": _fit["axis_max"],
        "note": "Errors grow with the size of the estimate, so higher estimates have wider ranges.",
        "points": _fit["points"],
    },
    "importance_note": (
        "Share of the model's error reduction credited to each input. It shows how much an input "
        "matters, not whether it raises or lowers sales."
    ),
    "importances": _importances,
    "takeaways": [
        {"title": "Item price", "body": f"Item_MRP carries {_share_of['Item_MRP']:.0%} of the importance."},
        {"title": "The store", "body": f"Store type, size, and age add up to {_store_share:.0%}."},
        {
            "title": "Fat content and item type",
            "body": "Each carries less than 1%, so changing them barely moves an estimate.",
        },
    ],
    "cleaning_note": "Applied before training",
    "cleaning": _cleaning(_model),
    "about": {
        "course": "SAIT ARTI404",
        "title": "About this project",
        "team": "AI Experts Extreme (AIEE)",
        "members": ["Haylegebrel Gashaw", "Youssef Ghaly", "Carl Forrest"],
        "dataset": "Kaggle Big Mart Sales",
    },
}
