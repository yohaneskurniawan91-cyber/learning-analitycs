"""Pipeline step 3: Table 4 (materials/video/total in assignment vs non-assignment sessions), naskah method:
student-level means over class-session units, paired Wilcoxon across students (n = 216)."""
import pandas as pd, numpy as np, json
from scipy.stats import wilcoxon
A=pd.read_pickle('events.pkl'); S=pd.read_pickle('students_final.pkl')
asg_cells=set(map(tuple,A[A.cat=='Tugas'][['cls','Sesi']].drop_duplicates().values))
allc=set(map(tuple,A[['cls','Sesi']].drop_duplicates().values))
non_cells=allc-asg_cells
def per_student(cells,cat):
    out=pd.Series(0.0,index=S.index)
    for c in S.cls.unique():
        cc=[s for (cl,s) in cells if cl==c]
        if not cc: continue
        sub=A[(A.cls==c)&(A.Sesi.isin(cc))]
        if cat=='Total': cnt=sub.groupby('nim').size()
        else: cnt=sub[sub.cat==cat].groupby('nim').size()
        out[S.index[S.cls==c]]=cnt.reindex(S.index[S.cls==c],fill_value=0).values/len(cc)
    return out
rows={}
for name,cat in [('Materials','Materi'),('Video conference','Video'),('Total actions','Total')]:
    a=per_student(asg_cells,cat); n=per_student(non_cells,cat)
    p=wilcoxon(a,n).pvalue
    share=None
    rows[name]=dict(assign_mean=round(a.mean(),2),assign_median=round(a.median(),2),non_mean=round(n.mean(),2),non_median=round(n.median(),2),p=float(p))
# materials share of all actions by session type
for lab,cells in [('assign',asg_cells),('non',non_cells)]:
    tot=sum(len(A[(A.cls==c)&(A.Sesi==s)]) for c,s in cells)
    mat=sum(len(A[(A.cls==c)&(A.Sesi==s)&(A.cat=='Materi')]) for c,s in cells)
    rows[f'materials_share_{lab}']=round(100*mat/tot,1)
rows['n_assign_units']=len(asg_cells); rows['n_nonassign_units']=len(non_cells); rows['n']=len(S)
print(json.dumps(rows,indent=1,default=float))
json.dump(rows,open('table4.json','w'),default=float,indent=1)
