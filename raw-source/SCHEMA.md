# Site data schema (v5)

A snapshot of `results/site/` plus this file and `README.md`. v5 keeps every v4 file and column (values are recomputed on
the expanded data) and adds time-normalized metrics, the pool audit, the qualifier table and a data-attempts log.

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


## New in v5

### Identity change: `leader_id`
`leader_id` is now `group|athlete_id`, where group is the sport except: every track and field stream is `Athletics`,
One athlete-season per group (best z across that group's streams), so Carl Lewis's
100m and long jump in the same year count once. Women's chess (the round-5 top-50 women's pool) was removed on 2026-12-07: its thin pool inflated z. `sport` is the sport
of the athlete's best contributing season. `fam` (normalizer family) is unchanged in meaning; new families: `Athletics`
(top-20 lists from all-time data, field events, hurdles, pre-2001 running) next to `Track` (2001-2023 top-100 lists).
Golf now includes the LPGA (`sport` = `Golf (LPGA)`, family Golf).

### New columns in field_dominance.csv / .json
| column | meaning |
|---|---|
| career_span | last_qualified − first_qualified + 1 (calendar seasons between first and last qualified season) |
| rate_qualified, rate_qualified_norm | total / seasons_qualified (raw, normalized): field dominance per qualified season |
| rate_span, rate_span_norm | total / career_span: per career season, counting gap years (injury, war, unqualified) as zero. Used as "all seasons in the sport" because unqualified seasons are not stored for every sport |
| peak3, peak5, peak10 (+ _norm) | sum of the athlete's best 3 / 5 / 10 single-season excesses (fewer seasons = sum of what exists) |
| rank_peak{3,5,10}, rank_peak{3,5,10}_norm | ranks (1 = largest) over all athletes |
| rank_rate_qualified_norm_min{3,5,8}, rank_rate_qualified_min5, rank_rate_span_norm_min5, rank_rate_span_min5 | rate ranks among athletes with at least 3 / 5 / 8 qualified seasons (blank = below the guard). Default guard = 5 |

### field_dominance_rate.csv / .json
Top 50 for every (min_seasons ∈ {3,5,8}) × (metric ∈ rate_qualified_norm, rate_qualified, rate_span_norm, rate_span).
Columns: min_seasons, metric, rank, then athlete, leader_id, sport, fam, seasons_qualified, career_span, first_qualified,
last_qualified, total, total_norm, all four rate columns, all six peak columns.

### field_dominance_peak.csv / .json
Top 50 for every window ∈ {3,5,10} × (peakN_norm, peakN). Columns: window, metric, rank, then the same athlete columns.

### robustness_scenarios.csv (also inside robustness.json → `scenarios`)
One row per scenario × ranking. Scenarios: `baseline`; `<pool> x<scale>` (that one pool rebuilt with QSCALE = 0.5, 0.75,
1.25, 1.5; every other pool at baseline); method scenarios `threshold 1.25`, `threshold 1.75`, `median normalizer`,
`rate guard 3 seasons`, `rate guard 8 seasons`. Rankings: `career_norm` (total_norm), `career_raw` (total),
`rate_norm` (rate_qualified_norm, guard 5), `peak5_norm`.
| column | meaning |
|---|---|
| scenario, kind, sport | scenario name; baseline / qualifier / method; perturbed pool (qualifier scenarios) |
| ranking | which ranking |
| kendall_tau_top20 | Kendall tau between baseline ranks 1-20 and the same 20 athletes' ranks in the scenario (missing = last) |
| top20_overlap | how many baseline top-20 athletes are still top 20 |
| entered, left | names entering / leaving the top 20 |

### robustness_stability.csv (robustness.json → `stability`)
One row per ranking × baseline-top-20 athlete.
| column | meaning |
|---|---|
| ranking, leader_id, athlete, fam, baseline_rank | |
| min_rank, max_rank, median_rank | over all non-baseline scenarios (max blank if the athlete vanished from a ranking in some scenario) |
| scenarios, scenarios_outside_top20 | scenario count; how many put the athlete outside the top 20 |
| worst_scenario, worst_rank, best_scenario | the single choice that hurts / helps most |
| flag | `rock-solid` (never outside top 20, never more than 3 places from baseline); `stable` (never outside top 20); `fragile: hinges on one choice` (exactly one scenario drops them out of the top 20); `fragile` (two or more) |

### qualifiers.csv / .json
One row per pool: sport, baseline_rule, files, audit_scales (QSCALE values run), scenarios_run.
QSCALE multiplies playing-time thresholds; for depth-defined pools (chess, track, athletics, swimming, PGA list) depth is
divided by QSCALE, so > 1 is always stricter. Caps: MLB stricter scales stop at 1.25 (3.9 PA per team game; above that
almost no modern player qualifies); share-of-schedule rules cap at 95%; golf cannot go deeper than the official list.

### data_attempts.csv
Every data target from the round-5 brief: status (added / broadened / fixed / failed / in progress / not retried),
source tried, result, reason.

### coverage.csv / coverage_primary.csv
Same columns as v4; now also lists the new streams (NHL D and goalies, NFL RB and receivers, LPGA,
Athletics top-20 streams).

## Unchanged from v3 (most untouchable and shared boards)

- dominance_integral.csv/.json — gap-over-#2 totals, seasons at #1 only.
- season_leader_margins.csv/.json — one row per stream-league-season leader.
- cumulative.json — running integral for the top 40 under any integral version.
- number_lines.json — field number lines (top 5 plus percentiles) for every integral stream.
- peak_seasons.csv/.json, best_per_sport.json, leaderboards.json — single-season boards (`z_adj`).
- sport_normalizers.csv — typical #1-minus-#2 margin, used by the integral.
- coverage.csv/.json, coverage_primary.csv — year ranges, athlete counts, sources.
