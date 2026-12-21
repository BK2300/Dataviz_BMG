from dash import Dash, ctx, Input, Output, State, dcc, html
import numpy as np
import models
import charts
from measurements import data, POLLUTANTS, STATIONS, SEASONS, compare, matched, gold_profiles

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

station_medians = data.groupby("station")[POLLUTANTS].median()
station_peaks = station_medians.max()
relative_widths = station_medians / station_peaks
bar_colours = dict(zip(POLLUTANTS, ["#245590", "#7251AC", "#CF91C6", "#F2A65D", "#F3D877", "#46C6CB"]))
bar_names = dict(zip(POLLUTANTS, ["PM2.5", "PM10", "SO₂", "NO₂", "CO", "O₃"]))
bar_button = {"background": "none", "border": "none", "cursor": "pointer",
              "font": "15px Arial", "padding": "5px 2px", "color": "var(--ink)"}


def warning_symbol(light=False):
    colour = "white" if light else "%23102234"
    icon = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16" '
        f'fill="none" stroke="{colour}" stroke-width="1.5" stroke-linejoin="round">'
        '<path d="M8 1.5 15 14H1Z"/><path d="M8 6V10M8 11V12.5"/></svg>'
    )
    return html.Img(src="data:image/svg+xml," + icon, alt="Highest median",
                    style={"width": "14px", "verticalAlign": "-2px"})


def legend_label(pol, visible):
    circle = html.Span(style={
        "display": "inline-block", "width": "14px", "height": "14px",
        "borderRadius": "50%", "marginRight": "7px", "verticalAlign": "-2px",
        "background": bar_colours[pol] if visible else "transparent",
        "border": "2px solid " + bar_colours[pol],
    })
    return [circle, bar_names[pol] if visible else html.S(bar_names[pol])]


def station_card():
    options = [{"label": bar_names[p] + " · High to low", "value": p} for p in POLLUTANTS]
    options.append({"label": "Station · A to Z", "value": "station"})
    row = {"display": "flex", "alignItems": "center", "flexWrap": "wrap",
           "justifyContent": "space-between", "gap": "12px"}
    buttons = [
        html.Button(legend_label(p, True), id="toggle-" + p.replace(".", ""),
                    style=bar_button, n_clicks=0) for p in POLLUTANTS
    ]
    return html.Article([
        dcc.Store(id="visibleBars", data=POLLUTANTS),
        html.Div([
            html.Div([
                html.H2("Which stations had the highest median concentrations?"),
                html.P("Beijing · March 2013 to February 2017 · Median in µg/m³"),
            ]),
            html.Div([
                html.Label("Sort by", htmlFor="stationSort"),
                dcc.Dropdown(options, "PM2.5", id="stationSort", searchable=False,
                             clearable=False, style={"width": "188px", "color": "#193648"}),
            ], style=row),
        ], style=row),
        html.Div([
            html.Div(buttons, style={**row, "gap": "8px 20px"}),
            html.Button("Show all", id="showBars", n_clicks=0,
                        style={**bar_button, "color": "var(--a)"}),
        ], style={**row, "borderBlock": "1px solid var(--line)", "padding": "10px 0"}),
        html.Div(html.Div(id="stationRows", style={"minWidth": "900px"}),
                 style={"overflowX": "auto", "padding": "14px 0"}),
        html.Div([
            html.B(id="barKey", style={"marginRight": "16px"}),
            html.Span(id="barNote", style={"color": "var(--muted)"}),
        ], style={"borderTop": "1px solid var(--line)", "paddingTop": "14px",
                  "fontSize": "14px", "lineHeight": "1.5"}),
    ], style={"marginTop": "18px"})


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
                html.A([html.B(n), html.P(t, style={"fontWeight": "normal"})], href="#" + n, className="step")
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
    station_card(),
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
                    [html.Strong("Beijing Air"), html.Small("Mar 2013 to Feb 2017")]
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
        return "N/A"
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
        tag = "Equal" if x == y else "N/A"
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
    info = "Random forest trained on March 2013 to December 2015. SHAP explains the estimate, not causation."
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

bar_buttons = ["toggle-" + p.replace(".", "") for p in POLLUTANTS]


@app.callback(
    [Output("visibleBars", "data"), Output("stationSort", "value"),
     Output("stationRows", "children"), Output("barNote", "children"), Output("barKey", "children")]
    + [Output(key, "children") for key in bar_buttons]
    + [Output(key, "aria-pressed") for key in bar_buttons],
    [Input("stationSort", "value"), Input("showBars", "n_clicks"), Input("dark", "value")]
    + [Input(key, "n_clicks") for key in bar_buttons],
    State("visibleBars", "data"),
)
def compare_stations(sort_by, show_all, dark, *args):
    visible = list(args[-1])
    clicked = ctx.triggered_id
    if clicked == "showBars":
        visible = POLLUTANTS.copy()
    elif clicked in bar_buttons:
        pol = POLLUTANTS[bar_buttons.index(clicked)]
        if pol in visible:
            visible.remove(pol)
        else:
            visible.append(pol)
        if not visible:
            visible = POLLUTANTS.copy()
        if sort_by == pol and pol not in visible:
            sort_by = visible[0]
    elif sort_by in POLLUTANTS and sort_by not in visible:
        visible.append(sort_by)

    order = [p for p in POLLUTANTS if p in visible]
    stations = station_medians
    if sort_by in order:
        stations = stations.sort_values(sort_by, ascending=False, kind="stable")
        order.remove(sort_by)
        order.insert(0, sort_by)

    # Scale each pollutant separately, then fit the longest stack to the chart.
    widths = relative_widths[order]
    scale = 100 / widths.sum(axis=1).max()
    rows = []
    for station in stations.index:
        parts = []
        for pol in order:
            median = stations.at[station, pol]
            label = f"{median:,.1f}".removesuffix(".0")
            if median == station_peaks[pol]:
                label = html.B([warning_symbol(pol in ["PM2.5", "PM10"]), " ", label])
            parts.append(html.Div(label, title=f"{station} · {bar_names[pol]} · {median:g} µg/m³",
                style={
                    "width": f"{widths.at[station, pol] * scale}%",
                    "background": bar_colours[pol], "borderRight": "1px solid var(--card)",
                    "color": "white" if pol in ["PM2.5", "PM10"] else "#102234",
                    "textAlign": "center", "fontSize": "14px", "lineHeight": "32px",
                }))
        rows.append(html.Div([
            html.Span(station, style={"width": "144px", "textAlign": "right",
                                      "paddingRight": "18px", "fontSize": "15px"}),
            html.Div(parts, style={"display": "flex", "flex": "1"}),
        ], style={"display": "flex", "alignItems": "center", "padding": "4px 0"}))

    note = "Compare the same colour across stations. Each pollutant has its own scale, so the total bar length has no physical unit."
    if len(order) == 1:
        note = f"Bar length shows the median concentration of {bar_names[order[0]]}."
    labels = [legend_label(p, p in visible) for p in POLLUTANTS]
    pressed = ["true" if p in visible else "false" for p in POLLUTANTS]
    return [visible, sort_by, rows, note, [warning_symbol(dark), " Highest median"]] + labels + pressed


if __name__ == "__main__":
    app.run(debug=False)
