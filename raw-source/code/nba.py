import pandas as pd, numpy as np, glob, re, sys
sys.path.insert(0, '/workspace/athlete-rank/code'); from common import *
def load(kind):
    rows = []
    for f in sorted(glob.glob(f'/workspace/athlete-rank/raw/nba/NBA_*_{kind}.html')):
        y = int(re.search(r'NBA_(\d+)_', f).group(1))
        try: t = pd.read_html(f)[0]
        except Exception: continue
        t = t[t.Player.notna() & (t.Player != 'Player') & (t.Player != 'League Average')].copy()
        t['Player'] = t.Player.str.replace('*', '', regex=False).str.strip()
        tm = 'Team' if 'Team' in t else 'Tm'
        t['multi'] = t[tm].astype(str).str.match(r'^(TOT|\dTM)$')
        # keep the combined row for traded players, otherwise the single row
        t = t.sort_values('multi', ascending=False).drop_duplicates('Player', keep='first')  # NB: same-name players in one season are rare
        t['season'] = y; rows.append(t)
    d = pd.concat(rows)
    for c in ['G', 'MP', 'PTS', 'PER', 'WS/48']:
        if c in d: d[c] = pd.to_numeric(d[c], errors='coerce')
    return d
pg = load('per_game'); adv = load('advanced')
pg['sched'] = pg.groupby('season').G.transform(lambda s: s.quantile(.95))
pg['lg'] = 'NBA'
q = pg[(pg.G >= 0.6 * pg.sched)].copy()
q = q[(q.MP.isna()) | (q.MP >= 20)]
out = []
r = score_pool(q.dropna(subset=['PTS']), 'PTS', ['season'], transform='boxcox'); out.append(finish(r, 'Basketball', 'Points per game', 'Player', 'Player', 'season', 'lg', 'PTS'))
adv['sched'] = adv.groupby('season').G.transform(lambda s: s.quantile(.95)); adv['lg'] = 'NBA'
adv['mpg'] = adv.MP / adv.G
qa = adv[(adv.G >= 0.6 * adv.sched) & (adv.mpg >= 20)].copy()
r = score_pool(qa.dropna(subset=['PER']), 'PER', ['season'], transform='boxcox'); out.append(finish(r, 'Basketball', 'PER', 'Player', 'Player', 'season', 'lg', 'PER'))
r = score_pool(qa.dropna(subset=['WS/48']), 'WS/48', ['season'], transform='boxcox'); out.append(finish(r, 'Basketball', 'Win shares per 48 min', 'Player', 'Player', 'season', 'lg', 'WS/48'))
o = pd.concat(out); o.to_csv('/workspace/athlete-rank/results/seasons/nba.csv', index=False)
print(sorted(o.season.unique())[:3], o.season.max(), o.groupby('metric').season.nunique().to_dict())
for mt, g in o.groupby('metric'):
    print(mt); print(g.sort_values('z_adj', ascending=False).head(10)[['athlete', 'season', 'value', 'N', 'z', 'z_raw', 'z_robust', 'ratio_next', 'z_adj']].round(2).to_string(index=False))
