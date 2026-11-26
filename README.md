# SmartMart Prediction Engine

Streamlit front end for the SmartMart Prediction Engine, built by AI Experts Extreme (AIEE) for SAIT ARTI404. Four pages follow the design in `html_code/`: Home, Explore, Predict, and Model & About.

The site logo lives in `images/` (`logo.svg`, `logo.png`, and `favicon.png` for the browser tab).

## Requirements

- Python 3.9 or newer
- pip

## Setup

From this folder, create a virtual environment and install dependencies:

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
pip install -r requirements.txt
```

macOS / Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
streamlit run app.py
```

The app opens in your browser, usually at http://localhost:8501.
