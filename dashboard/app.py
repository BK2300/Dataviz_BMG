from random import sample
from dash import Dash, Input, Output, State, ctx, dcc, html, no_update
from dash.exceptions import PreventUpdate
import charts
from measurements import POLLUTANTS, STATIONS, SEASONS, compare, matched, gold_profiles

app = Dash(__name__, title="Beijing Air")
pages = ["Overview", "Where", "When", "What", "Explore"]
defaults = ["Dingling", "Tiantan", "PM2.5", "All seasons", "All years", 15]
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
                    values, default, id=key, clearable=False, searchable=False
                ),
            ]
        )
    )

overview = section(
    "Overview",
    html.Strong("BEIJING, CHINA   /   MARCH 2013 – FEBRUARY 2017", className="kicker"),
    html.H1(
        "How did hourly concentrations of six air pollutants (PM2.5, PM10, SO₂, NO₂, CO, and O₃) vary by time of day, season, and monitoring station in Beijing from March 2013 through February 2017?"
    ),
    html.P(
        "Explore four years of hourly observations from 12 monitoring sites. Start with fine particles (PM2.5) or choose a different pollutant on the next page."
    ),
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
            html.H2("Follow the measurements"),
            html.P(
                "PM2.5 had similar medians in spring and winter. Did individual stations follow that pattern?",
                className="note",
            ),
            *[
                html.A([html.B(n + " →"), html.P(t)], href="#" + n, className="step")
                for n, t in zip(
                    pages[1:],
                    [
                        "Compare two monitoring sites.",
                        "Check how the gap changed by hour.",
                        "Compare all six pollutants.",
                        "Explore temperature on the same dates.",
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
            html.P("Select a station on the map to replace"),
            dcc.RadioItems(["A", "B"], "B", id="target", inline=True),
            graph("map"),
            html.Button("Shuffle pair", id="shuffle"),
            html.Small(" Approximate sites · Zhang et al., Table S1 · DataV districts"),
        ),
        card(
            html.Div(id="scores"),
            html.H2("Across the day"),
            graph("daily"),
            html.P(id="whereNote", className="note"),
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
            html.H2("Which station measured more?"),
            html.P(
                "Share of paired dates at the focus hour. Grey indicates equal readings."
            ),
            graph("shares"),
        ),
        card(
            html.H2("Median readings · µg/m³"),
            html.Div(id="numbers"),
            html.P(
                "Compare stations within each row. Each pollutant uses its own paired dates.",
                className="note",
            ),
        ),
    ),
)
explore = section(
    "Explore",
    html.H1("How did readings vary with temperature?"),
    grid(
        card(
            html.H2(id="weatherTitle"),
            html.P(
                "Drag a box around points to compare the same dates at both sites. Double-click to clear."
            ),
            graph("weather"),
        ),
        card(
            html.H2("Median readings · µg/m³"),
            html.Div(id="selection"),
            html.P(
                "Temperature is measured for station B. A relationship in these observations does not establish cause.",
                className="note",
            ),
        ),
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
                switch("dark", "Dark mode"),
                switch("accessible", "Colorblind mode"),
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
                        html.Small(
                            "UCI · Beijing Multi-Site Air Quality · Historical observations"
                        ),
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
    Input("shuffle", "n_clicks"),
    Input("map", "clickData"),
    State("target", "value"),
    State("first", "value"),
    State("second", "value"),
    prevent_initial_call=True,
)
def choose(reset, shuffle, point, target, a, b):
    if ctx.triggered_id == "reset":
        return defaults
    if ctx.triggered_id == "shuffle":
        return sample(list(STATIONS), 2) + [no_update] * 4
    if not point:
        raise PreventUpdate
    site = point["points"][0].get("customdata")
    if site not in STATIONS:
        raise PreventUpdate
    if site in (a, b):
        if (target == "A" and site == a) or (target == "B" and site == b):
            raise PreventUpdate
        return [b, a] + [no_update] * 4
    return [site if target == "A" else a, site if target == "B" else b] + [
        no_update
    ] * 4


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


def value(x):
    if x != x:
        return "—"
    return f"{x:,.1f}".removesuffix(".0")


def weather_data(a, b, pol, h):
    paired = matched(a, b, pol)
    days = paired[paired.index.hour == h].copy()
    days["TEMP"] = b.TEMP.reindex(days.index)
    return days.dropna()


outputs = [
    Output(k, "figure") for k in ["map", "daily", "gap", "months", "shares", "weather"]
]
outputs += [
    Output(k, "children")
    for k in ["coverage", "scores", "whereNote", "gapTitle", "numbers", "weatherTitle"]
]
outputs.append(Output("weather", "selectedData"))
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
    note = (
        f"{second} measured more than {first} on {(focus.B > focus.A).sum()} of {len(focus)} paired dates at {h:02}:00."
        if len(focus)
        else "No paired readings for this hour."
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
    days = weather_data(a, b, pol, h)
    return [
        charts.station_map(first, second, c),
        charts.hourly(pair, first, second, c),
        gap,
        months,
        charts.shares(rows, first, second, c),
        charts.scatter(days, pol, second, c),
        coverage,
        summary,
        note,
        f"{second} minus {first} · {pol} (µg/m³)",
        table(["Pollutant", first, second, "Days"], numbers),
        second + " · " + title,
        None,
    ]


@app.callback(
    Output("selection", "children"), [Input("weather", "selectedData")] + inputs
)
def selected(selection, first, second, pol, season, year, h):
    a, b = compare(first, second, season, year)
    days = weather_data(a, b, pol, h)
    chosen = days
    if selection and "points" in selection:
        dates = [p["customdata"] for p in selection["points"]]
        chosen = days[days.index.strftime("%Y-%m-%d").isin(dates)]
    rows = []
    for label, v in [("Available", days), ("Selected", chosen)]:
        rows.append([label, len(v), value(v.A.median()), value(v.B.median())])
    return table(["Dates", "Days", first, second], rows)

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
