import pyreadr, pandas as pd, numpy as np, sys
sys.path.insert(0, '/workspace/athlete-rank/code'); from common import *
R = lambda f: list(pyreadr.read_r(f'/workspace/athlete-rank/raw/{f}.RData').values())[0]
B, P, T, PE = R('Batting'), R('Pitching'), R('Teams'), R('People')
for d in (B, P, T):
    for col in d.columns:
        if col not in ('playerID','teamID','lgID','franchID','divID','name','park','teamIDBR','teamIDlahman45','teamIDretro','DivWin','WCWin','LgWin','WSWin'):
            try: d[col] = d[col].astype(float)
            except Exception: pass
    d['lgID'] = d['lgID'].astype(str); d['teamID'] = d['teamID'].astype(str)
LG = ['AL', 'NL']; Y0 = 1901
T = T[T.lgID.isin(LG) & (T.yearID >= Y0)].copy()
names = PE.set_index('playerID').apply(lambda r: f"{r.nameFirst} {r.nameLast}", axis=1)
# league context
T['PA'] = T.AB + T.BB + T.HBP.fillna(0) + T.SF.fillna(0)
lg = T.groupby(['yearID', 'lgID']).agg(H=('H', 'sum'), BB=('BB', 'sum'), HBP=('HBP', 'sum'), AB=('AB', 'sum'), SF=('SF', 'sum'),
     X2B=('X2B', 'sum'), X3B=('X3B', 'sum'), HR=('HR', 'sum'), ER=('ER', 'sum'), IPouts=('IPouts', 'sum'), G=('G', 'max')).reset_index()
lg['lgOBP'] = (lg.H + lg.BB + lg.HBP.fillna(0)) / (lg.AB + lg.BB + lg.HBP.fillna(0) + lg.SF.fillna(0))
lg['lgSLG'] = (lg.H + lg.X2B + 2 * lg.X3B + 3 * lg.HR) / lg.AB
lg['lgERA'] = 27 * lg.ER / lg.IPouts
pf = T[['yearID', 'teamID', 'BPF', 'PPF']]
# ---- batting
b = B[B.lgID.isin(LG) & (B.yearID >= Y0)].merge(pf, on=['yearID', 'teamID'], how='left')
for c in ['HBP', 'SF', 'SH', 'IBB']: b[c] = b[c].fillna(0)
b['PA'] = b.AB + b.BB + b.HBP + b.SF + b.SH
b['BPFw'] = b.BPF * b.PA
a = b.groupby(['playerID', 'yearID', 'lgID']).agg(dict(PA='sum', AB='sum', H='sum', X2B='sum', X3B='sum', HR='sum', BB='sum', HBP='sum', SF='sum', BPFw='sum')).reset_index()
a = a.merge(lg[['yearID', 'lgID', 'lgOBP', 'lgSLG', 'G']], on=['yearID', 'lgID'])
a['OBP'] = (a.H + a.BB + a.HBP) / (a.AB + a.BB + a.HBP + a.SF)
a['SLG'] = (a.H + a.X2B + 2 * a.X3B + 3 * a.HR) / a.AB
a['BPF'] = a.BPFw / a.PA
a['OPSplus'] = 100 * (a.OBP / a.lgOBP + a.SLG / a.lgSLG - 1) / (a.BPF / 100)
q = a[a.PA >= 3.1 * a.G].copy()
q['name'] = q.playerID.map(names)
out = []
s = score_pool(q, 'OPSplus', ['yearID', 'lgID'], transform='boxcox'); out.append(finish(s, 'Baseball', 'OPS+ (park-adj, batting)', 'name', 'playerID', 'yearID', 'lgID', 'OPSplus'))
s = score_pool(q, 'HR', ['yearID', 'lgID'], transform='boxcox'); out.append(finish(s, 'Baseball', 'Home runs', 'name', 'playerID', 'yearID', 'lgID', 'HR'))
# ---- pitching
p = P[P.lgID.isin(LG) & (P.yearID >= Y0)].merge(pf, on=['yearID', 'teamID'], how='left')
p['PPFw'] = p.PPF * p.IPouts
c = p.groupby(['playerID', 'yearID', 'lgID']).agg(dict(IPouts='sum', ER='sum', SO='sum', BFP='sum', PPFw='sum')).reset_index()
c = c.merge(lg[['yearID', 'lgID', 'lgERA', 'G']], on=['yearID', 'lgID'])
c['ERA'] = 27 * c.ER / c.IPouts
c['PPF'] = c.PPFw / c.IPouts
c['ERAplus'] = 100 * c.lgERA / c.ERA * (c.PPF / 100)
qp = c[(c.IPouts >= 3 * c.G) & (c.ER > 0)].copy()
qp['name'] = qp.playerID.map(names)
# Score pitchers on the runs scale (park-adjusted ERA / league ERA, lower is better), not on ERA+.
# ERA+ is a reciprocal (lgERA/ERA): it explodes as ERA -> 0, which stretched the right tail and inflated
# pitcher z-scores (leader mean pool-adjusted z 0.85 on ERA+ vs 0.17 on the runs scale). Value shown = ERA+.
qp['era_ratio'] = 100 / qp.ERAplus
s = score_pool(qp, 'era_ratio', ['yearID', 'lgID'], higher_is_better=False); out.append(finish(s, 'Baseball', 'Run prevention: ERA vs league (park-adj; shown as ERA+)', 'name', 'playerID', 'yearID', 'lgID', 'ERAplus'))
qp['K_rate'] = qp.SO / qp.BFP
qk = qp[qp.BFP > 0]
s = score_pool(qk, 'K_rate', ['yearID', 'lgID'], transform='boxcox'); out.append(finish(s, 'Baseball', 'Strikeout rate (K/BF)', 'name', 'playerID', 'yearID', 'lgID', 'K_rate'))
o = pd.concat(out); o.to_csv('/workspace/athlete-rank/results/seasons/mlb.csv', index=False)
for m, g in o.groupby('metric'):
    print(m); print(g.sort_values('z_adj', ascending=False).head(8)[['athlete', 'season', 'league', 'value', 'N', 'z', 'z_raw', 'z_robust', 'ratio_next', 'z_adj']].round(2).to_string(index=False))
