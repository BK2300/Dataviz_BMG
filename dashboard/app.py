from dash import Dash, Input, Output, State, dcc, html
import numpy as np
import models
import charts
from measurements import POLLUTANTS, STATIONS, SEASONS, compare, matched, gold_profiles

app = Dash(__name__, title="Beijing Air")
pages = ["Overview", "Where", "When", "What", "Explore"]
defaults = ["Aotizhongxin", "Changping", "PM2.5", "All seasons", "All years", 15]
ids = ["first", "second", "pollutant", "season", "year", "hour"]
options = [
    list(STATIONS),
    list(STATIONS),
    POLLUTANTS,
    ["All seasons"] + SEASONS,
    ["All years", "2013", "2014", "2015", "2016", "2017"],
    [{"label": f"{h:02}:00", "value": h} for h in range(24)],
]
labels = ["Station A", "Station B", "Pollutant", "Season", "Year", "Focus hour"]


def graph(name):
    return dcc.Graph(
        style={
            "height": (
                "175px"
                if name.startswith("mini")
                else {
                    "map": "435px",
                    "daily": "305px",
                    "gap": "245px",
                    "months": "300px",
                }.get(name, "365px")
            )
        },
        responsive=True,
        id=name,
        config={"displaylogo": False, "responsive": True, "displayModeBar": "hover"},
    )


def card(*items):
    return html.Article(list(items))


def grid(*items):
    return html.Div(list(items), className="grid")


def switch(name, label):
    return dcc.Checklist(
        id=name,
        options=[{"label": label, "value": "on"}],
        value=[],
        className="switch",
        persistence=True,
        persistence_type="local",
    )


def table(headers, rows):
    return html.Table(
        [
            html.Thead(html.Tr([html.Th(x) for x in headers])),
            html.Tbody([html.Tr([html.Td(x) for x in r]) for r in rows]),
        ]
    )


def nav(name):
    return html.A(name, href="#" + name, id="link" + name)


def section(name, *items):
    return html.Section(list(items), id=name + "Page", hidden=name != "Overview")


filters = []
for key, label, values, default in zip(ids, labels, options, defaults):
    filters.append(
        html.Div(
            [
                html.Label(label, htmlFor=key),
                dcc.Dropdown(
                    values, default, id=key, clearable=False, searchable=False,
                    maxHeight=440 if key in ("first", "second") else 260,
                ),
            ]
        )
    )

overview = section(
    "Overview",
    html.H1("How did air pollution vary across Beijing and over time?"),
    grid(
        card(
            html.H2("Which seasons had the highest medians?"),
            html.P(
                "All available station-hours · µg/m³ · Each chart has its own scale."
            ),
            html.Div(
                [
                    html.Div([html.B(p), graph("mini" + str(i))])
                    for i, p in enumerate(POLLUTANTS)
                ],
                className="minis",
            ),
        ),
        card(
            html.H2("Explore the data"),
            *[
                html.A([html.B(n + " →"), html.P(t)], href="#" + n, className="step")
                for n, t in zip(
                    pages[1:],
                    [
                        "Compare two monitoring sites.",
                        "Check how the gap changed by hour.",
                        "Compare all six pollutants.",
                        "Compare weather and pollution.",
                    ],
                )
            ],
        ),
    ),
)

