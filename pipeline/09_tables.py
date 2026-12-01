"""Pipeline step 9: table values for the manuscript (session table with category counts and deadline flag,
class table, profile table). Writes tables.json."""
import json, pandas as pd, numpy as np
A = pd.read_pickle('events.pkl'); A['nim'] = A.nim.astype(str)
S = pd.read_pickle('students_final.pkl'); N = len(S)
asg_cells = set(map(tuple, A[A.cat == 'Tugas'][['cls', 'Sesi']].drop_duplicates().values))
asg_sess = sorted({s for _, s in asg_cells})
rows = []
for s in range(1, 13):
    sub = A[A.Sesi == s]
    cnt = sub.cat.value_counts()
    rows.append({'session': s, 'events': int(len(sub)), 'students_active': int(sub.nim.nunique()),
                 'materi': int(cnt.get('Materi', 0)), 'video': int(cnt.get('Video', 0)), 'tugas': int(cnt.get('Tugas', 0)),
                 'deadline_in_classes': sorted({c for c, ss in asg_cells if ss == s}),
                 'per_student': round(len(sub) / N, 2)})
cls = []
for c, g in S.groupby('cls'):
    cls.append({'cls': c, 'N': int(len(g)), 'events': int(A[A.cls == c].shape[0]),
                'mean_total': round(g.events.mean(), 1), 'median_total': float(g.events.median()),
                'regularity': round(g.regularity.mean(), 3), 'breadth': round(g.breadth.mean(), 3),
                'assign_share': round(g.assign_share.mean(), 3)})
prof = []
for k, g in S.groupby('cluster'):
    prof.append({'cluster': int(k), 'n': int(len(g)), 'median_total': float(g.events.median()),
                 'regularity': round(g.regularity.mean(), 3), 'breadth': round(g.breadth.mean(), 3),
                 'assign_share': round(g.assign_share.mean(), 3)})
out = {'sessions': rows, 'classes': cls, 'profiles': prof,
       'overall': {'events': int(len(A)), 'mean_total': round(S.events.mean(), 1), 'median_total': float(S.events.median()),
                   'materi_pct': round((A.cat == 'Materi').mean() * 100, 1), 'video_pct': round((A.cat == 'Video').mean() * 100, 1),
                   'tugas_pct': round((A.cat == 'Tugas').mean() * 100, 1)}}
json.dump(out, open('tables.json', 'w'), indent=1, default=float)
print(json.dumps(out, indent=1, default=float))
