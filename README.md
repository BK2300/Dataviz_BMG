# Dataviz_BMG
This is the repository for Team Greasy Big Mac
(Data virsualization exam (Gespere. Babak. Mihir))

<img width="1377" height="1506" alt="image" src="https://github.com/user-attachments/assets/015ae4a2-050d-4e18-96c5-bd16777d9f9f" />

Burger Models Not Allowed

# Regional Video Game Sales

A group project for the Data Visualization course at SDU. We are developing
an interactive tool for exploring historical video game sales across
regions, genres, platforms, and release periods.

## Project motivation

Our proposed user is a publishing analyst preparing a market brief for a
game studio. The analyst needs to identify comparable past releases and
understand how their reported sales were distributed across regions.
Looking at regional figures gives the analyst more context than a worldwide
sales total alone.

## Draft research question

How do reported regional sales differ among video game releases of the
same genre and platform across release periods?

## Dataset

We use a VGChartz dataset supplied as `vgchartz-2024.csv`, with field
definitions in `vg_data_dictionary.csv`. The source file has 64,016
records and 14 fields. Each record describes a game on a particular
platform, and sales are reported in millions of copies.

The dataset reports sales for North America, Japan, PAL (Europe and
Africa according to the supplied dictionary), and the rest of the world.
We use release dates to define release periods. The sales figures are
reported totals for those releases, so the comparison concerns when the
games came out.

## Project status

We have identified a candidate dataset, a proposed audience, and a draft
research question. We are checking whether the dataset has sufficient
coverage for the comparisons we want to make and confirming whether its
regional and temporal detail meets the course requirements.

Our next steps are to agree on the criteria for comparable releases,
define one user-task requirement per team member, and document our design
alternatives.
