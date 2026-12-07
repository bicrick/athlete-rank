import pandas as pd, numpy as np, glob, json
from scipy.stats import norm
R = '/workspace/athlete-rank/results'
d = pd.concat([pd.read_csv(f) for f in glob.glob(f'{R}/seasons/*.csv')])
d['season'] = d.season.astype(int); d['when'] = d.season.astype(str)
cc = pd.read_csv(f'{R}/cricket_career.csv')
cc = pd.DataFrame({'sport': 'Cricket', 'metric': 'Career Test batting average vs contemporaries (top-6)', 'athlete': cc.athlete,
    'athlete_id': cc.athlete, 'season': cc.span.str[:4].astype(int), 'when': cc.span + ' (career)', 'league': 'Test', 'value': cc.ave, 'N': cc.N,
    'z': cc.z, 'z_raw': cc.z_raw, 'z_robust': cc.z_robust, 'z_adj': cc.z_adj, 'ratio_next': np.nan, 'season_rank': cc.z.rank(ascending=False)})
cc['z_minus_emax'] = np.nan
d = pd.concat([d, cc], ignore_index=True)
def adj(z, n):
    p = -np.expm1(n * np.log1p(-np.clip(norm.sf(z), 0, 1 - 1e-15)))
    return norm.isf(np.clip(p, 1e-300, 1))
d['z_raw_adj'] = adj(d.z_raw, d.N)
d['z_robust_adj'] = adj(d.z_robust, d.N)
PRIMARY = {
    'Baseball': ['OPS+ (park-adj, batting)', 'Run prevention: ERA vs league (park-adj; shown as ERA+)'],
    'Basketball': ['PER'], 'Hockey': ['Points per game (forwards)'], 'Tennis (men)': ['Year-end Elo'], 'Tennis (women)': ['Year-end Elo'],
    'Cricket': ['Career Test batting average vs contemporaries (top-6)'], 'American football': ['QB adj. net yards/attempt (ANY/A)'],
}
PRIMARY['Golf'] = ['Scoring average']; PRIMARY['Soccer'] = ['League goals+assists per 90']
d['primary'] = d.apply(lambda r: r.metric in PRIMARY.get(r.sport, []) or r.sport.startswith('Track'), axis=1)
# Leader-normalised score: how far a season sits above that same sport/metric's other season leaders
# (for cricket careers: above the best career of each other decade). Removes sport-level pool effects entirely.
d['decade'] = (d.season // 10) * 10
d['is_leader'] = d.season_rank == 1
cr_mask = d.sport.eq('Cricket') & d.metric.str.startswith('Career')
d.loc[cr_mask, 'is_leader'] = d[cr_mask].groupby('decade').z_adj.rank(ascending=False, method='first').eq(1)
d['z_lead'] = np.nan
for (sp, mt), g in d[d.is_leader].groupby(['sport', 'metric']):
    v = g.z_adj; n = len(v); S = v.sum(); SS = (v ** 2).sum()
    m = (S - v) / (n - 1); sd = np.sqrt((SS - v ** 2 - (n - 1) * m ** 2) / (n - 2))
    d.loc[g.index, 'z_lead'] = (v - m) / sd   # leave-one-out among leaders
d.to_csv(f'{R}/all_seasons_scored.csv', index=False)
keep = ['sport', 'metric', 'athlete', 'season', 'when', 'league', 'value', 'N', 'z', 'z_raw', 'z_robust', 'ratio_next', 'z_adj', 'z_lead', 'z_raw_adj', 'z_robust_adj', 'z_minus_emax']
# headline: best season per athlete, primary metrics
p = d[d.primary].sort_values('z_adj', ascending=False)
peak = p.drop_duplicates(['athlete', 'sport']).head(40)[keep]
peak.to_csv(f'{R}/headline_peak_primary.csv', index=False)
print('PEAK (primary metrics, pool-adjusted, shape-corrected z)'); print(peak.head(25).round(2).to_string(index=False))
# all metrics
a = d.sort_values('z_adj', ascending=False).drop_duplicates(['athlete', 'sport']).head(40)[keep]
a.to_csv(f'{R}/headline_peak_allmetrics.csv', index=False)
print('\nPEAK (any metric)'); print(a.head(20).round(2).to_string(index=False))
# sensitivity: rank by alternative scores (primary metrics)
sens = {}
for col in ['z_adj', 'z_lead', 'z', 'z_raw', 'z_raw_adj', 'z_robust', 'z_robust_adj', 'z_minus_emax', 'ratio_next']:
    s = d[d.primary].dropna(subset=[col]).sort_values(col, ascending=False).drop_duplicates(['athlete', 'sport']).head(20)
    sens[col] = s[keep].round(3).to_dict('records')
    print(f'\nTop 8 by {col}:', '; '.join(f"{r.athlete} {r.when} ({r.sport[:4]}) {getattr(r, col):.2f}" for r in s.head(8).itertuples()))
# career: mean of best 5 seasons z_adj per athlete+metric
c = (d[d.primary].sort_values('z_adj', ascending=False).groupby(['sport', 'metric', 'athlete'])
     .agg(n=('z_adj', 'size'), best5=('z_adj', lambda s: s.head(5).mean() if len(s) >= 5 else np.nan), first=('season', 'min'), last=('season', 'max')).dropna().reset_index()
     .sort_values('best5', ascending=False))
c.head(40).to_csv(f'{R}/career_best5.csv', index=False)
print('\nCAREER best-5 avg z_adj'); print(c.head(20).round(2).to_string(index=False))
# per-sport boards (all metrics)
boards = {m: g.sort_values('z_adj', ascending=False).head(10)[keep].round(3).to_dict('records') for m, g in d.groupby('metric')}
# leader distribution: every season leader (primary metric) -> for the chart
lead = d[d.primary & (d.season_rank == 1) & (d.sport != 'Cricket')][['sport', 'metric', 'athlete', 'season', 'N', 'z', 'z_raw', 'z_adj']]
lead.to_csv(f'{R}/season_leaders.csv', index=False)
json.dump(dict(peak=peak.round(3).to_dict('records'), allm=a.round(3).to_dict('records'), sens=sens, career=c.head(25).round(3).to_dict('records'),
               boards=boards, leaders=lead.round(3).to_dict('records'),
               coverage=d.groupby(['sport', 'metric']).agg(first=('season', 'min'), last=('season', 'max'), seasons=('season', 'nunique'), rows=('z', 'size'), medN=('N', 'median')).reset_index().to_dict('records')),
          open(f'{R}/page_data.json', 'w'), default=float)
