# Dataviz_BMG
This is the repository for Team Greasy Big Mac
(Data virsualization exam (Gespere. Babak. Mihir))

<img width="1377" height="1506" alt="image" src="https://github.com/user-attachments/assets/015ae4a2-050d-4e18-96c5-bd16777d9f9f" />

# Beijing Air Quality Explorer

Data Visualization exam at SDU  
Team Greasy Big Mac – Gespere, Babak and Mihir

## Motivation & Audience

A daily average for Beijing can hide differences between monitoring stations. If PM2.5 levels peak in the evening at one station, do nearby stations show the same pattern? Does this change during winter?

We built an interactive dashboard for air quality planners preparing a briefing for the Beijing Municipal Ecology and Environment Bureau. The goal is to make it easier to identify patterns, compare stations and explore how air pollution changes throughout the day and across seasons.

## Research Question

How did hourly concentrations of six air pollutants (PM2.5, PM10, SO₂, NO₂, CO and O₃) vary by time of day, season and monitoring station in Beijing from March 2013 to February 2017?

## Dataset

We used the [Beijing Multi-Site Air Quality dataset](https://archive.ics.uci.edu/dataset/501/beijing+multi+site+air+quality+data) from the UCI Machine Learning Repository.

The dataset contains:

- 420,768 hourly records
- 12 monitoring stations
- 6 air pollutants
- 6 weather variables
- 4 years of observations

Each row represents one hour of measurements at a single monitoring station.

PM2.5 is our primary pollutant, but we also included the remaining five pollutants to investigate whether they follow similar patterns.

## Data Preparation

We divided our work into three stages.

- **Bronze** – Initial exploratory data analysis (EDA) to understand the raw dataset and identify missing values and duplicates.
- **Silver** – Data cleaning followed by another EDA to examine the cleaned dataset.
- **Gold** – Feature engineering and data aggregation to prepare the data for visualization.

We also experimented with Explainable AI (XAI) using a Random Forest model. A SHAP waterfall plot shows how individual features contribute to the model's estimate.

## Running the Dashboard

The dashboard was built using Python, Plotly and Dash.

Using Python 3.12, open a terminal in the project directory and install the required packages.

```bash
python -m pip install -r dashboard/requirements.txt
```

Start the dashboard.

```bash
python dashboard/app.py
```

Open http://127.0.0.1:8050 in your browser.

The required datasets are already included in the repository, so running the notebooks beforehand is unnecessary.
