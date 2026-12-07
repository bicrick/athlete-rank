"""Golf: PGA Tour season scoring average, 2010-2025 (pgatour.com stats as collected in the
mbove1229/PGA_TOUR_ANALYTICS GitHub repo). Pool = every player on that season's scoring-average list."""
import pandas as pd, numpy as np, sys
sys.path.insert(0, '/workspace/athlete-rank/code'); from common import *
a = pd.read_csv('/workspace/athlete-rank/raw/golf/2010-2018_golf.csv')
a = a.rename(columns={'Player Name': 'name', 'Year': 'year', 'Average Score': 'avg'})[['name', 'year', 'avg']]
b = pd.read_csv('/workspace/athlete-rank/raw/golf/pga_tour_2019_2025.csv').rename(columns={'player_name': 'name', 'scoring_avg': 'avg'})[['name', 'year', 'avg']]
d = pd.concat([a, b]).dropna(); d['avg'] = pd.to_numeric(d.avg, errors='coerce'); d = d.dropna().drop_duplicates(['name', 'year'])
d['lg'] = 'PGA Tour'
s = score_pool(d, 'avg', ['year'], higher_is_better=False, transform='boxcox')
o = finish(s, 'Golf', 'Scoring average', 'name', 'name', 'year', 'lg', 'avg')
o.to_csv('/workspace/athlete-rank/results/seasons/golf.csv', index=False)
print(o.sort_values('z_adj', ascending=False).head(12)[['athlete', 'season', 'value', 'N', 'z', 'z_raw', 'z_robust', 'z_adj']].round(2).to_string(index=False))