where = section(
    "Where",
    html.H1("Where did concentrations differ?"),
    grid(
        card(
            html.H2("Beijing, China · 12 monitoring sites"),
            graph("map"),
        ),
        card(
            html.Div(id="scores"),
            html.H2("Across the day"),
            graph("daily"),
        ),
    ),
    card(
        html.H2(id="goldProfileTitle"),
        html.P("Historical baseline for March 2013 through February 2017."),
        dcc.RadioItems(
            options=[
                {"label": "Station A", "value": "A"},
                {"label": "Station B", "value": "B"},
            ],
            value="A",
            id="goldProfileStation",
            inline=True,
        ),
        graph("goldProfile"),
    ),
)
when = section(
    "When",
    html.H1("When did the gap change direction?"),
    card(
        html.H2(id="gapTitle"),
        html.P(
            "The line shows the median of hourly differences. The band contains the middle 50%. Positive values mean station B measured more."
        ),
        graph("gap"),
        html.H2("Did the pattern repeat across months?"),
        html.P(
            "Median difference in µg/m³ by calendar month and hour. Blank cells have no paired readings."
        ),
        graph("months"),
    ),
)
what = section(
    "What",
    html.H1("Did other pollutants follow the same pattern?"),
    grid(
        card(
            html.H2("Share of days with higher readings"),
            html.P(
                "Share of paired dates at the focus hour. Grey indicates equal readings."
            ),
            graph("shares"),
        ),
        card(
            html.H2("Median readings · µg/m³"),
            html.Div(id="numbers"),
        ),
    ),
)
explore = section(
    "Explore",
    html.H1("How does air pollution vary with the weather?"),
    dcc.Dropdown(options=[{"label": label, "value": key} for key, label in models.WEATHER.items()],
                 value="TEMP", clearable=False, id="variable", style={"maxWidth": "250px"}),
    grid(
        card(html.H2(id="weatherTitle"), graph("weather"),
             html.Small("Select a point to explain the model estimate.")),
        card(html.H2(id="explainTitle"), html.Div(id="comparison"), graph("waterfall"),
             html.Details([html.Summary("Model details"), html.P(id="modelInfo")])),
    ),
)
app.layout = html.Div(
    [
        dcc.Location(id="url", refresh=False),
        html.Header(
            [
                html.Div(
                    [html.Strong("Beijing Air"), html.Small("Mar 2013 – Feb 2017")]
                ),
                html.Nav([nav(n) for n in pages]),
                html.Div(
                    [switch("dark", "Dark mode"), switch("accessible", "Colorblind mode")],
                    className="settings",
                ),
            ]
        ),
        html.Main(
            [
                html.Div(
                    filters + [html.Button("Reset", id="reset")],
                    id="filters",
                    hidden=True,
                ),
                html.Div(id="coverage"),
                overview,
                where,
                when,
                what,
                explore,
                html.Footer(
                    [
                        html.A(id="next"),
                    ]
                ),
            ]
        ),
    ],
    id="shell",
)


@app.callback(
    [Output(n + "Page", "hidden") for n in pages]
    + [Output("link" + n, "className") for n in pages]
    + [
        Output("filters", "hidden"),
        Output("coverage", "hidden"),
        Output("next", "href"),
        Output("next", "children"),
    ],
    Input("url", "hash"),
)
def navigate(fragment):
    page = (fragment or "").lstrip("#")
    if page not in pages:
        page = "Overview"
    following = pages[(pages.index(page) + 1) % 5]
    return (
        [n != page for n in pages]
        + ["active" if n == page else "" for n in pages]
        + [page == "Overview", page == "Overview", "#" + following, following + " →"]
    )


@app.callback(
    [Output(k, "value") for k in ids],
    Input("reset", "n_clicks"),
    prevent_initial_call=True,
)
def reset_filters(clicks):
    return defaults


@app.callback(
    [Output("shell", "className")]
    + [Output("mini" + str(i), "figure") for i in range(6)],
    Input("dark", "value"),
    Input("accessible", "value"),
)
def theme(dark, accessible):
    c = charts.palette(dark, accessible)
    return [("dark " if dark else "") + ("accessible" if accessible else "")] + [
        charts.seasonal(p, c) for p in POLLUTANTS
    ]


@app.callback(
    Output("first", "options"),
    Output("second", "options"),
    Input("first", "value"),
    Input("second", "value"),
)
def available_stations(first, second):
    return [s for s in STATIONS if s != second], [s for s in STATIONS if s != first]


def value(x):
    if x != x:
        return "—"
    return f"{x:,.1f}".removesuffix(".0")


