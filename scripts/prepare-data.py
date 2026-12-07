#!/usr/bin/env python3
"""Trim analysis CSVs into static JSON for the Vite app. Run from repo root."""
from __future__ import annotations

import csv
import json
import math
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = (
    ROOT / "raw-source" / "results"
    if (ROOT / "raw-source" / "results" / "dominance_integral.csv").exists()
    else Path("/tmp/athlete-data/results")
)
SEASONS = Path("/tmp/athlete-seasons/results/seasons")
if not SEASONS.exists():
    SEASONS = ROOT / "raw-source" / "seasons"
OUT = ROOT / "public" / "data"
CAP_PER_SEASON = 22  # leader + field dots
TOP_ATHLETES_DETAIL = 80
RACE_ATHLETES = 16

SPORT_LABEL = {
    "American football": "NFL",
    "Tennis (men)": "Tennis (M)",
    "Tennis (women)": "Tennis (W)",
}

PRIMARY_STREAMS = [
    ("mlb-batting-al", "MLB batting AL", "Baseball", "OPS+ (park-adj, batting)", "AL", "mlb"),
    ("mlb-batting-nl", "MLB batting NL", "Baseball", "OPS+ (park-adj, batting)", "NL", "mlb"),
    ("mlb-pitching-al", "MLB pitching AL", "Baseball", "Run prevention: ERA vs league (park-adj; shown as ERA+)", "AL", "mlb"),
    ("mlb-pitching-nl", "MLB pitching NL", "Baseball", "Run prevention: ERA vs league (park-adj; shown as ERA+)", "NL", "mlb"),
    ("nhl", "NHL points/game", "Hockey", "Points per game (forwards)", None, "nhl"),
    ("nba", "NBA PER", "Basketball", "PER", None, "nba"),
    ("tennis-atp", "Tennis M Elo", "Tennis (men)", "Year-end Elo", None, "tennis_atp"),
    ("tennis-wta", "Tennis W Elo", "Tennis (women)", "Year-end Elo", None, "tennis_wta"),
    ("nfl", "NFL QB ANY/A", "American football", "QB adj. net yards/attempt (ANY/A)", None, "nfl"),
    ("golf", "Golf scoring avg", "Golf", "Scoring average", None, "golf"),
    ("cricket", "Cricket year avg", "Cricket", "Test batting average, top-6 batters (calendar year, 6+ inns)", None, "cricket"),
    ("soccer-epl", "Soccer EPL G+A/90", "Soccer", "League goals+assists per 90", "Premier League", "soccer"),
    ("soccer-laliga", "Soccer La Liga G+A/90", "Soccer", "League goals+assists per 90", "La Liga", "soccer"),
    ("soccer-ligue1", "Soccer Ligue 1 G+A/90", "Soccer", "League goals+assists per 90", "Ligue 1", "soccer"),
    ("track-m-100", "Track M 100m", "Track (M)", "100m season best", None, "track"),
    ("track-m-200", "Track M 200m", "Track (M)", "200m season best", None, "track"),
    ("track-m-10k", "Track M 10,000m", "Track (M)", "10,000m season best", None, "track"),
    ("track-w-800", "Track W 800m", "Track (W)", "800m season best", None, "track"),
]


def nm(s: str) -> str:
    return re.sub(r"\s*\([A-Z]+\)$", "", s)


def r2(x) -> float:
    return round(float(x), 2)


def r3(x) -> float:
    return round(float(x), 3)


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, separators=(",", ":"), ensure_ascii=False))
    print(f"  wrote {path.relative_to(ROOT)} ({path.stat().st_size:,} bytes)")


def load_integral():
    rows = []
    with open(RESULTS / "dominance_integral.csv") as f:
        for row in csv.DictReader(f):
            rows.append(
                {
                    "id": row["leader_id"],
                    "name": nm(row["leader"]),
                    "sport": SPORT_LABEL.get(row["sport"], row["sport"]),
                    "family": row["family"],
                    "years": int(row["years"]),
                    "first": int(float(row["first"])),
                    "last": int(float(row["last"])),
                    "total": r2(row["total"]),
                    "mean": r2(row["mean"]),
                    "total_robust": r2(row["total_robust"]),
                    "total_norm": r2(row["total_norm"]),
                    "total_robust_norm": r2(row["total_robust_norm"]),
                    "streams": row["streams"],
                }
            )
    return rows


