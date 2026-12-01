"""Pipeline step 4: timing tables on n = 216 (hour blocks per class and per session; per-student indicators)."""
import pandas as pd, numpy as np, json
A=pd.read_pickle('events.pkl')
BL=['00-06','07-08','09-12','13-16','17-20','21-23']
ct=pd.crosstab(A.cls,A.blk)[BL]; cls_pct=(ct.div(ct.sum(axis=1),axis=0)*100).round(1)
cls_pct['events']=ct.sum(axis=1)
tot=A.blk.value_counts()[BL]; allpct=(tot/tot.sum()*100).round(1)
ses=pd.crosstab(A.Sesi,A.blk)[BL]; ses_pct=(ses.div(ses.sum(axis=1),axis=0)*100).round(1)
ses_pct['events']=ses.sum(axis=1); ses_pct['students']=A.groupby('Sesi').nim.nunique()
ses_pct['mean_hour']=A.groupby('Sesi').hour.mean().round(2)
out={'class':cls_pct.reset_index().to_dict('records'),'all':{'events':int(tot.sum()),**{b:float(allpct[b]) for b in BL}},
     'session':ses_pct.reset_index().to_dict('records')}
print(cls_pct.to_string()); print(allpct.to_dict(), int(tot.sum()))
print(ses_pct.to_string())
# session-order check (claim 4.15% must be verified)
S=A.sort_values(['nim','dt']); S['prev']=S.groupby('nim').Sesi.shift()
p=S.dropna(subset=['prev']); out['session_order']={'pairs':len(p),'decreases':int((p.Sesi<p.prev).sum())}
print(out['session_order'])
json.dump(out,open('timing.json','w'),default=float,indent=1)
