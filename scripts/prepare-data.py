#!/usr/bin/env python3
"""Build public/data JSON from athlete-rank v6 site exports."""
from __future__ import annotations

import json
import math
import re
import shutil
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = Path("/tmp/site-v6/results/site")
if not (SITE / "field_dominance.json").exists():
    SITE = ROOT / "raw-source" / "results" / "site"
OUT = ROOT / "public" / "data"

SPORT_LABEL = {
    "American football": "NFL",
    "Tennis (men)": "Tennis (M)",
    "Tennis (women)": "Tennis (W)",
    "Basketball (W)": "WNBA",
    "Formula 1": "F1",
    "Golf (LPGA)": "Golf (LPGA)",
}

TOP_ATHLETES_DETAIL = 100
RACE_N = 18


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


def r4(x):
    v = clean(x)
    return None if v is None else round(v, 4)


def find_athlete(rows, *needles: str):
    for a in rows:
        name = a.get("athlete") or a.get("name") or ""
        if all(n.lower() in name.lower() for n in needles):
            return a
    return None


def flag_label(raw: str | None) -> str | None:
    if not raw:
        return None
    if raw.startswith("rock-solid"):
        return "rock-solid"
    if raw.startswith("stable"):
        return "stable"
    if "fragile" in raw:
        return "fragile"
    return raw


