"""Model & About page: setup, fit, feature importance, data preparation, and credits."""

import streamlit as st

from content import MODEL
from ui import charts
from ui.components import (
    callout,
    cleaning_cards,
    feature_chips,
    metric_tiles,
    missing,
    ranked_rows,
    section_heading,
)
from ui.format import esc


def render() -> None:
    data = MODEL

    with st.container(border=True):
        st.html(
            f"""
            <span class="bm-kicker"><span class="bm-dot bm-dot-primary"></span>{esc(data.get("eyebrow") or "Model")}</span>
            <span class="bm-row-note">{esc(data.get("updated") or "")}</span>
            <h1>{esc(data.get("title") or "About the model")}</h1>
            <p class="bm-lead">{esc(data.get("subtitle") or "")}</p>
            """
        )
        if data.get("validation_status"):
            st.html(f"<span class='bm-pill'>{esc(data.get('validation_status'))}</span>")

    _setup(data.get("setup") or {})
    _diagnostics(data)
    _influence(data)
    _cleaning(data)
    _about(data.get("about") or {})


def _setup(setup: dict) -> None:
    section_heading("01", "Setup and specifications", setup.get("library") or "Model setup")
    if not setup:
        missing("The model setup")
        return
    left, right = st.columns([1.3, 1])
    with left:
        with st.container(border=True):
            tiles = [
                ("Algorithm", setup.get("algorithm"), setup.get("algorithm_note")),
                ("Training dataset", setup.get("training_records"), setup.get("training_note")),
                ("Target variable", setup.get("target"), setup.get("target_note")),
                ("Loss function", setup.get("loss"), setup.get("loss_note")),
            ]
            cells = "".join(
                f"""
                <div class="bm-stat">
                  <span class="bm-label">{esc(label)}</span>
                  <span class="bm-value">{esc(value)}</span>
                  <span class="bm-row-note">{esc(note or "")}</span>
                </div>
                """
                for label, value, note in tiles
            )
            st.html(f"<div class='bm-stat-grid' style='grid-template-columns:1fr 1fr'>{cells}</div>")
            st.markdown("**Features in the model**")
            feature_chips(setup.get("features") or [])
    with right:
        with st.container(border=True):
            st.html(
                f"""
                <span class="bm-label">Excluded identifiers</span>
                <span class="bm-pill bm-pill-risk">{esc(setup.get("excluded_badge") or "Left out")}</span>
                """
            )
            for item in setup.get("excluded") or []:
                st.markdown(f"**{item.get('name', '')}**  \n{item.get('detail', '')}")
                st.caption(item.get("reason") or "")
            if not setup.get("excluded"):
                missing("The excluded-feature list")
            callout("Why identifiers are dropped", setup.get("exclusion_note") or "")


def _diagnostics(data: dict) -> None:
    section_heading("02", "Fit quality and error distribution", data.get("diagnostics_note") or "")
    metrics = data.get("metrics") or []
    if metrics:
        metric_tiles(metrics)
    else:
        missing("Fit metrics")
    scatter = data.get("scatter") or {}
    with st.container(border=True):
        st.subheader(scatter.get("title") or "Actual sales vs. predicted sales")
        if scatter.get("subtitle"):
            st.caption(scatter["subtitle"])
        points = scatter.get("points") or []
        if points:
            st.altair_chart(charts.parity(points, axis_max=_number(scatter.get("axis_max"))), use_container_width=True)
        else:
            missing("The actual-vs-predicted scatter")
        callout("Residual inspection", scatter.get("note") or "")


def _influence(data: dict) -> None:
    section_heading("03", "What the model leans on", "Feature importance")
    left, right = st.columns([1.3, 1])
    with left:
        with st.container(border=True):
            if data.get("importance_note"):
                st.caption(data["importance_note"])
            ranked_rows(data.get("importances") or [], as_money=False)
    with right:
        with st.container(border=True):
            st.subheader("Key takeaways")
            takeaways = data.get("takeaways") or []
            if not takeaways:
                missing("Importance takeaways")
            for item in takeaways:
                st.markdown(f"**{item.get('title', '')}**")
                st.caption(item.get("body") or "")


def _cleaning(data: dict) -> None:
    section_heading("04", "Data preparation", data.get("cleaning_note") or "")
    steps = data.get("cleaning") or []
    if steps:
        cleaning_cards(steps)
    else:
        missing("The preprocessing steps")


def _about(about: dict) -> None:
    if not about:
        return
    members = ", ".join(about.get("members") or [])
    with st.container(border=True):
        st.html(
            f"""
            <span class="bm-label">{esc(about.get("course") or "")}</span>
            <h3 style="margin:0.35rem 0">{esc(about.get("title") or "About this project")}</h3>
            <div class="bm-stat-grid bm-cols-3" style="margin-top:0.6rem">
              <div class="bm-stat"><span class="bm-label">Team</span><span class="bm-value">{esc(about.get("team"))}</span><span class="bm-row-note">{esc(members)}</span></div>
              <div class="bm-stat"><span class="bm-label">Course</span><span class="bm-value">{esc(about.get("course"))}</span></div>
              <div class="bm-stat"><span class="bm-label">Dataset</span><span class="bm-value">{esc(about.get("dataset"))}</span></div>
            </div>
            """
        )


def _number(value):
    if isinstance(value, (int, float)):
        return float(value)
    return None


render()
