"""Step 6: build report.html from the saved query results (results/*.csv) and the SQL itself (sql/*.sql).

    python3 report.py

One page: each question with its answer in plain words, the SQL that produced it, the result table, and a chart
for the time-based ones. Charts are inline SVG (no libraries). Every number comes from results/.
"""
import csv
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
RES, SQL = HERE / "results", HERE / "sql"
MEMBER, CASUAL = "#3987e5", "#d95926"          # checked for color-blind separation and contrast on #0b0b0b


def load(name):
    with open(RES / f"{name}.csv") as f:
        return list(csv.DictReader(f))


def num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return escape(str(v)) if v not in (None, "") else "&ndash;"
    return f"{int(f):,}" if f.is_integer() and "." not in str(v) else f"{f:,.1f}"


def table(rows, cols=None, labels=None):
    cols = cols or list(rows[0])
    labels = labels or cols
    numeric = [all(_isnum(r[c]) for r in rows) for c in cols]
    head = "".join(f'<th class="{"n" if n else ""}">{escape(l)}</th>' for l, n in zip(labels, numeric))
    body = "".join("<tr>" + "".join(f'<td class="{"n" if n else ""}">{num(r[c]) if n else escape(r[c] or "")}</td>'
                                    for c, n in zip(cols, numeric)) + "</tr>" for r in rows)
    return f'<div class="tw"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def _isnum(v):
    try:
        float(v); return True
    except (TypeError, ValueError):
        return v in (None, "")


def sql_of(name):
    return f'<details><summary>Show the SQL</summary><pre><code>{escape((SQL / f"{name}.sql").read_text().strip())}</code></pre></details>'


def chart(cats, series, kind="line", y_fmt=lambda v: f"{v:g}%", title=""):
    """series: [(label, color, values)]. Single y-axis, hairline grid, 2px lines / thin bars, <title> tooltips."""
    W, H, L, R, T, B = 760, 260, 44, 12, 14, 30
    pw, ph = W - L - R, H - T - B
    vmax = max(max(v for _, _, vals in series for v in vals) if kind != "stack" else max(sum(s[2][i] for s in series) for i in range(len(cats))), 1e-9)
    import math
    rough = vmax / 4                                   # aim for about 4 gridlines at round values
    mag = 10 ** math.floor(math.log10(rough))
    tstep = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= rough)
    top = math.ceil(vmax / tstep) * tstep
    ticks = [tstep * i for i in range(round(top / tstep) + 1)]
    y = lambda v: T + ph - v / top * ph
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{escape(title)}">']
    for t in ticks:
        out.append(f'<line x1="{L}" x2="{W - R}" y1="{y(t):.1f}" y2="{y(t):.1f}" class="g"/>'
                   f'<text x="{L - 6}" y="{y(t) + 4:.1f}" class="yt">{escape(y_fmt(t))}</text>')
    n = len(cats)
    band = pw / n
    every = max(1, round(n / 12))
    for i, c in enumerate(cats):
        if i % every == 0:
            out.append(f'<text x="{L + band * (i + .5):.1f}" y="{H - 10}" class="xt">{escape(str(c))}</text>')
    if kind == "line":
        for label, color, vals in series:
            pts = " ".join(f"{L + band * (i + .5):.1f},{y(v):.1f}" for i, v in enumerate(vals))
            out.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2" stroke-linejoin="round"/>')
            for i, v in enumerate(vals):
                out.append(f'<circle cx="{L + band * (i + .5):.1f}" cy="{y(v):.1f}" r="9" fill="transparent">'
                           f'<title>{escape(str(cats[i]))} · {escape(label)}: {escape(y_fmt(v))}</title></circle>')
    elif kind == "group":
        k = len(series); bw = min(22, band * .8 / k)
        for i in range(n):
            x0 = L + band * (i + .5) - bw * k / 2
            for j, (label, color, vals) in enumerate(series):
                v = vals[i]; h = y(0) - y(v)
                out.append(f'<path d="M{x0 + j * bw + 1:.1f},{y(0):.1f} v{-h + 3:.1f} q0,-3 3,-3 h{bw - 8:.1f} q3,0 3,3 v{h - 3:.1f} z" fill="{color}">'
                           f'<title>{escape(str(cats[i]))} · {escape(label)}: {escape(y_fmt(v))}</title></path>')
    else:  # stack: segments with a 2px surface gap
        bw = min(30, band * .7)
        for i in range(n):
            base = 0
            for label, color, vals in series:
                v = vals[i]
                out.append(f'<rect x="{L + band * (i + .5) - bw / 2:.1f}" y="{y(base + v) + 1:.1f}" width="{bw:.1f}" height="{max(0, y(base) - y(base + v) - 2):.1f}" fill="{color}" rx="2">'
                           f'<title>{escape(str(cats[i]))} · {escape(label)}: {escape(y_fmt(v))}</title></rect>')
                base += v
    out.append(f'<line x1="{L}" x2="{W - R}" y1="{y(0):.1f}" y2="{y(0):.1f}" class="b"/></svg>')
    legend = "".join(f'<span><i style="background:{c}"></i>{escape(l)}</span>' for l, c, _ in series)
    return f'<figure><div class="lg">{legend}</div>{"".join(out)}</figure>'


