"""Cricket: Test batting, innings at positions 1-6 only (statsguru batting-position filter), so the
peer pool is specialist batters rather than everyone who held a bat."""
import pandas as pd, numpy as np, glob, re, sys
sys.path.insert(0, '/workspace/athlete-rank/code'); from common import *
from scipy.stats import norm
def parse(f):
    t = [x for x in pd.read_html(f) if 'Ave' in x.columns and 'Player' in x.columns][0]
    t = t[[c for c in t.columns if not str(c).startswith('Unnamed')]].copy()
    for c in ['Inns', 'NO', 'Runs', 'Ave']: t[c] = pd.to_numeric(t[c], errors='coerce')
    return t
rows = []
for f in sorted(glob.glob('/workspace/athlete-rank/raw/cricket/top6_year_*.html')):
    y = int(re.search(r'year_(\d+)', f).group(1))
    try: t = parse(f)
    except Exception: continue
    t['year'] = y; rows.append(t)
d = pd.concat(rows).dropna(subset=['Ave'])
d = d[(d.Ave > 0) & (d.year <= 2025)]
d['lg'] = 'Test'
q = d[d.Inns >= 6].copy()
q = q[q.groupby('year').Player.transform('size') >= 10]
r = score_pool(q, 'Ave', ['year'], transform='boxcox')
o = finish(r, 'Cricket', 'Test batting average, top-6 batters (calendar year, 6+ inns)', 'Player', 'Player', 'year', 'lg', 'Ave')
o.to_csv('/workspace/athlete-rank/results/seasons/cricket.csv', index=False)
print('years', o.season.min(), o.season.max(), o.season.nunique())
print(o.sort_values('z_adj', ascending=False).head(12)[['athlete', 'season', 'value', 'N', 'z', 'z_raw', 'z_robust', 'ratio_next', 'z_adj']].round(2).to_string(index=False))
# ---- career vs contemporaries (career midpoint within +-10 years), top-6 innings only, 20+ inns
def tryparse(f):
    try: return parse(f)
    except Exception: return None
c = pd.concat([tryparse(f) for f in sorted(glob.glob('/workspace/athlete-rank/raw/cricket/top6_career_p*.html'))]).drop_duplicates(['Player', 'Span']).dropna(subset=['Ave']).reset_index(drop=True)
c.to_csv('/workspace/athlete-rank/raw/cricket/test_batting_top6_min20inns.csv', index=False)
sp = c.Span.str.split('-', expand=True).astype(int); c['mid'] = (sp[0] + sp[1]) / 2
from scipy.special import boxcox as bc
dec = (c.mid // 10) * 10
def bowley(lam):
    t = pd.Series(bc(c.Ave.values, lam), index=c.index)
    q = t.groupby(dec).quantile([.25, .5, .75]).unstack()
    return abs(((q[.75] + q[.25] - 2 * q[.5]) / (q[.75] - q[.25])).mean())
LAM = min(np.round(np.arange(-1, 1.01, 0.05), 2), key=bowley); print('career box-cox lambda', LAM)
c['T'] = bc(c.Ave.values, LAM)
res = []
for _, r0 in c.iterrows():
    x = c[((c.mid - r0.mid).abs() <= 10) & ~((c.Player == r0.Player) & (c.Span == r0.Span))].Ave   # peers, leave-one-out
    xa = c[~((c.Player == r0.Player) & (c.Span == r0.Span))].Ave   # all-time pool of top-6 batters
    lx = np.log(x)
    res.append(dict(athlete=r0.Player, span=r0.Span, ave=r0.Ave, inns=r0.Inns, N=len(x) + 1, peer_mean=x.mean(), peer_sd=x.std(),
                    z=(r0['T'] - c.loc[x.index, 'T'].mean()) / c.loc[x.index, 'T'].std(),
                    z_raw=(r0.Ave - x.mean()) / x.std(), z_log=(np.log(r0.Ave) - lx.mean()) / lx.std(),
                    z_robust=(r0.Ave - x.median()) / (1.4826 * (x - x.median()).abs().median()),
                    z_alltime=(r0.Ave - xa.mean()) / xa.std(), N_alltime=len(xa)))
cr = pd.DataFrame(res)
for k in ['z', 'z_raw', 'z_log']:
    p = 1 - (1 - norm.sf(cr[k])) ** (cr.N - 1); cr[k + '_adj'] = norm.isf(p.clip(lower=1e-300))
cr = cr.sort_values('z_adj', ascending=False); cr.to_csv('/workspace/athlete-rank/results/cricket_career.csv', index=False)
print(len(c)); print(cr.head(10).round(2).to_string(index=False))