outputs = [
    Output(k, "figure") for k in ["map", "daily", "gap", "months", "shares"]
]
outputs += [
    Output(k, "children")
    for k in ["coverage", "scores", "gapTitle", "numbers"]
]
inputs = [Input(k, "value") for k in ids]


@app.callback(outputs, inputs + [Input("dark", "value"), Input("accessible", "value")])
def refresh(first, second, pol, season, year, h, dark, accessible):
    c = charts.palette(dark, accessible)
    a, b = compare(first, second, season, year)
    pair = matched(a, b, pol)
    focus = pair[pair.index.hour == h]
    total = (a.hour == h).sum()
    title = f"{pol} · {h:02}:00"
    coverage = f"{title}   |   {len(pair):,} / {len(a):,} paired hours   |   {len(focus)} / {total} paired dates at the focus hour"
    if first == second:
        coverage = (
            "Choose two different stations. Both menus currently show the same site."
        )
    elif not len(pair):
        coverage = "No paired readings. Choose another period. The dataset runs from March 2013 to February 2017."
    med = focus.median()
    scores = []
    for label, name, x, y in [("A", first, med.A, med.B), ("B", second, med.B, med.A)]:
        tag = "Equal" if x == y else "—"
        if x > y:
            tag = "▲ Higher"
        if x < y:
            tag = "▼ Lower"
        scores.append(
            html.Div(
                [
                    html.B(label + " · " + name, className=label),
                    html.H2(value(x) + " µg/m³"),
                    html.Strong(
                        tag, className="higher" if x > y else "lower" if x < y else ""
                    ),
                ]
            )
        )
    summary = html.Div(
        [
            html.P("Station medians · " + title),
            html.Div([scores[0], html.B("VS"), scores[1]], className="scores"),
        ]
    )
    rows = []
    numbers = []
    for pollutant in POLLUTANTS:
        v = matched(a[a.hour == h], b[b.hour == h], pollutant)
        rows.append(
            [
                pollutant,
                (v.A > v.B).sum(),
                (v.A == v.B).sum(),
                (v.A < v.B).sum(),
                len(v),
            ]
        )
        numbers.append([pollutant, value(v.A.median()), value(v.B.median()), len(v)])
    gap, months = charts.differences(pair, c)
    daily = charts.hourly(pair, first, second, c)
    for plot in [daily, gap, months]:
        plot.add_vline(x=h, line_dash="dot", line_width=1, line_color=c["ink"])

    return [
        charts.station_map(first, second, c),
        daily,
        gap,
        months,
        charts.shares(rows, first, second, c),

        coverage,
        summary,

        f"{second} minus {first} · {pol} (µg/m³)",
        table(["Pollutant", first, second, "Days"], numbers),


    ]