def load_peaks():
    primary = []
    with open(RESULTS / "headline_peak_primary.csv") as f:
        for row in csv.DictReader(f):
            primary.append(
                {
                    "name": nm(row["athlete"]),
                    "sport": SPORT_LABEL.get(row["sport"], row["sport"]),
                    "metric": row["metric"],
                    "season": row["when"] or row["season"],
                    "league": row["league"],
                    "value": r2(row["value"]) if row["value"] else None,
                    "N": int(float(row["N"])),
                    "z_adj": r2(row["z_adj"]),
                    "z": r2(row["z"]),
                    "z_raw": r2(row["z_raw"]) if row["z_raw"] else None,
                    "z_robust": r2(row["z_robust"]) if row["z_robust"] else None,
                    "z_lead": r2(row["z_lead"]) if row["z_lead"] else None,
                    "z_raw_adj": r2(row["z_raw_adj"]) if row["z_raw_adj"] else None,
                    "z_robust_adj": r2(row["z_robust_adj"]) if row["z_robust_adj"] else None,
                    "ratio_next": r2(row["ratio_next"]) if row["ratio_next"] else None,
                }
            )
    return primary


def load_margins():
    rows = []
    with open(RESULTS / "season_leader_margins.csv") as f:
        for row in csv.DictReader(f):
            rows.append(
                {
                    "sport": SPORT_LABEL.get(row["sport"], row["sport"]),
                    "stream": row["stream"],
                    "league": row["league"],
                    "season": int(float(row["season"])),
                    "N": int(float(row["N"])),
                    "leader": nm(row["leader"]),
                    "leader_id": row["leader_id"],
                    "runner": nm(row["runner"]),
                    "margin": r3(row["margin"]),
                    "margin_robust": r3(row["margin_robust"]),
                    "margin_norm": r3(row["margin_norm"]),
                    "margin_robust_norm": r3(row["margin_robust_norm"]),
                    "v1": r2(row["v1"]),
                    "v2": r2(row["v2"]),
                }
            )
    return rows


def build_race(margins, integral_by_id):
    # Top athletes by raw total, plus Bolt for norm story
    top_ids = [
        r["id"]
        for r in sorted(integral_by_id.values(), key=lambda x: -x["total"])[:RACE_ATHLETES]
    ]
    extras = [i for i, r in integral_by_id.items() if r["name"] in ("Usain Bolt", "Caster Semenya", "DG Bradman")]
    for e in extras:
        if e not in top_ids:
            top_ids.append(e)

    series = []
    for lid in top_ids:
        ath = integral_by_id[lid]
        by_year = defaultdict(float)
        for m in margins:
            if m["leader_id"] == lid:
                by_year[m["season"]] += m["margin"]
        if not by_year:
            continue
        running = 0.0
        pts = []
        for y in sorted(by_year):
            running += by_year[y]
            pts.append([y, r2(running)])
        # also include first year before first #1 as 0? skip
        series.append(
            {
                "id": lid,
                "name": ath["name"],
                "sport": ath["sport"],
                "total": ath["total"],
                "pts": pts,
            }
        )
    return series


def build_streams():
    catalog = []
    for slug, label, sport, metric, league, file_key in PRIMARY_STREAMS:
        path = SEASONS / f"{file_key}.csv"
        by_year = defaultdict(list)
        with open(path) as f:
            for row in csv.DictReader(f):
                if row["sport"] != sport or row["metric"] != metric:
                    continue
                if league and row["league"] != league:
                    continue
                try:
                    season = int(float(row["season"]))
                except ValueError:
                    continue
                by_year[season].append(row)

        years = []
        for season in sorted(by_year):
            rows = by_year[season]
            # sort by transformed score t descending
            rows.sort(key=lambda r: -float(r["t"]))
            if len(rows) < 5:
                continue
            tvals = [float(r["t"]) for r in rows]
            rest = tvals[1:]
            mean_rest = sum(rest) / len(rest)
            var = sum((x - mean_rest) ** 2 for x in rest) / (len(rest) - 1)
            sd = math.sqrt(var) if var > 0 else 1.0
            zs = [(t - mean_rest) / sd for t in tvals]
            kept = rows[:CAP_PER_SEASON]
            dots = []
            for i, r in enumerate(kept):
                dots.append(
                    {
                        "n": nm(r["athlete"]),
                        "id": f"{sport}|{r['athlete_id']}",
                        "z": r2(zs[i]),
                        "v": r2(r["value"]),
                        "r": int(float(r["season_rank"])),
                    }
                )
            years.append(
                {
                    "y": season,
                    "N": len(rows),
                    "leader": dots[0]["n"],
                    "runner": dots[1]["n"] if len(dots) > 1 else None,
                    "gap": r2(zs[0] - zs[1]) if len(zs) > 1 else 0,
                    "dots": dots,
                }
            )

        payload = {
            "slug": slug,
            "label": label,
            "sport": SPORT_LABEL.get(sport, sport),
            "metric": metric,
            "league": league,
            "years": years,
            "ymin": years[0]["y"] if years else None,
            "ymax": years[-1]["y"] if years else None,
        }
        write_json(OUT / "streams" / f"{slug}.json", payload)
        catalog.append(
            {
                "slug": slug,
                "label": label,
                "sport": payload["sport"],
                "metric": metric,
                "league": league,
                "ymin": payload["ymin"],
                "ymax": payload["ymax"],
                "nYears": len(years),
            }
        )
    return catalog


