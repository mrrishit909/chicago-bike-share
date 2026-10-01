"""Step 5: check the SQL answers without SQL.

    python3 check.py

Re-reads the raw zips in plain Python, applies the same four cleaning rules as sql/01_clean.sql, recounts, and
asserts the numbers equal what the SQL queries saved in results/. Two separate implementations agreeing is
the test: a wrong WHERE clause, join or window function in SQL would make them disagree.
"""
import csv
import io
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent
RAW, RES = HERE / "data" / "raw", HERE / "results"


def results(name):
    with open(RES / f"{name}.csv") as f:
        return list(csv.DictReader(f))


def clean_rides():
    seen = set()
    for path in sorted(RAW.glob("*-divvy-tripdata.zip")):
        with zipfile.ZipFile(path) as z:
            name = next(n for n in z.namelist() if n.endswith(".csv") and not n.startswith("__MACOSX"))
            for r in csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8", newline="")):
                if r["ride_id"] in seen:                                  # rule 1: one row per ride_id
                    continue
                seen.add(r["ride_id"])
                start, end = datetime.fromisoformat(r["started_at"]), datetime.fromisoformat(r["ended_at"])
                minutes = (end - start).total_seconds() / 60
                if not 1 <= minutes <= 1440:                               # rule 2: 1 minute to 24 hours
                    continue
                if r["member_casual"] not in ("member", "casual"):        # rule 3
                    continue
                if not "2025-09-01" <= r["started_at"] < "2026-09-01":    # rule 4
                    continue
                yield start, r


def main():
    total, by_type, by_month, by_hour, by_station = 0, Counter(), Counter(), Counter(), Counter()
    for start, r in clean_rides():
        t = r["member_casual"]
        total += 1
        by_type[t] += 1
        by_month[start.strftime("%Y-%m"), t] += 1
        by_hour[start.hour, t] += 1
        if t == "casual" and r["start_station_name"]:
            by_station[r["start_station_name"]] += 1

    profile = {row["check_name"]: int(row["rides"]) for row in results("02_profile")}
    assert total == profile["Clean rides (kept)"], (total, profile["Clean rides (kept)"])
    for row in results("03_member_vs_casual"):
        assert by_type[row["rider_type"]] == int(row["rides"]), row
    for row in results("06_by_month"):
        assert by_month[row["month"], "member"] + by_month[row["month"], "casual"] == int(row["rides"]), row
        assert by_month[row["month"], "casual"] == int(row["casual_rides"]), row
    for row in results("04_by_hour"):
        assert by_hour[int(row["start_hour"]), row["rider_type"]] == int(row["rides"]), row
    for row in results("07_casual_stations"):
        assert by_station[row["station"]] == int(row["casual_rides"]), row
    top = [s for s, _ in by_station.most_common(3)]
    assert top == [row["station"] for row in results("07_casual_stations")[:3]], top
    print(f"OK: {total:,} clean rides; rider types, 12 months, 24 hours x 2 types and the top casual "
          f"stations all match the SQL results exactly")


if __name__ == "__main__":
    main()
