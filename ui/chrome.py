"""Shared header and footer."""

import streamlit as st

NAV = (
    ("views/home.py", "Home"),
    ("views/explore.py", "Explore"),
    ("views/predict.py", "Predict"),
    ("views/model.py", "Model"),
)


def render_header() -> None:
    brand, links = st.columns([1.5, 1.4], vertical_alignment="center")
    with brand:
        st.html(
            """
            <div class="bm-brand">
              <span class="bm-brand-mark">B</span>
              <span class="bm-brand-name">BigMart Sales Estimator</span>
              <span class="bm-badge"><span class="bm-dot"></span>train.csv • 8,523 rows</span>
            </div>
            """
        )
    with links:
        columns = st.columns(len(NAV))
        for column, (path, label) in zip(columns, NAV):
            with column:
                st.page_link(path, label=label)


def render_footer() -> None:
    st.html(
        """
        <div class="bm-footer">
          <span>Linear regression on 8,523 training rows. Target is sales in dollars.</span>
          <span><strong>BigMart Retail Intelligence</strong> · Target: Item_Outlet_Sales</span>
        </div>
        """
    )