@app.callback(
    Output("weather", "figure"),
    Output("weatherTitle", "children"),
    Output("waterfall", "figure"),
    Output("explainTitle", "children"),
    Output("comparison", "children"),
    Output("modelInfo", "children"),
    inputs + [Input("variable", "value"), Input("weather", "clickData"),
              Input("dark", "value"), Input("accessible", "value"), Input("url", "hash")]
)
def explore_reading(first, second, pol, season, year, hour, variable, click, dark, accessible, fragment):
    if fragment != "#Explore":
        from dash.exceptions import PreventUpdate
        raise PreventUpdate
    c = charts.palette(dark, accessible)
    scatter = charts.chart(c, 365)
    waterfall = charts.chart(c, 365)
    first_rows, second_rows = compare(first, second, season, year)
    columns = [pol] + list(models.WEATHER)
    first_rows = first_rows[first_rows.hour == hour].dropna(subset=columns)
    second_rows = second_rows.dropna(subset=columns)
    dates = first_rows.index.intersection(second_rows.index)
    if dates.empty:
        return scatter, "No paired readings", waterfall, "", "", ""

    frames = {first: first_rows.loc[dates], second: second_rows.loc[dates]}
    station = second
    date = "2016-02-12"
    if click and click["points"][0].get("customdata"):
        station, date = click["points"][0]["customdata"]
    if station not in frames:
        station = first
    available = dates.strftime("%Y-%m-%d").tolist()
    if date not in available:
        later = dates[dates.year >= 2016]
        date = (later[0] if len(later) else dates[0]).strftime("%Y-%m-%d")
    row = frames[station].iloc[available.index(date)]

    for site, color, shape, dash in [(first, c["a"], "circle", "solid"),
                                     (second, c["b"], "square", "dash")]:
        x = frames[site][variable]
        y = frames[site][pol]
        scatter.add_scatter(x=x, y=y, name=site, mode="markers",
                            marker=dict(color=color, symbol=shape, opacity=0.55),
                            customdata=[[site, day] for day in available],
                            hovertemplate="%{customdata[1]} · %{x} · %{y} µg/m³")
        if len(x) >= 3 and x.nunique() > 1:
            slope, offset = np.polyfit(x, y, 1)
            ends = np.array([x.min(), x.max()])
            scatter.add_scatter(x=ends, y=slope * ends + offset, mode="lines",
                                line=dict(color=color, dash=dash), hoverinfo="skip", showlegend=False)
    scatter.add_scatter(x=[row[variable]], y=[row[pol]], mode="markers",
                        marker=dict(symbol="circle-open", size=16, color=c["ink"]),
                        showlegend=False, hoverinfo="skip")
    scatter.update_xaxes(title=models.WEATHER[variable])
    scatter.update_yaxes(title="µg/m³", rangemode="tozero")

    baseline, effects, estimate = models.explain(row, pol)
    names = [f"{key} · {value(row[key])}" for key in models.WEATHER]
    names += [f"Hour · {hour:02}:00", row.season, station]
    order = np.argsort(-np.abs(effects))
    waterfall.add_waterfall(
        orientation="h", measure=["absolute"] + ["relative"] * 7 + ["total"],
        y=["Baseline"] + [names[i] for i in order] + ["Estimate"],
        x=[baseline] + [effects[i] for i in order] + [0],
        text=[value(baseline)] + [f"{effects[i]:+.1f}" for i in order] + [value(estimate)],
        textposition="outside", cliponaxis=False,
        increasing_marker_color=c["b"] if accessible else "#c13e44",
        decreasing_marker_color=c["a"] if accessible else "#23934b",
        totals_marker_color=c["a"], connector_line_color=c["grid"])
    waterfall.update_yaxes(autorange="reversed")
    waterfall.update_layout(margin_r=65, margin_l=55)
    summary = f"Estimated {value(estimate)} · Measured {value(row[pol])} µg/m³"
    info = "Random forest trained on March 2013 – December 2015. SHAP explains the estimate, not causation."
    return (scatter, f"{pol} · {hour:02}:00 · {len(dates)} paired days", waterfall,
            f"SHAP · {station} · {date}", summary, info)

@app.callback(
    Output("goldProfileTitle", "children"),
    Output("goldProfile", "figure"),
    Input("first", "value"),
    Input("second", "value"),
    Input("pollutant", "value"),
    Input("season", "value"),
    Input("hour", "value"),
    Input("goldProfileStation", "value"),
    Input("dark", "value"),
    Input("accessible", "value"),
)
def refresh_gold_profile(first, second, pollutant, season, hour, side, dark, accessible):
    # Use the station already selected in the main dashboard controls.
    station = first if side == "A" else second

    # Keep all seasons so the chart can highlight the selected one.
    rows = gold_profiles[
        (gold_profiles["station"] == station)
        & (gold_profiles["pollutant"] == pollutant)
    ]

    colors = charts.palette(dark, accessible)
    title = f"Typical day by season · {station} · {pollutant}"
    return title, charts.gold_profile(rows, season, hour, colors)

if __name__ == "__main__":
    app.run(debug=False)
