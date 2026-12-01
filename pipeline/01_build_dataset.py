"""Pipeline step 1: raw Edlink log -> analytic dataset (n = 216).
Inputs : LOG_TIME_STAMPS.xlsx (raw log), grade table features_B.pkl (earlier grade pipeline; column pid = pseudonym)
Outputs: events{SUF}.pkl (analysed events), students{SUF}.pkl (one row per analysed student). No raw identifiers are written.

Pseudonymisation: pid = HMAC-SHA256(secret key, "class|NIM")[:16]. The key is stored OUTSIDE this folder
(/home/claude/work/secret/pseudo_key.bin) and must never be copied into the repository or outputs.
Exclusions (in order; codes are pseudonymous, see excluded_pseudonyms.txt):
  E1  no assignment file (not in the grade table)                              219 -> 218
  E2  two records excluded as incomplete or not representative (rule in Methods):
        E2a no UTS, UAS or assignment grade; E2b 13 events, UTS and UAS missing  218 -> 216
      Not applied in the sensitivity run (SUF = '_sens').
  E3  'Komentar' events (2, class 24H): not analysed
  E4  sessions > 12, or events on/after 29 Nov 2026 (cutoff: up to 28 Nov): none removed
Usage: python3 01_build_dataset.py [_sens]
"""
import sys, hmac, hashlib, pandas as pd, numpy as np
SUF = sys.argv[1] if len(sys.argv) > 1 else ''
KEY = open('/home/claude/work/secret/pseudo_key.bin', 'rb').read()   # outside the repository
def pid(cls, nim): return hmac.new(KEY, f'{cls}|{nim}'.encode(), hashlib.sha256).hexdigest()[:16]
RAW = '/mnt/user-data/uploads/e9b4e884-LOG_TIME_STAMPS.xlsx'
GRADES = '/home/claude/work/lap/features_B.pkl'
CUTOFF = pd.Timestamp('2026-11-29')
EXCL_NO_FILE = {'49658de3433b06f6'}                                   # E1
EXCL_E2 = {'f285df563f88307f', '6e93885625a1dd40'} if SUF == '' else set()   # E2a, E2b
KEEP = ['cls', 'Sesi', 'Kategori Aktivitas', 'Jenis Aksi', 'Tanggal', 'Timestamp Lengkap', 'nim', 'dt']

frames = []
for s in ['Log_24D', 'Log_24E', 'Log_24F', 'Log_24G', 'Log_24H']:
    d = pd.read_excel(RAW, s, header=3)
    d['cls'] = s.replace('Log_', '')
    d['nim'] = [pid(c, str(n)) for c, n in zip(d['cls'], d['NIM'])]
    frames.append(d[['cls', 'Sesi', 'Kategori Aktivitas', 'Jenis Aksi', 'Tanggal', 'Timestamp Lengkap', 'nim']])
L = pd.concat(frames, ignore_index=True)     # raw NIM and student names are dropped here
L['dt'] = pd.to_datetime(L['Timestamp Lengkap'])
n_raw = L.nim.nunique(); ev_raw = len(L)
comment = (L['Kategori Aktivitas'] == 'Komentar') | (L['Jenis Aksi'] == 'Komentar')
A = L[~L.nim.isin(EXCL_NO_FILE | EXCL_E2) & ~comment & (L.Sesi <= 12) & (L.dt < CUTOFF)].copy()
A['hour'] = A.dt.dt.hour
A['blk'] = pd.cut(A.hour, [-1, 6, 8, 12, 16, 20, 23], labels=['00-06', '07-08', '09-12', '13-16', '17-20', '21-23']).astype(str)
A['wkend'] = A.dt.dt.dayofweek >= 5
A['cat'] = A['Kategori Aktivitas'].map({'Materi': 'Materi', 'Tugas': 'Tugas', 'Video Conference': 'Video'})

g = pd.read_pickle(GRADES)
g['pid'] = g.pid.astype(str)
S = A.groupby('nim').agg(cls=('cls', 'first'), events=('dt', 'size'), days=('dt', lambda x: x.dt.normalize().nunique()))
S = S.join(A.groupby(['nim', 'Sesi']).size().unstack(fill_value=0).reindex(columns=range(1, 13), fill_value=0).add_prefix('S'))
S = S.join(A.groupby(['nim', 'cat']).size().unstack(fill_value=0).reindex(columns=['Materi', 'Tugas', 'Video'], fill_value=0))
S = S.join(g.set_index('pid')[['ESS', 'B', 'UTS', 'UAS', 'grade']], how='left')
win = {c: sorted(gc.Sesi.unique()) for c, gc in A.groupby('cls')}
def reg(row):
    w = win[row.cls]; return sum(row[f'S{s}'] > 0 for s in w) / len(w)
S['regularity'] = S.apply(reg, axis=1)
S['breadth'] = (S[['Materi', 'Tugas', 'Video']] > 0).sum(axis=1) / 3
S['assign_share'] = S.Tugas / S.events
S['ln_total'] = np.log1p(S.events)
S = S.sort_index()   # fixed row order: k-means and the bootstrap depend on row position
A = A[['cls', 'Sesi', 'cat', 'hour', 'blk', 'wkend', 'dt', 'nim']]
A.to_pickle(f'events{SUF}.pkl'); S.to_pickle(f'students{SUF}.pkl')
print(f'raw: {n_raw} students, {ev_raw} events')
print(f'analysed: {S.shape[0]} students, {len(A)} events')
print('class counts', S.cls.value_counts().sort_index().to_dict())
print('complete grades (B,UTS,UAS,ESS):', S[['B', 'UTS', 'UAS', 'ESS']].dropna().shape[0])
