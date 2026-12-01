"""Pipeline step 7: figures (English and Indonesian label sets) and a numbers file for the manuscript (n = 216 main sample).
Outputs: figures/fig{1..4}_{en,id}.png, manuscript_numbers.json
"""
import json, os, numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import mannwhitneyu
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
os.makedirs('figures', exist_ok=True)
A = pd.read_pickle('events.pkl'); S = pd.read_pickle('students_final.pkl')
A['nim'] = A.nim.astype(str); N = len(S)
BL = ['00-06', '07-08', '09-12', '13-16', '17-20', '21-23']
PAL = {'00-06': '#1b1b1b', '07-08': '#E69F00', '09-12': '#56B4E9', '13-16': '#009E73', '17-20': '#F0E442', '21-23': '#0072B2'}
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10})
LANG = {
 'en': dict(cat={'Materi': 'Materials', 'Video': 'Video conference', 'Tugas': 'Assignment'},
            hour_xlabel='Share of analysed events (%)', hour_unit=' WITA',
            sess_x='Session', sess_y=f'Events per enrolled student (n = {N})',
            prof_names={0: 'Broad, low-volume', 1: 'High-volume, regular', 2: 'Narrow, assignment-focused'},
            prof_x='Total analysed events per student (log scale)', prof_y='Session regularity (share of class sessions with activity)',
            t_x='Weekend share of events', t_y='Mid Exam score', r_x='Weekly regularity (Rw)', d_x='Active calendar days', d_y='Assignment grade',
            c_y='Mid Exam score'),
 'id': dict(cat={'Materi': 'Materi', 'Video': 'Video conference', 'Tugas': 'Tugas'},
            hour_xlabel='Proporsi kejadian yang dianalisis (%)', hour_unit=' WITA',
            sess_x='Sesi', sess_y=f'Kejadian per mahasiswa terdaftar (n = {N})',
            prof_names={0: 'Luas, volume rendah', 1: 'Volume tinggi, teratur', 2: 'Sempit, berfokus tugas'},
            prof_x='Total kejadian per mahasiswa (skala log)', prof_y='Keteraturan sesi (proporsi sesi kelas dengan aktivitas)',
            t_x='Proporsi kejadian akhir pekan', t_y='Nilai Mid Exam', r_x='Keteraturan mingguan (Rw)', d_x='Hari aktif kalender', d_y='Nilai tugas',
            c_y='Nilai Mid Exam'),
}
# Figure 1: hour distribution (labels identical in both languages except axis label)
ct = pd.crosstab(A.cls, A.blk)[BL]; allc = A.blk.value_counts()[BL]
rows = pd.concat([ct, allc.to_frame('All').T]); pct = rows.div(rows.sum(axis=1), axis=0) * 100
for lg, L_ in LANG.items():
    fig, ax = plt.subplots(figsize=(8, 4.2)); left = np.zeros(len(pct))
    for b in BL:
        ax.barh(pct.index, pct[b], left=left, color=PAL[b], label=f'{b}', edgecolor='white')
        for i, v in enumerate(pct[b]):
            if v >= 5: ax.text(left[i] + v / 2, i, f'{v:.0f}', ha='center', va='center', fontsize=8, color='white' if b in ('00-06', '13-16') else 'black')
        left += pct[b].values
    ax.invert_yaxis(); ax.set_xlabel(L_['hour_xlabel']); ax.set_xlim(0, 100)
    ax.legend(ncol=6, fontsize=7.5, loc='upper center', bbox_to_anchor=(0.5, -0.18), frameon=False)
    plt.tight_layout(); plt.savefig(f'figures/fig1_hour_distribution_{lg}.png', dpi=200); plt.close()

