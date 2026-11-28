# Changelog

## 2026-11-27: Connect the site to the gradient boosting model

The site still described an earlier linear regression prototype, and the Predict
page mixed real and placeholder numbers. These changes make the API and every
page match the saved model, `gbr_item_sales.pkl`, and the notebook that produced
it (`DATA440_Grp1.Phase3_BigMart_Modeling_FINAL.ipynb`, commit `209ca06`).
The model itself is unchanged and was not retrained.

### API

The Flask API moved from the root of the `backend-api` branch to `api/` on this
branch. It is still Flask, with the same `/predict` route, request fields, and
`Item_Outlet_Sales` response key.

| Change | Why |
|---|---|
| Still loads the model with `from pycaret import load_model`, now with PyCaret pinned to 4.0.0a8 | That import needs PyCaret 4.0, which is a pre-release; a plain `pip install pycaret` gives 3.3.2. Version 3.3.0 was tested and fails to import alongside scikit-learn 1.9.1, which the model file was saved with. |
| `Outlet_Age` is `2013 - year`, not `current year - year` | The model was trained on 2013. Ages were 13 years too high, which changed estimates (one Dairy example: $3,671 instead of $4,097). |
| Predictions have a floor of $0 | Cheap grocery items could return a negative figure, for example -$144. |
| Added `range_low` and `range_high` to the response | Gives the site a real range, taken from test-set errors. |
| Price, weight, visibility, and year are limited to the training data range | The API accepted values such as a $1 billion price or a store opened in 2020. |
| Category must suit the item type, and fat content must suit both | Combinations such as a drink in Fruits and Vegetables do not exist in the data. |
| Removed the `Non-Edible` fat content value | The model never saw it and silently treated it as Low Fat. |
| `NaN` and non-text category values return 422 | They caused a 500 error. |
| The model file is found relative to `app.py`; added `python api/app.py` startup | Loading depended on the folder the command was run from. |
| Added `api/requirements.txt` | There was no dependency list. `pycaret` is pinned to 4.0.0a8 and `scikit-learn` to 1.9.1 to match the model file. |

**Callers to check:** requests with the old looser values now get a 422.

### Predict page

| Change | Why |
|---|---|
| Removed the hardcoded confidence interval, feature contributions, baseline notes, and tip | They were placeholder numbers that did not come from the model. |
| Added "Typical range" | It held 90% of actual sales for similarly sized test predictions. It is wide, because the model's errors are. |
| No figure is shown before an estimate or after a failed request | A made-up estimate appeared in both cases, and real results were labelled "Sample estimate". |
| A notice appears when inputs change after an estimate | Stops an old figure being read as the new one. |
| The estimate button and result stay on screen while scrolling (wide screens) | The result was out of view after pressing the button on this long page. |
| Item category and fat content follow the item type | Only Dairy has a category choice. Household, Health and Hygiene, Others, Hard Drinks, and dairy drinks are recorded only as Low Fat. |
| Fruits and Vegetables keeps both fat content values | The data has 630 Low Fat and 602 Regular rows for it. The setting barely affects estimates. |
| Store type, size, location, and year can be chosen in any combination, with a warning when no store in the data matches | Testing new combinations is useful, but those estimates cannot be checked against real sales. |
| Removed the outlet size "Missing" | The API rejects it. Training filled the three blank stores with "Small". |
| Store age is shown as of 2013 | It was measured to 2024. |
| Visibility shows as a true percentage | A value of 0.054 displayed as "0.1%" instead of "5.4%". The API still receives a ratio. |
| `API_URL` defaults to `http://127.0.0.1:5000/predict`; added `.env.example` | The page failed unless an undocumented setting was present. |

### Home, Model & About, Explore, header, and footer

| Was | Now | Why |
|---|---|---|
| Multivariate OLS / linear regression | Gradient Boosting Regressor | Matches the saved model. |
| R² 0.579, RMSE 1,069, MAE 792 | R² 0.606, RMSE 1,035, MAE 730 | Recalculated from the model; matches the notebook. |
| Coefficients | Feature importance | A tree model has no coefficients. |
| Median weight fill; blank size kept as "Missing" | Mean weight per product; most common size per store type | Matches the notebook's cleaning. |
| Visibility zeros left as is | Kept and flagged with `Visibility_Zero` | Matches the notebook. |
| Establishment year as a feature | `Outlet_Age`, `Item_Category`, `MRP_Bins` described | These are the model's inputs. |
| "Planned", "prototype", "in development", "raw" | Describes what was done | The work is complete. |
| "How it works" described a linear equation and attribution | Describes boosted trees and the typical range | Matches what the site does. |
| Store codes such as OUT027 on Explore and Model & About | Counts of stores | The codes mean nothing to a reader and are not model inputs. |
| Team credits did not appear | Shown on Model & About | The content entry was missing. |
| Sample estimate and preview charts | Regenerated from the model | They came from the old model. |

### Project

- Added `scripts/build_model_data.py`, which rebuilds the model figures in
  `content_data.json` and `api/error_bands.json` from the model and `train.csv`.
- Added API and page tests in `tests/`.
- Removed `api/logs.log` (a local log containing a file path) and ignored `*.log`.
- Raised the minimum Streamlit version to 1.67.0, the version tested.
- Updated the README with API setup and test commands.
- Removed `html_code/`, the mock-ups and specification for the original linear
  regression design. It remains in Git history.

### Not changed

- Explore page charts and sales figures.
