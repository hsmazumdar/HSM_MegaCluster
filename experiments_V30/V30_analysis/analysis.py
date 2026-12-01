import pandas as pd, numpy as np, glob, json, os
S8='src/Step8_full'
fs=[f for f in glob.glob(S8+'/results/N*.csv')]
df=pd.concat([pd.read_csv(f) for f in fs]); df=df.drop_duplicates(subset=['N','C','method','seed'])
g=df.groupby(['N','C','method'])
rows=[]
for k,d in g:
    r=dict(N=k[0],C=k[1],method=k[2],reps=len(d))
    for c in ['t_clustering_s','size_cv_all','out_pm5pct','frac6_interior','sse_to_mean','area_cv_interior','psi6_interior','voronoi_mismatch_points','min_over_NC','max_over_NC','frac6_deep','n_empty']:
        r[c+'_mean']=d[c].mean(); r[c+'_sd']=d[c].std(ddof=1) if len(d)>1 else np.nan
    r['minNC_min']=d.min_over_NC.min(); r['maxNC_max']=d.max_over_NC.max()
    r['peak_ws_gb_max']=d.peak_ws_gb.max(); r['gb_per_M']=d.peak_ws_gb.max()/(k[0]/1e6)
    r['n_iter']=';'.join(str(x) for x in d.n_iter.tolist())
    rows.append(r)
T=pd.DataFrame(rows).sort_values(['method','C','N']); T.to_csv('out/derived_step8_summary.csv',index=False)
pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
print(T[['N','C','method','reps','t_clustering_s_mean','t_clustering_s_sd','peak_ws_gb_max','gb_per_M','size_cv_all_mean','size_cv_all_sd','out_pm5pct_mean','out_pm5pct_sd','frac6_interior_mean','frac6_interior_sd','minNC_min','maxNC_max','n_empty_mean']].to_string())
print(T[['N','method','sse_to_mean_mean','area_cv_interior_mean','psi6_interior_mean','voronoi_mismatch_points_mean','voronoi_mismatch_points_sd','n_iter']].to_string())
L=pd.read_csv(S8+'/largestN/results/largestN_hsm2mar_C100.csv'); print(L.T.to_string())
# slope fit HSM C=100
h=df[(df.method=='hsm2mar')&(df.C==100)]
x=np.log10(h.N.values); y=np.log10(h.t_clustering_s.values)
A=np.vstack([x,np.ones_like(x)]).T; coef,res,_,_=np.linalg.lstsq(A,y,rcond=None)
n=len(x); resid=y-A@coef; s2=(resid**2).sum()/(n-2); se=np.sqrt(s2/((x-x.mean())**2).sum())
from scipy import stats; tq=stats.t.ppf(0.975,n-2)
print('slope 1M-35M all reps',coef[0],'se',se,'95CI',coef[0]-tq*se,coef[0]+tq*se,'n',n)
x2=np.concatenate([x,np.log10(L.N.values)]); y2=np.concatenate([y,np.log10(L.t_clustering_s.values)])
A2=np.vstack([x2,np.ones_like(x2)]).T; c2=np.linalg.lstsq(A2,y2,rcond=None)[0]; r2=y2-A2@c2; n2=len(x2); se2=np.sqrt((r2**2).sum()/(n2-2)/((x2-x2.mean())**2).sum()); t2=stats.t.ppf(0.975,n2-2)
print('slope 1M-400M',c2[0],se2,c2[0]-t2*se2,c2[0]+t2*se2,n2)
json.dump(dict(slope=coef[0],lo=coef[0]-tq*se,hi=coef[0]+tq*se,n=n,slope2=c2[0],lo2=c2[0]-t2*se2,hi2=c2[0]+t2*se2,n2=n2),open('out/derived_slopes.json','w'))
