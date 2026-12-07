# Site data schema (v4)

A snapshot of `results/site/` plus this file and `README.md`. v4 adds the field-dominance headline;
every v3 file is still present and unchanged in meaning.

`threshold` on field-dominance files is 1.5 unless noted. `z` is the leave-one-out single-season
score against the field. Excess is `max(0, z − 1.5)`. Normalized excess is excess divided by that
sport family's typical #1 excess (see field_dominance_normalizers.csv).

## New in v4

### field_dominance.csv / .json
One row per athlete-sport with at least one contributing season (excess > 0). Sorted by `total_norm` descending.

| column | meaning |
|---|---|
| athlete, leader_id | display name; `sport\|athlete_id` |
| sport, fam | sport as stored; family used for the normalizer (WNBA separate from NBA/ABA) |
| streams | primary metrics that supplied the athlete's best-stat seasons |
| seasons | seasons with excess > 0 (the ones that count) |
| seasons_qualified | seasons in a qualified pool, including years below the threshold |
| first, last | first and last contributing season |
| first_qualified, last_qualified | first and last qualified season |
| total, total_norm | raw and per-sport-normalized field dominance |
| mean, mean_norm | those totals divided by `seasons` |
| peak_season, peak_stream, peak_league, peak_value, peak_N, peak_z, peak_excess, peak_excess_norm | the contributing season with the highest z |
| rank_total, rank_total_norm | dense ranks (1 = largest) |
| threshold | 1.5 |

### field_dominance_seasons.csv / .json
Per-season contributions for the top 100 athletes by `total_norm`. CSV is flat. JSON is nested:
`[{ athlete, leader_id, sport, fam, seasons: [{ season, stream, league, value, N, z, season_rank, excess, excess_norm }] }]`.

### field_dominance_cumulative.json
Running totals by calendar year for the top 40 under raw or normalized field dominance.
`{ athlete, leader_id, sport, seasons: [year, …], total: [raw cumulative], total_norm: [normalized cumulative] }`.

### field_dominance_best.json
Top 10 by `total_norm` in each sport family. Same columns as field_dominance.csv.

### field_dominance_normalizers.csv
Typical #1 excess at thresholds 1.5, 2.0 and 2.5. Columns: `fam, seasons_with_leader, median_pool, mean_leader_z, median_leader_z, frac_above, typ, threshold`.
`typ` is the normalizer: mean of `max(0, z_#1 − threshold)` over season leaders in that family.

### field_dominance_sensitivity.csv / .json
Top 20 lists at thresholds 1.5, 2.0 and 2.5, for both `raw` and `norm`. Columns: `threshold, version, rank, athlete, sport, fam, seasons, total, total_norm, peak_season, peak_z`.

## Unchanged from v3 (most untouchable and shared boards)

- dominance_integral.csv/.json — gap-over-#2 totals, seasons at #1 only.
- season_leader_margins.csv/.json — one row per stream-league-season leader.
- cumulative.json — running integral for the top 40 under any integral version.
- number_lines.json — field number lines (top 5 plus percentiles) for every integral stream.
- peak_seasons.csv/.json, best_per_sport.json, leaderboards.json — single-season boards (`z_adj`).
- sport_normalizers.csv — typical #1-minus-#2 margin, used by the integral.
- coverage.csv/.json, coverage_primary.csv — year ranges, athlete counts, sources.