# Figure 2: events per enrolled student per session by category
asg_sessions = sorted(A[A.cat == 'Tugas'].Sesi.unique())
g = A.groupby(['Sesi', 'cat']).size().unstack(fill_value=0).reindex(range(1, 13), fill_value=0) / N
cols = {'Materi': '#56B4E9', 'Video': '#E69F00', 'Tugas': '#009E73'}
for lg, L_ in LANG.items():
    fig, ax = plt.subplots(figsize=(8, 4.2)); bottom = np.zeros(12)
    for c in ['Materi', 'Video', 'Tugas']:
        ax.bar(g.index, g[c], bottom=bottom, color=cols[c], label=L_['cat'][c], width=0.7); bottom += g[c].values
    for s in asg_sessions: ax.axvspan(s - 0.5, s + 0.5, color='grey', alpha=0.12, lw=0)
    ax.set_xticks(range(1, 13)); ax.set_xlabel(L_['sess_x']); ax.set_ylabel(L_['sess_y'])
    ax.legend(frameon=False, fontsize=8, ncol=3, loc='upper left')
    plt.tight_layout(); plt.savefig(f'figures/fig2_session_activity_{lg}.png', dpi=200); plt.close()

# Profiles (k = 3), identical fit to 02_analyses.py
Z = StandardScaler().fit_transform(np.column_stack([np.log1p(S.events), S.regularity, S.breadth]))
km = KMeans(n_clusters=3, n_init=50, random_state=42).fit(Z)
S['profile'] = km.labels_
colors = ['#D55E00', '#0072B2', '#009E73']
for lg, L_ in LANG.items():
    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    for k in range(3):
        m = S.profile == k
        ax.scatter(S.events[m], S.regularity[m] + np.random.default_rng(k).uniform(-0.012, 0.012, m.sum()), s=18, alpha=0.75, color=colors[k], label=L_['prof_names'][k])
    ax.set_xscale('log'); ax.set_xlabel(L_['prof_x']); ax.set_ylabel(L_['prof_y'])
    ax.legend(frameon=False, fontsize=7.5, loc='lower right')
    plt.tight_layout(); plt.savefig(f'figures/fig3_profiles_{lg}.png', dpi=200); plt.close()

# Figure 4: timing indicators vs Mid Exam (2 panels) and active days vs assignment grade
for lg, L_ in LANG.items():
    fig, axes = plt.subplots(1, 3, figsize=(9.5, 3.4))
    pairs = [('wkend', 'UTS', L_['t_x'], L_['t_y']), ('Rw', 'UTS', L_['r_x'], L_['c_y']), ('days', 'B', L_['d_x'], L_['d_y'])]
    for ax, (x, y, xl, yl) in zip(axes, pairs):
        d = S[[x, y]].dropna()
        ax.scatter(d[x], d[y], s=12, alpha=0.6, color='#555555'); ax.set_ylim(d[y].min() - 1, d[y].max() + 1)
        ax.set_xlabel(xl, fontsize=8); ax.set_ylabel(yl, fontsize=8); ax.tick_params(labelsize=7)
    plt.tight_layout(); plt.savefig(f'figures/fig4_timing_vs_exams_{lg}.png', dpi=200); plt.close()

# numbers for the manuscript
num = {'n': N, 'events': int(len(A)), 'class_sizes': S.cls.value_counts().sort_index().to_dict()}
num['hour_all'] = {b: round(float(allc[b] / allc.sum() * 100), 1) for b in BL}
cell_asg = set(map(tuple, A[A.cat == 'Tugas'][['cls', 'Sesi']].drop_duplicates().values))
cell_all = set(map(tuple, A[['cls', 'Sesi']].drop_duplicates().values))
def cell_vals(cells, cat):
    v = []
    for c, s in cells:
        sub = A[(A.cls == c) & (A.Sesi == s)]
        if cat != 'Total': sub = sub[sub.cat == cat]
        v.append(sub.groupby('nim').size().reindex(S.index[S.cls == c], fill_value=0).mean())
    return np.array(v)
num['cell_mw'] = {n_: float(mannwhitneyu(cell_vals(cell_asg, c_), cell_vals(cell_all - cell_asg, c_)).pvalue) for n_, c_ in [('Materials', 'Materi'), ('Video', 'Video'), ('Total', 'Total')]}
num['profile_sizes'] = S.profile.value_counts().sort_index().to_dict()
json.dump(num, open('manuscript_numbers.json', 'w'), indent=1, default=float)
print('figures written:', sorted(os.listdir('figures')))
print('profile sizes', num['profile_sizes'], 'cell_mw', num['cell_mw'])
