import pandas as pd, numpy as np, glob, sys
TOUR = sys.argv[1] if len(sys.argv) > 1 else 'atp'
SPORT = 'Tennis (men)' if TOUR == 'atp' else 'Tennis (women)'
sys.path.insert(0, '/workspace/athlete-rank/code'); from common import *
fs = sorted(glob.glob(f'/workspace/athlete-rank/raw/{TOUR}/{TOUR}_matches_[12]*.csv'))
m = pd.concat([pd.read_csv(f, usecols=['tourney_id', 'tourney_date', 'tourney_level', 'match_num', 'winner_id', 'winner_name', 'loser_id', 'loser_name', 'score'], low_memory=False) for f in fs])
m = m[~m.score.astype(str).str.contains('W/O|DEF|Walkover', case=False, na=False)]
m['year'] = m.tourney_date // 10000
m = m.sort_values(['tourney_date', 'tourney_id', 'match_num'])
print(m.year.min(), m.year.max(), len(m), m.tourney_level.value_counts().to_dict())
names = pd.concat([m[['winner_id', 'winner_name']].set_axis(['id', 'name'], axis=1), m[['loser_id', 'loser_name']].set_axis(['id', 'name'], axis=1)]).drop_duplicates('id').set_index('id').name
# --- season win %
w = m.groupby(['year', 'winner_id']).size().rename('W'); l = m.groupby(['year', 'loser_id']).size().rename('L')
w.index.names = l.index.names = ['year', 'id']
s = pd.concat([w, l], axis=1).fillna(0).reset_index(); s['n'] = s.W + s.L; s['winpct'] = s.W / s.n
q = s[(s.n >= 30) & (s.year >= 1970)].copy(); q['name'] = q.id.map(names); q['lg'] = TOUR.upper()
out = []
r = score_pool(q, 'winpct', ['year'], transform='logit'); out.append(finish(r, SPORT, 'Season match win %', 'name', 'id', 'year', 'lg', 'winpct'))
# --- Elo (FiveThirtyEight-style K = 250/(matches+5)^0.4), year-end rating
elo, cnt = {}, {}
ye = []
cur = None
for row in m.itertuples(index=False):
    if cur is not None and row.year != cur:
        ye.append((cur, dict(elo)))
    cur = row.year
    a, b = row.winner_id, row.loser_id
    ra, rb = elo.get(a, 1500.0), elo.get(b, 1500.0)
    ea = 1 / (1 + 10 ** ((rb - ra) / 400))
    ka = 250 / (cnt.get(a, 0) + 5) ** 0.4; kb = 250 / (cnt.get(b, 0) + 5) ** 0.4
    elo[a] = ra + ka * (1 - ea); elo[b] = rb - kb * (1 - ea)
    cnt[a] = cnt.get(a, 0) + 1; cnt[b] = cnt.get(b, 0) + 1
ye.append((cur, dict(elo)))
er = pd.DataFrame([(y, pid, e) for y, dct in ye for pid, e in dct.items()], columns=['year', 'id', 'elo'])
er = er.merge(s[['year', 'id', 'n']], on=['year', 'id'])
qe = er[(er.n >= 20) & (er.year >= 1973)].copy(); qe['name'] = qe.id.map(names); qe['lg'] = TOUR.upper()
r = score_pool(qe, 'elo', ['year']); out.append(finish(r, SPORT, 'Year-end Elo', 'name', 'id', 'year', 'lg', 'elo'))
o = pd.concat(out); o.to_csv(f'/workspace/athlete-rank/results/seasons/tennis_{TOUR}.csv', index=False)
for mt, g in o.groupby('metric'):
    print(mt); print(g.sort_values('z_adj', ascending=False).head(10)[['athlete', 'season', 'value', 'N', 'z', 'z_raw', 'z_robust', 'ratio_next', 'z_adj']].round(3).to_string(index=False))
