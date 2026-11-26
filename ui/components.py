"""HTML blocks that follow the SmartMart card layout."""

from __future__ import annotations

from typing import Any

import streamlit as st

from ui.format import esc, money, signed_money, signed_number, text


def section_heading(index: str, title: str, aside: str = "") -> None:
    aside_html = f"<span class='bm-label'>{esc(aside)}</span>" if aside else ""
    st.markdown(
        f"<h2><span class='bm-section-index'>{esc(index)}</span>{esc(title)}</h2>",
        unsafe_allow_html=True,
    )
    if aside_html:
        st.caption(aside)


def stat_grid(stats: list[dict[str, Any]]) -> None:
    cells = []
    for stat in stats:
        badge = stat.get("badge")
        tone = stat.get("tone", "positive")
        pill_class = "bm-pill" if tone == "positive" else "bm-pill bm-pill-risk" if tone == "negative" else "bm-pill bm-pill-neutral"
        badge_html = f"<span class='{pill_class}'>{esc(badge)}</span>" if badge else ""
        sub_html = f"<span class='bm-row-note'>{esc(stat.get('sub'))}</span>" if stat.get("sub") else ""
        cells.append(
            f"""
            <div class="bm-stat">
              <span class="bm-label">{esc(stat.get("label"))}</span>
              <span class="bm-value">{esc(stat.get("value"))}</span>
              {sub_html}
              {badge_html}
            </div>
            """
        )
    st.html(f"<div class='bm-stat-grid'>{''.join(cells)}</div>")


def callout(title: str, body: str) -> None:
    if not body:
        return
    st.html(
        f"""
        <div class="bm-callout">
          <div>
            <strong>{esc(title)}</strong>
            <div class="bm-lead">{esc(body)}</div>
          </div>
        </div>
        """
    )


def ranked_rows(rows: list[dict[str, Any]], *, tone: str = "primary", as_money: bool = True) -> None:
    if not rows:
        st.caption("No rows to show.")
        return
    amounts = [abs(float(row.get("value") or 0)) for row in rows]
    peak = max(amounts) or 1
    blocks = []
    for index, row in enumerate(rows, start=1):
        value = float(row.get("value") or 0)
        width = max(2, min(100, abs(value) / peak * 100))
        shown = row.get("display")
        if shown is None:
            shown = money(value) if as_money else f"{value:,.2f}"
        note = row.get("note")
        note_html = f"<div class='bm-row-note'>{esc(note)}</div>" if note else ""
        share = row.get("share")
        share_html = f"<span class='bm-row-note'>{esc(share)}</span>" if share else ""
        row_tone = row.get("tone", tone)
        blocks.append(
            f"""
            <div class="bm-row" style="display:block">
              <div style="display:flex;justify-content:space-between;gap:0.75rem;align-items:center">
                <div>
                  <span class="bm-row-note">{index:02d}</span>
                  <span class="bm-row-name">{esc(row.get("name"))}</span>
                  {note_html}
                </div>
                <div style="text-align:right">
                  <div class="bm-amount {esc(row_tone)}">{esc(shown)}</div>
                  {share_html}
                </div>
              </div>
              <div class="bm-track {esc(row_tone)}"><span style="width:{width:.1f}%"></span></div>
            </div>
            """
        )
    st.html("".join(blocks))


