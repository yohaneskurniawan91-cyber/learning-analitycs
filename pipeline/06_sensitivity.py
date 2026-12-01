"""Pipeline step 6: sensitivity of the main results to the two exclusions (n = 216 main vs n = 218 sensitivity).
Requires: 01_build_dataset.py (main and '_sens'), 05_timing_indicators.py (main and '_sens').
Reports, for both samples: class sizes; session comparison (paired Wilcoxon, student-level, as in 03);
the cell-level Mann-Whitney used in 02 (disclosed); k = 3 clustering; ARI between the two solutions on the 216 common students.
"""
import numpy as np, pandas as pd, json
from scipy.stats import wilcoxon, mannwhitneyu
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import adjusted_rand_score, silhouette_score

def session_tests(A, S):
    asg = set(map(tuple, A[A.cat == 'Tugas'][['cls', 'Sesi']].drop_duplicates().values))
    allc = set(map(tuple, A[['cls', 'Sesi']].drop_duplicates().values))
    non = allc - asg
    def per_student(cells, cat):
        out = pd.Series(0.0, index=S.index)
        for c in S.cls.unique():
            cc = [s for (cl, s) in cells if cl == c]
            if not cc: continue
            sub = A[(A.cls == c) & (A.Sesi.isin(cc))]
            cnt = sub.groupby('nim').size() if cat == 'Total' else sub[sub.cat == cat].groupby('nim').size()
            out[S.index[S.cls == c]] = cnt.reindex(S.index[S.cls == c], fill_value=0).values / len(cc)
        return out
    res = {}
    for name, cat in [('Materials', 'Materi'), ('Video', 'Video'), ('Total', 'Total')]:
        a = per_student(asg, cat); n = per_student(non, cat)
        res[name] = {'assign_mean': round(a.mean(), 2), 'non_mean': round(n.mean(), 2), 'p_wilcoxon_paired': float(wilcoxon(a, n).pvalue)}
    # cell-level test used in the earlier draft (02_analyses.py): units = class-session cells, unpaired
    def cell_vals(cells, cat):
        v = []
        for c, s in cells:
            sub = A[(A.cls == c) & (A.Sesi == s)]
            if cat != 'Total': sub = sub[sub.cat == cat]
            v.append(sub.groupby('nim').size().reindex(S.index[S.cls == c], fill_value=0).mean())
        return np.array(v)
    non_cells = non
    for name, cat in [('Materials', 'Materi'), ('Video', 'Video')]:
        res[name]['p_cell_mannwhitney'] = float(mannwhitneyu(cell_vals(asg, cat), cell_vals(non_cells, cat)).pvalue)
    res['n_units'] = {'assign': len(asg), 'non_assign': len(non)}
    return res

def clusters(S, T):
    X = pd.concat([np.log1p(S.events), T.Rw, T.reindex(S.index).Rw.rename('x')], axis=1)  # placeholder not used
    return None

out = {}
labels = {}
for suf, tag in [('', 'main_216'), ('_sens', 'sens_218')]:
    A = pd.read_pickle(f'events{suf}.pkl'); S = pd.read_pickle(f'students{suf}.pkl')
    T = pd.read_pickle(f'timing_indicators{suf}.pkl').reindex(S.index)
    S = S.copy(); S['regularity'] = S.regularity
    S['breadth'] = (S[['Materi', 'Tugas', 'Video']] > 0).sum(axis=1) / 3
    S['ln_total'] = np.log1p(S.events)
    Z = StandardScaler().fit_transform(S[['ln_total', 'regularity', 'breadth']].values)
    km = KMeans(n_clusters=3, n_init=50, random_state=42).fit(Z)
    labels[tag] = pd.Series(km.labels_, index=S.index)
    out[tag] = {'n': len(S), 'class_sizes': S.cls.value_counts().sort_index().to_dict(),
                'session': session_tests(A, S), 'k3_sizes': np.bincount(km.labels_).tolist(),
                'k3_silhouette': round(silhouette_score(Z, km.labels_), 3)}
common = labels['main_216'].index.intersection(labels['sens_218'].index)
out['ari_common_216'] = round(adjusted_rand_score(labels['main_216'][common], labels['sens_218'][common]), 3)
out['n_common'] = len(common)
print(json.dumps(out, indent=1, default=float))
json.dump(out, open('sensitivity.json', 'w'), indent=1, default=float)

# grade associations on both samples (crude Spearman; partial with class ranks is in 08 for the main sample)
from scipy.stats import spearmanr
corr_sens = {}
for suf, tag in [('', 'main_216'), ('_sens', 'sens_218')]:
    S = pd.read_pickle(f'students{suf}.pkl')
    T = pd.read_pickle(f'timing_indicators{suf}.pkl').reindex(S.index)
    S = S.join(T[['night', 'late', 'wkend', 'Rw', 'R']])
    res = {}
    for v in ['events', 'days', 'Rw', 'wkend', 'ESS']:
        for o in ['UTS', 'UAS', 'B']:
            d = S[[v, o]].dropna()
            r, p = spearmanr(d[v], d[o])
            res[f'{v}|{o}'] = (round(float(r), 3), round(float(p), 4), len(d))
    corr_sens[tag] = res
out2 = {'crude_spearman': corr_sens}
json.dump(out2, open('sensitivity_corr.json', 'w'), indent=1, default=float)
for tag in corr_sens:
    print(tag, {k: v for k, v in corr_sens[tag].items() if k.split('|')[1] in ('B',) or k.split('|')[0] in ('wkend', 'days')})