def main() -> None:
    print("Preparing v6 static data from", SITE)
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True, exist_ok=True)

    fd = json.loads((SITE / "field_dominance.json").read_text())
    integral = json.loads((SITE / "dominance_integral.json").read_text())
    sensitivity = json.loads((SITE / "field_dominance_sensitivity.json").read_text())
    fd_cum = json.loads((SITE / "field_dominance_cumulative.json").read_text())
    fd_seasons = json.loads((SITE / "field_dominance_seasons.json").read_text())
    integ_cum = json.loads((SITE / "cumulative.json").read_text())
    margins = json.loads((SITE / "season_leader_margins.json").read_text())
    peaks = json.loads((SITE / "peak_seasons.json").read_text())
    lines = json.loads((SITE / "number_lines.json").read_text())
    coverage = json.loads((SITE / "coverage.json").read_text())
    rate_rows = json.loads((SITE / "field_dominance_rate.json").read_text())
    peak_board = json.loads((SITE / "field_dominance_peak.json").read_text())
    robustness = json.loads((SITE / "robustness.json").read_text())
    qualifiers = json.loads((SITE / "qualifiers.json").read_text())

    threshold = float(fd[0].get("threshold") or 1.5)

    stability_by_id = {}
    for row in robustness.get("stability") or []:
        if row.get("ranking") != "career_norm":
            continue
        stability_by_id[row["leader_id"]] = {
            "flag": flag_label(row.get("flag")),
            "flagRaw": row.get("flag"),
            "baselineRank": row.get("baseline_rank"),
            "minRank": clean(row.get("min_rank")),
            "maxRank": clean(row.get("max_rank")),
            "medianRank": clean(row.get("median_rank")),
            "scenariosOutsideTop20": row.get("scenarios_outside_top20"),
            "worstScenario": row.get("worst_scenario"),
        }

    career_scenarios = [
        s
        for s in robustness.get("scenarios") or []
        if s.get("ranking") == "career_norm" and s.get("scenario") != "baseline"
    ]
    taus = [clean(s.get("kendall_tau_top20")) for s in career_scenarios]
    taus = [t for t in taus if t is not None]
    median_tau = round(statistics.median(taus), 2) if taus else None

    rock = [
        s["athlete"]
        for s in robustness.get("stability") or []
        if s.get("ranking") == "career_norm" and flag_label(s.get("flag")) == "rock-solid"
    ]
    fragile = [
        s["athlete"]
        for s in robustness.get("stability") or []
        if s.get("ranking") == "career_norm" and flag_label(s.get("flag")) == "fragile"
    ]

    headline_athletes = []
    for a in fd:
        stab = stability_by_id.get(a["leader_id"])
        headline_athletes.append(
            {
                "id": a["leader_id"],
                "name": a["athlete"],
                "sport": label(a["sport"]),
                "family": a.get("fam") or a["sport"],
                "years": int(a["seasons"]),
                "seasons_qualified": int(a.get("seasons_qualified") or a["seasons"]),
                "career_span": int(a["career_span"]) if a.get("career_span") is not None else None,
                "first": int(a["first"]),
                "last": int(a["last"]),
                "total": r2(a["total"]),
                "mean": r2(a["mean"]),
                "total_norm": r2(a["total_norm"]),
                "mean_norm": r2(a.get("mean_norm")),
                "total_robust": r2(a["total"]),
                "total_robust_norm": r2(a["total_norm"]),
                "rate_qualified": r2(a.get("rate_qualified")),
                "rate_qualified_norm": r2(a.get("rate_qualified_norm")),
                "peak5": r2(a.get("peak5")),
                "peak5_norm": r2(a.get("peak5_norm")),
                "streams": a.get("streams") or "",
                "rank_total": a.get("rank_total"),
                "rank_total_norm": a.get("rank_total_norm"),
                "peak_season": a.get("peak_season"),
                "peak_z": r2(a.get("peak_z")),
                "threshold": threshold,
                "stability": stab["flag"] if stab else None,
            }
        )

    # Per season: rate per qualified season, min 5 seasons
    rate_board = [
        r
        for r in rate_rows
        if int(r.get("min_seasons") or 0) == 5 and r.get("metric") == "rate_qualified_norm"
    ]
    by_fd = {a["leader_id"]: a for a in fd}
    per_season_athletes = []
    for r in rate_board:
        src = by_fd.get(r["leader_id"], r)
        stab = stability_by_id.get(r["leader_id"])
        per_season_athletes.append(
            {
                "id": r["leader_id"],
                "name": r["athlete"],
                "sport": label(r["sport"]),
                "family": r.get("fam") or r["sport"],
                "years": int(src.get("seasons") or r.get("seasons_qualified") or 0),
                "seasons_qualified": int(r.get("seasons_qualified") or 0),
                "career_span": int(r["career_span"]) if r.get("career_span") is not None else None,
                "first": int(r.get("first_qualified") or src.get("first") or 0),
                "last": int(r.get("last_qualified") or src.get("last") or 0),
                "total": r2(r.get("total")),
                "mean": r2(src.get("mean")),
                "total_norm": r2(r.get("total_norm")),
                "mean_norm": r2(src.get("mean_norm")),
                "total_robust": r2(r.get("total")),
                "total_robust_norm": r2(r.get("total_norm")),
                "rate_qualified": r2(r.get("rate_qualified")),
                "rate_qualified_norm": r2(r.get("rate_qualified_norm")),
                "peak5": r2(r.get("peak5")),
                "peak5_norm": r2(r.get("peak5_norm")),
                "streams": src.get("streams") or "",
                "rank_total": src.get("rank_total"),
                "rank_total_norm": src.get("rank_total_norm"),
                "peak_season": src.get("peak_season"),
                "peak_z": r2(src.get("peak_z")),
                "threshold": threshold,
                "stability": stab["flag"] if stab else None,
            }
        )

    peak5_board = [
        r
        for r in peak_board
        if int(r.get("window") or 0) == 5 and r.get("metric") == "peak5_norm"
    ]
    peak_athletes = []
    for r in peak5_board:
        src = by_fd.get(r["leader_id"], r)
        stab = stability_by_id.get(r["leader_id"])
        peak_athletes.append(
            {
                "id": r["leader_id"],
                "name": r["athlete"],
                "sport": label(r["sport"]),
                "family": r.get("fam") or r["sport"],
                "years": int(src.get("seasons") or r.get("seasons_qualified") or 0),
                "seasons_qualified": int(r.get("seasons_qualified") or 0),
                "career_span": int(r["career_span"]) if r.get("career_span") is not None else None,
                "first": int(r.get("first_qualified") or src.get("first") or 0),
                "last": int(r.get("last_qualified") or src.get("last") or 0),
                "total": r2(r.get("total")),
                "mean": r2(src.get("mean")),
                "total_norm": r2(r.get("total_norm")),
                "mean_norm": r2(src.get("mean_norm")),
                "total_robust": r2(r.get("total")),
                "total_robust_norm": r2(r.get("total_norm")),
                "rate_qualified": r2(r.get("rate_qualified")),
                "rate_qualified_norm": r2(r.get("rate_qualified_norm")),
                "peak5": r2(r.get("peak5")),
                "peak5_norm": r2(r.get("peak5_norm")),
                "streams": src.get("streams") or "",
                "rank_total": src.get("rank_total"),
                "rank_total_norm": src.get("rank_total_norm"),
                "peak_season": src.get("peak_season"),
                "peak_z": r2(src.get("peak_z")),
                "threshold": threshold,
                "stability": stab["flag"] if stab else None,
            }
        )

    untouchable_athletes = []
    for a in integral:
        untouchable_athletes.append(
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
                "streams": a.get("streams") or "",
                "rank_total": a.get("rank_total"),
                "rank_total_norm": a.get("rank_total_norm"),
            }
        )

    sports = sorted({a["sport"] for a in headline_athletes})
    write_json(
        OUT / "rankings.json",
        {
            "schemaVersion": "v6",
            "defaultMethod": "total_norm",
            "fieldDominanceDefault": "total_norm",
            "fieldDominanceThreshold": threshold,
            "fieldDominanceMethods": [
                {
                    "key": "total_norm",
                    "label": "Per-sport normalized",
                    "unit": f"typical #1-calibre seasons · max(0, z − {threshold:g})",
                },
                {
                    "key": "total",
                    "label": "Raw field dominance",
                    "unit": f"sum max(0, z − {threshold:g})",
                },
            ],
            "rankingViews": {
                "career": {
                    "available": True,
                    "defaultKey": "total_norm",
                    "blurb": "Sum of surplus above the threshold across a whole career.",
                    "methods": [
                        {
                            "key": "total_norm",
                            "label": "Per-sport normalized",
                            "unit": f"typical #1-calibre seasons · max(0, z − {threshold:g})",
                        },
                        {
                            "key": "total",
                            "label": "Raw field dominance",
                            "unit": f"sum max(0, z − {threshold:g})",
                        },
                    ],
                },
                "per_season": {
                    "available": True,
                    "defaultKey": "rate_qualified_norm",
                    "blurb": "Career total divided by qualified seasons; at least five seasons required.",
                    "methods": [
                        {
                            "key": "rate_qualified_norm",
                            "label": "Normalized per season",
                            "unit": "field dominance per qualified season · min 5",
                        },
                        {
                            "key": "rate_qualified",
                            "label": "Raw per season",
                            "unit": "raw excess per qualified season · min 5",
                        },
                    ],
                },
                "peak_5": {
                    "available": True,
                    "defaultKey": "peak5_norm",
                    "blurb": "Sum of an athlete’s five strongest single-season contributions.",
                    "methods": [
                        {
                            "key": "peak5_norm",
                            "label": "Best five (normalized)",
                            "unit": "sum of top-5 season excesses · per-sport scale",
                        },
                        {
                            "key": "peak5",
                            "label": "Best five (raw)",
                            "unit": "sum of top-5 season excesses",
                        },
                    ],
                },
            },
            "methods": [
                {
                    "key": "total_norm",
                    "label": "Per-sport normalized integral",
                    "unit": "typical #1 gap years",
                },
                {
                    "key": "total",
                    "label": "Raw gap-over-#2 integral",
                    "unit": "SD · seasons at #1",
                },
                {
                    "key": "total_robust",
                    "label": "Robust (MAD) integral",
                    "unit": "robust SD · seasons at #1",
                },
                {
                    "key": "total_robust_norm",
                    "label": "Robust + normalized integral",
                    "unit": "typical robust #1 years",
                },
            ],
            "athletes": sorted(headline_athletes, key=lambda r: -r["total_norm"]),
            "perSeasonAthletes": sorted(
                per_season_athletes, key=lambda r: -(r["rate_qualified_norm"] or 0)
            ),
            "peakAthletes": sorted(peak_athletes, key=lambda r: -(r["peak5_norm"] or 0)),
            "untouchableAthletes": sorted(
                untouchable_athletes, key=lambda r: -r["total_norm"]
            ),
            "sports": sports,
        },
    )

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

    want_names = {
        a["name"] for a in sorted(headline_athletes, key=lambda x: -x["total_norm"])[:12]
    }
    want_names.update(
        {
            "Lionel Messi",
            "Cristiano Ronaldo",
            "Roger Federer",
            "Rafael Nadal",
            "Larry Bird",
            "Magic Johnson",
            "Tiger Woods",
            "Serena Williams",
            "Carl Lewis",
            "Sergey Bubka",
        }
    )
    by_fd_out = {a["id"]: a for a in headline_athletes}
    series = []
    for c in fd_cum:
        ath = by_fd_out.get(c["leader_id"])
        pts_norm = list(zip(c["seasons"], c["total_norm"]))
        pts_raw = list(zip(c["seasons"], c["total"]))
        series.append(
            {
                "id": c["leader_id"],
                "name": c["athlete"],
                "sport": label(c["sport"]),
                "total": ath["total_norm"] if ath else r2(pts_norm[-1][1]),
                "total_raw": ath["total"] if ath else r2(pts_raw[-1][1]),
                "pts": [[int(y), r2(v)] for y, v in pts_norm],
                "pts_raw": [[int(y), r2(v)] for y, v in pts_raw],
                "priority": 0 if c["athlete"] in want_names else 1,
            }
        )
    series.sort(key=lambda s: (s["priority"], -s["total"]))
    write_json(
        OUT / "race.json",
        {
            "series": series[:RACE_N],
            "metric": "total_norm",
            "kind": "field_dominance",
            "threshold": threshold,
        },
    )

    by_int = {a["id"]: a for a in untouchable_athletes}
    integ_series = []
    for c in integ_cum:
        ath = by_int.get(c["leader_id"])
        pts_norm = list(zip(c["seasons"], c["total_norm"]))
        integ_series.append(
            {
                "id": c["leader_id"],
                "name": c["athlete"],
                "sport": label(c["sport"]),
                "total": ath["total_norm"] if ath else r2(pts_norm[-1][1]),
                "pts": [[int(y), r2(v)] for y, v in pts_norm],
            }
        )
    integ_series.sort(key=lambda s: -s["total"])
    write_json(
        OUT / "race-untouchable.json",
        {"series": integ_series[:RACE_N], "metric": "total_norm", "kind": "integral"},
    )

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

    write_json(
        OUT / "sensitivity.json",
        {
            "threshold": threshold,
            "rows": [
                {
                    "threshold": float(r["threshold"]),
                    "version": r["version"],
                    "rank": int(r["rank"]),
                    "athlete": r["athlete"],
                    "sport": label(r["sport"]),
                    "fam": r.get("fam") or r["sport"],
                    "seasons": int(r["seasons"]),
                    "total": r2(r["total"]),
                    "total_norm": r2(r["total_norm"]),
                    "peak_season": r.get("peak_season"),
                    "peak_z": r2(r.get("peak_z")),
                }
                for r in sensitivity
            ],
        },
    )

    write_json(
        OUT / "robustness.json",
        {
            "scenarioCount": len(career_scenarios),
            "medianKendallTauTop20": median_tau,
            "rockSolid": rock,
            "fragile": fragile,
            "stability": [
                {
                    "id": s["leader_id"],
                    "name": s["athlete"],
                    "family": s.get("fam"),
                    "ranking": s.get("ranking"),
                    "baselineRank": s.get("baseline_rank"),
                    "flag": flag_label(s.get("flag")),
                    "minRank": clean(s.get("min_rank")),
                    "maxRank": clean(s.get("max_rank")),
                    "medianRank": clean(s.get("median_rank")),
                    "worstScenario": s.get("worst_scenario"),
                }
                for s in robustness.get("stability") or []
                if s.get("ranking") == "career_norm"
            ],
            "qualifiers": [
                {
                    "sport": q["sport"],
                    "rule": q.get("baseline_rule") or "",
                    "scales": q.get("audit_scales") or "",
                }
                for q in qualifiers
            ],
        },
    )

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
    priority = [
        "Baseball batting (OPS+) · AL",
        "Baseball batting (OPS+) · NL",
        "Chess (FIDE rating) · FIDE",
        "Golf (scoring avg) · PGA Tour",
        "NBA/ABA (PER) · NBA",
        "WNBA (PER) · WNBA",
        "NHL/WHA (points/game) · NHL",
        "NHL/WHA defensemen (points/game) · NHL",
        "NHL goalie (save %) · NHL",
        "NFL QB (ANY/A) · NFL",
        "NFL rushers (rush yds/game) · NFL",
        "NFL receivers (rec yds/game) · NFL",
        "Tennis M (Elo) · ATP",
        "Tennis W (Elo) · WTA",
        "F1 (points/start) · F1",
        "Soccer (G+A/90) · Premier League",
        "Track (M) 100m · World",
        "Athletics (M) LJ (top 20) · World",
        "Cricket (year avg) · Test",
    ]
    catalog.sort(
        key=lambda c: (
            priority.index(c["label"]) if c["label"] in priority else 100,
            c["label"],
        )
    )
    write_json(OUT / "streams.json", {"streams": catalog})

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
                "PGA Tour 2009 scoring average is missing from archived pages.",
                "Track top-100 season lists cover 2001–2023; Athletics top-20 lists cover field events and earlier running seasons (1972–2022).",
                "Most LPGA seasons still lack archived scoring-average pages; available LPGA seasons are included.",
                "Women’s chess is excluded: the thin top-50 women’s pool inflated z-scores; chess uses the open top-100 active list only.",
                "Chess and tennis raw totals remain large because their pools are truncated at the top; normalized is the default.",
            ],
        },
    )

    seasons_by_id = {a["leader_id"]: a for a in fd_seasons}
    fd_cum_by_id = {c["leader_id"]: c for c in fd_cum}

    top_ids = [
        a["id"] for a in sorted(headline_athletes, key=lambda x: -x["total_norm"])[:TOP_ATHLETES_DETAIL]
    ]
    for name in (
        "Tiger Woods",
        "Cristiano Ronaldo",
        "Lionel Messi",
        "Roger Federer",
        "Rafael Nadal",
        "Larry Bird",
        "Magic Johnson",
        "Serena Williams",
        "Aaron Judge",
        "Bobby Orr",
        "Armand Duplantis",
        "Anita Włodarczyk",
        "Paweł Fajdek",
        "Carl Lewis",
    ):
        hit = next((a for a in headline_athletes if a["name"] == name), None)
        if hit:
            top_ids.append(hit["id"])
    top_ids = list(dict.fromkeys(top_ids))

    index = []
    for aid in top_ids:
        ath = by_fd_out.get(aid)
        if not ath:
            continue
        detail = seasons_by_id.get(aid)
        seasons = []
        if detail:
            for s in detail["seasons"]:
                seasons.append(
                    {
                        "y": int(s["season"]),
                        "stream": s.get("stream") or "",
                        "slug": "",
                        "v": r2(s.get("value")),
                        "z": r2(s.get("z")),
                        "z_adj": r2(s.get("z")),
                        "rank": int(float(s["season_rank"])) if s.get("season_rank") is not None else None,
                        "N": int(s["N"]) if s.get("N") is not None else None,
                        "league": s.get("league") or "",
                        "excess": r2(s.get("excess")),
                        "excess_norm": r2(s.get("excess_norm")),
                    }
                )
        fc = fd_cum_by_id.get(aid)
        cum_pts = (
            [[int(y), r2(v)] for y, v in zip(fc["seasons"], fc["total_norm"])] if fc else []
        )
        file_slug = slugify_id(aid)
        payload = {
            "id": aid,
            "name": ath["name"],
            "sport": ath["sport"],
            "integral": by_int.get(aid),
            "fieldDominance": ath,
            "seasons": seasons,
            "cum": cum_pts,
        }
        write_json(OUT / "athletes" / f"{file_slug}.json", payload)
        index.append(
            {
                "id": aid,
                "file": file_slug,
                "name": ath["name"],
                "sport": ath["sport"],
                "total": ath["total_norm"],
                "years": ath["years"],
                "stability": ath.get("stability"),
            }
        )
    write_json(
        OUT / "athlete-index.json",
        {"athletes": sorted(index, key=lambda a: -a["total"])},
    )

    def pair(names_a, names_b, label_pair):
        a_fd = find_athlete(fd, *names_a)
        b_fd = find_athlete(fd, *names_b)
        a_int = find_athlete(integral, *names_a)
        b_int = find_athlete(integral, *names_b)
        if not a_fd or not b_fd:
            return None
        return {
            "label": label_pair,
            "a": {
                "name": a_fd["athlete"],
                "sport": label(a_fd["sport"]),
                "fdRank": a_fd["rank_total_norm"],
                "fdNorm": r2(a_fd["total_norm"]),
                "integralRank": a_int.get("rank_total_norm") if a_int else None,
                "integralNorm": r2(a_int["total_norm"]) if a_int else None,
            },
            "b": {
                "name": b_fd["athlete"],
                "sport": label(b_fd["sport"]),
                "fdRank": b_fd["rank_total_norm"],
                "fdNorm": r2(b_fd["total_norm"]),
                "integralRank": b_int.get("rank_total_norm") if b_int else None,
                "integralNorm": r2(b_int["total_norm"]) if b_int else None,
            },
        }

    rivals = [
        p
        for p in [
            pair(["Lionel Messi"], ["Cristiano Ronaldo"], "Messi / Ronaldo"),
            pair(["Roger Federer"], ["Rafael Nadal"], "Federer / Nadal"),
            pair(["Larry Bird"], ["Magic Johnson"], "Bird / Magic"),
        ]
        if p
    ]

    norm_top = sorted(headline_athletes, key=lambda a: -a["total_norm"])[:15]
    raw_top = sorted(headline_athletes, key=lambda a: -a["total"])[:5]
    integ_norm_top = sorted(untouchable_athletes, key=lambda a: -a["total_norm"])[:10]
    rate_top = sorted(per_season_athletes, key=lambda a: -(a["rate_qualified_norm"] or 0))[:5]
    peak_top = sorted(peak_athletes, key=lambda a: -(a["peak5_norm"] or 0))[:5]

    ruth_fd = find_athlete(fd, "Babe Ruth")
    ruth_margins = sorted(
        [x for x in margins if x["leader"] == "Babe Ruth"],
        key=lambda x: x["season"],
    )

    sens_norm = [
        r
        for r in sensitivity
        if r["version"] == "norm" and float(r["threshold"]) in (1.5, 2.0, 2.5)
    ]

    write_json(
        OUT / "meta.json",
        {
            "title": "The Most Dominant Athletes of All Time, by the Numbers",
            "headlineMetric": "total_norm",
            "schemaVersion": "v6",
            "threshold": threshold,
            "definition": {
                "fieldDominance": (
                    f"Field dominance = sum over all qualified seasons of max(0, z − {threshold:g}), "
                    "one best-z athlete-season per sport group per year. Normalized divides each season excess "
                    "by that sport family’s typical #1 excess so an ordinary #1-calibre season ≈ 1.0."
                ),
                "integral": "Career dominance integral = sum over seasons at #1 of (leader − runner-up) in leave-one-out field SDs.",
                "normalized": "Per-sport normalized divides each season contribution by the sport family’s typical #1 contribution.",
                "rate": "Per-season rate = career field dominance ÷ qualified seasons, among athletes with at least five qualified seasons.",
                "peak5": "Peak 5 = sum of an athlete’s five largest single-season excesses (normalized or raw).",
                "robust": "Robust integral version uses MAD (median absolute deviation × 1.4826) instead of SD.",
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
            ][:50],
            "caveats": [
                "Headline is field dominance (normalized) at threshold 1.5; raw totals are inflated by chess and tennis pool size.",
                "Women’s chess is excluded: the women’s top-50 pool inflated z-scores; other women’s sports remain.",
                "Athletics uses its own normalizer for top-20 field-event and early running lists (1972–2022); Track covers 2001–2023 top-100 running lists.",
                "Hockey now scores defensemen and goalies as separate pools; NFL includes rushers and receivers; soccer includes all outfield regulars.",
                "Golf includes available LPGA seasons; PGA Tour 2009 is still missing.",
                "Baseball includes Negro major leagues and 19th-century leagues (1876+).",
                "One athlete-season per sport group: best z wins when a player has multiple stats or events that year.",
            ],
            "sources": sorted({c["source"] for c in cov_rows if c["source"]}),
            "rivals": rivals,
            "sensitivity": [
                {
                    "threshold": float(r["threshold"]),
                    "rank": int(r["rank"]),
                    "athlete": r["athlete"],
                    "sport": label(r["sport"]),
                    "total_norm": r2(r["total_norm"]),
                    "peak_z": r2(r.get("peak_z")),
                }
                for r in sorted(
                    sens_norm, key=lambda r: (float(r["threshold"]), int(r["rank"]))
                )
                if int(r["rank"]) <= 5
            ],
            "robustness": {
                "scenarioCount": len(career_scenarios),
                "medianKendallTauTop20": median_tau,
                "rockSolid": rock,
                "fragile": fragile,
                "note": (
                    "Stability flags come from 55 rule variations on the career-normalized ranking: "
                    "playing-time scales, threshold shifts, and rate-guard choices."
                ),
            },
            "qualifiers": [
                {"sport": q["sport"], "rule": q.get("baseline_rule") or ""}
                for q in qualifiers
            ],
            "headline": {
                "integralTop": [
                    [a["name"], a["total_norm"], a["years"]] for a in norm_top
                ],
                "rateTop": [
                    [a["name"], a["rate_qualified_norm"], a["seasons_qualified"]]
                    for a in rate_top
                ],
                "peak5Top": [
                    [a["name"], a["peak5_norm"], a["years"]] for a in peak_top
                ],
                "rawNote": (
                    f"Raw field dominance is led by {raw_top[0]['name']} "
                    f"({raw_top[0]['total']:.2f}); chess and tennis dominate raw totals because "
                    "of truncated top pools. Normalized is the default for cross-sport comparison."
                ),
                "normNote": "",
                "untouchableNote": "",
                "peakNote": "Peak seasons still use pool-adjusted z; Bradman remains robust across methods.",
            },
            "ruthTotal": r2(sum(float(m["margin"]) for m in ruth_margins)),
            "ruthFieldDominance": r2(ruth_fd["total_norm"]) if ruth_fd else None,
            "ruthSeasons": [
                {
                    "y": int(m["season"]),
                    "margin": round(float(m["margin"]), 3),
                    "note": f"{m['stream']} — over {m['runner']}",
                }
                for m in ruth_margins
            ],
        },
    )

    dest = ROOT / "raw-source" / "results" / "site"
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(SITE, dest)
    for name in ("README.md", "SCHEMA.md"):
        src = SITE.parents[1] / name
        if src.exists():
            (ROOT / "raw-source" / name).write_text(src.read_text())
    print("Done.")


if __name__ == "__main__":
    main()
