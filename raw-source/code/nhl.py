import json, glob, pandas as pd, sys
sys.path.insert(0, '/workspace/athlete-rank/code'); from common import *
rows = []
for f in glob.glob('/workspace/athlete-rank/raw/nhl/skaters_*.json'):
    rows += json.load(open(f))
d = pd.DataFrame(rows)
d['season'] = d.seasonId // 10000 + 1  # season labelled by end year (1981-82 -> 1982)
# a traded player appears once per team in some seasons: aggregate
a = d.groupby(['playerId', 'skaterFullName', 'season', 'positionCode']).agg(gp=('gamesPlayed', 'sum'), g=('goals', 'sum'), pts=('points', 'sum')).reset_index()
a = a.groupby(['playerId', 'skaterFullName', 'season']).agg(gp=('gp', 'sum'), g=('g', 'sum'), pts=('pts', 'sum'), pos=('positionCode', 'first')).reset_index()
maxgp = a.groupby('season').gp.transform(lambda s: s.quantile(.95))
q = a[(a.gp >= 0.5 * maxgp) & (a.pos != 'D')].copy()   # forwards, half a season of games
q['ppg'] = q.pts / q.gp; q['gpg'] = q.g / q.gp; q['lg'] = 'NHL'
q = q[q.season >= 1918]
out = []
s = score_pool(q, 'ppg', ['season'], transform='boxcox'); out.append(finish(s, 'Hockey', 'Points per game (forwards)', 'skaterFullName', 'playerId', 'season', 'lg', 'ppg'))
s = score_pool(q, 'gpg', ['season'], transform='boxcox'); out.append(finish(s, 'Hockey', 'Goals per game (forwards)', 'skaterFullName', 'playerId', 'season', 'lg', 'gpg'))
o = pd.concat(out); o.to_csv('/workspace/athlete-rank/results/seasons/nhl.csv', index=False)
for m, g in o.groupby('metric'):
    print(m); print(g.sort_values('z_adj', ascending=False).head(10)[['athlete', 'season', 'value', 'N', 'z', 'z_raw', 'z_robust', 'ratio_next', 'z_adj']].round(2).to_string(index=False))
