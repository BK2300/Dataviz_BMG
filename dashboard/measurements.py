from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
POLLUTANTS = ["PM2.5", "PM10", "SO2", "NO2", "CO", "O3"]
SEASONS = ["Spring", "Summer", "Autumn", "Winter"]
STATIONS = {
    "Aotizhongxin": (116.397, 39.982),
    "Changping": (116.23, 40.217),
    "Dingling": (116.22, 40.292),
    "Dongsi": (116.417, 39.929),
    "Guanyuan": (116.339, 39.929),
    "Gucheng": (116.184, 39.914),
    "Huairou": (116.628, 40.328),
    "Nongzhanguan": (116.461, 39.937),
    "Shunyi": (116.655, 40.127),
    "Tiantan": (116.407, 39.886),
    "Wanliu": (116.287, 39.987),
    "Wanshouxigong": (116.352, 39.878),
}
columns = ["timestamp", "station", "month", "year", "hour", "TEMP", "WSPM", "PRES", "RAIN"] + POLLUTANTS
data = pd.read_csv(
    ROOT / "Data/silver/beijing_air_quality_clean.csv",
    usecols=columns,
    parse_dates=["timestamp"],
)
# Load the precomputed profiles once when Dash starts.
gold_profiles = pd.read_csv(
    ROOT / "Data" / "gold" / "beijing_hourly_seasonal_profiles.csv"
)
data["season"] = data.month.map(
    {
        3: "Spring",
        4: "Spring",
        5: "Spring",
        6: "Summer",
        7: "Summer",
        8: "Summer",
        9: "Autumn",
        10: "Autumn",
        11: "Autumn",
        12: "Winter",
        1: "Winter",
        2: "Winter",
    }
)
data = data.sort_values(["station", "timestamp"])
data["season_id"] = data.month % 12 // 3
data["site_id"] = data.station.map(dict(zip(STATIONS, range(len(STATIONS)))))
overview = data.groupby("season")[POLLUTANTS].median().loc[SEASONS]
sites = {}
for name, rows in data.groupby("station"):
    sites[name] = rows.set_index("timestamp").sort_index()


def compare(first, second, season, year):
    a = sites[first]
    if year != "All years":
        a = a[a.year == int(year)]
    if season != "All seasons":
        a = a[a.season == season]
    b = sites[second].reindex(a.index)
    return a, b


def matched(a, b, pol):
    return pd.DataFrame({"A": a[pol], "B": b[pol]}).dropna()
