# Athlete dominance analysis

Cross-sport, data-only ranking of single seasons and of sustained dominance. Every number comes from a public source
listed below. Nothing is estimated or filled in by hand; gaps stay gaps.

## Headline: field dominance

For every season an athlete was in a qualified pool, credit `max(0, z − 1.5)`, where `z` is the existing
leave-one-out single-season score against the field (same Box-Cox transform; pitching is park-adjusted ERA
relative to the league). Sum those excesses over the career.

This is the headline because comparing #1 only with #2 cancelled contemporaries: two players well above the
field in the same years should both count. Field dominance uses every qualified season, not only seasons at #1.

- One athlete-season per sport: if a player has two primary stats or two leagues / events in the same year,
  keep the row with the highest `z` (best of batting vs pitching, 100m vs 200m, a mid-year transfer, etc.).
- `total` is the raw sum of excesses. `total_norm` divides each season's excess by that sport family's typical
  #1 excess (`mean` of `max(0, z_#1 − 1.5)` over season leaders). 1.0 is an ordinary #1-calibre season in that sport.
- Default threshold is 1.5, not 2. At 2, a typical Formula 1 champion sits at `z ≈ 1.93`, so 70% of world
  champions contribute nothing and the normalizer collapses to 0.07 — a single season just above 2 is then
  worth many "typical" F1 titles (Senna 1991 becomes #3 all-time at threshold 2.5). At 1.5, nearly every
  sport's typical #1 has a positive excess. Sensitivity at 1.5, 2 and 2.5 is in `results/site/field_dominance_sensitivity.csv`.

Code: `code/field_dominance.py`. Site files: `results/site/field_dominance*.csv/json`.

## Secondary: most untouchable (dominance integral)

The older career total, kept as a secondary view. For every season a stream has a #1, margin = (z of #1 − z of #2)
in SDs of the field without #1. An athlete's integral is the sum of those margins over seasons they were #1.
`total_norm` divides by the sport's mean leader margin. This answers a different question: how far ahead of the
next-best player, in the years you finished first.

## Single-season method (unchanged)
1. Each sport/metric/league/season is a "pool" of qualified athletes (rules per sport below).
2. Per metric, a Box-Cox transform (lambda picked by the Bowley skewness criterion, bounded to [-1, 1]) makes the field roughly symmetric.
3. `z` = leave-one-out z-score (athlete vs the rest of the pool). `z_adj` = Φ⁻¹((1−p)^(N−1)) corrects for pool size.
   `z_lead` compares a season leader with the same sport's other season leaders.

## Coverage and pool rules
See results/site/coverage.csv (all metrics) and results/site/coverage_primary.csv (the metric used per sport).

| Sport | League(s) | Metric | Years | Source |
|---|---|---|---|---|
| Baseball | AL, NL, AA, UA, PL, FL, Negro majors (NNL, ECL, ANL, EWL, NSL, NN2, NAL) | OPS+, ERA+ (park-adj.) | 1876–2025 | Lahman database |
| NFL | NFL | QB ANY/A (also rush/receiving yds per game) | 1970–2024 | nflverse (1999+), footballdb.com (1970–98) |
| NBA / ABA | NBA, ABA | PER | 1952–2025 / 1968–76 | Basketball-Reference |
| WNBA | WNBA | PER | 1997–2025 | Basketball-Reference |
| NHL / WHA | NHL, WHA | Points per game (forwards) | 1918–2025 / 1973–79 | NHL stats API; Hockey-Reference |
| Tennis | ATP, WTA | Year-end Elo (win% from 1968) | 1970–2025 | Sackmann data (GitHub mirrors) |
| Golf | PGA Tour | Scoring average (adjusted from 1988, actual before) | 1980–2025, no 2009 | pgatour.com stat 120 via Wayback; mbove1229 (2010+) |
| Soccer | EPL 1992+, other Big-5 2000+ | Goals+assists per 90 | 1992–2025 | FBref (georgeroscoe/fbrefanalysis) to 2011–12; Transfermarkt datasets 2012–13+ |
| Cricket | Tests | Batting avg vs contemporaries (calendar year, for career totals) | 1877–2025 | ESPNcricinfo Statsguru |
| Track | World lists | Season bests, 100m–10,000m | 2001–2023 | World Athletics lists (kaijchang scraper repo) |
| F1 | World Championship | Points per start, fixed 25-18-15-12-10-8-6-4-2-1 table | 1950–2025 | f1db CSV v2026.23.0 |
| Chess | FIDE | Rating, top 100 active | 1970–2025 | FIDE lists via ianrastall/fide-db-archive |

Pool rules that changed in the enrichment pass:
- Soccer: position-free pool, ≥1500 league minutes and G+A/90 ≥ 0.20 (FBref has no positions before 2012).
- NFL receiving: 30+ catches (targets exist only from 1992). Games per season use the real schedule (14, 16, 9 in 1982, 15 in 1987, 17 from 2021).
- Chess: season Y = first rating list of Y+1; player is "active" if not flagged inactive and his rating or games changed during Y. One id per player (early lists without ids matched by name).
- F1: drivers who started ≥50% of the season's races; Indy 500 and sprints excluded.
- WNBA: G ≥ 60% of schedule and ≥17 minutes per game.

Not obtainable (blocked, paid, or not archived): Pro-Football-Reference (403, not bypassed), swimrankings.net (403),
Chessmetrics (500), LPGA historical stats, track before 2001 / 2024–25 / field events (World Athletics data only via an internal API; tilastopaja is paid),
PGA Tour 2009 (no archived snapshot), women's chess (not in top-300 extracts).

## Run order
```
code/fetch_*.py / fetch_*.sh          # raw downloads into raw/ (kept small)
code/mlb.py nba.py nhl.py nfl.py cricket.py tennis.py track.py soccer.py golf.py f1.py chess.py wnba.py
code/aggregate.py                      # transform + z + z_adj + z_lead -> results/all_seasons_scored.csv
code/integral.py                       # season leader margins + dominance integral (most untouchable)
code/field_dominance.py                # headline career total + results/site/field_dominance*
code/export_site.py                    # results/site/* for the older integral and boards
code/coverage.py                       # results/site/coverage*.csv/json
code/export_page_v2.py                 # compact data for earlier Page revisions
```

## Files the site should consume (results/site/)
Headline: field_dominance.csv/.json, field_dominance_seasons.csv/.json, field_dominance_cumulative.json,
field_dominance_best.json, field_dominance_normalizers.csv, field_dominance_sensitivity.csv/.json.
See SCHEMA.md for column definitions.

Secondary (most untouchable) and shared: dominance_integral.csv/.json, season_leader_margins.csv/.json,
cumulative.json, number_lines.json, peak_seasons.csv/.json, best_per_sport.json, leaderboards.json,
sport_normalizers.csv, coverage.csv/.json, coverage_primary.csv.
Full per-season table: results/all_seasons_scored.csv.