def main():
    prof = {r["check_name"]: int(r["rides"]) for r in load("02_profile")}
    mv = {r["rider_type"]: r for r in load("03_member_vs_casual")}
    hours = load("04_by_hour")
    hp = {(int(r["start_hour"]), r["rider_type"]): float(r["pct_of_type"]) for r in hours}
    days = load("05_by_weekday")
    months = load("06_by_month")
    stations = load("07_casual_stations")
    routes = load("08_casual_routes")
    bands = load("09_duration_bands")
    m, c = mv["member"], mv["casual"]
    peak_m = max(range(24), key=lambda h: hp[h, "member"]); peak_c = max(range(24), key=lambda h: hp[h, "casual"])
    am_m = max(range(5, 11), key=lambda h: hp[h, "member"])          # members' morning commute peak
    sat = next(d for d in days if d["day"] == "Sat")
    best_month = max(months, key=lambda r: float(r["casual_share_pct"]))
    worst_month = min(months, key=lambda r: float(r["casual_share_pct"]))
    over_hour = {b["band"]: b for b in bands}["6  60 min +"]
    top3 = stations[:3]

    sections = [
        ("Data quality first",
         f"<p>{prof['Raw rides']:,} rides in the raw files; {prof['Clean rides (kept)']:,} are kept after four rules. "
         f"{prof['Clean rides with no start station']:,} clean rides have no start station (e-bikes parked outside a dock): they "
         f"count in every total, and only the station questions leave them out.</p>",
         table(load("02_profile"), ["check_name", "rides"], ["Check", "Rides"]), "02_profile"),
        ("1 · Members and casual riders ride differently",
         f"<p>Members take {m['share_pct']}% of rides and keep them short (median {m['median_min']} min). Casual riders ride "
         f"longer (median {c['median_min']} min), far more on weekends ({c['weekend_pct']}% vs {m['weekend_pct']}%), and "
         f"are over three times as likely to end where they started ({c['round_trip_pct']}% vs {m['round_trip_pct']}%): leisure, not commuting.</p>",
         table(load("03_member_vs_casual"), None, ["Rider", "Rides", "Share %", "Median min", "Mean min", "Weekend %", "E-bike %", "Round trip %"]),
         "03_member_vs_casual"),
        ("2 · When: commute peaks vs an afternoon hump",
         f"<p>Members have two peaks, {am_m}:00 and {peak_m}:00: the commute. Casual riding has no morning peak; it builds through the "
         f"day to {peak_c}:00. Saturday alone holds {sat['casual_pct']}% of casual rides but only {sat['member_pct']}% of members'.</p>",
         chart(list(range(24)), [("Member", MEMBER, [hp[h, "member"] for h in range(24)]), ("Casual", CASUAL, [hp[h, "casual"] for h in range(24)])],
               "line", lambda v: f"{v:g}%", "Share of each rider type's rides by starting hour")
         + chart([d["day"] for d in days], [("Member", MEMBER, [float(d["member_pct"]) for d in days]), ("Casual", CASUAL, [float(d["casual_pct"]) for d in days])],
                 "group", lambda v: f"{v:g}%", "Share of each rider type's rides by day of week"),
         "04_by_hour"),
        ("3 · Seasonality: casual riding is a summer business",
         f"<p>Rides fall from {int(months[0]['rides']):,} in {months[0]['month']} to {min(int(r['rides']) for r in months):,} in the "
         f"coldest month, then rebuild. The casual share swings from {worst_month['casual_share_pct']}% ({worst_month['month']}) "
         f"to {best_month['casual_share_pct']}% ({best_month['month']}).</p>",
         chart([r["month"][2:].replace("-", "/") for r in months],
               [("Member", MEMBER, [int(r["rides"]) - int(r["casual_rides"]) for r in months]), ("Casual", CASUAL, [int(r["casual_rides"]) for r in months])],
               "stack", lambda v: f"{v / 1e6:g}M" if v >= 1e6 else f"{v / 1000:g}K", "Rides per month, members and casual riders")
         + table(months, None, ["Month", "Rides", "Casual rides", "Casual share %", "Change vs last month %"]),
         "06_by_month"),
        ("4 · Where casual riders start",
         f"<p>The lakefront and the museums: {top3[0]['station']} ({int(top3[0]['casual_rides']):,} casual rides, "
         f"{top3[0]['casual_share_pct']}% casual), {top3[1]['station']} and {top3[2]['station']}. Stations like these, with lots of "
         f"casual riders and a high casual share, are where a membership offer would reach the most non-members.</p>",
         table(stations, None, ["Rank", "Station", "Casual rides", "All rides", "Casual share %"]), "07_casual_stations"),
        ("5 · The casual routes are loops",
         f"<p>The most common casual ride starts and ends at {escape(routes[0]['from_station'])} "
         f"(average {routes[0]['avg_min']} min). {sum(r['round_trip'] == 'yes' for r in routes)} of the top {len(routes)} "
         f"casual routes are round trips, back to the station they started from.</p>",
         table(routes, None, ["From", "To", "Round trip", "Casual rides", "Avg min"]), "08_casual_routes"),
        ("6 · Ride length",
         f"<p>{over_hour['casual_pct']}% of casual rides last an hour or more, against {over_hour['member_pct']}% of members'.</p>",
         chart([b["band"][3:] for b in bands], [("Member", MEMBER, [float(b["member_pct"]) for b in bands]), ("Casual", CASUAL, [float(b["casual_pct"]) for b in bands])],
               "group", lambda v: f"{v:g}%", "Share of each rider type's rides by duration band"),
         "09_duration_bands"),
    ]
    recs = (f"<ul><li><b>Where:</b> run a membership push at the lakefront and museum stations, starting with "
            f"{escape(top3[0]['station'])}, {escape(top3[1]['station'])} and {escape(top3[2]['station'])}.</li>"
            f"<li><b>When:</b> May to September and weekend afternoons, when casual riders are out in the largest numbers.</li>"
            f"<li><b>What to say:</b> casual riders take long leisure rides, so lead with what a membership saves on a 30-60 minute "
            f"weekend loop, not on commuting.</li></ul>"
            f"<p class='dim'>These are recommendations drawn from the patterns above; testing them would need pricing data and a "
            f"campaign experiment, which public trip data can't provide.</p>")

    body = "".join(f'<section><h2>{escape(t)}</h2>{p}{v}{sql_of(n)}</section>' for t, p, v, n in sections)
    html = TEMPLATE.replace("{{BODY}}", body).replace("{{RECS}}", recs).replace("{{RIDES}}", f"{prof['Clean rides (kept)']:,}")
    (HERE / "report.html").write_text(html)
    print(f"wrote report.html ({len(html) / 1000:.0f} KB)")


