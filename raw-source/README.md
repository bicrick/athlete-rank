# Athlete dominance analysis

Cross-sport, data-only ranking of single seasons and of sustained dominance. Every number comes from a public source
listed below. Nothing is estimated or filled in by hand; gaps stay gaps.

## Method (unchanged)
1. Each sport/metric/league/season is a "pool" of qualified athletes (rules per sport below).
2. Per metric, a Box-Cox transform (lambda picked by the Bowley skewness criterion, bounded to [-1, 1]) makes the field roughly symmetric.
3. `z` = leave-one-out z-score (athlete vs the rest of the pool). `z_adj` = Φ⁻¹((1−p)^(N−1)) corrects for pool size.
   `z_lead` compares a season leader with the same sport's other season leaders.
4. Dominance integral: for every season a stream has a #1, margin = (z of #1 − z of #2), already in SDs of the field without #1.
   An athlete's integral is the sum of margins over the seasons they were #1.
   - `total` raw; `total_robust` uses median/MAD instead of mean/SD;
   - `total_norm` divides every margin by its sport family's mean leader margin (results/site/sport_normalizers.csv), so
     each sport's "typical #1 season" is worth 1.0. This is the headline version: raw margins are inflated in sports whose
     pool is truncated at the top (chess uses the top 100 active players, typical leader margin 0.84 vs 0.21 in track).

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
| Cricket | Tests | Batting avg vs contemporaries | 1877–2025 | ESPNcricinfo Statsguru |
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
code/integral.py                       # season leader margins + dominance integral
code/export_site.py                    # results/site/* for the website
code/coverage.py                       # results/site/coverage*.csv/json
code/export_page_v2.py                 # compact data for the canvas Page
```

## Files the site should consume (results/site/)
dominance_integral.csv/.json, season_leader_margins.csv/.json, cumulative.json, number_lines.json,
peak_seasons.csv/.json, best_per_sport.json, leaderboards.json, sport_normalizers.csv, coverage.csv/.json, coverage_primary.csv.
Full per-season table: results/all_seasons_scored.csv.