def build_athlete_careers(integral_rows, margins):
    """Career season ranks for top athletes + searchable index."""
    want_ids = {r["id"] for r in sorted(integral_rows, key=lambda x: -x["total"])[:TOP_ATHLETES_DETAIL]}
    # also include famous peaks
    for name in ("Aaron Judge", "DG Bradman", "Usain Bolt", "Steffi Graf", "Roger Federer"):
        for r in integral_rows:
            if r["name"] == name or r["name"].startswith(name):
                want_ids.add(r["id"])

    # Map athlete_id -> seasons across primary streams only
    stream_map = {(sp, mt, lg): slug for slug, _, sp, mt, lg, _ in PRIMARY_STREAMS}
    careers = defaultdict(lambda: {"seasons": [], "name": None, "sport": None})

    for slug, label, sport, metric, league, file_key in PRIMARY_STREAMS:
        path = SEASONS / f"{file_key}.csv"
        with open(path) as f:
            for row in csv.DictReader(f):
                if row["sport"] != sport or row["metric"] != metric:
                    continue
                if league and row["league"] != league:
                    continue
                aid = f"{sport}|{row['athlete_id']}"
                if aid not in want_ids:
                    continue
                try:
                    season = int(float(row["season"]))
                except ValueError:
                    continue
                careers[aid]["name"] = nm(row["athlete"])
                careers[aid]["sport"] = SPORT_LABEL.get(sport, sport)
                careers[aid]["seasons"].append(
                    {
                        "y": season,
                        "stream": label,
                        "slug": slug,
                        "v": r2(row["value"]),
                        "z": r2(row["z"]),
                        "z_adj": r2(row["z_adj"]),
                        "rank": int(float(row["season_rank"])),
                        "N": int(float(row["N"])),
                    }
                )

    # cumulative integral from margins
    by_leader = defaultdict(list)
    for m in margins:
        by_leader[m["leader_id"]].append(m)

    index = []
    for aid in sorted(want_ids):
        c = careers.get(aid)
        if not c or not c["name"]:
            # still list from integral even if no primary-stream seasons matched
            integ = next((r for r in integral_rows if r["id"] == aid), None)
            if not integ:
                continue
            payload = {
                "id": aid,
                "name": integ["name"],
                "sport": integ["sport"],
                "integral": integ,
                "seasons": [],
                "cum": [],
            }
        else:
            integ = next((r for r in integral_rows if r["id"] == aid), None)
            seasons = sorted(c["seasons"], key=lambda s: (s["y"], s["stream"]))
            # build cum from margins
            ys = defaultdict(float)
            for m in by_leader.get(aid, []):
                ys[m["season"]] += m["margin"]
            running = 0.0
            cum = []
            for y in sorted(ys):
                running += ys[y]
                cum.append([y, r2(running)])
            payload = {
                "id": aid,
                "name": c["name"],
                "sport": c["sport"],
                "integral": integ,
                "seasons": seasons,
                "cum": cum,
            }
        write_json(OUT / "athletes" / f"{slugify_id(aid)}.json", payload)
        index.append(
            {
                "id": aid,
                "file": slugify_id(aid),
                "name": payload["name"],
                "sport": payload["sport"],
                "total": integ["total"] if integ else 0,
                "years": integ["years"] if integ else 0,
            }
        )
    return index