TEMPLATE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Chicago Bike-Share in SQL</title>
<meta name="description" content="How members and casual riders use Chicago's Divvy bikes: a year of trips analysed in SQL.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500&family=Geist+Mono&display=swap">
<style>
:root{--bg:#000;--card:#0b0b0b;--fg:#f2f2f0;--dim:#8a8a87;--faint:#5c5c5a;--line:#1d1d1d}
*{box-sizing:border-box}html{background:var(--bg);color-scheme:dark}
body{margin:0;background:var(--bg);color:var(--fg);font-family:Geist,"Helvetica Neue",Arial,sans-serif;font-size:16px;line-height:1.6;padding:32px 40px 60px;-webkit-font-smoothing:antialiased}
main{max-width:1000px;margin:0 auto}a{color:var(--fg)}
.cap{font-size:12px;font-weight:500;letter-spacing:.06em;text-transform:uppercase;color:var(--dim)}
h1{margin:10px 0 14px;font-size:clamp(40px,7vw,84px);line-height:.98;font-weight:500;letter-spacing:-.045em}
.lede{margin:0;max-width:60ch;color:var(--dim);font-size:clamp(16px,1.7vw,19px)}
section{margin-top:36px;padding:26px 0 0;border-top:1px solid var(--line)}
h2{margin:0 0 8px;font-size:22px;font-weight:500;letter-spacing:-.015em}
section p{max-width:72ch;color:#c9c9c6}.dim{color:var(--dim)}
.tw{overflow-x:auto;margin:14px 0}
table{border-collapse:collapse;font-size:14px;min-width:100%}
th,td{padding:7px 14px 7px 0;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap}
th{font-size:12px;font-weight:500;letter-spacing:.06em;text-transform:uppercase;color:var(--dim)}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
figure{margin:16px 0;padding:16px;background:var(--card);border:1px solid var(--line);border-radius:12px}
figure svg{display:block;width:100%;height:auto}
.lg{display:flex;gap:18px;margin:0 0 6px;font-size:13px;color:var(--dim)}.lg i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:6px;vertical-align:-1px}
.g{stroke:#1b1b1b;stroke-width:1}.b{stroke:#3a3a3a;stroke-width:1}
.yt{fill:#8a8a87;font-size:11px;text-anchor:end;font-family:Geist,sans-serif}.xt{fill:#8a8a87;font-size:11px;text-anchor:middle;font-family:Geist,sans-serif}
details{margin:6px 0 0}summary{cursor:pointer;font-size:12px;font-weight:500;letter-spacing:.06em;text-transform:uppercase;color:var(--dim)}
pre{margin:10px 0 0;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;overflow-x:auto;font:13px/1.55 "Geist Mono",ui-monospace,Menlo,monospace;color:#d6d6d3}
.recs{margin-top:44px;padding:26px 0 0;border-top:1px solid var(--line)}.recs li{margin:6px 0;max-width:72ch}
footer{margin-top:48px;color:var(--faint)}
@media (max-width:640px){body{padding:20px 20px 40px}}
</style></head>
<body><main>
<nav class="cap" style="display:flex;gap:28px;margin-bottom:6vh"><a style="text-decoration:none" href="https://mrrishit909.github.io/projects/chicago-bike-share/">&larr; How this was built</a><a style="text-decoration:none" href="https://mrrishit909.github.io/projects/">All projects</a></nav>
<p class="cap">SQL · SQLite · Divvy, Chicago · Sep 2025 – Aug 2026</p>
<h1>How Chicago rides</h1>
<p class="lede">{{RIDES}} bike-share rides, one question per section: how members and casual riders use the bikes differently,
and where a membership campaign should go. Every number on this page comes from the SQL shown under it.</p>
{{BODY}}
<div class="recs"><h2>So what</h2>{{RECS}}</div>
<footer class="cap">Data: Divvy trip data (Lyft Bikes and Scooters, City of Chicago) · Rishit Raj Mathur</footer>
</main></body></html>
"""

if __name__ == "__main__":
    main()
