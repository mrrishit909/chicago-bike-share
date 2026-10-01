"""Step 1: download 12 months of Divvy (Chicago bike-share) trip data.

    python3 download.py

One zip per month from Divvy's public bucket into data/raw/ (about 250 MB in total, not committed).
Already-downloaded months are skipped; months download in parallel.
"""
import ssl
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

MONTHS = [f"2025{m:02d}" for m in range(9, 13)] + [f"2026{m:02d}" for m in range(1, 9)]   # Sep 2025 - Aug 2026
URL = "https://divvy-tripdata.s3.amazonaws.com/{ym}-divvy-tripdata.zip"
RAW = Path(__file__).parent / "data" / "raw"
CTX = ssl.create_default_context(cafile="/etc/ssl/cert.pem" if Path("/etc/ssl/cert.pem").exists() else None)


def fetch(ym):
    out = RAW / f"{ym}-divvy-tripdata.zip"
    if out.exists():
        return f"have {out.name}"
    part = out.with_suffix(".part")
    with urllib.request.urlopen(URL.format(ym=ym), timeout=1800, context=CTX) as r, open(part, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    part.rename(out)  # only a finished download gets the .zip name
    return f"got  {out.name}"


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(len(MONTHS)) as pool:
        for line in pool.map(fetch, MONTHS):
            print(line)
