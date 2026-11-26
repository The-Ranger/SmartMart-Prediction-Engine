"""Inject the SmartMart design tokens into the Streamlit app."""

from pathlib import Path

import streamlit as st

_CSS_PATH = Path(__file__).with_name("theme.css")


def inject_theme() -> None:
    css = _CSS_PATH.read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
