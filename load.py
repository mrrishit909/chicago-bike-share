"""Step 2: load the 12 monthly CSVs into SQLite, then build the clean `trips` table.

    python3 load.py

data/divvy.db  (about 1 GB, not committed; rebuild it with download.py + load.py)
  trips_raw   every row exactly as published
  trips       sql/01_clean.sql: durations, time parts, and the cleaning rules
"""
import csv
import io
import sqlite3
import time
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
RAW, DB = HERE / "data" / "raw", HERE / "data" / "divvy.db"
COLS = ["ride_id", "rideable_type", "started_at", "ended_at", "start_station_name", "start_station_id",
        "end_station_name", "end_station_id", "start_lat", "start_lng", "end_lat", "end_lng", "member_casual"]


def rows(path):
    with zipfile.ZipFile(path) as z:
        name = next(n for n in z.namelist() if n.endswith(".csv") and not n.startswith("__MACOSX"))
        with z.open(name) as f:
            reader = csv.reader(io.TextIOWrapper(f, encoding="utf-8", newline=""))
            assert next(reader) == COLS, f"{path.name}: unexpected columns"
            for r in reader:
                yield [v if v != "" else None for v in r]   # empty cell -> NULL, not ''


def main():
    t0 = time.time()
    DB.unlink(missing_ok=True)
    con = sqlite3.connect(DB)
    con.executescript("PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF;")
    con.execute(f"CREATE TABLE trips_raw ({', '.join(c + (' REAL' if c.endswith(('lat', 'lng')) else ' TEXT') for c in COLS)})")
    for path in sorted(RAW.glob("*-divvy-tripdata.zip")):
        n = con.execute("SELECT count(*) FROM trips_raw").fetchone()[0]
        con.executemany(f"INSERT INTO trips_raw VALUES ({', '.join('?' * len(COLS))})", rows(path))
        print(f"{path.name}: {con.execute('SELECT count(*) FROM trips_raw').fetchone()[0] - n:>9,} rows")
    con.commit()
    con.executescript((HERE / "sql" / "01_clean.sql").read_text())
    raw, clean = (con.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in ("trips_raw", "trips"))
    print(f"trips_raw {raw:,} -> trips {clean:,} ({raw - clean:,} removed) in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
