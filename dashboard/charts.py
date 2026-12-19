import json
from pathlib import Path
import plotly.graph_objects as go
from measurements import STATIONS, overview

districts = json.loads(
    Path(__file__).with_name("districts.json").read_text(encoding="utf-8")
)


def palette(dark, accessible):
    if dark:
        a, b = "#88baff", "#ffa36b"
        ink, grid, card = "#e9f4fb", "#43596b", "#172a38"
        if accessible:
            a, b = "#65c5f6", "#E69F00"
    else:
        a, b = "#235fa7", "#b44b12"
        ink, grid, card = "#1b3646", "#d5e0e5", "#ffffff"
        if accessible:
            a, b = "#0072B2", "#D55E00"
    return dict(a=a, b=b, ink=ink, grid=grid, card=card, patterns=bool(accessible), dark=bool(dark))


def chart(c, height=300):
    f = go.Figure()
    f.update_layout(
        template="none",
        height=height,
        margin=dict(l=12, r=18, t=20, b=10),
        paper_bgcolor=c["card"],
        plot_bgcolor=c["card"],
        font=dict(color=c["ink"], size=13),
        legend=dict(orientation="h", y=1.04),
        hoverlabel=dict(bgcolor=c["card"], font_color=c["ink"]),
    )
    f.update_xaxes(automargin=True, showgrid=False)
    f.update_yaxes(automargin=True, gridcolor=c["grid"], zerolinecolor=c["grid"])
    return f


def seasonal(pol, c):
    v = overview[pol]
    colors = ["#369452", "#eab729", "#db661b", "#428ad6"]
    if c["dark"]:
        colors = ["#74ce83", "#ffda50", "#ff923f", "#81c5ff"]
    if c["patterns"]:
        peak = "#00d7ff" if c["dark"] else "#00bcff"
        colors = [peak if x == v.max() else c["card"] for x in v]
    f = chart(c, 175)
    f.add_bar(
        x=v.index,
        y=v,
        text=v,
        textposition="outside",
        cliponaxis=False,
        marker_color=colors,
        hovertemplate="%{x} · %{y} µg/m³<extra></extra>",
    )
    if c["patterns"]:
        f.update_traces(marker_pattern_shape=["" if x == v.max() else "/" for x in v],
                        marker_pattern_fgcolor=c["ink"], marker_pattern_fillmode="overlay")
    f.update_yaxes(visible=False, range=[0, v.max() * 1.25])
    return f


def station_map(a, b, c):
    f = chart(c, 435)
    f.update_layout(margin=dict(l=0, r=0, t=0, b=0), showlegend=False, dragmode=False)
    for ring in districts.values():
        x, y = zip(*ring)
        f.add_scatter(
            x=x,
            y=y,
            mode="lines",
            line=dict(width=1, color=c["grid"]),
            fill="toself",
            fillcolor="rgba(112,154,168,.09)",
            hoverinfo="skip",
        )
    # Draw the selected sites last so nearby markers cannot cover them.
    names = [name for name in STATIONS if name not in (a, b)] + [a, b]
    for name in names:
        x, y = STATIONS[name]
        color = c["a"] if name == a else c["b"] if name == b else "#8095a1"
        selected = name in (a, b)
        f.add_scatter(
            x=[x],
            y=[y],
            mode="markers",
            customdata=[name],
            marker=dict(
                size=17 if selected else 11,
                color=color,
                symbol="square" if name == b else "circle",
                line=dict(color=c["card"], width=1),
            ),
            hovertemplate="%{customdata}<extra></extra>",
        )
    f.update_xaxes(visible=False, range=[115.82, 117.02], fixedrange=True)
    f.update_yaxes(visible=False, range=[39.815, 40.37], fixedrange=True)
    return f


def hourly(pair, a, b, c):
    f = chart(c, 276)
    v = pair.groupby(pair.index.hour).median().reindex(range(24))
    for key, name, color, style, symbol in [
        ("A", a, c["a"], "solid", "circle"),
        ("B", b, c["b"], "dash", "square"),
    ]:
        f.add_scatter(
            x=v.index,
            y=v[key],
            mode="lines+markers",
            name=name,
            line=dict(color=color, dash=style, width=2.5),
            marker_symbol=symbol,
        )
    f.update_xaxes(dtick=3, range=[-0.4, 23.4], title="Hour")
    f.update_yaxes(title="µg/m³", rangemode="tozero")
    f.update_layout(hovermode="x unified")
    return f


def differences(pair, c):
    gap = pair.B - pair.A
    by_hour = gap.groupby(gap.index.hour)
    f = chart(c, 245)
    for q in [0.25, 0.75, 0.5]:
        values = by_hour.quantile(q).reindex(range(24))
        f.add_scatter(
            x=values.index,
            y=values,
            mode="lines",
            showlegend=False,
            name=f"{q:.0%}",
            line=dict(color=c["ink"], width=2.5 if q == 0.5 else 0.6),
            fill="tonexty" if q == 0.75 else None,
            fillcolor="rgba(120,156,176,.3)",
        )
    f.add_hline(y=0, line_dash="dot", line_color=c["ink"])
    f.update_xaxes(dtick=2, range=[-0.4, 23.4], title="Hour")
    f.update_yaxes(title="µg/m³")
    f.update_layout(hovermode="x unified")
    grid = (
        gap.groupby([gap.index.month, gap.index.hour])
        .median()
        .unstack()
        .reindex(columns=range(24))
    )
    h = chart(c, 145 + 19 * len(grid))
    h.add_heatmap(
        x=grid.columns,
        y=[str(m) for m in grid.index],
        z=grid.values,
        zmid=0,
        colorscale=[c["a"], c["card"], c["b"]],
        hovertemplate="Month %{y} · %{x}:00<br>Gap %{z:.1f} µg/m³<extra></extra>",
        hoverongaps=False,
    )
    h.update_yaxes(type="category", autorange="reversed", title="Month")
    h.update_xaxes(dtick=1, title="Hour")
    return f, h


def shares(rows, a, b, c):
    f = chart(c, 355)
    for k, name, color in [(1, a, c["a"]), (2, "Tie", c["grid"]), (3, b, c["b"])]:
        pct = [100 * r[k] / r[4] if r[4] else None for r in rows]
        f.add_bar(
            y=[r[0] for r in rows],
            x=pct,
            orientation="h",
            name=name,
            marker_color=color,
            
            insidetextfont=dict(
                color=c["ink"] if k == 2 else c["card"],
            ),
            text=[f"{v:.0f}%" if v and v > 10 else "" for v in pct],
            textposition="inside",
            hovertemplate="%{y} · %{x:.1f}%",
        )
    f.update_layout(barmode="stack", uniformtext=dict(minsize=11, mode="hide"))
    f.update_xaxes(range=[0, 100], ticksuffix="%")
    f.update_yaxes(autorange="reversed")
    return f

