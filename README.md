# How Chicago Rides: bike-share analysis in SQL

How do Divvy members and casual riders use Chicago's bikes differently, and where should a membership campaign
target casual riders? One year of trips (Sep 2025 – Aug 2026, 6.1 million raw rides) loaded into SQLite and
answered with SQL: CTEs, window functions (`ROW_NUMBER`, `RANK`, `LAG`, windowed `SUM`), `CASE`, date functions.

**Report:** [report.html](report.html) (also on the [build log](https://mrrishit909.github.io/projects/chicago-bike-share/)).

## Steps

| Step | Files | What it does |
|---|---|---|
| 1 | `download.py` | 12 monthly zips from Divvy's public bucket (~230 MB, not committed) |
| 2 | `load.py`, `sql/01_clean.sql` | loads 6,115,982 rows into SQLite, builds the clean `trips` table (4 rules) |
| 3 | `sql/02_profile.sql`, `run_queries.py` | data-quality profile: every cleaning rule counted, reconciles to the clean total |
| 4 | `sql/03`–`09_*.sql` → `results/*.csv` | six questions: rider types, hour, weekday, month, casual stations, routes, ride length |
| 5 | `check.py` | recounts the answers in plain Python straight from the raw files and asserts they equal the SQL |
| 6 | `report.py` → `report.html` | one page per question: answer, SQL, result table, chart |

## Run it

```
python3 download.py      # ~1 min
python3 load.py          # ~1 min; data/divvy.db is ~2.5 GB
python3 run_queries.py   # ~1 min; writes results/
python3 check.py         # independent recount; prints OK or fails
python3 report.py        # report.html
```
Python 3 standard library only (`sqlite3`, `csv`, `zipfile`): no packages to install.

## Cleaning rules (`sql/01_clean.sql`)

1. One row per `ride_id` (35 exact duplicates dropped).
2. Duration from 1 minute to 24 hours, measured in whole milliseconds (158,904 under a minute, 5,302 over a day).
   Float minutes put a ride of exactly 60.000 s at 0.99999994, which `check.py` caught.
3. Rider type is `member` or `casual` (none failed).
4. The ride starts inside Sep 2025 – Aug 2026 (225 rides from Aug 31 sat in the September file).

5,951,516 rides remain. Rides with no station (1,196,255, mostly e-bikes parked outside a dock) stay in every total;
only the station questions leave them out.

## Findings

- Members take 65.0% of rides, median 8.7 min; casual riders 35.0%, median 11.3 min.
- Members peak at 8:00 and 17:00 (commuting); casual riding has no morning peak and builds to 17:00.
  Saturday holds 21.1% of casual rides vs 12.7% of members'.
- Casual share runs from 17.9% (Jan 2026) to 40.8% (Jul 2026).
- Top casual start stations are the lakefront and museums: Navy Pier (50,768 casual rides, 75.9% casual),
  DuSable Lake Shore Dr & Monroe St, Michigan Ave & Oak St. 5 of the top 10 casual routes are round trips.
- 4.0% of casual rides last an hour or more, vs 0.7% of members'.

The campaign suggestions in the report are recommendations from these patterns, not tested results.

## Data

Divvy trip data, https://divvybikes.com/system-data (Lyft Bikes and Scooters, LLC, under the Divvy Data License
Agreement). No rider identities are in the data.

## Not done

- No pricing or revenue data, so no estimate of what converting casual riders is worth.
- No weather join (would explain day-to-day swings).
- Station names only; station IDs change between years, so this doesn't compare across years.
