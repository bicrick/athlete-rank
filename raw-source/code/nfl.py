import pandas as pd, numpy as np, sys
sys.path.insert(0, '/workspace/athlete-rank/code'); from common import *
d = pd.read_csv('/workspace/athlete-rank/raw/nfl_player_stats_season.csv', low_memory=False)
d = d[d.season_type == 'REG'].copy(); d['lg'] = 'NFL'
print(d.season.min(), d.season.max())
games = np.where(d.season >= 2021, 17, 16)
out = []
qb = d[d.attempts >= 14 * games].copy()
qb['anya'] = (qb.passing_yards + 20 * qb.passing_tds - 45 * qb.interceptions - qb.sack_yards) / (qb.attempts + qb.sacks)
r = score_pool(qb, 'anya', ['season']); out.append(finish(r, 'American football', 'QB adj. net yards/attempt (ANY/A)', 'player_display_name', 'player_id', 'season', 'lg', 'anya'))
rb = d[(d.carries >= 100) & (d.games >= 0.6 * games)].copy(); rb['rypg'] = rb.rushing_yards / rb.games
r = score_pool(rb, 'rypg', ['season'], transform='boxcox'); out.append(finish(r, 'American football', 'Rushing yards per game (100+ carries)', 'player_display_name', 'player_id', 'season', 'lg', 'rypg'))
wr = d[(d.targets >= 50) & (d.games >= 0.6 * games)].copy(); wr['recypg'] = wr.receiving_yards / wr.games
r = score_pool(wr, 'recypg', ['season'], transform='boxcox'); out.append(finish(r, 'American football', 'Receiving yards per game (50+ targets)', 'player_display_name', 'player_id', 'season', 'lg', 'recypg'))
o = pd.concat(out); o.to_csv('/workspace/athlete-rank/results/seasons/nfl.csv', index=False)
for mt, g in o.groupby('metric'):
    print(mt); print(g.sort_values('z_adj', ascending=False).head(8)[['athlete', 'season', 'value', 'N', 'z', 'z_raw', 'z_robust', 'ratio_next', 'z_adj']].round(2).to_string(index=False))
