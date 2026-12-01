"""Step 10: bootstrap 95% CIs for class-controlled partial Spearman correlations (33 tests)
and bounded sensitivity analysis for missing outcomes (UTS, UAS, B).
Reads students_final.pkl. Writes ci_partial.json and missing_sensitivity.json. No identifiers used.
"""
import json, numpy as np, pandas as pd
from scipy.stats import t as tdist, mannwhitneyu
rng = np.random.default_rng(42)
S = pd.read_pickle('students_final.pkl')
VARS = ['events','regularity','breadth','assign_share','ESS','night','late','wkend','days','Rw','R']
OUTS = [('UTS','Mid Exam'),('UAS','Final Exam'),('B','Assignment grade')]
ALIAS = {'events':'Total actions','regularity':'Regularity (sessions)','breadth':'Breadth','assign_share':'Assignment share',
         'ESS':'Engagement Score','night':'Night share','late':'Late share','wkend':'Weekend share','days':'Active calendar days',
         'Rw':'Weekly regularity Rw','R':'Circadian concentration R'}

def partial_rho(df, x, y):
    D = pd.get_dummies(df.cls, drop_first=True).astype(float).values
    Xd = np.column_stack([np.ones(len(df)), D])
    rx = pd.Series(df[x].values).rank().values; ry = pd.Series(df[y].values).rank().values
    ex = rx - Xd @ np.linalg.lstsq(Xd, rx, rcond=None)[0]
    ey = ry - Xd @ np.linalg.lstsq(Xd, ry, rcond=None)[0]
    return float(np.corrcoef(ex, ey)[0, 1])

def bh(p):
    p=np.asarray(p,float); n=len(p); o=np.argsort(p); r=np.empty(n); r[o]=np.arange(1,n+1)
    q=p*n/r; qs=np.minimum.accumulate(np.sort(q)[::-1])[::-1]; out=np.empty(n); out[o]=np.minimum(qs,1); return out

def p_from_r(r, n, k):
    df=n-k-2; tt=r*np.sqrt(df/(1-r**2)); return float(2*tdist.sf(abs(tt),df))

res=[]; ps=[]
B=2000
for v in VARS:
    for o,lab in OUTS:
        d=S[['cls',v,o]].dropna().reset_index(drop=True)
        n=len(d); r0=partial_rho(d,v,o)
        # stratified bootstrap by class
        boots=[]
        idx_by_cls=[np.where(d.cls.values==c)[0] for c in d.cls.unique()]
        for _ in range(B):
            idx=np.concatenate([rng.choice(ix, size=len(ix), replace=True) for ix in idx_by_cls])
            bd=d.iloc[idx].reset_index(drop=True)
            if bd[v].nunique()<2 or bd[o].nunique()<2: continue
            boots.append(partial_rho(bd,v,o))
        lo,hi=np.percentile(boots,[2.5,97.5])
        p=p_from_r(r0,n,len(d.cls.unique())-1+1)
        ps.append(p)
        res.append({'indicator':ALIAS[v],'outcome':lab,'n':n,'rho_partial':round(r0,3),
                    'ci95':[round(float(lo),3),round(float(hi),3)],'p':round(p,4)})
q=bh(ps)
for r,qq in zip(res,q): r['q']=round(float(qq),3)
json.dump(res, open('ci_partial.json','w'), indent=1, ensure_ascii=False)

# ---- missing outcomes: observed vs missing comparison and bounded imputation
miss={}
for o,lab in OUTS:
    m=S[o].isna()
    cmp={}
    for v in ['events','days','ESS','regularity','assign_share']:
        a=S.loc[~m,v].dropna(); b=S.loc[m,v].dropna()
        if len(b)>=3:
            cmp[ALIAS[v]]={'median_observed':round(float(a.median()),3),'median_missing':round(float(b.median()),3),
                           'p_mannwhitney':round(float(mannwhitneyu(a,b).pvalue),4),'n_missing':int(len(b))}
    miss[lab]={'n_missing':int(m.sum()),'comparison':cmp}
json.dump(miss, open('missing_comparison.json','w'), indent=1, ensure_ascii=False)

# bounded sensitivity: impute missing outcome at observed 5th / 95th percentile (low / high scenario)
bounds={}
for o,lab in OUTS:
    obs=S[o].dropna(); lo_v,hi_v=obs.quantile(0.05),obs.quantile(0.95)
    for scen,val in [('low',lo_v),('high',hi_v)]:
        T=S.copy(); T[o]=T[o].fillna(val)
        for v in ['events','ESS','days']:
            r=partial_rho(T[['cls',v,o]].dropna(),v,o)
            bounds.setdefault(lab,{}).setdefault(ALIAS[v],{})[scen]=round(r,3)
json.dump(bounds, open('missing_bounds.json','w'), indent=1, ensure_ascii=False)
print('done')
