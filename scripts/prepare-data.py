#!/usr/bin/env python3
"""Build public/data JSON from athlete-rank v3 site exports + seasons."""
from __future__ import annotations

import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = Path("/tmp/site-v3/results/site")
if not (SITE / "dominance_integral.json").exists():
    SITE = ROOT / "raw-source" / "results" / "site"
SEASONS = Path("/tmp/seasons-v3/results/seasons")
if not SEASONS.exists():
    SEASONS = ROOT / "raw-source" / "seasons"
OUT = ROOT / "public" / "data"

SPORT_LABEL = {
    "American football": "NFL",
    "Tennis (men)": "Tennis (M)",
    "Tennis (women)": "Tennis (W)",
    "Basketball (W)": "WNBA",
    "Formula 1": "F1",
}

TOP_ATHLETES_DETAIL = 100
RACE_N = 18
CAP_SEASON_DOTS = 18


def label(sport: str) -> str:
    return SPORT_LABEL.get(sport, sport)


def slugify_id(aid: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", aid)


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(obj, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    )
    print(f"  wrote {path.relative_to(ROOT)} ({path.stat().st_size:,} bytes)")


def clean(x):
    """JSON-safe number: None for missing/NaN/Inf."""
    if x is None or x == "":
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    if v != v or v in (float("inf"), float("-inf")):
        return None
    return v


def r2(x):
    v = clean(x)
    return None if v is None else round(v, 2)


def main() -> None:
    print("Preparing v3 static data from", SITE)
    OUT.mkdir(parents=True, exist_ok=True)

    integral = json.loads((SITE / "dominance_integral.json").read_text())
    athletes = []
    for a in integral:
        athletes.append(
            {
                "id": a["leader_id"],
                "name": a["athlete"],
                "sport": label(a["sport"]),
                "family": a.get("family") or a["sport"],
                "years": int(a["years"]),
                "first": int(a["first"]),
                "last": int(a["last"]),
                "total": r2(a["total"]),
                "mean": r2(a["mean"]),
                "total_robust": r2(a["total_robust"]),
                "total_norm": r2(a["total_norm"]),
                "total_robust_norm": r2(a["total_robust_norm"]),
                "streams": a.get("streams", ""),
                "rank_total": a.get("rank_total"),
                "rank_total_norm": a.get("rank_total_norm"),
            }
        )

    sports = sorted({a["sport"] for a in athletes})
    write_json(
        OUT / "rankings.json",
        {
            "defaultMethod": "total_norm",
            "methods": [
                {
                    "key": "total_norm",
                    "label": "Per-sport normalized (headline)",
                    "unit": "typical #1 years",
                },
                {
                    "key": "total",
                    "label": "Raw dominance integral",
                    "unit": "SD · seasons at #1",
                },
                {
                    "key": "total_robust",
                    "label": "Robust (MAD) integral",
                    "unit": "robust SD · seasons",
                },
                {
                    "key": "total_robust_norm",
                    "label": "Robust + normalized",
                    "unit": "typical robust #1 years",
                },
            ],
            "athletes": sorted(athletes, key=lambda r: -r["total_norm"]),
            "sports": sports,
        },
    )

    peaks = json.loads((SITE / "peak_seasons.json").read_text())
    peak_rows = []
    for p in peaks:
        peak_rows.append(
            {
                "name": p["athlete"],
                "sport": label(p["sport"]),
                "metric": p["metric"],
                "season": str(p.get("when") or p["season"]),
                "league": p.get("league") or "",
                "value": r2(p["value"]) if p.get("value") is not None else None,
                "N": int(p["N"]),
                "z_adj": r2(p["z_adj"]),
                "z": r2(p["z"]),
                "z_raw": r2(p["z_raw"]) if p.get("z_raw") is not None else None,
                "z_robust": r2(p["z_robust"]) if p.get("z_robust") is not None else None,
                "z_lead": r2(p["z_lead"]) if p.get("z_lead") is not None else None,
                "z_raw_adj": None,
                "z_robust_adj": r2(p["z_robust_adj"]) if p.get("z_robust_adj") is not None else None,
                "ratio_next": r2(p["ratio_next"]) if p.get("ratio_next") is not None else None,
            }
        )
    write_json(OUT / "peaks.json", {"primary": peak_rows})

    # Race / cumulative — prefer total_norm points
    cum = json.loads((SITE / "cumulative.json").read_text())
    by_id = {a["id"]: a for a in athletes}
    # Order race series by total_norm among cumulative athletes, plus headline names
    want_names = {
        "Babe Ruth",
        "Barry Bonds",
        "Rogers Hornsby",
        "Wayne Gretzky",
        "Garry Kasparov",
        "Usain Bolt",
        "Ted Williams",
        "Serena Williams",
        "Tiger Woods",
        "Pedro Martinez",
        "Magnus Carlsen",
        "Kareem Abdul-Jabbar",
        "Michael Schumacher",
        "Lionel Messi",
    }
    series = []
    for c in cum:
        ath = by_id.get(c["leader_id"])
        pts_norm = list(zip(c["seasons"], c["total_norm"]))
        pts_raw = list(zip(c["seasons"], c["total"]))
        series.append(
            {
                "id": c["leader_id"],
                "name": c["athlete"],
                "sport": label(c["sport"]),
                "total": ath["total_norm"] if ath else pts_norm[-1][1],
                "total_raw": ath["total"] if ath else pts_raw[-1][1],
                "pts": [[int(y), r2(v)] for y, v in pts_norm],
                "pts_raw": [[int(y), r2(v)] for y, v in pts_raw],
                "priority": 0 if c["athlete"] in want_names else 1,
            }
        )
    series.sort(key=lambda s: (s["priority"], -s["total"]))
    write_json(OUT / "race.json", {"series": series[:RACE_N], "metric": "total_norm"})

    margins = json.loads((SITE / "season_leader_margins.json").read_text())
    write_json(
        OUT / "margins.json",
        {
            "rows": [
                {
                    "y": int(m["season"]),
                    "stream": m["stream"],
                    "sport": label(m["sport"]),
                    "leader": m["leader"],
                    "leader_id": m["leader_id"],
                    "runner": m["runner"],
                    "margin": r2(m["margin"]),
                    "margin_norm": r2(m["margin_norm"]),
                    "N": int(m["N"]),
                }
                for m in margins
            ]
        },
    )

    # Number lines: split provided streams for lazy load
    lines = json.loads((SITE / "number_lines.json").read_text())
    catalog = []
    for stream in lines:
        slug = slugify_id(f"{stream['stream']}_{stream.get('league') or 'all'}").lower()
        seasons = []
        for s in stream["seasons"]:
            dots = []
            for i, t in enumerate(s["top"]):
                dots.append(
                    {
                        "n": t["athlete"],
                        "id": f"{stream['sport']}|{t['athlete']}",
                        "z": r2(t["z"]),
                        "v": r2(t["value"]),
                        "r": i + 1,
                    }
                )
            seasons.append(
                {
                    "y": int(s["season"]),
                    "N": int(s["N"]),
                    "leader": dots[0]["n"] if dots else None,
                    "runner": dots[1]["n"] if len(dots) > 1 else None,
                    "gap": r2(dots[0]["z"] - dots[1]["z"]) if len(dots) > 1 else 0,
                    "dots": dots,
                    "median": r2(s["median"]) if s.get("median") is not None else None,
                    "p10": r2(s["p10"]) if s.get("p10") is not None else None,
                    "p90": r2(s["p90"]) if s.get("p90") is not None else None,
                }
            )
        payload = {
            "slug": slug,
            "label": f"{stream['stream']} · {stream.get('league') or stream['sport']}",
            "sport": label(stream["sport"]),
            "metric": stream["metric"],
            "league": stream.get("league"),
            "years": seasons,
            "ymin": seasons[0]["y"] if seasons else None,
            "ymax": seasons[-1]["y"] if seasons else None,
        }
        write_json(OUT / "streams" / f"{slug}.json", payload)
        catalog.append(
            {
                "slug": slug,
                "label": payload["label"],
                "sport": payload["sport"],
                "metric": stream["metric"],
                "league": stream.get("league"),
                "ymin": payload["ymin"],
                "ymax": payload["ymax"],
                "nYears": len(seasons),
            }
        )
    # Prefer primary modern leagues early in the catalog
    priority = [
        "Baseball batting (OPS+) · AL",
        "Baseball batting (OPS+) · NL",
        "Chess (FIDE rating) · FIDE",
        "Golf (scoring avg) · PGA Tour",
        "NBA/ABA (PER) · NBA",
        "WNBA (PER) · WNBA",
        "NHL/WHA (points/game) · NHL",
        "NFL QB (ANY/A) · NFL",
        "Tennis M (Elo) · ATP",
        "Tennis W (Elo) · WTA",
        "F1 (points/start) · F1",
        "Soccer (G+A/90) · Premier League",
        "Track (M) 100m · World",
        "Cricket (year avg) · Test",
    ]
    catalog.sort(
        key=lambda c: (
            priority.index(c["label"]) if c["label"] in priority else 100,
            c["label"],
        )
    )
    write_json(OUT / "streams.json", {"streams": catalog})

    # Coverage
    coverage = json.loads((SITE / "coverage.json").read_text())
    cov_rows = [
        {
            "sport": label(c["sport"]),
            "league": c.get("league") or "",
            "metric": c["metric"],
            "years": f"{c['first']}–{c['last']}",
            "first": int(c["first"]),
            "last": int(c["last"]),
            "seasons": int(c["seasons"]),
            "athletes": int(c["athletes"]),
            "median_pool": c.get("median_pool"),
            "in_integral": bool(c.get("in_integral")),
            "source": c.get("source") or "",
        }
        for c in coverage
    ]
    write_json(
        OUT / "coverage.json",
        {
            "rows": cov_rows,
            "gaps": [
                "No swimming (swimrankings blocked).",
                "No track & field field events; track season bests only 2001–2023.",
                "PGA Tour 2009 missing (no archived scoring-average snapshot).",
                "No LPGA and no women’s chess lists in this extract.",
                "Chess uses the top-100 active FIDE pool — raw leader margins run large; headline ranking is per-sport normalized for that reason.",
            ],
        },
    )

    # Athlete detail careers from season CSVs for top athletes
    want_ids = {a["id"] for a in sorted(athletes, key=lambda x: -x["total_norm"])[:TOP_ATHLETES_DETAIL]}
    for name in ("Tiger Woods", "Garry Kasparov", "Magnus Carlsen", "Babe Ruth", "Usain Bolt"):
        for a in athletes:
            if a["name"] == name:
                want_ids.add(a["id"])

    # Map leader_id sport|id -> seasons file rows
    # seasons CSVs have athlete_id; leader_id is sport|athlete_id
    careers: dict[str, dict] = defaultdict(lambda: {"seasons": [], "name": None, "sport": None})
    id_to_file = {}
    for a in athletes:
        if a["id"] in want_ids:
            id_to_file[a["id"]] = slugify_id(a["id"])

    season_files = {
        "mlb.csv": None,
        "nba.csv": None,
        "nhl.csv": None,
        "nfl.csv": None,
        "soccer.csv": None,
        "golf.csv": None,
        "tennis_atp.csv": None,
        "tennis_wta.csv": None,
        "track.csv": None,
        "cricket.csv": None,
        "chess.csv": None,
        "f1.csv": None,
        "wnba.csv": None,
    }
    for fname in season_files:
        path = SEASONS / fname
        if not path.exists():
            continue
        with open(path) as f:
            for row in csv.DictReader(f):
                aid = f"{row['sport']}|{row['athlete_id']}"
                if aid not in want_ids:
                    # also try label-normalized sport mismatch — skip
                    continue
                try:
                    season = int(float(row["season"]))
                except ValueError:
                    continue
                careers[aid]["name"] = row["athlete"]
                careers[aid]["sport"] = label(row["sport"])
                careers[aid]["seasons"].append(
                    {
                        "y": season,
                        "stream": row["metric"][:48],
                        "slug": "",
                        "v": r2(row["value"]),
                        "z": r2(row["z"]),
                        "z_adj": r2(row["z_adj"]),
                        "rank": int(float(row["season_rank"])),
                        "N": int(float(row["N"])),
                        "league": row.get("league") or "",
                    }
                )

    # cum from margins
    by_leader = defaultdict(list)
    for m in margins:
        by_leader[m["leader_id"]].append(m)

    index = []
    for aid in sorted(want_ids):
        integ = by_id.get(aid)
        c = careers.get(aid)
        if integ is None:
            continue
        seasons = sorted(c["seasons"], key=lambda s: (s["y"], s["stream"])) if c else []
        ys = defaultdict(float)
        for m in by_leader.get(aid, []):
            ys[int(m["season"])] += float(m["margin_norm"])
        running = 0.0
        cum_pts = []
        for y in sorted(ys):
            running += ys[y]
            cum_pts.append([y, r2(running)])
        file_slug = slugify_id(aid)
        payload = {
            "id": aid,
            "name": integ["name"],
            "sport": integ["sport"],
            "integral": integ,
            "seasons": seasons,
            "cum": cum_pts,
        }
        write_json(OUT / "athletes" / f"{file_slug}.json", payload)
        index.append(
            {
                "id": aid,
                "file": file_slug,
                "name": integ["name"],
                "sport": integ["sport"],
                "total": integ["total_norm"],
                "years": integ["years"],
            }
        )
    write_json(
        OUT / "athlete-index.json",
        {"athletes": sorted(index, key=lambda a: -a["total"])},
    )

    # Meta / methods headline
    norm_top = sorted(athletes, key=lambda a: -a["total_norm"])[:10]
    raw_top = sorted(athletes, key=lambda a: -a["total"])[:5]
    write_json(
        OUT / "meta.json",
        {
            "title": "The Most Dominant Athletes of All Time, by the Numbers",
            "headlineMetric": "total_norm",
            "definition": {
                "integral": "Career dominance integral = sum over seasons at #1 of (leader − runner-up) in leave-one-out field SDs.",
                "normalized": "Per-sport normalized divides each season margin by that sport family’s mean leader margin (sport_normalizers.csv), so a typical #1 year ≈ 1.0. Headline ranking uses this because truncated top pools (e.g. chess top-100) inflate raw margins.",
                "robust": "Robust version uses MAD (median absolute deviation × 1.4826) instead of SD.",
                "peak": "Single-season peak uses leave-one-out z with Box-Cox shape correction, then pool-size adjustment z_adj = Φ⁻¹((1−p)^(N−1)).",
            },
            "coverage": [
                {
                    "s": c["sport"],
                    "m": c["metric"],
                    "yrs": c["years"],
                    "seasons": c["seasons"],
                    "rows": c["athletes"],
                    "medN": int(c["median_pool"] or 0),
                }
                for c in cov_rows
                if c["in_integral"]
            ][:40],
            "caveats": [
                "Headline ranking is per-sport normalized; chess raw margins run large because the pool is the top 100 active players.",
                "Golf scoring average from 1980 (Tiger’s peak included); PGA 2009 missing.",
                "Soccer Big-5 from 1992 (EPL) / 2000+ elsewhere; NFL from 1970; tennis 1970–2025; F1 1950–2025; chess FIDE 1970–2025; WNBA 1997–2025.",
                "Baseball includes Negro major leagues and 19th-century leagues (1876+).",
                "Track season bests 2001–2023 only; no swimming or field events; no LPGA or women’s chess.",
                "Tennis Elo is year-end and does not decay inactive rankings.",
            ],
            "sources": sorted({c["source"] for c in cov_rows if c["source"]}),
            "headline": {
                "integralTop": [
                    [a["name"], a["total_norm"], a["years"]] for a in norm_top
                ],
                "rawNote": f"Raw integral is led by {raw_top[0]['name']} ({raw_top[0]['total']:.2f}); normalized is the site default.",
                "normNote": "Per-sport normalized is the headline: Ruth 31.0, Bonds 27.7, Hornsby 25.6, Gretzky 25.1, Kasparov 24.6, Bolt 22.9, Ted Williams 21.0, Serena 19.3, Tiger 19.0, Pedro 16.5.",
                "peakNote": "Peak seasons still use pool-adjusted z; Bradman remains robust across methods.",
            },
            "ruthTotal": 14.34,
            "ruthSeasons": [
                {
                    "y": int(m["season"]),
                    "margin": round(float(m["margin"]), 3),
                    "note": f"{m['stream']} — over {m['runner']}",
                }
                for m in sorted(
                    [x for x in margins if x["leader"] == "Babe Ruth"],
                    key=lambda x: x["season"],
                )
            ],
        },
    )

    # Refresh raw-source site mirror (trimmed)
    dest = ROOT / "raw-source" / "results" / "site"
    dest.mkdir(parents=True, exist_ok=True)
    for name in [
        "dominance_integral.json",
        "dominance_integral.csv",
        "season_leader_margins.json",
        "season_leader_margins.csv",
        "cumulative.json",
        "number_lines.json",
        "peak_seasons.json",
        "peak_seasons.csv",
        "coverage.json",
        "coverage.csv",
        "coverage_primary.csv",
        "sport_normalizers.csv",
        "best_per_sport.json",
        "leaderboards.json",
    ]:
        src = SITE / name
        if src.exists():
            (dest / name).write_bytes(src.read_bytes())
    (ROOT / "raw-source" / "README.md").write_text((SITE.parents[1] / "README.md").read_text())
    print("Done.")


if __name__ == "__main__":
    main()
