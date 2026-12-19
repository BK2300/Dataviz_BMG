# Beijing Air | Dash

Use Python 3.12. Run these commands from the repository root.

```bash
python -m pip install -r dashboard/requirements.txt
python dashboard/app.py
```

Open http://127.0.0.1:8050 in a browser. In PyCharm you can also run dashboard/app.py directly. The app reads Data/silver/beijing_air_quality_clean.csv from this repository without changing it.

## Exploring the data

- Overview shows the median of all available station-hours in each season. The six panels have independent scales. Winter means December to February. Year filters refer to calendar years, so 2013 and 2017 are partial years.
- Where compares two sites on matched timestamps. Select both sites in the dropdowns. The score uses the focus hour. Lines show the hourly medians for the entire day.
- When subtracts A from B at each paired hour before calculating medians and quartiles. A median of differences can differ from a difference of medians. Monthly cells pool the selected years.
- What matches each pollutant separately at the focus hour. The displayed day counts can differ across rows.
- Explore compares both stations on days with complete weather readings. Click a point to see its estimate and SHAP waterfall. The first use of each pollutant trains a model and can take a few seconds.

PM2.5 is the starting measure. Use the same station, season, year and hour filters across the four detail views. Overview always shows the full study. Theme switches are independent and saved in this browser.

## Sources

[UCI Beijing Multi-Site Air Quality](https://archive.ics.uci.edu/dataset/501/beijing+multi+site+air+quality+data). Concentrations are in µg/m³ and temperature is in °C.

Approximate station positions from [supplementary Table S1](https://acp.copernicus.org/preprints/acp-2021-192/acp-2021-192-AR2.pdf#page=6). The local district outlines are simplified from [DataV Beijing 110000](https://geo.datav.aliyun.com/areas_v3/bound/110000_full.json). Use the map for orientation only.

## Editing the dashboard

- app.py contains the layout, filters, callbacks and Explore charts.
- assets/style.css controls fonts, spacing, switches and page colours.
- charts.py contains the seasonal bars, map, hourly curves, heatmap and percentage bars.
- measurements.py reads the Silver CSV and matches timestamps.
- models.py trains one random forest per pollutant and computes the SHAP contributions for a selected measurement. It averages over 64 reference rows for each of the 128 subsets of seven features. Training uses a sample of 45,000 complete records per pollutant from March 2013 through December 2015. The estimates use weather from the same hour. They are not forecasts. Predictive performance has not been evaluated. Observations from 2016 onwards are outside the training period.

Restart app.py after editing Python files. The standalone HTML is an independent reference snapshot. Changes in Dash do not alter it.
