"""Shared scoring: every sport produces one row per (athlete, season, metric) with the value and the
qualified peer pool for that season. score_pool() turns that into dominance scores."""
import numpy as np, pandas as pd
from scipy.stats import norm

def expected_max_z(n):
    """Expected maximum of n iid standard normals (Blom approximation)."""
    n = np.asarray(n, float)
    return norm.ppf((n - 0.375) / (n + 0.25))

def score_pool(df, value_col, group_cols, higher_is_better=True, transform=None):
    """df: qualified rows only. Adds z, robust z, pool size, ratio-to-next, pool-adjusted z.
    transform: None | 'log' | 'logit' applied before the (headline) z-score."""
    d = df.copy()
    v = d[value_col].astype(float)
    if not higher_is_better:
        v = -v
    if transform == 'log':
        t = np.log(v.clip(lower=0) + 1)
    elif transform == 'boxcox':
        # One Box-Cox power per metric, chosen so the *bulk* of each season's pool is symmetric:
        # minimise the average Bowley (quartile) skewness within seasons. Quartiles ignore the
        # extreme tail, so the outliers we are trying to measure don't pick their own transform.
        from scipy.special import boxcox as bc
        shift = (1.0 - v.min()) if (v <= 0).any() else 0.0
        x = v + shift
        keys = d[group_cols].astype(str).agg('|'.join, axis=1) if isinstance(group_cols, list) else d[group_cols]
        def bowley(lam):
            tt = pd.Series(bc(x.values, lam), index=x.index)
            q = tt.groupby(keys).quantile([.25, .5, .75]).unstack()
            b = (q[.75] + q[.25] - 2 * q[.5]) / (q[.75] - q[.25])
            return abs(b.replace([np.inf, -np.inf], np.nan).mean())
        grid = np.round(np.arange(-1, 1.01, 0.05), 2)  # bounded: no harsher than log-reciprocal
        lam = min(grid, key=bowley)
        t = pd.Series(bc(x.values, lam), index=x.index)
        print(f'  box-cox lambda for {value_col}: {lam:.2f}')
    elif transform == 'logit':
        p = v.clip(0.005, 0.995); t = np.log(p / (1 - p))
    else:
        t = v
    d['_t'] = t; d['_raw'] = v
    g = d.groupby(group_cols)
    d['N'] = g['_t'].transform('size')
    # Leave-one-out z: the athlete is compared with everyone else in the pool, not with a pool that
    # contains themself (with self included, z can never exceed (N-1)/sqrt(N), which caps outliers in
    # small pools such as 1930s Test cricket).
    def loo(col):
        n = g[col].transform('size'); S = g[col].transform('sum'); SS = (d[col] ** 2).groupby([d[c] for c in group_cols]).transform('sum')
        m = (S - d[col]) / (n - 1)
        var = (SS - d[col] ** 2 - (n - 1) * m ** 2) / (n - 2)
        return (d[col] - m) / np.sqrt(var)
    d['z'] = loo('_t')
    d['z_raw'] = loo('_raw')   # untransformed value, leave-one-out
    d['z_incl'] = (d['_t'] - g['_t'].transform('mean')) / g['_t'].transform('std')  # classic z, self included
    med = g['_t'].transform('median')
    mad = g['_t'].transform(lambda s: np.median(np.abs(s - np.median(s)))) * 1.4826
    d['z_robust'] = (d['_t'] - med) / mad
    d['pctile'] = g['_t'].rank(pct=True)
    # ratio to the next-best in the pool (on the untransformed, sign-corrected value)
    def ratio_next(s):
        s2 = s.sort_values(ascending=False)
        out = pd.Series(np.nan, index=s.index)
        if len(s2) >= 2:
            top, second = s2.iloc[0], s2.iloc[1]
            if higher_is_better and second > 0:
                out[s2.index[0]] = top / second
            elif not higher_is_better and top != 0:
                out[s2.index[0]] = second / top  # both negative: |2nd| / |top|
        return out
    d['ratio_next'] = g['_raw'].transform(ratio_next)
    # Pool-size adjustment (uses N-1 = the other athletes, matching the leave-one-out z): chance that the best of N-1 draws from a normal would reach this z;
    # converted back to an equivalent single-draw z. z_adj = how surprising the season is
    # given that someone in a pool of N was always going to lead.
    p1 = pd.Series(norm.sf(d['z']), index=d.index)
    p_best = -np.expm1((d['N'] - 1) * np.log1p(-p1.clip(upper=1 - 1e-15)))
    d['p_pool'] = p_best
    d['z_adj'] = norm.isf(p_best.clip(lower=1e-300))
    d['z_minus_emax'] = d['z'] - expected_max_z(d['N'] - 1)
    d['season_rank'] = g['_t'].rank(ascending=False, method='min')
    d['t'] = d['_t'] if higher_is_better else d['_t']  # transformed, sign-corrected (higher = better)
    return d.drop(columns=['_t', '_raw'])

COLS = ['sport', 'metric', 'athlete', 'athlete_id', 'season', 'league', 'value', 'N', 'z', 'z_raw',
        'z_robust', 'z_incl', 'pctile', 'ratio_next', 'z_adj', 'z_minus_emax', 'p_pool', 'season_rank', 't']

def finish(d, sport, metric, name_col, id_col, season_col, league_col, value_col):
    out = pd.DataFrame({'sport': sport, 'metric': metric, 'athlete': d[name_col], 'athlete_id': d[id_col],
                        'season': d[season_col], 'league': d[league_col], 'value': d[value_col]})
    for c in COLS[7:]:
        out[c] = d[c]
    return out
