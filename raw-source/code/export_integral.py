import pandas as pd, numpy as np, json, glob, re
R = '/workspace/athlete-rank/results'
L = pd.read_csv(f'{R}/season_leader_margins.csv')
A = pd.read_csv(f'{R}/dominance_integral.csv')
def nm(s): s = re.sub(r'\s*\([A-Z]+\)$', '', s); return s
FAMS = {'Tennis (men)': 'Tennis (M)', 'Tennis (women)': 'Tennis (W)', 'American football': 'NFL'}
A['sp'] = A.sport.replace(FAMS)
top = A.sort_values('total', ascending=False).head(25)
head = [[nm(r.leader), r.sp, r.streams.replace('Track (M) ', '').replace('Track (W) ', ''), f'{r['first']}–{r['last']}', int(r.years), round(r.total, 2), round(r['mean'], 2), round(r.total_norm, 1), round(r.total_robust, 2)] for _, r in top.iterrows()]
rank = {}
for c in ['total', 'total_norm', 'total_robust', 'total_robust_norm']:
    rank[c] = [[nm(r.leader), r.sp, int(r.years), round(r[c], 2)] for _, r in A.sort_values(c, ascending=False).head(12).iterrows()]
# cumulative curves for top 8 by total and top 3 normalized extras
who = list(A.sort_values('total', ascending=False).head(8).leader_id) + [x for x in A.sort_values('total_norm', ascending=False).head(6).leader_id if x not in list(A.sort_values('total', ascending=False).head(8).leader_id)]
cum = []
for lid in who:
    g = L[L.leader_id == lid].groupby('season').margin.sum().sort_index().cumsum()
    cum.append([nm(L[L.leader_id == lid].leader.iloc[0]), [[int(y), round(v, 2)] for y, v in g.items()]])
# number lines
d = pd.concat([pd.read_csv(f, low_memory=False) for f in glob.glob(f'{R}/seasons/*.csv')], ignore_index=True)
STREAMS = [('MLB batting AL', 'Baseball', 'OPS+ (park-adj, batting)', 'AL'), ('MLB batting NL', 'Baseball', 'OPS+ (park-adj, batting)', 'NL'),
           ('MLB pitching AL', 'Baseball', 'Run prevention: ERA vs league (park-adj; shown as ERA+)', 'AL'), ('MLB pitching NL', 'Baseball', 'Run prevention: ERA vs league (park-adj; shown as ERA+)', 'NL'),
           ('NHL points/game', 'Hockey', 'Points per game (forwards)', None), ('NBA PER', 'Basketball', 'PER', None),
           ('Tennis M Elo', 'Tennis (men)', 'Year-end Elo', None), ('Tennis W Elo', 'Tennis (women)', 'Year-end Elo', None),
           ('NFL QB ANY/A', 'American football', 'QB adj. net yards/attempt (ANY/A)', None), ('Golf scoring avg', 'Golf', 'Scoring average', None),
           ('Cricket year avg', 'Cricket', 'Test batting average, top-6 batters (calendar year, 6+ inns)', None),
           ('Soccer EPL G+A/90', 'Soccer', 'League goals+assists per 90', 'Premier League'), ('Soccer La Liga G+A/90', 'Soccer', 'League goals+assists per 90', 'La Liga'),
           ('Soccer Ligue 1 G+A/90', 'Soccer', 'League goals+assists per 90', 'Ligue 1'),
           ('Track M 100m', 'Track (M)', '100m season best', None), ('Track M 200m', 'Track (M)', '200m season best', None),
           ('Track M 10,000m', 'Track (M)', '10,000m season best', None), ('Track W 800m', 'Track (W)', '800m season best', None)]
lines = {}
for key, sp, mt, lg in STREAMS:
    g0 = d[(d.sport == sp) & (d.metric == mt)]
    if lg: g0 = g0[g0.league == lg]
    names = []; rows = []
    for yr, g in g0.groupby('season'):
        g = g.sort_values('t', ascending=False); t = g.t.values
        if len(t) < 5: continue
        rest = t[1:]; m, s = rest.mean(), rest.std(ddof=1)
        z = (t - m) / s
        def idx(n):
            n = nm(n)
            if n not in names: names.append(n)
            return names.index(n)
        rows.append([int(yr), idx(g.athlete.iloc[0]), idx(g.athlete.iloc[1])] + [int(round(x * 10)) for x in z[:5]] + [int(round(np.percentile(z, 50) * 10)), int(round(np.percentile(z, 90) * 10)), int(round(z.min() * 10))])
    lines[key] = dict(names=names, rows=';'.join(','.join(map(str, r)) for r in rows))
out = dict(head=head, rank=rank, cum=cum, lines=lines)
s = json.dumps(out, separators=(',', ':'), ensure_ascii=False)
open(f'{R}/page_integral.json', 'w').write(s); print(len(s), {k: len(v['rows']) for k, v in lines.items()})
