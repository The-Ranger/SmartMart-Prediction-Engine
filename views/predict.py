"""Predict page: product and store inputs, with a sales estimate panel."""

from __future__ import annotations

import json
import os
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import streamlit as st
from dotenv import load_dotenv

from api.rules import (
    DATA_YEAR,
    ITEM_TYPES,
    OUTLET_SIZES,
    OUTLET_TYPES,
    OUTLETS,
    LOCATION_TIERS,
    YEAR_RANGE,
    categories_for,
    fat_contents_for,
)
from content import PREDICT_OPTIONS
from ui.format import esc, money, signed_money

DEFAULT_API_URL = "http://127.0.0.1:5000/predict"
NUMERIC = PREDICT_OPTIONS["numeric"]
DEFAULTS = {
    "predict_item_type": "Fruits and Vegetables",
    "predict_category": "Food",
    "predict_fat": "Low Fat",
    "predict_weight": round(NUMERIC["Item_Weight"]["median"], 2),
    # The slider works in percent; the model expects a ratio between 0 and 1.
    "predict_visibility": round(NUMERIC["Item_Visibility"]["median"] * 100, 1),
    "predict_mrp": round(NUMERIC["Item_MRP"]["median"], 2),
    "predict_outlet_type": "Supermarket Type1",
    "predict_outlet_size": "Medium",
    "predict_tier": "Tier 1",
    "predict_year": 1999,
}

load_dotenv(Path(__file__).resolve().parents[1] / ".env")


def render() -> None:
    for key, value in DEFAULTS.items():
        st.session_state.setdefault(key, value)

    fit = f"R² = {PREDICT_OPTIONS['r_squared']:.3f}"
    st.html(
        f"""
        <span class="bm-kicker">Sales estimator</span>
        <h1>Estimate sales</h1>
        <p class="bm-lead">Describe a product and a store to see estimated sales for that item at that store.</p>
        <span class="bm-badge"><span class="bm-dot"></span>{esc(PREDICT_OPTIONS["model_name"])} · {esc(fit)}</span>
        """
    )

    form_col, result_col = st.columns([1.3, 1], gap="large")
    with form_col:
        product = _product_inputs()
        store = _store_inputs()
    values = {**product, **store}

    # The buttons sit in the result column so they stay on screen with the estimate.
    with result_col:
        with st.container(key="bm-result"):
            estimate_col, reset_col = st.columns([3, 1])
            with estimate_col:
                submitted = st.button("Estimate sales", type="primary", width="stretch")
            with reset_col:
                st.button("Reset", on_click=_reset, width="stretch")
            if submitted:
                _estimate(values)
            _result(values)


def _product_inputs() -> dict:
    with st.container(border=True):
        _section("Product", "What is being sold")
        item_type = st.selectbox("Item Type", ITEM_TYPES, key="predict_item_type")

        categories = categories_for(item_type)
        category = _choice("Item Category", categories, "predict_category", "Set by the item type.")
        fats = fat_contents_for(item_type, category)
        fat = _choice("Fat Content", fats, "predict_fat", "This kind of item is only recorded as Low Fat.")

        limits = NUMERIC["Item_Weight"]
        weight = st.number_input(
            "Item weight (kg)",
            min_value=limits["min"],
            max_value=limits["max"],
            step=0.1,
            format="%.2f",
            key="predict_weight",
        )
        limits = NUMERIC["Item_Visibility"]
        visibility = st.slider(
            "Item visibility (share of shelf space)",
            min_value=0.0,
            max_value=round(limits["max"] * 100, 1),
            step=0.1,
            format="%.1f%%",
            key="predict_visibility",
        )
        st.caption(f"Average in the data: {limits['mean']:.1%}.")
        limits = NUMERIC["Item_MRP"]
        price = st.number_input(
            "Item price (MRP, $)",
            min_value=round(limits["min"], 2),
            max_value=round(limits["max"], 2),
            step=1.0,
            format="%.2f",
            key="predict_mrp",
        )
        st.caption(
            f"The model's most important input. Median in the data: {money(limits['median'])}."
        )
    return {
        "Item_Category": category,
        "Item_Type": item_type,
        "Item_Fat_Content": fat,
        "Item_Weight": float(weight),
        "Item_Visibility": round(visibility / 100, 4),
        "Item_MRP": float(price),
    }


def _store_inputs() -> dict:
    with st.container(border=True):
        _section("Store", "Any combination")
        outlet_type = st.selectbox("Outlet type", OUTLET_TYPES, key="predict_outlet_type")
        size = st.segmented_control(
            "Outlet size", OUTLET_SIZES, key="predict_outlet_size", required=True, width="stretch"
        )
        tier = st.segmented_control(
            "Location tier", LOCATION_TIERS, key="predict_tier", required=True, width="stretch"
        )
        year = st.number_input(
            "Year established",
            min_value=YEAR_RANGE[0],
            max_value=YEAR_RANGE[1],
            step=1,
            key="predict_year",
        )
        st.caption(
            f"{DATA_YEAR - year} years old in {DATA_YEAR}, when the sales data was collected."
        )
        _store_match(outlet_type, size, tier, year)
    return {
        "Outlet_Type": outlet_type,
        "Outlet_Size": size,
        "Outlet_Location_Type": tier,
        "Outlet_Establishment_Year": year,
    }