def slugify_id(aid: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", aid)


def main():
    print("Preparing static data…")
    OUT.mkdir(parents=True, exist_ok=True)

    integral = load_integral()
    integral_by_id = {r["id"]: r for r in integral}
    peaks = load_peaks()
    margins = load_margins()

    # Rankings payload
    write_json(
        OUT / "rankings.json",
        {
            "methods": [
                {"key": "total", "label": "Raw dominance integral", "unit": "SD · seasons at #1"},
                {"key": "total_norm", "label": "Per-sport normalized", "unit": "typical #1 years"},
                {"key": "total_robust", "label": "Robust (MAD) integral", "unit": "robust SD · seasons"},
                {"key": "total_robust_norm", "label": "Robust + normalized", "unit": "typical robust #1 years"},
            ],
            "athletes": sorted(integral, key=lambda r: -r["total"]),
            "sports": sorted({r["sport"] for r in integral}),
        },
    )

    write_json(OUT / "peaks.json", {"primary": peaks, "methodsNote": "Primary ranking uses pool-size-adjusted leave-one-out z (z_adj)."})

    race = build_race(margins, integral_by_id)
    write_json(OUT / "race.json", {"series": race})

    # compact margins for filters / gap chart
    write_json(
        OUT / "margins.json",
        {
            "rows": [
                {
                    "y": m["season"],
                    "stream": m["stream"],
                    "sport": m["sport"],
                    "leader": m["leader"],
                    "leader_id": m["leader_id"],
                    "runner": m["runner"],
                    "margin": m["margin"],
                    "margin_norm": m["margin_norm"],
                    "N": m["N"],
                }
                for m in margins
            ]
        },
    )

    catalog = build_streams()
    write_json(OUT / "streams.json", {"streams": catalog})

    athlete_index = build_athlete_careers(integral, margins)
    write_json(
        OUT / "athlete-index.json",
        {"athletes": sorted(athlete_index, key=lambda a: -a["total"])},
    )

    # Meta / methods / coverage from compact page + README facts
    compact = json.loads((RESULTS / "page_data_compact.json").read_text())
    write_json(
        OUT / "meta.json",
        {
            "title": "The Most Dominant Athletes of All Time, by the Numbers",
            "definition": {
                "integral": "Career dominance integral = sum over seasons at #1 of (leader − runner-up) / SD of the rest of that season's field, on the same shape-corrected scale used for z-scores.",
                "normalized": "Per-sport normalized divides each season's margin by that sport's average leader margin, so 1.0 = a typical year at #1 in that sport. Baseball's long history of #1 slots still accumulates, but hockey and track stop looking artificially small.",
                "robust": "Robust version uses MAD (median absolute deviation × 1.4826) instead of SD in the denominator.",
                "peak": "Single-season peak uses leave-one-out z with Box-Cox shape correction, then pool-size adjustment z_adj = Φ⁻¹((1−p)^(N−1)).",
            },
            "coverage": compact.get("cov", []),
            "caveats": [
                "Soccer coverage starts in 2012–13 (Big-5 leagues G+A/90).",
                "Golf scoring average from 2010 onward.",
                "Track & field season bests: 2001–2023; no swimming or field events.",
                "NFL from 1999 (modern passing era ANY/A and skill stats).",
                "Baseball has far more historical #1 slots than other sports — raw integral favors long MLB careers; use the normalized toggle to re-scale.",
                "Tennis Elo is year-end and does not decay inactive rankings the way some Elo variants do.",
                "OPS+ recomputed from Lahman can differ slightly from Baseball-Reference published OPS+.",
                "Cricket career average (Bradman) is a career-pool comparison, not a single-season margin; year-average stream feeds the integral.",
            ],
            "sources": [
                "MLB: Lahman Baseball Database (OPS+, ERA park-adjusted)",
                "NBA: Basketball-Reference / NBA advanced stats (PER)",
                "NHL: Hockey-Reference (points per game, forwards)",
                "NFL: pro-football-reference (ANY/A)",
                "Tennis: FiveThirtyEight / Tennis Abstract Elo archives",
                "Soccer: FBref Big-5 league playing time and G+A",
                "Golf: PGA Tour scoring average",
                "Track: World Athletics season bests",
                "Cricket: ESPNcricinfo / Cricsheet Test batting",
            ],
            "headline": {
                "integralTop": [
                    ["Babe Ruth", 14.92, 14],
                    ["Barry Bonds", 13.34, 10],
                    ["Rogers Hornsby", 12.22, 11],
                    ["Ted Williams", 10.15, 8],
                    ["Serena Williams", 9.47, 13],
                    ["Wayne Gretzky", 8.66, 11],
                    ["Pedro Martinez", 7.69, 5],
                    ["Kylian Mbappé", 6.91, 6],
                    ["Lefty Grove", 6.36, 9],
                    ["Lionel Messi", 6.11, 6],
                ],
                "normNote": "Per-sport normalized moves Wayne Gretzky and Usain Bolt into 4th and 5th.",
                "peakNote": "Peak single seasons (z_adj): Bonds 2004, Pedro 2000, Judge 2025, Ruth 1921. Bradman is the most robust across alternate scorings.",
            },
        },
    )
    print("Done.")


if __name__ == "__main__":
    main()
