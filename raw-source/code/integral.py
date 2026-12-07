"""Dominance integral: for every (sport, metric, league, season) pool, the #1 athlete's margin over #2,
measured in standard deviations of the rest of the field (leader excluded), on the same shape-corrected
scale as the z-scores. Summed over every season the athlete was #1."""
import pandas as pd, numpy as np, glob, json
R = '/workspace/athlete-rank/results'
d = pd.concat([pd.read_csv(f, low_memory=False) for f in glob.glob(f'{R}/seasons/*.csv')], ignore_index=True)
d['athlete_id'] = d.athlete_id.astype(str)
PRIMARY = {('Baseball', 'OPS+ (park-adj, batting)'): 'MLB batting (OPS+)',
           ('Baseball', 'Run prevention: ERA vs league (park-adj; shown as ERA+)'): 'MLB pitching (ERA)',
           ('Basketball', 'PER'): 'NBA (PER)', ('Hockey', 'Points per game (forwards)'): 'NHL (points/game)',
           ('Tennis (men)', 'Year-end Elo'): 'Tennis M (Elo)', ('Tennis (women)', 'Year-end Elo'): 'Tennis W (Elo)',
           ('American football', 'QB adj. net yards/attempt (ANY/A)'): 'NFL QB (ANY/A)',
           ('Cricket', 'Test batting average, top-6 batters (calendar year, 6+ inns)'): 'Cricket (year avg)',
           ('Golf', 'Scoring average'): 'Golf (scoring avg)', ('Soccer', 'League goals+assists per 90'): 'Soccer (G+A/90)'}
for _, r in d[d.sport.str.startswith('Track')].drop_duplicates(['sport', 'metric']).iterrows():
    PRIMARY[(r.sport, r.metric)] = f"{r.sport.replace('Track ', 'Track ')} {r.metric.replace(' season best', '')}"
d['stream'] = [PRIMARY.get((a, b)) for a, b in zip(d.sport, d.metric)]
d = d[d.stream.notna()].copy()
SPORT_FAMILY = lambda s: s.replace(' (men)', '').replace(' (women)', '').replace(' (M)', '').replace(' (W)', '')
rows = []
for (sp, mt, lg, yr), g in d.groupby(['sport', 'metric', 'league', 'season']):
    g = g.sort_values('t', ascending=False)
    if len(g) < 5: continue
    t = g.t.values
    rest = t[1:]
    sd_rest = rest.std(ddof=1)
    mad = 1.4826 * np.median(np.abs(t - np.median(t)))
    one, two = g.iloc[0], g.iloc[1]
    rows.append(dict(sport=sp, family=SPORT_FAMILY(sp), metric=mt, stream=one.stream, league=lg, season=int(yr), N=len(g),
                     leader=one.athlete, leader_id=f'{sp}|{one.athlete_id}', runner=two.athlete,
                     z1=(t[0] - rest.mean()) / sd_rest, z2=(t[1] - rest.mean()) / sd_rest,
                     margin=(t[0] - t[1]) / sd_rest, margin_robust=(t[0] - t[1]) / mad,
                     v1=one.value, v2=two.value))
L = pd.DataFrame(rows)
# Normalise by the sport's average leader margin (pooled over its streams: both MLB leagues and both jobs,
# both tours, all track events): 1.0 = an average year at #1 in that sport. Per-stream medians were tried
# first and rejected: distance-running medians are ~0.05 SD, so dividing by them blew a few runners up 5-10x.
FAM = lambda s: 'Baseball' if s == 'Baseball' else s.split(' (')[0]
L['fam'] = L.sport.map(FAM)
L['typ'] = L.groupby('fam').margin.transform('mean')
L['typ_r'] = L.groupby('fam').margin_robust.transform('mean')
L['margin_norm'] = L.margin / L.typ
L['margin_robust_norm'] = L.margin_robust / L.typ_r
L.to_csv(f'{R}/season_leader_margins.csv', index=False)
A = (L.groupby(['leader_id', 'leader', 'sport', 'family']).agg(years=('season', 'size'), first=('season', 'min'), last=('season', 'max'),
       total=('margin', 'sum'), mean=('margin', 'mean'), total_robust=('margin_robust', 'sum'), total_norm=('margin_norm', 'sum'),
       total_robust_norm=('margin_robust_norm', 'sum'), streams=('stream', lambda s: ', '.join(sorted(set(s))))).reset_index())
A.to_csv(f'{R}/dominance_integral.csv', index=False)
for col in ['total', 'total_norm', 'total_robust', 'total_robust_norm']:
    print(f'\n=== by {col}'); print(A.sort_values(col, ascending=False).head(15)[['leader', 'sport', 'streams', 'years', 'first', 'last', 'total', 'mean', 'total_norm', 'total_robust', 'total_robust_norm']].round(2).to_string(index=False))
print('\nTypical margin per sport:'); print(L.groupby('fam').agg(seasons=('season', 'size'), medN=('N', 'median'), typ=('margin', 'median'), typ_r=('margin_robust', 'median')).round(2).to_string())
