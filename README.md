# Dataviz_BMG
This is the repository for Team Greasy Big Mac
(Data virsualization exam (Gespere. Babak. Mihir))

<img width="1377" height="1506" alt="image" src="https://github.com/user-attachments/assets/015ae4a2-050d-4e18-96c5-bd16777d9f9f" />

Burger Models Not Allowed

# Beijing Air Quality Explorer

A group project for the Data Visualization course at SDU. We are exploring
how historical PM2.5 concentrations varied across Beijing’s monitoring
stations, seasons, and hours of the day.

## Motivation & Audience

We design for air-quality planners preparing a historical briefing for 
the Beijing Municipal Ecology and Environment Bureau. They need to identify
which daily pollution patterns recur across monitoring sites and which are specific
to particular stations or seasons. The visualization helps them select patterns
and exceptions for follow-up and assess how much monitoring data supports each comparison.

## Proposed research question

How did hourly concentrations of six air pollutants (PM2.5, PM10, SO₂, NO₂, CO, and O₃) vary by time of day, season, and monitoring station in Beijing from March 2013 through February 2017?

## Dataset

We use the [Beijing Multi-Site Air Quality dataset](https://www.archive.ics.uci.edu/dataset/501/beijing%2Bmulti%2Bsite%2Bair%2Bquality%2Bdata)
from the UCI Machine Learning Repository. It contains 420,768 hourly records
from 12 monitoring stations, with six air pollutants and six weather
variables. Each row represents one station at one hour.

PM2.5 is our primary measure. The comparisons describe the monitored
stations during the study period. The source files identify stations by
name. A map would require verified station coordinates.

## Initial EDA findings

- Each station has all 35,064 expected hourly records. We found no duplicate
  station-hour pairs.
- PM2.5 readings are missing in 2.08% of all station-hour records. Coverage
  varies by station and month. For example, Aotizhongxin had 52.0% PM2.5
  coverage in December 2014.
- In 28,663 hours (81.7%), all 12 stations have a PM2.5 reading. These hours
  allow comparisons across stations using the same timestamps.

## Run the EDA

1. Download `beijing+multi+site+air+quality+data.zip` from the dataset page.
2. Place the ZIP in the notebook's working directory or in an `upload/`
   folder within that directory.
3. Open `beijing_air_quality_eda.ipynb` in JupyterLab with a Python kernel
   that has `pandas` and `matplotlib` installed.
4. Select **Run → Run All Cells**.

The notebook reads the 12 station CSVs directly from the archive and
generates charts for missing readings, PM2.5 coverage by station and
month, and median PM2.5 by season and hour of day.

## Project status

The initial EDA is complete. Next, we will agree on the user tasks and
check whether the patterns hold when we compare stations using the same
hours. Those findings will guide the data preparation for the interactive
prototype.
