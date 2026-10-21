"""Altair charts themed to the BigMart palette."""

from __future__ import annotations

from typing import Any

import altair as alt
import pandas as pd

PRIMARY = "#4f46e5"
SECONDARY = "#006c49"
TERTIARY = "#bf0f3c"
MUTED = "#777587"
GRID = "#e2e7ff"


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
    frame["mid"] = (frame["start"].astype(float) + frame["end"].astype(float)) / 2
    bars = (
        alt.Chart(frame)
        .mark_bar(color=PRIMARY, cornerRadiusTopLeft=2, cornerRadiusTopRight=2)
        .encode(
            x=alt.X("mid:Q", title="Item_Outlet_Sales ($)"),
            y=alt.Y("count:Q", title="Frequency"),
            tooltip=["start", "end", "count"],
        )
    )
    layers = [bars]
    rules = []
    if mean is not None:
        rules.append({"x": float(mean), "label": "Mean"})
    if median is not None:
        rules.append({"x": float(median), "label": "Median"})
    if rules:
        rule_frame = pd.DataFrame(rules)
        layers.append(
            alt.Chart(rule_frame)
            .mark_rule(strokeDash=[4, 3], color=TERTIARY)
            .encode(x="x:Q", tooltip=["label", "x"])
        )
    return _theme(alt.layer(*layers).properties(height=280))


def scatter(points: list[dict[str, Any]], *, x: str, y: str, x_title: str, y_title: str) -> alt.Chart:
    frame = pd.DataFrame(points)
    if len(frame) > 2000:
        frame = frame.sample(2000, random_state=42)
    marks = (
        alt.Chart(frame)
        .mark_circle(color=PRIMARY, opacity=0.45, size=28)
        .encode(
            x=alt.X(f"{x}:Q", title=x_title),
            y=alt.Y(f"{y}:Q", title=y_title),
            tooltip=[x, y],
        )
    )
    return _theme(marks.properties(height=280))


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
            x=alt.X("actual:Q", title="Actual sales ($)", scale=alt.Scale(domain=[0, limit])),
            y=alt.Y("predicted:Q", title="Predicted sales ($)", scale=alt.Scale(domain=[0, limit])),
            tooltip=["actual", "predicted"],
        )
    )
    line = (
        alt.Chart(diagonal)
        .mark_line(strokeDash=[5, 4], color=MUTED)
        .encode(x="actual:Q", y="predicted:Q")
    )
    return _theme((line + points_chart).properties(height=320))


def preview_bars(values: list[float]) -> alt.Chart:
    frame = pd.DataFrame({"bin": list(range(len(values))), "count": values})
    chart = (
        alt.Chart(frame)
        .mark_bar(color=PRIMARY, cornerRadiusTopLeft=2, cornerRadiusTopRight=2)
        .encode(x=alt.X("bin:O", axis=None), y=alt.Y("count:Q", axis=None))
        .properties(height=90)
    )
    return chart.configure(background="transparent").configure_view(strokeWidth=0)
