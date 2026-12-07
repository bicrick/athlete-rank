import pandas as pd, numpy as np, json
R = '/workspace/athlete-rank/results'
d = pd.read_csv(f'{R}/all_seasons_scored.csv', low_memory=False)
SHORT = {'OPS+ (park-adj, batting)': 'OPS+', 'Run prevention: ERA vs league (park-adj; shown as ERA+)': 'ERA+ (scored on ERA)',
 'Home runs': 'Home runs', 'Strikeout rate (K/BF)': 'K per batter faced', 'PER': 'PER', 'Points per game': 'Points/game',
 'Win shares per 48 min': 'WS/48', 'Points per game (forwards)': 'Points/game', 'Goals per game (forwards)': 'Goals/game',
 'Year-end Elo': 'Year-end Elo', 'Season match win %': 'Match win %', 'Career Test batting average vs contemporaries (top-6)': 'Career batting avg',
 'Test batting average, top-6 batters (calendar year, 6+ inns)': 'Calendar-year batting avg',
 'QB adj. net yards/attempt (ANY/A)': 'QB ANY/A', 'Rushing yards per game (100+ carries)': 'Rush yds/game', 'Receiving yards per game (50+ targets)': 'Rec yds/game'}
SP = {'Tennis (men)': 'Tennis (M)', 'Tennis (women)': 'Tennis (W)', 'American football': 'NFL'}
d['m'] = d.metric.map(SHORT); d['sp'] = d.sport.replace(SP)
d['name'] = d.athlete.str.replace(r'\s*\([A-Z]+\)$', '', regex=True)
def fmt(r):
    v = r.value
    if r.m in ('Match win %',): return f'{v*100:.1f}%'
    if r.m == 'K per batter faced': return f'{v*100:.1f}%'
    if r.m == 'WS/48': return f'{v:.3f}'
    if r.m in ('Year-end Elo', 'OPS+', 'ERA+ (scored on ERA)', 'Home runs'): return f'{v:.0f}'
    return f'{v:.2f}' if v < 20 else f'{v:.1f}'
d['val'] = d.apply(fmt, axis=1)
def rec(r, cols=('z_adj', 'z_lead', 'z', 'z_raw', 'z_robust', 'z_raw_adj', 'z_robust_adj', 'ratio_next')):
    o = dict(n=r['name'], s=r.sp, m=r.m, w=str(r.when), v=r.val, N=int(r.N))
    for c in cols:
        x = r[c]; o[c] = None if pd.isna(x) else round(float(x), 2)
    return o
P = d[d.primary]
head = P.sort_values('z_adj', ascending=False).drop_duplicates(['athlete', 'sport']).head(25)
sens = {}
for c in ['z_adj', 'z_lead', 'z', 'z_raw_adj', 'z_robust_adj', 'ratio_next']:
    sens[c] = [rec(r) for _, r in P.dropna(subset=[c]).sort_values(c, ascending=False).drop_duplicates(['athlete', 'sport']).head(12).iterrows()]
best_sport = [rec(r) for _, r in P.sort_values('z_adj', ascending=False).drop_duplicates('sport').iterrows()]
boards = {}
for (sp, mt), g in d.groupby(['sp', 'm']):
    boards.setdefault(sp, {})[mt] = [rec(r, ('z_adj', 'z', 'z_raw', 'z_robust', 'ratio_next')) for _, r in g.sort_values('z_adj', ascending=False).head(8).iterrows()]
strip = {}
for (sp, mm), g in P[P.is_leader].groupby(['sp', 'm']):
    sp = sp if sp != 'Baseball' else ('Baseball batting' if mm == 'OPS+' else 'Baseball pitching')
    g = g.sort_values('z_adj', ascending=False)
    strip[sp] = dict(vals=[round(float(x), 1) for x in g.z_adj], top=[[r['name'], str(r.when), round(float(r.z_adj), 2)] for _, r in g.head(2).iterrows()], medN=int(g.N.median()), n=len(g))
car = pd.read_csv(f'{R}/career_best5.csv').head(15)
car['m'] = car.metric.map(SHORT); car['sp'] = car.sport.replace(SP)
career = [dict(n=r.athlete, s=r.sp, m=r.m, yrs=f'{int(r['first'])}–{int(r['last'])}', seasons=int(r.n), best5=round(r.best5, 2)) for _, r in car.iterrows()]
cc = pd.read_csv(f'{R}/cricket_career.csv').head(6)
cricket = [dict(n=r.athlete, span=r.span, ave=r.ave, inns=int(r.inns), N=int(r.N), z=round(r.z, 2), z_adj=round(r.z_adj, 2), z_alltime=round(r.z_alltime, 2), z_robust=round(r.z_robust, 2)) for _, r in cc.iterrows()]
lead_stats = [dict(s=sp, m=SHORT[mt], n=len(g), medN=int(g.N.median()), mean=round(float(g.z_adj.mean()), 2)) for (sp, mt), g in d[(d.season_rank == 1) & d.metric.isin(SHORT) & ~d.metric.str.startswith('Career')].groupby(['sp', 'metric'])]
cov = d.groupby(['sp', 'm']).agg(first=('season', 'min'), last=('season', 'max'), seasons=('season', 'nunique'), rows=('z', 'size'), medN=('N', 'median')).reset_index()
cov = [dict(s=r.sp, m=r.m, yrs=f'{r['first']}–{r['last']}', seasons=int(r.seasons), rows=int(r.rows), medN=int(r.medN)) for _, r in cov.iterrows()]
era = pd.read_csv(f'{R}/era_ratio_check.csv')
out = dict(head=[rec(r) for _, r in head.iterrows()], sens=sens, best=best_sport, boards=boards, strip=strip, career=career, cricket=cricket, lead=lead_stats, cov=cov)
s = json.dumps(out, separators=(',', ':'), ensure_ascii=False)
open(f'{R}/page_data_compact.json', 'w').write(s); print(len(s))
print(json.dumps(strip)[:600]); print(lead_stats)
