from functools import lru_cache
from math import comb
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from measurements import data, STATIONS

WEATHER = {"TEMP": "Temperature (°C)", "WSPM": "Wind speed (m/s)",
           "PRES": "Pressure (hPa)", "RAIN": "Rainfall (mm)"}
features = list(WEATHER) + ["hour", "season_id", "site_id"]
training = data[data.year < 2016].dropna(subset=features)
reference = training.sample(64, random_state=8)[features].to_numpy(dtype="float32")


def encode(rows):
    seasons = np.eye(4)[rows[:, 5].astype(int)]
    stations = np.eye(len(STATIONS))[rows[:, 6].astype(int)]
    return np.column_stack((rows[:, :5], seasons, stations))


@lru_cache(maxsize=6)
def train(pollutant):
    rows = training.dropna(subset=[pollutant]).sample(45000, random_state=11)
    model = RandomForestRegressor(n_estimators=32, max_depth=10,
                                  min_samples_leaf=14, max_features=0.65,
                                  random_state=12, n_jobs=2)
    model.fit(encode(rows[features].to_numpy()), rows[pollutant])
    return model


def explain(row, pollutant):
    model = train(pollutant)
    count = len(features)
    samples = []
    for mask in range(2 ** count):
        sample = reference.copy()
        for j, feature in enumerate(features):
            if mask & (1 << j):
                sample[:, j] = row[feature]
        samples.append(sample)
    predictions = model.predict(encode(np.vstack(samples)))
    averages = predictions.reshape(len(samples), len(reference)).mean(axis=1)
    contributions = []
    for j in range(count):
        bit = 1 << j
        total = 0
        for mask in range(2 ** count):
            if mask & bit:
                continue
            weight = 1 / (count * comb(count - 1, mask.bit_count()))
            total += weight * (averages[mask + bit] - averages[mask])
        contributions.append(total)
    return averages[0], contributions, averages[-1]
