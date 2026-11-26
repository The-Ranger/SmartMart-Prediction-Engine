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

_NUMERIC = {"Item_Weight", "Item_Visibility", "Item_MRP", "Outlet_Establishment_Year"}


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
                "remediation": "The model fill uses the median weight of the same Item_Identifier.",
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
                "remediation": "The model keeps the blank size as its own level, Missing.",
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
                "remediation": "The zeros are left as recorded. The model is fit with them.",
            }
        )
    return {
        "issues": issues,
        "note_title": "Missingness by outlet" if notes else "",
        "note": " ".join(notes),
    }


def _cleaning(model: dict) -> list[dict]:
    steps = []
    labels = model["fat_labels"]
    if labels:
        mapped = sum(item["count"] for item in labels if item["mapped_to"])
        parts = []
        for item in labels:
            if item["mapped_to"]:
                parts.append(f"{item['label']} ({item['count']:,}) maps to {item['mapped_to']}")
            else:
                parts.append(f"{item['label']} ({item['count']:,}) is left unchanged")
        steps.append(
            {
                "kind": "Categorical",
                "title": "Fat content labels",
                "problem": f"{sum(item['count'] for item in labels):,} rows use a label other than Low Fat or Regular.",
                "treatment": ". ".join(parts) + ".",
                "result": f"{mapped:,} labels mapped before the fit.",
            }
        )
    if model["visibility_zeros"]:
        steps.append(
            {
                "kind": "Numeric zero",
                "title": "Visibility zeros",
                "problem": f"{model['visibility_zeros']:,} rows have visibility 0.",
                "treatment": "No replacement. The recorded zero is the model input.",
                "result": f"{model['visibility_zeros']:,} zero values kept.",
            }
        )
    if model["weight_missing"]:
        steps.append(
            {
                "kind": "Missing values",
                "title": "Item weight",
                "problem": f"{model['weight_missing']:,} rows have no weight.",
                "treatment": "Filled with the median weight of the same Item_Identifier, then the overall median.",
                "result": f"{model['weight_missing']:,} weights filled before the fit.",
            }
        )
    if model["size_missing"]:
        steps.append(
            {
                "kind": "Store nulls",
                "title": "Outlet size",
                "problem": f"{model['size_missing']:,} sizes are missing: {_gap_text(model['size_gaps'])}.",
                "treatment": "Blank size is kept as the level Missing.",
                "result": "Missing size is its own coefficient level.",
            }
        )
    for index, step in enumerate(steps, start=1):
        step["step"] = f"{index:02d}"
    return steps


def _takeaways(coefficients: list[dict]) -> list[dict]:
    top = coefficients[0]
    if top["name"] in _NUMERIC:
        body = f"Largest absolute coefficient ({top['value']:+.2f}) on a standardized input."
    else:
        body = (
            f"Largest absolute coefficient ({top['value']:+.2f}), "
            "relative to the dropped category level."
        )
    points = [{"title": top["name"], "body": body}]
    numeric = [row for row in coefficients if row["name"] in _NUMERIC]
    if numeric:
        quiet = min(numeric, key=lambda row: abs(row["value"]))
        if quiet["name"] != top["name"]:
            points.append(
                {
                    "title": quiet["name"],
                    "body": f"Smallest absolute numeric coefficient ({quiet['value']:+.2f}).",
                }
            )
    return points


def _predict_fields() -> dict:
    fields = _predict["fields"]
    visibility = fields["Item_Visibility"]
    price = fields["Item_MRP"]
    year = fields["Outlet_Establishment_Year"]
    return {
        "Item_Category": {
            "widget": "segmented",
            "options": ["Food", "Drinks", "Non-Consumable"],
            "default": "Food",
        },
        "Item_Type": {"widget": "select", **fields["Item_Type"]},
        "Item_Fat_Content": {"widget": "segmented", **fields["Item_Fat_Content"]},
        "Item_Weight": {"widget": "number", "unit": "kg", "step": 0.01, **fields["Item_Weight"]},
        "Item_Visibility": {
            "widget": "slider",
            "step": 0.001,
            "hint": "Shelf share ratio",
            "min": visibility["min"],
            "max": visibility["max"],
            "default": visibility["default"],
            "ticks": [
                f"{visibility['min']:.2f}",
                f"{visibility['mean']:.3f} mean",
                f"{visibility['max']:.2f}",
            ],
        },
        "Item_MRP": {
            "widget": "number",
            "step": 0.01,
            "min": price["min"],
            "max": price["max"],
            "default": price["default"],
            "badge": "Largest numeric coefficient"
            if _predict["largest_numeric_feature"] == "Item_MRP"
            else "",
            "help": (
                f"Observed range {_money(price['min'])} to {_money(price['max'])}. "
                f"Median {_money(price['default'])}."
            ),
        },
        "Outlet_Type": {"widget": "segmented", **fields["Outlet_Type"]},
        "Outlet_Size": {"widget": "segmented", **fields["Outlet_Size"]},
        "Outlet_Location_Type": {"widget": "segmented", **fields["Outlet_Location_Type"]},
        "Outlet_Establishment_Year": {
            "widget": "number",
            "step": 1,
            "help": "Used for the store maturity readout.",
            "min": year["min"],
            "max": year["max"],
            "default": year["default"],
        },
    }