def contribution_rows(rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    peak = max(abs(float(row.get("value") or 0)) for row in rows) or 1
    blocks = []
    for row in rows:
        value = float(row.get("value") or 0)
        tone = "positive" if value > 0 else "negative" if value < 0 else "neutral"
        width = max(2, min(100, abs(value) / peak * 100))
        shown = row.get("display") or signed_money(value)
        note = row.get("note")
        note_html = f"<div class='bm-row-note'>{esc(note)}</div>" if note else ""
        blocks.append(
            f"""
            <div style="margin-bottom:0.85rem">
              <div style="display:flex;justify-content:space-between;gap:0.75rem">
                <span class="bm-row-name">{esc(row.get("label"))}</span>
                <span class="bm-amount {tone}">{esc(shown)}</span>
              </div>
              <div class="bm-track {tone}"><span style="width:{width:.1f}%"></span></div>
              {note_html}
            </div>
            """
        )
    st.html("".join(blocks))


def coefficient_rows(rows: list[dict[str, Any]]) -> None:
    if not rows:
        st.caption("No coefficients to show.")
        return
    peak = max(abs(float(row.get("value") or 0)) for row in rows) or 1
    blocks = [
        """
        <div class="bm-legend">
          <span><i class="pos"></i>Raises the estimate</span>
          <span><i class="neg"></i>Lowers the estimate</span>
        </div>
        """
    ]
    for row in rows:
        value = float(row.get("value") or 0)
        width = max(1, min(50, abs(value) / peak * 50))
        side = "pos" if value >= 0 else "neg"
        shown = row.get("display") or signed_number(value)
        blocks.append(
            f"""
            <div style="margin-bottom:0.7rem">
              <div style="display:flex;justify-content:space-between;gap:0.75rem">
                <span class="bm-row-name">{esc(row.get("name"))}</span>
                <span class="bm-amount">{esc(shown)}</span>
              </div>
              <div class="bm-split"><i class="{side}" style="width:{width:.1f}%"></i></div>
            </div>
            """
        )
    st.html("".join(blocks))


def quality_cards(issues: list[dict[str, Any]]) -> None:
    cards = []
    for issue in issues:
        cards.append(
            f"""
            <div class="bm-issue">
              <div style="display:flex;justify-content:space-between;gap:0.5rem">
                <span class="bm-label">{esc(issue.get("feature"))}</span>
                <span class="bm-pill bm-pill-risk">{esc(issue.get("badge"))}</span>
              </div>
              <div class="bm-metric" style="font-size:24px">{esc(issue.get("headline"))}</div>
              <p class="bm-lead" style="font-size:13px">{esc(issue.get("detail"))}</p>
              <div class="bm-mini">
                <span class="bm-label">Planned fix</span>
                <span class="bm-value">{esc(issue.get("remediation"))}</span>
              </div>
            </div>
            """
        )
    st.html(f"<div class='bm-quality-grid bm-cols-auto'>{''.join(cards)}</div>")


def cleaning_cards(steps: list[dict[str, Any]]) -> None:
    cards = []
    for step in steps:
        cards.append(
            f"""
            <div class="bm-clean">
              <div style="display:flex;justify-content:space-between;gap:0.5rem">
                <span class="bm-section-index">{esc(step.get("step"))}</span>
                <span class="bm-label">{esc(step.get("kind"))}</span>
              </div>
              <h3 style="margin:0.6rem 0">{esc(step.get("title"))}</h3>
              <div class="bm-mini">
                <span class="bm-label">Problem found</span>
                <span class="bm-value" style="font-weight:500">{esc(step.get("problem"))}</span>
              </div>
              <div class="bm-mini" style="margin-top:0.45rem">
                <span class="bm-label">Planned treatment</span>
                <span class="bm-value" style="font-weight:500">{esc(step.get("treatment"))}</span>
              </div>
              <div class="bm-row-note" style="margin-top:0.6rem">{esc(step.get("result"))}</div>
            </div>
            """
        )
    st.html(f"<div class='bm-clean-grid bm-cols-4'>{''.join(cards)}</div>")


def metric_tiles(metrics: list[dict[str, Any]]) -> None:
    cards = []
    for metric in metrics:
        tone = metric.get("tone", "neutral")
        pill = "bm-pill" if tone == "positive" else "bm-pill bm-pill-risk" if tone == "negative" else "bm-pill bm-pill-neutral"
        cards.append(
            f"""
            <div class="bm-issue">
              <div style="display:flex;justify-content:space-between;gap:0.5rem;align-items:center">
                <span class="bm-label">{esc(metric.get("label"))}</span>
                <span class="{pill}">{esc(metric.get("badge"))}</span>
              </div>
              <div class="bm-metric">{esc(metric.get("value"))}</div>
              <div class="bm-row-name">{esc(metric.get("subtitle"))}</div>
              <p class="bm-lead" style="font-size:13px">{esc(metric.get("note"))}</p>
            </div>
            """
        )
    st.html(f"<div class='bm-quality-grid bm-cols-3'>{''.join(cards)}</div>")


def feature_chips(features: list[dict[str, Any]]) -> None:
    chips = []
    for feature in features:
        name = feature.get("name", feature) if isinstance(feature, dict) else feature
        primary = isinstance(feature, dict) and feature.get("primary")
        style = (
            "background:#4f46e5;color:#fff;font-weight:600"
            if primary
            else "background:#fff;color:#131b2e"
        )
        chips.append(
            f"<span class='bm-badge' style='{style}'>{esc(name)}</span>"
        )
    st.html(f"<div style='display:flex;flex-wrap:wrap;gap:0.4rem'>{''.join(chips)}</div>")


def flow_steps(steps: list[dict[str, Any]]) -> None:
    cards = []
    for index, step in enumerate(steps, start=1):
        cards.append(
            f"""
            <div class="bm-flow">
              <div style="display:flex;gap:0.5rem;align-items:center">
                <span class="bm-section-index" style="border-radius:999px">{index}</span>
                <strong>{esc(step.get("title"))}</strong>
              </div>
              <p class="bm-lead" style="font-size:13px;margin-top:0.45rem">{esc(step.get("body"))}</p>
            </div>
            """
        )
    st.html(f"<div class='bm-quality-grid bm-cols-3'>{''.join(cards)}</div>")


def missing(label: str) -> None:
    st.caption(f"{label} is not available.")


def show(value: object) -> str:
    return text(value)
