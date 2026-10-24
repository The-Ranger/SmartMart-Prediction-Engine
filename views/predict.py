"""Predict page: product and store form, with a sales estimate panel."""

from __future__ import annotations

import streamlit as st

from content import PREDICT_OPTIONS
from ui.components import contribution_rows
from ui.format import esc, money, signed_money

PRODUCT_FIELDS = (
    "Item_Type",
    "Item_Fat_Content",
    "Item_Weight",
    "Item_Visibility",
    "Item_MRP",
)
STORE_FIELDS = (
    "Outlet_Type",
    "Outlet_Size",
    "Outlet_Location_Type",
    "Outlet_Establishment_Year",
)
LABELS = {
    "Item_Type": "Item Type",
    "Item_Fat_Content": "Fat Content",
    "Item_Weight": "Item Weight",
    "Item_Visibility": "Item Visibility",
    "Item_MRP": "Item Maximum Retail Price (MRP)",
    "Outlet_Type": "Outlet Type",
    "Outlet_Size": "Outlet Size",
    "Outlet_Location_Type": "Location Tier",
    "Outlet_Establishment_Year": "Year Established",
}


def render() -> None:
    options = PREDICT_OPTIONS
    fields = options.get("fields") or {}
    reference_year = options.get("reference_year")
    if isinstance(reference_year, (int, float)):
        st.session_state["_reference_year"] = int(reference_year)

    if st.session_state.pop("_reset_predict", False):
        _apply_defaults(fields)
        st.session_state["prediction"] = _sample_result(_values_from_fields(fields))

    r_squared = options.get("r_squared")
    model_name = options.get("model_name") or "OLS Estimator"
    fit = f"R² = {float(r_squared):.3f}" if isinstance(r_squared, (int, float)) else ""

    st.html(
        f"""
        <span class="bm-kicker">Interactive regression workbench</span>
        <h1>Estimate sales</h1>
        <p class="bm-lead">Configure product specifications and retail outlet parameters to estimate Item_Outlet_Sales in dollars.</p>
        <span class="bm-badge"><span class="bm-dot"></span>{esc(model_name)}{(" · " + esc(fit)) if fit else ""}</span>
        """
    )

    form_col, result_col = st.columns([1.3, 1], gap="large")
    with form_col:
        with st.form("estimate"):
            _product_fields(fields)
            _store_fields(fields)
            submitted = st.form_submit_button("Estimate sales", type="primary", width="stretch")
        if st.button("Reset to sample defaults"):
            st.session_state["_reset_predict"] = True
            st.rerun()

    if "prediction" not in st.session_state:
        st.session_state["prediction"] = _sample_result(_values_from_fields(fields))
    if submitted:
        st.session_state["prediction"] = _sample_result(
            {name: st.session_state.get(f"predict_{name}") for name in (*PRODUCT_FIELDS, *STORE_FIELDS)}
        )

    with result_col:
        _result(st.session_state.get("prediction"))


def _section(title: str, eyebrow: str):
    st.html(
        f"""
        <div style="display:flex;justify-content:space-between;gap:0.5rem">
          <h3 style="margin:0">{esc(title)}</h3>
          <span class="bm-label">{esc(eyebrow)}</span>
        </div>
        """
    )


def _product_fields(fields: dict) -> None:
    with st.container(border=True):
        _section("Product specifications", "Features 1–5")
        if "Item_Type" in fields:
            _widget("Item_Type", fields["Item_Type"])
        fat, weight = st.columns(2)
        with fat:
            if "Item_Fat_Content" in fields:
                _widget("Item_Fat_Content", fields["Item_Fat_Content"])
        with weight:
            if "Item_Weight" in fields:
                _widget("Item_Weight", fields["Item_Weight"])
        if "Item_Visibility" in fields:
            _widget("Item_Visibility", fields["Item_Visibility"])
        if "Item_MRP" in fields:
            _widget("Item_MRP", fields["Item_MRP"])


