"""Run every question in sql/ (02_*.sql onward) against data/divvy.db and save each result.

    python3 run_queries.py            # all queries
    python3 run_queries.py 05         # just the ones whose file name starts with 05

results/<name>.csv  one file per query (committed: small, and it's what the report and the website show)
"""
import csv
import sqlite3
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
DB, SQL, OUT = HERE / "data" / "divvy.db", HERE / "sql", HERE / "results"


def run(path, con):
    t0 = time.time()
    cur = con.execute(path.read_text())
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    with open(OUT / f"{path.stem}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(cols); w.writerows(rows)
    return cols, rows, time.time() - t0


def show(cols, rows, limit=15):
    widths = [max(len(str(c)), *(len(f"{r[i]:,}" if isinstance(r[i], int) else str(r[i])) for r in rows[:limit])) for i, c in enumerate(cols)]
    fmt = lambda v: f"{v:,}" if isinstance(v, int) else str(v)
    print("  " + "  ".join(str(c).ljust(w) for c, w in zip(cols, widths)))
    for r in rows[:limit]:
        print("  " + "  ".join(fmt(v).rjust(w) if isinstance(v, (int, float)) else str(v).ljust(w) for v, w in zip(r, widths)))
    if len(rows) > limit:
        print(f"  ... {len(rows) - limit} more rows")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    con = sqlite3.connect(DB)
    for path in sorted(SQL.glob("[0-9][0-9]_*.sql")):
        if path.stem.startswith("01_") or not path.stem.startswith(only):
            continue
        cols, rows, secs = run(path, con)
        print(f"\n{path.stem}  ({len(rows)} rows, {secs:.1f}s)")
        show(cols, rows)
