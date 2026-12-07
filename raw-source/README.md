# Athlete dominance analysis
Page: https://cursor.com/canvas/store-161396f8-3dc3-4716-a1d1-3df04e6db0f3/c0228a98-1df0-4f41-adaa-16e5a5a950b6
Run order: code/fetch_*.sh|py (downloads into raw/), then code/{mlb,nba,nhl,nfl,cricket}.py, code/tennis.py atp, code/tennis.py wta,
code/aggregate.py, code/export_page.py. Python venv: .venv (pandas, scipy, pyreadr, lxml).
Scoring lives in code/common.py: per-metric Box-Cox (lambda picked to zero the mean within-season quartile skew, bounded -1..1),
leave-one-out z, pool-size adjustment score = Phi^-1((1-p)^(N-1)), plus robust/raw/ratio alternatives.
Pitching is scored on park-adjusted ERA/lgERA (ERA+ reciprocal inflated pitcher z; see results/era_ratio_check.csv).
Outputs: results/all_seasons_scored.csv, headline_*.csv, career_best5.csv, cricket_career.csv, page_data_*.json.
