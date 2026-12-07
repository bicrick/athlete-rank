"""Soccer: Big-5 European leagues, league goals per 90 (and goals+assists per 90), per league-season.
Source: dcaribou/transfermarkt-datasets (appearances, games, players), public CSV download."""
import pandas as pd, numpy as np, sys
sys.path.insert(0, '/workspace/athlete-rank/code'); from common import *
R = '/workspace/athlete-rank/raw/soccer/'
LG = {'GB1': 'Premier League', 'ES1': 'La Liga', 'IT1': 'Serie A', 'L1': 'Bundesliga', 'FR1': 'Ligue 1'}
a = pd.read_csv(R + 'appearances.csv.gz', usecols=['game_id', 'player_id', 'player_name', 'competition_id', 'goals', 'assists', 'minutes_played'])
a = a[a.competition_id.isin(LG)]
g = pd.read_csv(R + 'games.csv.gz', usecols=['game_id', 'season'])
a = a.merge(g, on='game_id')
p = pd.read_csv(R + 'players.csv.gz', usecols=['player_id', 'name', 'position'])
s = a.groupby(['player_id', 'competition_id', 'season']).agg(goals=('goals', 'sum'), assists=('assists', 'sum'), mins=('minutes_played', 'sum'), apps=('game_id', 'size')).reset_index()
s = s.merge(p, on='player_id', how='left')
games_per_season = a.groupby(['competition_id', 'season']).game_id.nunique()
print((games_per_season).unstack(0).to_string())
s['g90'] = s.goals / s.mins * 90; s['ga90'] = (s.goals + s.assists) / s.mins * 90
s['league'] = s.competition_id.map(LG); s['label'] = s.season.astype(str) + '-' + (s.season + 1).astype(str).str[-2:]
# Qualified: attackers and midfielders with 1,500+ league minutes (about 17 full matches)
q = s[(s.mins >= 1500) & s.position.isin(['Attack', 'Midfield'])].copy()
# drop incomplete seasons (fewer than 90% of a full fixture list in the data)
full = {'GB1': 380, 'ES1': 380, 'IT1': 380, 'L1': 306, 'FR1': 380}
ok = games_per_season.reset_index().rename(columns={'game_id': 'ng'})
def expected(r):
    if r.competition_id == 'FR1' and r.season == 2019: return 279   # Ligue 1 2019-20 was abandoned (COVID); 279 is the full official record
    if r.competition_id == 'FR1' and r.season >= 2023: return 306   # Ligue 1 cut to 18 clubs
    return full[r.competition_id]
ok = ok[ok.apply(lambda r: r.ng >= 0.9 * expected(r), axis=1)]
q = q.merge(ok[['competition_id', 'season']], on=['competition_id', 'season'])
out = []
r = score_pool(q, 'g90', ['season', 'league'], transform='boxcox'); out.append(finish(r, 'Soccer', 'League goals per 90', 'name', 'player_id', 'season', 'league', 'g90'))
r = score_pool(q, 'ga90', ['season', 'league'], transform='boxcox'); out.append(finish(r, 'Soccer', 'League goals+assists per 90', 'name', 'player_id', 'season', 'league', 'ga90'))
o = pd.concat(out); o.to_csv('/workspace/athlete-rank/results/seasons/soccer.csv', index=False)
print(o.groupby('league').season.agg(['min', 'max', 'nunique']))
for m, gg in o.groupby('metric'):
    print(m); print(gg.sort_values('z_adj', ascending=False).head(10)[['athlete', 'season', 'league', 'value', 'N', 'z', 'z_raw', 'ratio_next', 'z_adj']].round(2).to_string(index=False))