_r2 = _home["r_squared"]
_outlet_rows = _outlet_rows(_outlets)
_shown_coefficients = _model["coefficients"][:12]

HOME = {
    "hero_eyebrow": "Regression Analytics Platform",
    "hero_subtitle": (
        "Pick a product and a store, get a sales estimate powered by linear regression on "
        f"{_home['rows']:,} historical records."
    ),
    "stats": [
        {"label": "Target Variable", "value": "Item_Outlet_Sales ($)"},
        {"label": "Training Set", "value": f"{_home['rows']:,} Rows ({_home['products']:,} Products)"},
        {"label": "Algorithm", "value": "Multivariate OLS"},
        {
            "label": "Validation Fit",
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
            "title": "Input Parameters",
            "body": "Supply item specifics (MRP, visibility, fat content, item type) and outlet attributes (tier, size, type, establishment year).",
        },
        {
            "title": "Regression Weights",
            "body": "A multivariate linear equation evaluates the trained feature coefficients, including encoded store attributes.",
        },
        {
            "title": "Attribution and Output",
            "body": "A dollar sales forecast, with a confidence interval and the features that raised or lowered it.",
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
    "model_name": "OLS Estimator",
    "r_squared": _predict["r_squared"],
    "reference_year": 2024,
    "fields": _predict_fields(),
}

MODEL = {
    "eyebrow": "Production model spec",
    "updated": "Linear regression · train.csv",
    "title": "About the model",
    "subtitle": "How the regression was fit, how well it does, and what was cleaned before training.",
    "validation_status": f"Holdout {_model['holdout_fraction']:.0%}",
    "diagnostics_note": f"Held-out test slice (N = {_model['holdout_rows']:,})",
    "setup": {
        "library": "Ordinary least squares",
        "algorithm": "Linear Regression",
        "algorithm_detail": "OLS",
        "algorithm_note": "Ordinary least squares fit on the prepared training rows.",
        "training_records": f"{_model['rows']:,} Records",
        "training_note": "Source: train.csv. Target is Item_Outlet_Sales.",
        "target": "Item_Outlet_Sales",
        "target_note": "Sales column in train.csv.",
        "loss": "Residual Sum of Squares",
        "loss_note": "Numeric inputs are standardized before the coefficients are fit.",
        "features": [
            {"name": name, **({"primary": True} if name == _model["largest_numeric_feature"] else {})}
            for name in _model["features"]
        ],
        "excluded_badge": "Left out",
        "excluded": [
            {
                "name": item["name"],
                "detail": f"{item['count']:,} unique keys" if item["name"] == "Item_Identifier" else f"{item['count']} stores",
                "reason": "Not included in the fitted features.",
            }
            for item in _model["excluded"]
        ],
        "exclusion_note": "Item_Identifier and Outlet_Identifier are in the file and are not model features.",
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
            "subtitle": f"{_fit['rmse'] / _fit['mae']:.2f} times MAE" if _fit["mae"] else "Holdout RMSE",
            "note": f"Holdout RMSE is {_money(_fit['rmse'])}.",
        },
    ],
    "scatter": {
        "title": "Actual sales vs. predicted sales",
        "subtitle": f"Held-out rows (N = {_fit['holdout_rows']:,}).",
        "axis_max": _fit["axis_max"],
        "note": f"Holdout MAE is {_money(_fit['mae'])} and RMSE is {_money(_fit['rmse'])}.",
        "points": _fit["points"],
    },
    "coefficient_note": "Numeric inputs are standardized. Category coefficients are relative to the dropped level.",
    "coefficients": _shown_coefficients,
    "takeaways": _takeaways(_model["coefficients"]),
    "scaling_note": "Item weight, visibility, MRP, and establishment year are standardized.",
    "significance": f"{_model['coefficients'][0]['name']} has the largest absolute coefficient.",
    "cleaning_note": "Adjustments applied only while fitting",
    "cleaning": _cleaning(_model),
}
