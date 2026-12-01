"""Pipeline step 8: grade descriptives per class and per profile; Spearman correlations controlling for class
(rank-based partial correlation: ranks residualised on class dummies), BH correction over the full family (11 x 3 = 33 tests).
Requires 07 (students_final.pkl is written by 02). Writes grades_partial.json.
"""
import json, numpy as np, pandas as pd
from scipy.stats import spearmanr, kruskal
S = pd.read_pickle('students_final.pkl')
def bh(p):
    p = np.asarray(p, float); n = len(p); o = np.argsort(p); r = np.empty(n); r[o] = np.arange(1, n + 1)
    q = p * n / r; qs = np.minimum.accumulate(np.sort(q)[::-1])[::-1]; out = np.empty(n); out[o] = np.minimum(qs, 1); return out
D = pd.get_dummies(S.cls, drop_first=True).astype(float)
def partial(x, y, mask):
    d = S.loc[mask]; Dm = D.loc[mask].values
    rx = pd.Series(x.loc[mask]).rank().values; ry = pd.Series(y.loc[mask]).rank().values
    Xd = np.column_stack([np.ones(len(d)), Dm])
    ex = rx - Xd @ np.linalg.lstsq(Xd, rx, rcond=None)[0]; ey = ry - Xd @ np.linalg.lstsq(Xd, ry, rcond=None)[0]
    r = np.corrcoef(ex, ey)[0, 1]; df = len(d) - Xd.shape[1] - 2
    from scipy.stats import t as tdist
    p = 2 * tdist.sf(abs(r * np.sqrt(df / (1 - r ** 2))), df)
    return float(r), float(p), int(len(d))
vars_ = ['events', 'regularity', 'breadth', 'assign_share', 'ESS', 'night', 'late', 'wkend', 'days', 'Rw', 'R']
outs = [('UTS', 'Mid Exam'), ('UAS', 'Final Exam'), ('B', 'Assignment grade')]
rows = []; ps = []
for v in vars_:
    rec = {'var': v}
    for o, _ in outs:
        mask = S[v].notna() & S[o].notna()
        r, p, n = partial(S[v], S[o], mask); rec[o] = {'rho_partial': round(r, 3), 'p': round(p, 4), 'n': n}; ps.append(p)
    rows.append(rec)
q = bh(ps); k = 0
for rec in rows:
    for o, _ in outs: rec[o]['q_bh33'] = round(float(q[k]), 3); k += 1
desc = {}
for c in ['UTS', 'UAS', 'B', 'ESS']:
    desc[c] = {'n': int(S[c].notna().sum()), 'mean': round(S[c].mean(), 2), 'sd': round(S[c].std(), 2), 'median': round(S[c].median(), 2)}
desc['by_class'] = {c: {o: {'n': int(g[o].notna().sum()), 'mean': round(g[o].mean(), 2), 'sd': round(g[o].std(), 2)} for o in ['UTS', 'UAS', 'B']} for c, g in S.groupby('cls')}
desc['by_profile'] = {int(k_): {o: {'n': int(g[o].notna().sum()), 'median': round(g[o].median(), 2)} for o in ['UTS', 'UAS', 'B']} for k_, g in S.groupby('cluster')} if 'cluster' in S else None
out = {'partial_rows': rows, 'descriptives': desc}
print(json.dumps(out, indent=1, default=float))
json.dump(out, open('grades_partial.json', 'w'), indent=1, default=float)