def _store_fields(fields: dict) -> None:
    with st.container(border=True):
        _section("Store attributes", "Features 6–9")
        if "Outlet_Type" in fields:
            _widget("Outlet_Type", fields["Outlet_Type"])
        size, tier = st.columns(2)
        with size:
            if "Outlet_Size" in fields:
                _widget("Outlet_Size", fields["Outlet_Size"])
        with tier:
            if "Outlet_Location_Type" in fields:
                _widget("Outlet_Location_Type", fields["Outlet_Location_Type"])
        if "Outlet_Establishment_Year" in fields:
            _widget("Outlet_Establishment_Year", fields["Outlet_Establishment_Year"])


def _widget(name: str, spec: dict) -> None:
    label = spec.get("label") or LABELS.get(name, name)
    kind = spec.get("widget", "select")
    key = f"predict_{name}"
    if key not in st.session_state:
        st.session_state[key] = _coerce_default(spec)

    if kind == "select":
        options = list(spec.get("options") or [])
        st.selectbox(label, options, key=key)
    elif kind == "segmented":
        options = list(spec.get("options") or [])
        st.segmented_control(label, options, key=key, required=True, width="stretch")
    elif kind == "slider":
        hint = spec.get("hint")
        full_label = f"{label} ({hint})" if hint else label
        st.slider(
            full_label,
            min_value=float(spec.get("min", 0)),
            max_value=float(spec.get("max", 1)),
            step=float(spec.get("step", 0.001)),
            key=key,
            format="%.3f",
        )
        value = float(st.session_state[key])
        st.caption(f"{value:.3f} ({value * 100:.1f}%)")
        ticks = spec.get("ticks") or []
        if ticks:
            st.caption(" · ".join(str(tick) for tick in ticks))
    else:
        unit = spec.get("unit")
        full_label = f"{label} ({unit})" if unit else label
        minimum, maximum, step = _numeric_bounds(spec)
        value = st.number_input(
            full_label,
            min_value=minimum,
            max_value=maximum,
            step=step,
            key=key,
        )
        if spec.get("badge"):
            st.caption(str(spec["badge"]))
        if spec.get("help"):
            st.caption(str(spec["help"]))
        if name == "Outlet_Establishment_Year":
            reference = st.session_state.get("_reference_year")
            if isinstance(reference, int):
                st.caption(f"{reference - int(value)} yrs active")


def _values_from_fields(fields: dict) -> dict:
    values = {}
    for name, spec in fields.items():
        key = f"predict_{name}"
        values[name] = st.session_state.get(key, spec.get("default"))
    return values


def _sample_result(values: dict) -> dict:
    year = int(values.get("Outlet_Establishment_Year") or 1999)
    age = int(PREDICT_OPTIONS["reference_year"]) - year
    mrp = float(values.get("Item_MRP") or 0)
    visibility = float(values.get("Item_Visibility") or 0)
    return {
        "predicted_sales": 3428.60,
        "context": f"{values.get('Item_Type', 'Item')} · {values.get('Outlet_Type', 'Outlet')}",
        "delta_vs_mean": 1247.60,
        "baseline": 2181,
        "confidence_low": 3050,
        "confidence_high": 3810,
        "error_margin": 380,
        "status": "Prediction generated",
        "model_code": "OLS",
        "contributions": [
            {"label": f"Item MRP (${mrp:,.2f})", "value": 1142.30, "note": "Higher than the median price tier"},
            {"label": f"Outlet type ({values.get('Outlet_Type', '')})", "value": 412.50, "note": "Supermarket formats sell more per item"},
            {"label": f"Item visibility ({visibility:.3f})", "value": -107.20, "note": "Below a typical eye-level share"},
            {"label": f"Store year ({year})", "value": 15.00, "note": f"{age} years since opening"},
            {"label": "Item fat and weight", "value": 0, "note": "These inputs barely move the estimate"},
        ],
        "contribution_note": "How each input sits relative to the training average.",
        "methodology": "Linear regression on 8,523 training rows. Target is sales in dollars.",
        "tip_title": "What moves the estimate",
        "tip": "Item MRP is the strongest input. Shelf visibility adds less once it passes about 0.12.",
    }


