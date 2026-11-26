"""Home page for the SmartMart Prediction Engine."""

import streamlit as st

from content import HOME
from ui import charts
from ui.brand import logo_img
from ui.components import flow_steps, stat_grid
from ui.format import esc, money


def render() -> None:
    data = HOME
    eyebrow = data.get("hero_eyebrow") or "AI Experts Extreme · Sales prediction"
    subtitle = data.get("hero_subtitle") or "Pick a product and a store, get a sales estimate."

    with st.container(border=True, key="bm-hero-card"):
        st.html(
            f"""
            <div class="bm-hero">
              <div class="bm-hero-top">
                {logo_img(88, "bm-hero-logo")}
                <span class="bm-kicker"><span class="bm-dot bm-dot-primary"></span>{esc(eyebrow)}</span>
              </div>
              <h1>Estimate product sales at a <span>Big Mart</span> store</h1>
              <p class="bm-lead">{esc(subtitle)}</p>
            </div>
            """
        )
        predict, explore = st.columns(2)
        with predict:
            if st.button("Estimate sales", type="primary", width="stretch"):
                st.switch_page("views/predict.py")
        with explore:
            if st.button("Explore the data", width="stretch"):
                st.switch_page("views/explore.py")
        stats = data.get("stats") or []
        if stats:
            stat_grid(stats)

    explore_card, predict_card, model_card = st.columns(3)
    with explore_card:
        _destination_card(
            "01 / Diagnostics",
            "Explore the Data",
            "Charts of sales by item type, store, and price. Examine distributions, correlations, and data quality.",
            "Explore the data",
            "views/explore.py",
            data.get("explore_preview"),
            "explore",
        )
    with predict_card:
        _destination_card(
            "02 / Estimator",
            "Predict Sales",
            "A form that returns one sales number from item attributes and store characteristics.",
            "Estimate sales",
            "views/predict.py",
            data.get("predict_preview"),
            "predict",
        )
    with model_card:
        _destination_card(
            "03 / Benchmark",
            "About the Model",
            "How the regression was fit and how well it does, including the coefficients and the planned cleaning steps.",
            "See the model",
            "views/model.py",
            data.get("model_preview"),
            "model",
        )

    with st.container(border=True):
        st.subheader("How it works")
        st.caption("Product and store details go in. The model turns them into a dollar estimate and a short explanation of what moved it.")
        flow_steps(data.get("steps") or [])


def _destination_card(kicker: str, title: str, body: str, action: str, path: str, preview: dict | None, kind: str) -> None:
    with st.container(border=True, key=f"bm-card-{kind}"):
        st.html(
            f"""
            <span class="bm-label">{esc(kicker)}</span>
            <h3 style="margin:0.35rem 0">{esc(title)}</h3>
            <p class="bm-lead" style="font-size:14px">{esc(body)}</p>
            """
        )
        _preview(kind, preview or {})
        if st.button(action, key=f"go-{kind}", width="stretch"):
            st.switch_page(path)


def _preview(kind: str, preview: dict) -> None:
    if kind == "explore" and preview.get("bins"):
        st.caption(str(preview.get("mean_label") or "Sales frequency"))
        st.altair_chart(charts.preview_bars(preview["bins"]), use_container_width=True)
    elif kind == "predict" and preview.get("predicted_sales") is not None:
        st.html(
            f"""
            <div class="bm-mini">
              <span class="bm-label">Sample estimated sales</span>
              <div class="bm-metric" style="color:#3525cd">{esc(money(preview.get("predicted_sales")))}</div>
              <span class="bm-pill">{esc(preview.get("badge") or "Sample")}</span>
              <div class="bm-row-note">{esc(preview.get("interval") or "")}</div>
            </div>
            """
        )
    elif kind == "model" and preview.get("points"):
        st.caption(str(preview.get("rmse_label") or "Actual vs predicted") + " · actual vs predicted ($)")
        st.altair_chart(
            charts.scatter(preview["points"], x="x", y="y", x_title="", y_title="", axes=False),
            use_container_width=True,
        )
    else:
        st.caption("Preview chart")


render()
