"""Pipeline step 2: analyses on the n = 216 dataset. Writes results.json and prints key numbers."""
import pandas as pd, numpy as np, json
from scipy.stats import spearmanr, kruskal
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, adjusted_rand_score
A=pd.read_pickle('events.pkl'); S=pd.read_pickle('students.pkl')
R={}
def bh(p):
    p=np.asarray(p,float); n=len(p); o=np.argsort(p); r=np.empty(n); r[o]=np.arange(1,n+1)
    q=p*n/r; qs=np.minimum.accumulate(np.sort(q)[::-1])[::-1]; out=np.empty(n); out[o]=np.minimum(qs,1); return out
def sp(x,y):
    d=pd.concat([x,y],axis=1).dropna(); r,p=spearmanr(d.iloc[:,0],d.iloc[:,1]); return float(r),float(p),len(d)

# 1 class summary
cs=S.groupby('cls').agg(N=('events','size'),total_mean=('events','mean'),regularity=('regularity','mean'),breadth=('breadth','mean'),assign_share=('assign_share','mean'))
cs['events_sum']=A.groupby('cls').size()
R['class']=cs.round(3).reset_index().to_dict('records')
print(cs.round(3).to_string())
print('overall total mean',round(S.events.mean(),1),'median',S.events.median(),'assign share overall',round(A[A.cat=='Tugas'].shape[0]/len(A)*100,1),'materi',round(A[A.cat=='Materi'].shape[0]/len(A)*100,1),'video',round(A[A.cat=='Video'].shape[0]/len(A)*100,1))

# 2 session patterns: students active per session, assignment sessions (class-level)
act=A.groupby(['cls','Sesi']).nim.nunique().unstack(fill_value=0)
print('students active per session (all):', A.groupby('Sesi').nim.nunique().to_dict())
asg=A[A.cat=='Tugas'].groupby(['cls','Sesi']).size().unstack(fill_value=0)
# assignment sessions = class-session cells with >=1 Tugas event
cells=[(c,s) for c in asg.index for s in asg.columns if asg.loc[c,s]>0]
allcells=[(c,s) for c in win for s in win[c]] if False else None
win={c:sorted(A[A.cls==c].Sesi.unique()) for c in S.cls.unique()}
allcells=[(c,s) for c in win for s in win[c]]
nonc=[x for x in allcells if x not in cells]
def cell_stats(lst,cat):
    out=[]
    for c,s in lst:
        out.append(A[(A.cls==c)&(A.Sesi==s)&(A.cat==cat)].groupby('nim').size().reindex(S.index[S.cls==c],fill_value=0).mean())
    return np.array(out)
mat_a=cell_stats(cells,'Materi'); mat_n=cell_stats(nonc,'Materi')
vid_a=cell_stats(cells,'Video'); vid_n=cell_stats(nonc,'Video')
tot_a=np.array([A[(A.cls==c)&(A.Sesi==s)].groupby('nim').size().reindex(S.index[S.cls==c],fill_value=0).mean() for c,s in cells])
tot_n=np.array([A[(A.cls==c)&(A.Sesi==s)].groupby('nim').size().reindex(S.index[S.cls==c],fill_value=0).mean() for c,s in nonc])
from scipy.stats import mannwhitneyu
R['sessions']={'n_assign_cells':len(cells),'n_nonassign_cells':len(nonc),
  'materials_assign_mean':round(mat_a.mean(),2),'materials_nonassign_mean':round(mat_n.mean(),2),'materials_p':float(mannwhitneyu(mat_a,mat_n).pvalue),
  'video_assign_mean':round(vid_a.mean(),2),'video_nonassign_mean':round(vid_n.mean(),2),'video_p':float(mannwhitneyu(vid_a,vid_n).pvalue),
  'total_assign_mean':round(tot_a.mean(),2),'total_nonassign_mean':round(tot_n.mean(),2)}
print('session cells: assign',len(cells),'nonassign',len(nonc)); print(R['sessions'])
mat_share_a=A[(A.cat=='Materi')&A.set_index(['cls','Sesi']).index.isin(cells)].shape[0]
print('materials share assign cells', round(A[A.cat=='Materi'].shape[0] and 0,1))

# 3 clustering k=3 (k-means, standardized ln(1+total), regularity, breadth)
X=S[['ln_total','regularity','breadth']].values
Z=StandardScaler().fit_transform(X)
res={}
for k in [2,3,4]:
    km=KMeans(n_clusters=k,n_init=50,random_state=42).fit(Z)
    res[k]=(km.labels_, silhouette_score(Z,km.labels_))
    print('k',k,'silhouette',round(res[k][1],3),'sizes',np.bincount(km.labels_).tolist())
lab=res[3][0]
S['cluster']=lab
prof=S.groupby('cluster').agg(n=('events','size'),total_median=('events','median'),regularity=('regularity','mean'),breadth=('breadth','mean'),assign_share=('assign_share','mean'))
print(prof.round(3).to_string())
# bootstrap stability ARI
rng=np.random.default_rng(42); aris=[]
base=KMeans(n_clusters=3,n_init=50,random_state=42).fit(Z)
for b in range(200):
    idx=rng.integers(0,len(Z),len(Z))
    km=KMeans(n_clusters=3,n_init=10,random_state=42).fit(Z[idx])
    aris.append(adjusted_rand_score(base.predict(Z[idx]),km.labels_))
R['clusters']={'k3_silhouette':round(res[3][1],3),'k2_silhouette':round(res[2][1],3),'k4_silhouette':round(res[4][1],3),
  'sizes':np.bincount(lab).tolist(),'boot_ari_median':round(float(np.median(aris)),3),'boot_ari_p5':round(float(np.percentile(aris,5)),3),'boot_ari_p95':round(float(np.percentile(aris,95)),3),
  'profiles':prof.round(3).reset_index().to_dict('records')}
print('bootstrap ARI median',R['clusters']['boot_ari_median'],'5-95',R['clusters']['boot_ari_p5'],R['clusters']['boot_ari_p95'])

# 4 student-level correlations with grades (activity + timing)
T=pd.read_pickle('timing_indicators.pkl').reindex(S.index)  # produced by 05_timing_indicators.py
for c in ['night','late','wkend','days','Rw','R']:
    S[c]=T[c]
outs=[('UTS','Mid Exam'),('UAS','Final Exam'),('B','Assignment grade')]
rows=[]; ps=[]
vars_=['events','regularity','breadth','assign_share','ESS','night','late','wkend','days','Rw','R']
for v in vars_:
    rec={'var':v}
    for o,_ in outs:
        r,p,n=sp(S[v],S[o]); rec[o]=(round(r,3),p,n); ps.append(p)
    rows.append(rec)
q=bh(ps); k=0
for rec in rows:
    for o,_ in outs: rec[o]=(rec[o][0],round(rec[o][1],4),round(float(q[k]),3),rec[o][2]); k+=1
R['corr']=rows
for rr in rows: print(rr['var'], {o:rr[o] for o,_ in outs})
kw={o:round(kruskal(*[S.loc[S.cluster==c,o].dropna() for c in range(3)]).pvalue,3) for o,_ in outs}
print('KW across profiles p', kw); R['kw_profiles']=kw
S.to_pickle('students_final.pkl')
json.dump(R,open('results.json','w'),default=str,indent=1)
