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

## Peak, career and rate (v5)

The career total rewards long careers. Three time-normalized views sit next to it (all at threshold 1.5, raw and normalized):
- Rate per qualified season: `total / seasons_qualified`. Only athletes with at least 5 qualified seasons are ranked
  (guards of 3 and 8 are also published and tested in the audit), so one great season cannot top the list.
- Rate per career season: `total / career_span`, where career_span runs from the first to the last qualified season and
  gap years count as zero. Unqualified seasons are not stored for every sport, so the span stands in for "all seasons".
- Peak windows: sum of the best 3, 5 and 10 single-season excesses.
Files: `field_dominance_rate.*`, `field_dominance_peak.*`, plus new columns in `field_dominance.*`.

## How robust is it? (pool audit, v5)

Every sport script reads `QSCALE` (multiplies playing-time qualifiers; depth-defined pools use depth / QSCALE) and
`SEASONS_OUT`. `code/perturb_run.py` rebuilds each pool at 0.5, 0.75, 1.25 and 1.5; `code/robustness.py` swaps one pool
at a time into the baseline, adds method scenarios (threshold 1.25 / 1.75, median normalizer, rate guard 3 / 8), and
records Kendall tau of the baseline top 20, each top-20 athlete's rank range, and a stability flag.
Files: `robustness_scenarios.csv`, `robustness_stability.csv`, `robustness.json`, `qualifiers.csv/json`.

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
| NFL | NFL | QB ANY/A, RB rush yds/game, receiver rec yds/game (separate pools) | 1970–2024 | nflverse (1999+), footballdb.com (1970–98) |
| NBA / ABA | NBA, ABA | PER | 1952–2025 / 1968–76 | Basketball-Reference |
| WNBA | WNBA | PER | 1997–2025 | Basketball-Reference |
| NHL / WHA | NHL, WHA | Points per game, forwards and defensemen as separate pools; goalie save % (1968+) | 1918–2025 / 1973–79 | NHL stats API; Hockey-Reference |
| Tennis | ATP, WTA | Year-end Elo (win% from 1968) | 1970–2025 | Sackmann data (GitHub mirrors) |
| Golf | PGA Tour | Scoring average (adjusted from 1988, actual before) | 1980–2025, no 2009 | pgatour.com stat 120 via Wayback; mbove1229 (2010+) |
| Golf | LPGA Tour | Scoring average, rounds ≥ half the 95th-percentile rounds | 2004, 2014–2023 | lpga.com stats pages via Wayback snapshots taken after each season |
| Soccer | EPL 1992+, other Big-5 2000+ | Goals+assists per 90 | 1992–2025 | FBref (georgeroscoe/fbrefanalysis) to 2011–12; Transfermarkt datasets 2012–13+ |
| Cricket | Tests | Batting avg vs contemporaries (calendar year, for career totals) | 1877–2025 | ESPNcricinfo Statsguru |
| Track | World lists | Season bests, 100m–10,000m + steeple, top 100 | 2001–2023 | World Athletics lists (kaijchang scraper repo) |
| Athletics | World all-time lists | Top-20 season bests: field events and hurdles (all years), running events before 2001 | 1972–2022 | World Athletics all-time lists (thomascamminady/world-athletics-database) |
| F1 | World Championship | Points per start, fixed 25-18-15-12-10-8-6-4-2-1 table | 1950–2025 | f1db CSV v2026.23.0 |
| Chess | FIDE | Rating, top 100 active (women's pool excluded) | 1970–2024 | FIDE lists via ianrastall/fide-db-archive |

Pool rules that changed in the enrichment pass:
- Soccer (v5): all outfield regulars with ≥1500 league minutes; the 0.20 G+A/90 floor is gone. Goalkeepers are out (Transfermarkt position from 2012; before that a Transfermarkt goalkeeper name or zero G+A over 5,000+ career minutes).
- Hockey (v5): defensemen and goalies are separate pools; WHA seasons share the NHL id when the name is unique, so WHA and NHL years form one career.
- Identity (v5): one athlete-season per group; all track and field streams are one group.
- Women's chess excluded (2026-12-07, user decision): the round-5 top-50 women's pool is removed from the dataset entirely. Its thin pool inflated z: Polgár's women's-pool seasons reached z 7.6 and gave her the largest career total, while in the open top 100 her best z was 1.72. Chess is scored on the open top 100 active list only. Other women's sports (WTA tennis, LPGA, women's athletics and track, WNBA) are unchanged.
- NFL receiving: 30+ catches (targets exist only from 1992). Games per season use the real schedule (14, 16, 9 in 1982, 15 in 1987, 17 from 2021).
- Chess: season Y = first rating list of Y+1; player is "active" if not flagged inactive and his rating or games changed during Y. One id per player (early lists without ids matched by name).
- F1: drivers who started ≥50% of the season's races; Indy 500 and sprints excluded.
- WNBA: G ≥ 60% of schedule and ≥17 minutes per game.

Still missing, with reasons, in `results/site/data_attempts.csv`: swimming (World Aquatics export is slow and often
times out; a polite fetch is still running and is not in the v5 numbers), track 2024–25 (no complete public season lists),
NFL defense (no columns / no playing-time denominator), PGA Tour 2009 and most LPGA years (no archived pages),
Pro-Football-Reference and swimrankings.net (403 to scripts; not bypassed).

## Run order
```
code/fetch_*.py / fetch_*.sh          # raw downloads into raw/ (kept small)
code/mlb.py nba.py nhl.py nfl.py cricket.py tennis.py atp|wta track.py athletics.py soccer.py golf.py f1.py chess.py wnba.py [swim.py]
code/aggregate.py                      # transform + z + z_adj + z_lead -> results/all_seasons_scored.csv
code/integral.py                       # season leader margins + dominance integral (most untouchable)
code/field_dominance.py                # headline career total + results/site/field_dominance*
code/export_site.py                    # results/site/* for the older integral and boards
code/coverage.py                       # results/site/coverage*.csv/json
code/export_page_v2.py                 # compact data for earlier Page revisions
code/perturb_run.py                    # pool audit: rebuild every pool at QSCALE 0.5/0.75/1.25/1.5 (results/seasons_perturb/)
code/robustness.py                     # Kendall tau, rank ranges, stability flags, qualifier table
```

## Files the site should consume (results/site/)
Headline: field_dominance.csv/.json, field_dominance_seasons.csv/.json, field_dominance_cumulative.json,
field_dominance_best.json, field_dominance_normalizers.csv, field_dominance_sensitivity.csv/.json.
Time-normalized (v5): field_dominance_rate.csv/.json, field_dominance_peak.csv/.json.
Audit (v5): robustness_scenarios.csv, robustness_stability.csv, robustness.json, qualifiers.csv/.json, data_attempts.csv.
See SCHEMA.md for column definitions.

Secondary (most untouchable) and shared: dominance_integral.csv/.json, season_leader_margins.csv/.json,
cumulative.json, number_lines.json, peak_seasons.csv/.json, best_per_sport.json, leaderboards.json,
sport_normalizers.csv, coverage.csv/.json, coverage_primary.csv.
Full per-season table: results/all_seasons_scored.csv.
