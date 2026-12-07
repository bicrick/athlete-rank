#!/usr/bin/env python3
"""Build public/data JSON from athlete-rank v4 site exports."""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = Path("/tmp/site-v4/results/site")
if not (SITE / "field_dominance.json").exists():
    SITE = ROOT / "raw-source" / "results" / "site"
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


def main() -> None:
    print("Preparing v4 static data from", SITE)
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

    threshold = float(fd[0].get("threshold") or 1.5)

    headline_athletes = []
    for a in fd:
        headline_athletes.append(
            {
                "id": a["leader_id"],
                "name": a["athlete"],
                "sport": label(a["sport"]),
                "family": a.get("fam") or a["sport"],
                "years": int(a["seasons"]),
                "seasons_qualified": int(a.get("seasons_qualified") or a["seasons"]),
                "first": int(a["first"]),
                "last": int(a["last"]),
                "total": r2(a["total"]),
                "mean": r2(a["mean"]),
                "total_norm": r2(a["total_norm"]),
                "mean_norm": r2(a.get("mean_norm")),
                "total_robust": r2(a["total"]),
                "total_robust_norm": r2(a["total_norm"]),
                "streams": a.get("streams") or "",
                "rank_total": a.get("rank_total"),
                "rank_total_norm": a.get("rank_total_norm"),
                "peak_season": a.get("peak_season"),
                "peak_z": r2(a.get("peak_z")),
                "threshold": threshold,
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
            "schemaVersion": "v4",
            "defaultMethod": "total_norm",
            "fieldDominanceDefault": "total_norm",
            "fieldDominanceThreshold": threshold,
            "fieldDominanceMethods": [
                {
                    "key": "total_norm",
                    "label": "Per-sport normalized (headline)",
                    "unit": f"typical #1-calibre seasons · max(0, z − {threshold:g})",
                },
                {
                    "key": "total",
                    "label": "Raw field dominance",
                    "unit": f"sum max(0, z − {threshold:g}) · chess/tennis inflate pools",
                },
            ],
            "rankingViews": {
                "career": {
                    "available": True,
                    "defaultKey": "total_norm",
                    "methods": [
                        {
                            "key": "total_norm",
                            "label": "Per-sport normalized (headline)",
                            "unit": f"typical #1-calibre seasons · max(0, z − {threshold:g})",
                        },
                        {
                            "key": "total",
                            "label": "Raw field dominance",
                            "unit": f"sum max(0, z − {threshold:g}) · chess/tennis inflate pools",
                        },
                    ],
                },
                "per_season": {
                    "available": False,
                    "defaultKey": "per_season_norm",
                    "methods": [
                        {
                            "key": "per_season_norm",
                            "label": "Dominance per season (coming)",
                            "unit": "pending v5",
                        }
                    ],
                },
                "peak_5": {
                    "available": False,
                    "defaultKey": "peak5_norm",
                    "methods": [
                        {
                            "key": "peak5_norm",
                            "label": "Best five seasons (coming)",
                            "unit": "pending v5",
                        }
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

    # Field-dominance race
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
        }
    )
    by_fd = {a["id"]: a for a in headline_athletes}
    series = []
    for c in fd_cum:
        ath = by_fd.get(c["leader_id"])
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

    # Untouchable race from integral cumulative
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
                "Chess uses the top-100 active FIDE pool — raw field-dominance totals run large; the headline uses per-sport normalization.",
            ],
        },
    )

    # Athlete explorer from field_dominance_seasons (top 100) + integral cum for overlay
    seasons_by_id = {a["leader_id"]: a for a in fd_seasons}
    integ_cum_by_id = {c["leader_id"]: c for c in integ_cum}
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
    ):
        hit = next((a for a in headline_athletes if a["name"] == name), None)
        if hit:
            top_ids.append(hit["id"])
    top_ids = list(dict.fromkeys(top_ids))

    index = []
    for aid in top_ids:
        ath = by_fd.get(aid)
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
        if fc:
            cum_pts = [[int(y), r2(v)] for y, v in zip(fc["seasons"], fc["total_norm"])]
        else:
            cum_pts = []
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
            }
        )
    write_json(
        OUT / "athlete-index.json",
        {"athletes": sorted(index, key=lambda a: -a["total"])},
    )

    # Rival pairs for essay copy (ranks from data)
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

    norm_top = sorted(headline_athletes, key=lambda a: -a["total_norm"])[:10]
    raw_top = sorted(headline_athletes, key=lambda a: -a["total"])[:5]
    integ_norm_top = sorted(untouchable_athletes, key=lambda a: -a["total_norm"])[:10]

    ruth_fd = find_athlete(fd, "Babe Ruth")
    ruth_margins = sorted(
        [x for x in margins if x["leader"] == "Babe Ruth"],
        key=lambda x: x["season"],
    )

    # Sensitivity snippet for methods footnote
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
            "schemaVersion": "v4",
            "threshold": threshold,
            "definition": {
                "fieldDominance": (
                    f"Field dominance = sum over all qualified seasons of max(0, z − {threshold:g}), "
                    "one best-z athlete-season per sport per year. Normalized divides each season excess "
                    "by that sport family’s typical #1 excess so an ordinary #1-calibre season ≈ 1.0."
                ),
                "integral": "Career dominance integral = sum over seasons at #1 of (leader − runner-up) in leave-one-out field SDs.",
                "normalized": "Per-sport normalized divides each season contribution by the sport family’s typical #1 contribution.",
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
            ][:40],
            "caveats": [
                "Headline is field dominance (normalized) at threshold 1.5; raw totals are inflated by chess and tennis pool size.",
                "Golf scoring average from 1980; PGA 2009 missing.",
                "Soccer Big-5 from 1992 (EPL) / 2000+ elsewhere; NFL from 1970; tennis 1970–2025; F1 1950–2025; chess FIDE 1970–2025; WNBA 1997–2025.",
                "Baseball includes Negro major leagues and 19th-century leagues (1876+).",
                "Track season bests 2001–2023 only; no swimming or field events; no LPGA or women’s chess.",
                "Tennis Elo is year-end and does not decay inactive rankings.",
                "One athlete-season per sport: best z wins when a player has multiple stats or leagues that year.",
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
            "headline": {
                "integralTop": [
                    [a["name"], a["total_norm"], a["years"]] for a in norm_top
                ],
                "rawNote": (
                    f"Raw field dominance is led by {raw_top[0]['name']} "
                    f"({raw_top[0]['total']:.2f}); chess and tennis dominate raw totals because "
                    "of truncated top pools. Normalized is the site default."
                ),
                "normNote": (
                    "Normalized field dominance (threshold "
                    f"{threshold:g}): "
                    + ", ".join(
                        f"{a['name']} {a['total_norm']:.1f}" for a in norm_top
                    )
                    + "."
                ),
                "untouchableNote": (
                    "Gap-over-#2 integral (normalized): "
                    + ", ".join(
                        f"{a['name']} {a['total_norm']:.1f}" for a in integ_norm_top[:8]
                    )
                    + "."
                ),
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

    # Keep raw-source site mirror current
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
