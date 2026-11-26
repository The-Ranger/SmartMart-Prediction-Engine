import streamlit as st

from ui.brand import FAVICON_PNG
from ui.chrome import render_footer, render_header
from ui.theme import inject_theme

st.set_page_config(
    page_title="SmartMart Prediction Engine",
    page_icon=str(FAVICON_PNG),
    layout="wide",
    initial_sidebar_state="collapsed",
)

inject_theme()

home = st.Page("views/home.py", title="Home", default=True)
explore = st.Page("views/explore.py", title="Explore", url_path="explore")
predict = st.Page("views/predict.py", title="Predict", url_path="predict")
model = st.Page("views/model.py", title="Model & About", url_path="model")

current = st.navigation([home, explore, predict, model], position="hidden")
render_header()
current.run()
render_footer()
