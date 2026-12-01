"""Pipeline step 5: per-student timing indicators computed from the analysed events (replaces the external T_raw.pkl).
Definitions (WITA, UTC+8):
  n        : analysed events
  days     : number of distinct calendar days with >= 1 event
  night    : share of events 00:00-06:59
  late     : share of events 21:00-23:59
  day      : share of events 07:00-16:59
  wkend    : share of events on Saturday or Sunday
  Rw       : weekly regularity = clip(1 - CV, 0, 1) of weekly event counts over weeks 0-11,
             weeks counted from Monday 7 Sep 2026 (floor of days/7); weeks with zero events included
  R        : circadian mean resultant length, theta = 2*pi*h/24 with h = hour + minute/60 + second/3600
Validation: these definitions reproduced an earlier per-student file exactly (max abs difference 0.00000 for
  days, night, late, wkend, Rw, R) before that file was retired; the check is not repeated here.
Usage: python3 05_timing_indicators.py [suffix]   (suffix '' = main sample, '_sens' = sensitivity sample)
"""
import sys, numpy as np, pandas as pd
suf = sys.argv[1] if len(sys.argv) > 1 else ''
A = pd.read_pickle(f'events{suf}.pkl'); A['nim'] = A.nim.astype(str)
S = pd.read_pickle(f'students{suf}.pkl')
g = A.groupby('nim')
out = pd.DataFrame(index=S.index)
out['n'] = g.size()
out['days'] = g.dt.apply(lambda x: x.dt.normalize().nunique())
out['night'] = g.hour.apply(lambda h: (h <= 6).mean())
out['late'] = g.hour.apply(lambda h: (h >= 21).mean())
out['day'] = g.hour.apply(lambda h: ((h >= 7) & (h <= 16)).mean())
out['wkend'] = g.dt.apply(lambda x: (x.dt.dayofweek >= 5).mean())
A['wk'] = (A.dt.dt.normalize() - pd.Timestamp('2026-09-07')).dt.days // 7
W = list(range(0, 12))
cnt = A[A.wk.isin(W)].groupby(['nim', 'wk']).size().unstack(fill_value=0).reindex(columns=W, fill_value=0)
cnt = cnt.reindex(S.index, fill_value=0)
m = cnt.mean(axis=1); cv = cnt.std(axis=1, ddof=0) / m
out['Rw'] = (1 - cv).clip(0, 1).fillna(0)
h = A.hour + A.dt.dt.minute / 60 + A.dt.dt.second / 3600
th = 2 * np.pi * h / 24
A['c'] = np.cos(th); A['s'] = np.sin(th)
gg = A.groupby('nim')
out['R'] = np.sqrt(gg.c.mean() ** 2 + gg.s.mean() ** 2).reindex(S.index)
out = out.fillna(0)
out.to_pickle(f'timing_indicators{suf}.pkl')
print(out.describe().round(3).to_string())
print('timing indicators written:', f'timing_indicators{suf}.pkl')
