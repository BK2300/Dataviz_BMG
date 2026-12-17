from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
POLLUTANTS = ["PM2.5", "PM10", "SO2", "NO2", "CO", "O3"]
SEASONS = ["Spring", "Summer", "Autumn", "Winter"]
STATIONS = {
    "Aotizhongxin": (116.407, 40.003),
    "Changping": (116.230, 40.195),
    "Dingling": (116.170, 40.287),
    "Dongsi": (116.434, 39.952),
    "Guanyuan": (116.361, 39.943),
    "Gucheng": (116.225, 39.928),
    "Huairou": (116.644, 40.394),
    "Nongzhanguan": (116.473, 39.972),
    "Shunyi": (116.720, 40.144),
    "Tiantan": (116.434, 39.875),
    "Wanliu": (116.315, 39.993),
    "Wanshouxigong": (116.366, 39.867),
}
columns = ["timestamp", "station", "month", "year", "hour", "TEMP"] + POLLUTANTS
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
