"""Altair charts themed to the SmartMart palette."""

from __future__ import annotations

from typing import Any

import altair as alt
import pandas as pd

PRIMARY = "#4f46e5"
SECONDARY = "#006c49"
TERTIARY = "#bf0f3c"
MUTED = "#6b6979"
RULE = "#464555"
GRID = "#e2e7ff"
X_MAX = 10000
Y_MAX = 1200


def _theme(chart: alt.Chart) -> alt.Chart:
    return (
        chart.configure(background="transparent")
        .configure_axis(
            gridColor=GRID,
            labelColor=MUTED,
            titleColor="#464555",
            labelFont="Inter",
            titleFont="Inter",
            domainColor="#c7c4d8",
        )
        .configure_view(strokeWidth=0)
        .configure_legend(labelFont="Inter", titleFont="Inter", labelColor=MUTED)
    )


def histogram(bins: list[dict[str, Any]], *, mean: float | None = None, median: float | None = None) -> alt.Chart:
    frame = pd.DataFrame(bins)
    frame["range"] = frame.apply(
        lambda row: f"${float(row['start']):,.0f}–${float(row['end']):,.0f}: {int(row['count']):,} pairs", axis=1
    )
    x_scale = alt.Scale(domain=[0, X_MAX], nice=False)
    y_scale = alt.Scale(domain=[0, Y_MAX], nice=False)
    bars = (
        alt.Chart(frame)
        .mark_rect(color=PRIMARY, stroke="white", strokeWidth=1, clip=True)
        .encode(
            x=alt.X(
                "start:Q",
                title="Sales per item per store, grouped in $500 bands",
                scale=x_scale,
                axis=alt.Axis(format="$,.0f", values=list(range(0, X_MAX + 1, 1000))),
            ),
            x2="end:Q",
            y=alt.Y("count:Q", title="Number of product–store pairs", scale=y_scale),
            y2=alt.value(280),
            tooltip=[alt.Tooltip("range:N", title="Sales band")],
        )
    )
    layers = [bars]
    # Labels sit in the headroom above the tallest bar; the median (left of the
    # mean) is right-aligned to its line so the two labels never collide.
    rules = []
    if median is not None:
        rules.append({"x": float(median), "label": f"Median ${median:,.0f}", "align": "right", "dx": -5})
    if mean is not None:
        rules.append({"x": float(mean), "label": f"Mean ${mean:,.0f}", "align": "left", "dx": 5})
    for rule in rules:
        base = alt.Chart(pd.DataFrame([{**rule, "top": Y_MAX}]))
        layers.append(base.mark_rule(strokeDash=[4, 3], color=RULE).encode(x=alt.X("x:Q", scale=x_scale)))
        layers.append(
            base.mark_text(align=rule["align"], dx=rule["dx"], dy=-6, baseline="bottom", color=RULE, fontSize=12, fontWeight=600)
            .encode(x=alt.X("x:Q", scale=x_scale), y=alt.Y("top:Q", scale=y_scale), text="label:N")
        )
    return _theme(alt.layer(*layers).properties(height=280, padding={"top": 24, "left": 5, "right": 10, "bottom": 5}))


def scatter(
    points: list[dict[str, Any]],
    *,
    x: str,
    y: str,
    x_title: str,
    y_title: str,
    axes: bool = True,
) -> alt.Chart:
    frame = pd.DataFrame(points)
    if len(frame) > 2000:
        frame = frame.sample(2000, random_state=42)
    x_enc = alt.X(f"{x}:Q", title=x_title) if axes else alt.X(f"{x}:Q", axis=None)
    y_enc = alt.Y(f"{y}:Q", title=y_title) if axes else alt.Y(f"{y}:Q", axis=None)
    if axes:
        tooltip = [
            alt.Tooltip(f"{x}:Q", title=x_title or x, format="$,.0f"),
            alt.Tooltip(f"{y}:Q", title=y_title or y, format="$,.0f"),
        ]
    else:
        tooltip = []
    marks = alt.Chart(frame).mark_circle(color=PRIMARY, opacity=0.45, size=28).encode(x=x_enc, y=y_enc, tooltip=tooltip)
    return _theme(marks.properties(height=280 if axes else 140))


def parity(points: list[dict[str, Any]], *, axis_max: float | None = None) -> alt.Chart:
    frame = pd.DataFrame(points)
    if len(frame) > 2000:
        frame = frame.sample(2000, random_state=42)
    observed_max = float(frame[["actual", "predicted"]].max().max()) if len(frame) else 1
    limit = float(axis_max) if axis_max else observed_max
    diagonal = pd.DataFrame({"actual": [0, limit], "predicted": [0, limit]})
    points_chart = (
        alt.Chart(frame)
        .mark_circle(color=PRIMARY, opacity=0.4, size=30)
        .encode(
            x=alt.X("actual:Q", title="Actual sales ($)", scale=alt.Scale(domain=[0, limit]), axis=alt.Axis(format="$,.0f")),
            y=alt.Y("predicted:Q", title="Predicted sales ($)", scale=alt.Scale(domain=[0, limit]), axis=alt.Axis(format="$,.0f")),
            tooltip=[
                alt.Tooltip("actual:Q", title="Actual sales", format="$,.0f"),
                alt.Tooltip("predicted:Q", title="Predicted sales", format="$,.0f"),
            ],
        )
    )
    line = (
        alt.Chart(diagonal)
        .mark_line(strokeDash=[5, 4], color=MUTED)
        .encode(x="actual:Q", y="predicted:Q")
    )
    label = (
        alt.Chart(pd.DataFrame({"actual": [limit * 0.62], "predicted": [limit * 0.62], "label": ["Perfect prediction"]}))
        .mark_text(align="left", baseline="bottom", dx=6, dy=-6, color=MUTED, fontSize=12, angle=330)
        .encode(x="actual:Q", y="predicted:Q", text="label:N")
    )
    return _theme((line + points_chart + label).properties(height=320))


def preview_bars(values: list[float]) -> alt.Chart:
    frame = pd.DataFrame({"bin": list(range(len(values))), "count": values})
    chart = (
        alt.Chart(frame)
        .mark_bar(color=PRIMARY, cornerRadiusTopLeft=2, cornerRadiusTopRight=2)
        .encode(x=alt.X("bin:O", axis=None), y=alt.Y("count:Q", axis=None))
        .properties(height=90)
    )
    return chart.configure(background="transparent").configure_view(strokeWidth=0)