def _store_match(outlet_type: str, size: str, tier: str, year: int) -> None:
    """Say whether the chosen store exists in the training data."""
    years = sorted(
        store[3] for store in OUTLETS.values() if store[:3] == (outlet_type, size, tier)
    )
    if year in years:
        st.caption("A store like this is in the training data.")
    elif years:
        st.warning(
            "No store in the data has this opening year. Stores with this type, size, and "
            f"location opened in {', '.join(map(str, years))}. The estimate is untested."
        )
    else:
        st.warning(
            "No store in the data has this type, size, and location. The estimate is "
            "untested, and the typical range may not apply."
        )


def _choice(label: str, options: tuple, key: str, fixed_help: str) -> str:
    """Segmented control that locks itself when only one value makes sense."""
    if st.session_state.get(key) not in options:
        st.session_state[key] = options[0]
    else:
        # Re-assigning keeps the value when the list of options changes.
        st.session_state[key] = st.session_state[key]
    locked = len(options) == 1
    value = st.segmented_control(
        label, options, key=key, required=True, disabled=locked, width="stretch"
    )
    if locked:
        st.caption(fixed_help)
    return value


def _section(title: str, eyebrow: str) -> None:
    st.html(
        f"""
        <div style="display:flex;justify-content:space-between;gap:0.5rem">
          <h3 style="margin:0">{esc(title)}</h3>
          <span class="bm-label">{esc(eyebrow)}</span>
        </div>
        """
    )


def _reset() -> None:
    st.session_state.update(DEFAULTS)
    st.session_state.pop("prediction", None)
    st.session_state.pop("prediction_error", None)


def _estimate(values: dict) -> None:
    result, error = _post_inputs(values)
    st.session_state["prediction_error"] = error
    if result is None:
        # Never leave an old figure on screen next to a failed request.
        st.session_state.pop("prediction", None)
    else:
        st.session_state["prediction"] = {**result, "inputs": values}


def _post_inputs(values: dict) -> tuple[dict | None, str | None]:
    url = os.getenv("API_URL") or DEFAULT_API_URL
    try:
        request = Request(
            url,
            data=json.dumps(values).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=10) as response:
            body = json.loads(response.read() or b"null")
    except HTTPError as error:
        return None, f"The API returned HTTP {error.code}: {error.read().decode('utf-8', 'replace')}"
    except (URLError, TimeoutError, ConnectionError, HTTPException) as error:
        return None, f"Could not reach the API at {url}. Is it running? ({error})"
    except ValueError:
        return None, f"{url} is not a valid API address or did not return JSON."

    if not isinstance(body, dict) or not _is_number(body.get("Item_Outlet_Sales")):
        return None, f"No predicted sales value in the response: {body}"
    return body, None


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _result(values: dict) -> None:
    error = st.session_state.get("prediction_error")
    prediction = st.session_state.get("prediction")
    with st.container(border=True):
        if error:
            st.error(error.replace("$", "\\$"))
        if not prediction:
            st.html(
                """
                <span class="bm-label">Estimated sales (this item, this store)</span>
                <p class="bm-empty">Press <strong>Estimate sales</strong> to see the estimated dollar amount and a typical range.</p>
                """
            )
        else:
            _estimate_card(prediction, values)
        if st.button("See how this model was trained", width="stretch"):
            st.switch_page("views/model.py")


def _estimate_card(prediction: dict, values: dict) -> None:
    inputs = prediction["inputs"]
    if inputs != values:
        st.warning("Inputs have changed. Press Estimate sales to update.")
    sales = prediction["Item_Outlet_Sales"]
    delta = sales - PREDICT_OPTIONS["mean_sales"]
    tone = "bm-pill" if delta >= 0 else "bm-pill bm-pill-risk"
    low, high = prediction.get("range_low"), prediction.get("range_high")
    interval = ""
    if _is_number(low) and _is_number(high):
        interval = f"""
            <div class="bm-mini">
              <span class="bm-label">Typical range</span>
              <span class="bm-value">{esc(money(low))} – {esc(money(high))}</span>
              <p style="font-size:0.85rem; margin:0.5rem 0 0; line-height:1.5;">
                In testing, 90% of actual sales for similar estimates fell in this range.
                It does not guarantee the actual sales value.
              </p>
            </div>
        """
    context = f"{inputs['Item_Type']} · {inputs['Outlet_Type']}"
    st.html(
        f"""
        <span class="bm-label">Estimated sales (this item, this store)</span>
        <div class="bm-metric">{esc(money(sales))}</div>
        <div style="display:flex;gap:0.4rem;flex-wrap:wrap;margin:0.4rem 0 0.8rem">
          <span class="bm-badge">{esc(context)}</span>
          <span class="{tone}">{esc(signed_money(delta))} vs average</span>
        </div>
        {interval}
        """
    )


render()
