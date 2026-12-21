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
        ink, grid, card = "#193648", "#cbdade", "#ffffff"
        if accessible:
            a, b = "#0072B2", "#a84400"
    return dict(a=a, b=b, ink=ink, grid=grid, card=card, patterns=accessible, dark=dark)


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
        colors = [c["ink"] if x == v.max() else c["grid"] for x in v]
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
        f.update_traces(
            marker_pattern_shape=["" if x == v.max() else "/" for x in v],
            marker_pattern_fgcolor=c["ink"],
            marker_pattern_fillmode="overlay",
        )
    colour = c["ink"].replace("#", "%23")
    triangle = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 16 16" '
        f'fill="none" stroke="{colour}" stroke-width="1.5" stroke-linejoin="round">'
        '<path d="M8 1.5 15 14H1Z"/><path d="M8 6V10M8 11V12.5"/></svg>'
    )
    for index, median in enumerate(v):
        if median == v.max():
            f.add_layout_image(
                source="data:image/svg+xml," + triangle, xref="paper", yref="paper",
                x=(index + 0.5) / len(v), y=0.98, sizex=0.18, sizey=0.14,
                xanchor="center", yanchor="top",
            )
    f.update_layout(margin_t=4)
    f.update_yaxes(visible=False, range=[0, v.max() * 1.43])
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
    for name, (x, y) in STATIONS.items():
        color = c["a"] if name == a else c["b"] if name == b else "#8095a1"
        selected = name in (a, b)
        position = "bottom center" if name == b else "top center"
        f.add_scatter(
            x=[x],
            y=[y],
            mode="markers+text",
            customdata=[name],
            text=[name if selected else ""],
            textposition=position,
            textfont=dict(size=14, color=c["ink"]),
            marker=dict(
                size=17 if selected else 11,
                color=color,
                symbol="square" if name == b else "circle",
                line=dict(color=c["card"], width=1),
            ),
            hovertemplate="%{customdata}<extra></extra>",
        )
    f.update_xaxes(visible=False, fixedrange=True, range=[115.95, 116.95])
    f.update_yaxes(
        visible=False,
        fixedrange=True,
        range=[39.73, 40.51],
        scaleanchor="x",
        scaleratio=1.3,
    )
    f.add_annotation(
        x=0.02, y=0.97, xref="paper", yref="paper", text="↑ N", showarrow=False
    )
    f.update_layout(
        xaxis2=dict(
            domain=[0.76, 1], range=[115.3, 117.7], visible=False, fixedrange=True
        ),
        yaxis2=dict(
            domain=[0.66, 1], range=[39.35, 41.15], visible=False, fixedrange=True
        ),
    )
    for ring in districts.values():
        x, y = zip(*ring)
        f.add_scatter(
            x=x,
            y=y,
            xaxis="x2",
            yaxis="y2",
            mode="lines",
            fill="toself",
            fillcolor=c["card"],
            line=dict(width=0.7, color=c["ink"]),
            hoverinfo="skip",
        )
    f.add_shape(
        type="rect",
        xref="x2",
        yref="y2",
        x0=115.95,
        x1=116.95,
        y0=39.73,
        y1=40.51,
        line_color=c["a"],
        line_width=2,
    )
    return f


def hourly(pair, a, b, c):
    f = chart(c, 276)
    f.update_layout(legend_yanchor="bottom", legend_y=1.05, margin_t=52)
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
    f.update_layout(legend_yanchor="bottom", legend_y=1.05, legend_traceorder="normal", margin_t=55)
    for k, name, color in [(1, a, c["a"]), (2, "Tie", c["grid"]), (3, b, c["b"])]:
        pct = [100 * r[k] / r[4] if r[4] else None for r in rows]
        f.add_bar(
            y=[r[0] for r in rows],
            x=pct,
            orientation="h",
            name=name,
            marker_color=color,
            texttemplate="%{x:.0f}%",
            textposition="inside",
            textangle=0,
            insidetextanchor="middle",
            insidetextfont_color=c["ink"] if k == 2 else ("#102332" if c["dark"] else "#ffffff"),
            hovertemplate="%{y} · %{x:.1f}%",
        )
    f.update_layout(barmode="stack", uniformtext=dict(minsize=11, mode="hide"))
    f.update_xaxes(range=[0, 100], ticksuffix="%")
    f.update_yaxes(autorange="reversed")
    return f


def scatter(days, pol, name, c):
    f = chart(c, 365)
    f.add_scatter(
        x=days.TEMP,
        y=days.B,
        customdata=days.index.strftime("%Y-%m-%d"),
        mode="markers",
        marker=dict(color=c["b"], size=8, opacity=0.75),
        hovertemplate="%{customdata}<br>%{x} °C · %{y} µg/m³<extra></extra>",
    )
    f.update_layout(dragmode="select")
    f.update_xaxes(title=f"Temperature at {name} (°C)")
    f.update_yaxes(title=f"{pol} (µg/m³)")
    return f

def gold_profile(rows, season, focus_hour, c):
    """Plot the historical hourly profile for one station and pollutant."""
    fig = chart(c, height=365)

    # Give each season a distinct line style.
    season_styles = {
        "Spring": "solid",
        "Summer": "dash",
        "Autumn": "dashdot",
        "Winter": "dot",
    }

    for season_name, line_style in season_styles.items():
        # Sort by hour so the line connects from midnight to 23:00.
        profile = rows[rows["season"] == season_name].sort_values("hour")
        highlighted = season == "All seasons" or season == season_name

        # Pass the quartiles and coverage counts to the hover label.
        hover_values = profile[
            [
                "q1_concentration",
                "q3_concentration",
                "valid_readings",
                "expected_readings",
                "coverage_pct",
            ]
        ].to_numpy()

        fig.add_trace(
            go.Scatter(
                x=profile["hour"],
                y=profile["median_concentration"],
                name=season_name,
                mode="lines",
                line=dict(
                    color=c["a"] if highlighted else c["ink"],
                    dash=line_style,
                    width=3 if highlighted else 2,
                ),
                opacity=1 if highlighted else 0.55,
                customdata=hover_values,
                hovertemplate=(
                    f"{season_name} · %{{x:02.0f}}:00"
                    "<br>Median: %{y:.1f} µg/m³"
                    "<br>Middle 50%: %{customdata[0]:.1f} to %{customdata[1]:.1f} µg/m³"
                    "<br>Readings: %{customdata[2]:.0f} / %{customdata[3]:.0f}"
                    "<br>Coverage: %{customdata[4]:.1f}%"
                    "<extra></extra>"
                ),
            )
        )

    # Mark the hour selected in the dashboard controls.
    fig.add_vline(x=focus_hour, line_dash="dot", line_color=c["ink"])
    fig.update_xaxes(title_text="Hour of day", range=[0, 23], dtick=3)
    fig.update_yaxes(title_text="Median concentration (µg/m³)")

    return fig
