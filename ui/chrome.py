"""Shared header and footer."""

import streamlit as st

from ui.brand import logo_img

NAV = (
    ("views/home.py", "Home"),
    ("views/explore.py", "Explore"),
    ("views/predict.py", "Predict"),
    ("views/model.py", "Model & About"),
)


def render_header() -> None:
    brand, links = st.columns([1.5, 1.4], vertical_alignment="center")
    with brand:
        st.html(
            f"""
            <div class="bm-brand">
              {logo_img(32, "bm-brand-logo")}
              <span class="bm-brand-name">SmartMart Prediction Engine</span>
              <span class="bm-badge"><span class="bm-dot"></span>Big Mart train.csv · 8,523 rows · raw</span>
            </div>
            """
        )
    with links:
        with st.container(key="bm-nav"):
            columns = st.columns(len(NAV))
            for column, (path, label) in zip(columns, NAV):
                with column:
                    st.page_link(path, label=label)


def render_footer() -> None:
    st.html(
        """
        <div class="bm-footer">
          <span>Prototype · Linear regression model (in development) · Data: Kaggle Big Mart Sales</span>
          <span><strong>SmartMart Prediction Engine</strong> · Built by AI Experts Extreme (AIEE) · SAIT ARTI404</span>
        </div>
        """
    )
