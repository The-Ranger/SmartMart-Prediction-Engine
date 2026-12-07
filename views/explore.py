"""Explore page: what the training data shows."""

import streamlit as st

from content import EXPLORE
from ui import charts
from ui.components import callout, missing, quality_cards, ranked_rows, section_heading, stat_grid
from ui.format import esc, money

def render() -> None:
    data = EXPLORE

    eyebrow = data.get("eyebrow") or "Exploratory Data Analysis"
    title = data.get("title") or "What the training data shows"
    subtitle = data.get("subtitle") or ""
    dataset_note = data.get("dataset_note") or ""

    with st.container(border=True):
        st.html(
            f"""
            <span class="bm-kicker"><span class="bm-dot bm-dot-primary"></span>{esc(eyebrow)}</span>
            <h1>{esc(title)}</h1>
            <p class="bm-lead">{esc(subtitle)}</p>
            <p class="bm-row-note">{esc(dataset_note)}</p>
            """
        )
        pills = data.get("pills") or []
        if pills:
            chips = "".join(f"<span class='bm-badge'>{esc(pill.get('label'))}</span>" for pill in pills)
            st.html(f"<div style='display:flex;flex-wrap:wrap;gap:0.4rem'>{chips}</div>")

    _sales_shape(data.get("sales_shape") or {})
    _alignment(data.get("mrp_scatter") or {}, data.get("outlet_types") or {})
    _categories(data)
    _quality(data.get("quality") or {})


def _sales_shape(shape: dict) -> None:
    section_heading("01", "How much does each item sell?", "Each bar counts how many product–store pairs sold within that ₹500 range")
    with st.container(border=True):
        if not shape:
            missing("The sales distribution")
            return
        stats = [
            {"label": "Mean target", "value": money(shape.get("mean"), approx=True)},
            {"label": "Median target", "value": money(shape.get("median"), approx=True), "badge": shape.get("skew_note"), "tone": "neutral"},
            {"label": "Minimum", "value": money(shape.get("minimum")), "badge": shape.get("min_note"), "tone": "neutral"},
            {"label": "Maximum", "value": money(shape.get("maximum")), "badge": shape.get("max_note"), "tone": "neutral"},
        ]
        stat_grid(stats)
        bins = shape.get("histogram") or []
        if bins:
            st.altair_chart(
                charts.histogram(bins, mean=_number(shape.get("mean")), median=_number(shape.get("median"))),
                use_container_width=True,
            )
        else:
            missing("The sales histogram")
        callout("Distribution insight", shape.get("insight") or "")


def _alignment(scatter: dict, outlets: dict) -> None:
    section_heading("02", "What lines up with sales", "Primary correlations")
    left, right = st.columns(2)
    with left:
        with st.container(border=True):
            correlation = scatter.get("correlation")
            badge = f"r = {float(correlation):+.2f}" if isinstance(correlation, (int, float)) else correlation
            st.html(
                f"""
                <span class="bm-label">Numeric driver</span>
                <h3>Item price vs sales</h3>
                <span class="bm-pill-neutral bm-pill">{esc(badge or "")}</span>
                <p class="bm-lead" style="font-size:13px">{esc(scatter.get("subtitle") or "")}</p>
                """
            )
            points = scatter.get("points") or []
            if points:
                st.altair_chart(
                    charts.scatter(points, x="mrp", y="sales", x_title="Item price, MRP (₹)", y_title="Sales per item per store (₹)"),
                    use_container_width=True,
                )
            else:
                missing("The MRP scatter")
            if scatter.get("footnote"):
                st.caption(scatter["footnote"])
    with right:
        with st.container(border=True):
            st.html(
                f"""
                <span class="bm-label">Store format impact</span>
                <h3>Average sales by store type</h3>
                <p class="bm-lead" style="font-size:13px">{esc(outlets.get("subtitle") or "")}</p>
                """
            )
            ranked_rows(outlets.get("rows") or [], tone="primary")
            if outlets.get("footnote"):
                st.caption(outlets["footnote"])


def _categories(data: dict) -> None:
    section_heading("03", "Category breakdown", "Volume vs SKU efficiency")
    callout("Key structural distinction", data.get("category_note") or "")
    totals = data.get("item_type_totals") or {}
    averages = data.get("item_type_averages") or {}
    left, right = st.columns(2)
    with left:
        with st.container(border=True):
            st.html(
                f"""
                <span class="bm-label">Macro aggregate</span>
                <h3>Total sales by item type</h3>
                <span class="bm-badge">{esc(totals.get("badge") or "")}</span>
                <p class="bm-lead" style="font-size:13px">{esc(totals.get("subtitle") or "")}</p>
                """
            )
            ranked_rows(totals.get("rows") or [])
    with right:
        with st.container(border=True):
            st.html(
                f"""
                <span class="bm-label">SKU level unit economics</span>
                <h3>Average sales by item type</h3>
                <span class="bm-badge">{esc(averages.get("badge") or "")}</span>
                <p class="bm-lead" style="font-size:13px">{esc(averages.get("subtitle") or "")}</p>
                """
            )
            ranked_rows(averages.get("rows") or [])


def _quality(quality: dict) -> None:
    section_heading("04", "Data quality and missingness", "Issues found in the raw data, and how they were handled before training")
    issues = quality.get("issues") or []
    if issues:
        quality_cards(issues)
    else:
        missing("The data-quality audit")
    callout(quality.get("note_title") or "Structural note", quality.get("note") or "")


def _number(value):
    if isinstance(value, (int, float)):
        return float(value)
    return None


render()
