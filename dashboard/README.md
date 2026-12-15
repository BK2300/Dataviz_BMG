# Beijing Air | Dash

Use Python 3.12. Run these commands from the repository root.

```bash
python -m pip install -r dashboard/requirements.txt
python dashboard/app.py
```

Open http://127.0.0.1:8050 in a browser. In PyCharm you can also run dashboard/app.py directly. The app reads Data/silver/beijing_air_quality_clean.csv from this repository without changing it.

## Exploring the data

- Overview shows the median of all available station-hours in each season. The six panels have independent scales. Winter means December to February. Year filters refer to calendar years, so 2013 and 2017 are partial years.
- Where compares two sites on matched timestamps. Choose A or B before clicking a map marker. The score uses the focus hour. Lines show the hourly medians for the entire day.
- When subtracts A from B at each paired hour before calculating medians and quartiles. A median of differences can differ from a difference of medians. Monthly cells pool the selected years.
- What matches each pollutant separately at the focus hour. The displayed day counts can differ across rows.
- Explore adds temperature at station B to the paired readings. Drag a rectangle to update the table for the selected dates. Associations do not establish cause.

PM2.5 is the starting measure. Use the same station, season, year and hour filters across the four detail views. Overview always shows the full study. Theme switches are independent and saved in this browser.

## Sources

[UCI Beijing Multi-Site Air Quality](https://archive.ics.uci.edu/dataset/501/beijing+multi+site+air+quality+data). Concentrations are in µg/m³ and temperature is in °C.

Approximate station positions from [Zhang et al., supplementary Table S1](https://aaqr.org/articles/aaqr-20-03-baq-0108_suppl.pdf). The local district outlines are simplified from [DataV Beijing 110000](https://geo.datav.aliyun.com/areas_v3/bound/110000_full.json). Use the map for orientation only.