def _result(prediction: dict | None) -> None:
    with st.container(border=True):
        if not prediction:
            st.html(
                """
                <span class="bm-label">Predicted Item_Outlet_Sales</span>
                <p class="bm-empty">Estimate sales to see the predicted dollar amount, a confidence interval, and the features that moved the estimate.</p>
                """
            )
        else:
            delta = prediction.get("delta_vs_mean")
            tone = "bm-pill" if isinstance(delta, (int, float)) and delta >= 0 else "bm-pill bm-pill-risk"
            delta_html = ""
            if delta is not None:
                delta_html = f"<span class='{tone}'>{esc(signed_money(delta))} vs mean</span>"
            low = prediction.get("confidence_low")
            high = prediction.get("confidence_high")
            interval = ""
            if low is not None and high is not None:
                interval = f"{money(low)} – {money(high)}"
            margin = prediction.get("error_margin")
            margin_html = f"±{money(margin)}" if margin is not None else ""
            st.html(
                f"""
                <div style="display:flex;justify-content:space-between;gap:0.5rem">
                  <span class="bm-pill"><span class="bm-dot"></span>{esc(prediction.get("status") or "Prediction generated")}</span>
                  <span class="bm-row-note">{esc(prediction.get("model_code") or "")}</span>
                </div>
                <span class="bm-label">Predicted Item_Outlet_Sales</span>
                <div class="bm-metric">{esc(money(prediction.get("predicted_sales")))}</div>
                <div style="display:flex;gap:0.4rem;flex-wrap:wrap;margin:0.4rem 0 0.8rem">
                  <span class="bm-badge">{esc(prediction.get("context") or "")}</span>
                  {delta_html}
                <div class="bm-mini">
                    <span class="bm-label">95% confidence interval</span>
                    <span class="bm-value">{esc(interval)}</span>
                    <span class="bm-row-note">{esc(margin_html)}</span>
                    <p style="font-size:0.85rem; margin:0.5rem 0 0; line-height:1.5;">
                        This range represents uncertainty in the model's estimate.
                        It does not guarantee the actual sales value.
                    </p>
                </div>  
             
                """
            )
            contributions = prediction.get("contributions") or []
            if contributions:
                baseline = prediction.get("baseline")
                baseline_label = f"Baseline: {money(baseline)}" if baseline is not None else ""
                st.markdown(f"**Feature contribution**  \n{baseline_label}")
                st.caption(prediction.get("contribution_note") or "Marginal difference from the training average.")
                contribution_rows(contributions)
            if prediction.get("methodology"):
                st.caption(prediction["methodology"])
        if st.button("See how this model was trained", width="stretch"):
            st.switch_page("views/model.py")

    tip = (prediction or {}).get("tip")
    if tip:
        with st.container(border=True):
            st.markdown(f"**{(prediction or {}).get('tip_title') or 'Commercial sensitivity'}**")
            st.write(tip)


def _apply_defaults(fields: dict) -> None:
    for name, spec in fields.items():
        st.session_state[f"predict_{name}"] = _coerce_default(spec)


def _coerce_default(spec: dict):
    default = spec.get("default")
    kind = spec.get("widget", "select")
    options = list(spec.get("options") or [])
    if kind in {"select", "segmented"}:
        if default in options:
            return default
        return options[0] if options else default
    if kind == "slider":
        return float(default if default is not None else spec.get("min", 0))
    minimum, _, _ = _numeric_bounds(spec)
    if default is None:
        return minimum if minimum is not None else 0
    if isinstance(minimum, float):
        return float(default)
    return int(float(default))


def _numeric_bounds(spec: dict):
    step_raw = float(spec.get("step", 1))
    use_float = not step_raw.is_integer()

    def cast(value, fallback=None):
        if value is None:
            return fallback
        return float(value) if use_float else int(float(value))

    step = float(step_raw) if use_float else int(step_raw)
    return cast(spec.get("min")), cast(spec.get("max")), step


render()
