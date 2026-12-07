"""Track: World Athletics outdoor season top lists (one best mark per athlete), 2001-2024, via the
kaijchang/worldathletics-toplist-scraper GitHub dataset. Pool = top 100 athletes per event-year."""
import pandas as pd, numpy as np, glob, re, csv, sys
sys.path.insert(0, '/workspace/athlete-rank/code'); from common import *
EV = {'100-metres': '100m', '200-metres': '200m', '400-metres': '400m', '800-metres': '800m', '1500-metres': '1500m',
      '5000-metres': '5000m', '10000-metres': '10,000m', '3000-metres-steeplechase': 'Steeplechase'}
def secs(m):
    m = str(m).strip().rstrip('h').replace('A', '')
    parts = m.split(':')
    try: return sum(float(p) * 60 ** i for i, p in enumerate(reversed(parts)))
    except ValueError: return np.nan
rows = []
for f in sorted(glob.glob('/workspace/athlete-rank/raw/track/*__*__*.csv')):
    ev, sex, rest = f.split('/')[-1].split('__'); yr = int(rest[:4])
    with open(f, newline='', encoding='utf-8') as fh:
        r = csv.reader(fh); next(r, None)
        for row in r:
            if len(row) < 4: continue
            name = next((x for x in row[2:6] if re.search(r'[a-z]', x) and re.search(r'[A-Z]{2,}', x) and not re.search(r'\d{4}', x)), None)
            if not name: continue
            rows.append(dict(event=EV[ev], sex=sex, year=yr, rank=int(row[0]) if row[0].isdigit() else np.nan, name=name.title(), secs=secs(row[1])))
d = pd.DataFrame(rows).dropna(subset=['secs'])
d = d.sort_values('secs').drop_duplicates(['event', 'sex', 'year', 'name'])
d['r'] = d.groupby(['event', 'sex', 'year']).secs.rank(method='first')
q = d[(d.r <= 100) & (d.year <= 2023)].copy()  # 2024 lists were scraped in June 2024 (partial season)
q = q[q.groupby(['event', 'sex', 'year']).secs.transform('size') >= 50]
out = []
for (ev, sex), g in q.groupby(['event', 'sex']):
    g = g.copy(); g['lg'] = 'World'
    s = score_pool(g, 'secs', ['year'], higher_is_better=False, transform='boxcox')
    out.append(finish(s, 'Track (M)' if sex == 'men' else 'Track (W)', f'{ev} season best', 'name', 'name', 'year', 'lg', 'secs'))
o = pd.concat(out); o.to_csv('/workspace/athlete-rank/results/seasons/track.csv', index=False)
print(o.groupby('metric').season.agg(['min', 'max', 'nunique']).to_string())
print(o.sort_values('z_adj', ascending=False).head(15)[['sport', 'metric', 'athlete', 'season', 'value', 'N', 'z', 'z_raw', 'ratio_next', 'z_adj']].round(2).to_string(index=False))
