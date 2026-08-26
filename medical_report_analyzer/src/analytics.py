"""
Analytics helpers: builds Plotly figures from the current analysis result.
Every function returns None when there isn't enough real data to plot --
callers should skip rendering rather than showing an empty chart.
"""

from collections import Counter

import plotly.graph_objects as go

from src.config import THEME

_CHART_COLORS = [THEME["primary"], THEME["secondary"], THEME["warning"], THEME["success"], THEME["error"]]


def _base_layout(fig, title: str):
    fig.update_layout(
        title=title,
        paper_bgcolor=THEME["card"],
        plot_bgcolor=THEME["card"],
        font=dict(color=THEME["text"], family="Inter, sans-serif"),
        margin=dict(l=30, r=20, t=50, b=30),
    )
    return fig


def entity_type_distribution_chart(counts_by_label: dict):
    if not counts_by_label:
        return None
    labels = list(counts_by_label.keys())
    values = [sum(counter.values()) for counter in counts_by_label.values()]
    if sum(values) == 0:
        return None

    fig = go.Figure(data=[go.Pie(
        labels=labels, values=values, hole=0.45,
        marker=dict(colors=_CHART_COLORS * ((len(labels) // len(_CHART_COLORS)) + 1)),
    )])
    return _base_layout(fig, "Entity Type Distribution")


def entity_frequency_chart(counts_by_label: dict, top_n: int = 15):
    if not counts_by_label:
        return None
    combined = Counter()
    for counter in counts_by_label.values():
        combined.update(counter)
    if not combined:
        return None

    top = combined.most_common(top_n)
    terms = [t for t, _ in top][::-1]
    freqs = [c for _, c in top][::-1]

    fig = go.Figure(data=[go.Bar(x=freqs, y=terms, orientation="h", marker_color=THEME["primary"])])
    return _base_layout(fig, "Most Frequent Medical Terms")


def medical_category_distribution_chart(history_rows: list):
    """history_rows: list of dicts with a 'prediction' field, from the DB."""
    if not history_rows:
        return None
    counter = Counter(r["prediction"] for r in history_rows if r.get("prediction"))
    if not counter:
        return None

    labels = list(counter.keys())
    values = list(counter.values())
    fig = go.Figure(data=[go.Bar(x=labels, y=values, marker_color=THEME["secondary"])])
    fig.update_xaxes(tickangle=-30)
    return _base_layout(fig, "Medical Category Distribution (History)")


def text_length_chart(word_count: int, avg_history_word_count: float = None):
    if not word_count:
        return None
    labels = ["Current Report"]
    values = [word_count]
    if avg_history_word_count:
        labels.append("Average (History)")
        values.append(round(avg_history_word_count))

    fig = go.Figure(data=[go.Bar(x=labels, y=values, marker_color=THEME["primary"])])
    fig.update_yaxes(title_text="Word Count")
    return _base_layout(fig, "Text Length Statistics")
