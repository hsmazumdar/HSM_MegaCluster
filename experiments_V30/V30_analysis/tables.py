import pandas as pd, numpy as np, json
R='src/'
T=pd.read_csv('out/derived_step8_summary.csv'); L=pd.read_csv(R+'Step8_full/largestN/results/largestN_hsm2mar_C100.csv')
import re
def pm(x): return re.sub(r'(?<![A-Za-z0-9])-(?=[0-9.])','−',x) if isinstance(x,str) else x
def ms(m,s,f='{:.1f}'): return (f.format(m)+' ± '+f.format(s)) if not (s is None or (isinstance(s,float) and np.isnan(s))) else f.format(m)
def Nlab(N):
    return {1e6:'1 × 10⁶',5e6:'5 × 10⁶',7e6:'7 × 10⁶',1e7:'1 × 10⁷',2e7:'2 × 10⁷',3e7:'3 × 10⁷',3.5e7:'3.5 × 10⁷',1.3e8:'1.3 × 10⁸',4e8:'4 × 10⁸'}[float(N)]
def table3():
    H=T[(T.method=='hsm2mar')].sort_values(['C','N'],ascending=[False,True])
    rows=[]
    for _,r in H[H.C==100].iterrows():
        rows.append([Nlab(r.N),'100',int(r.reps),ms(r.t_clustering_s_mean,r.t_clustering_s_sd),f'{r.peak_ws_gb_max:.2f}',ms(r.size_cv_all_mean,r.size_cv_all_sd,'{:.4f}'),ms(r.out_pm5pct_mean,r.out_pm5pct_sd),f'{r.minNC_min:.2f}–{r.maxNC_max:.2f}',ms(r.frac6_interior_mean,r.frac6_interior_sd,'{:.3f}'),f'{r.area_cv_interior_mean:.4f}'])
    r=H[H.C==50].iloc[0]
    rows.append([Nlab(r.N),'50',int(r.reps),f'{r.t_clustering_s_mean:.1f}',f'{r.peak_ws_gb_max:.2f}',f'{r.size_cv_all_mean:.4f}',f'{r.out_pm5pct_mean:.0f} (of 50)',f'{r.minNC_min:.2f}–{r.maxNC_max:.2f}',f'{r.frac6_interior_mean:.3f}',f'{r.area_cv_interior_mean:.4f}'])
    for _,r in L.iterrows():
        rows.append([Nlab(r.N),'100','1',f'{r.t_clustering_s:.1f}',f'{r.peak_ws_gb:.2f}',f'{r.size_cv_all:.4f}',f'{r.out_pm5pct:.0f}',f'{r.min_over_NC:.2f}–{r.max_over_NC:.2f}',f'{r.frac6_interior:.3f}',f'{r.area_cv_interior:.4f}'])
    hdr=['N','C','Runs','Clustering time (s)','Peak RAM (GB)','Size CV','Outside ±5%','Size / (N/C)','6-nbr share','Area CV']
    return hdr,rows
def table4():
    rows=[]; lab={'hsm2mar':'HSM','kpp':'k-means++','lloyd':'Lloyd'}
    for N in [5e6,7e6]:
        q=T[T.N==N].set_index('method'); k=q.loc['kpp','sse_to_mean_mean']
        for m in ['hsm2mar','kpp','lloyd']:
            r=q.loc[m]
            rows.append([Nlab(N),lab[m],int(r.reps),ms(r.t_clustering_s_mean,r.t_clustering_s_sd),f'{r.peak_ws_gb_max:.2f}'+('' if m=='hsm2mar' else '*'),ms(r.size_cv_all_mean,r.size_cv_all_sd,'{:.4f}'),ms(r.out_pm5pct_mean,r.out_pm5pct_sd),f'{r.minNC_min:.2f}–{r.maxNC_max:.2f}',ms(r.frac6_interior_mean,r.frac6_interior_sd,'{:.3f}'),f'{r.area_cv_interior_mean:.4f}',f'{100*(r.sse_to_mean_mean/k-1):+.2f}%'])
    hdr=['N','Method','Runs','Time (s)','Peak RAM (GB)','Size CV','Outside ±5%','Size / (N/C)','6-nbr share','Area CV','SSE vs k-means++']
    return hdr,rows
def table5():
    A3=pd.read_csv(R+'HSM_Cluster_Step3_Baselines_2026-11-30/results/metrics_all_baselines_225918.csv'); A4=pd.read_csv(R+'HSM_Cluster_Step4_LargeC_2026-11-30/results/metrics_all_baselines.csv')
    A=pd.concat([A3,A4]); rows=[]; lab={'hsm':'HSM','kpp':'k-means++','lloyd':'Lloyd','bbd':'BBD (exact)'}
    order=[('1M',100),('1M',200),('1M',250),('1M',500),('1M',1000),('100k',100),('10k',100)]
    nl={'1M':'10⁶','100k':'10⁵','10k':'10⁴'}
    for ds,C in order:
        q=A[(A.dataset==ds)&(A.C==C)].set_index('method'); k=q.loc['kpp','sse_to_mean_mean']
        for m in ['hsm','kpp','lloyd','bbd']:
            if m not in q.index: continue
            r=q.loc[m]
            rows.append([nl[ds],str(C),lab[m],ms(r.size_cv_all_mean,r.size_cv_all_std,'{:.4f}'),f'{r.min_over_NC_min:.2f}–{r.max_over_NC_max:.2f}',ms(r.frac6_interior_mean,r.frac6_interior_std,'{:.3f}'),f'{r.area_cv_interior_mean:.4f}',f'{100*(r.sse_to_mean_mean/k-1):+.2f}%',f'{r.t_fit_s_mean:.1f}'])
    hdr=['N','C','Method','Size CV','Size / (N/C)','6-nbr share','Area CV','SSE vs k-means++','Time per start (s)']
    return hdr,rows
def table6():
    A=pd.read_csv(R+'HSM_Cluster_Step5_3D_2026-11-30/results/A5_summary_3D_022444.csv'); rows=[]; lab={'hsm':'HSM (3D)','kpp':'k-means++','lloyd':'Lloyd'}
    for C in [100,1000]:
        q=A[A.C==C].set_index('method'); k=q.loc['kpp','sse_to_mean_mean']
        for m in ['hsm','kpp','lloyd']:
            r=q.loc[m]
            rows.append([str(C),lab[m],ms(r.size_cv_all_mean,r.size_cv_all_std,'{:.4f}'),f'{r.min_over_NC_min:.2f}–{r.max_over_NC_max:.2f}',f'{100*r.viol_pm5pct_mean/C:.1f}%',f'{r.volume_cv_interior_mean:.3f}',ms(r.frac14_interior_mean,r.frac14_interior_std,'{:.3f}'),f'{100*(r.sse_to_mean_mean/k-1):+.2f}%',f'{r.t_fit_s_mean:.1f}'])
    hdr=['C','Method','Size CV','Size / (N/C)','Outside ±5%','Volume CV','14-face share','SSE vs k-means++','Time per start (s)']
    return hdr,rows
def table7():
    A=pd.read_csv(R+'HSM_Cluster_Step6_NonUniform_2026-11-30/results/A6_summary.csv'); rows=[]; lab={'hsm2mar':'HSM','kpp':'k-means++','lloyd':'Lloyd'}
    dl={'gmm15k':'GMM, 1.5 × 10⁴','gmm100k':'GMM, 10⁵','gmm1M':'GMM, 10⁶','calif':'California, 20,640'}
    for ds,C in [('gmm15k',50),('gmm100k',50),('gmm1M',50),('calif',20),('calif',100)]:
        q=A[(A.dataset==ds)&(A.C==C)].set_index('method'); k=q.loc['kpp','SSE_mean']
        for m in ['hsm2mar','kpp','lloyd']:
            r=q.loc[m]
            rows.append([dl[ds],str(C),lab[m],ms(r.ClusterSizeCV_mean,r.ClusterSizeCV_std,'{:.3f}'),f'{r.min_over_NC_min:.2f}–{r.max_over_NC_max:.2f}',f'{r.CapacityViolationCount_mean:.1f} of {C}',f'{100*(r.SSE_mean/k-1):+.1f}%',f'{r.t_fit_s_mean:.2f}'])
    hdr=['Data, N','C','Method','Size CV','Size / (N/C)','Outside ±5%','SSE vs k-means++','Time per start (s)']
    return hdr,rows
if __name__=='__main__':
    for f in [table3,table4,table5,table6,table7]:
        h,r=f(); print(f.__name__,h); [print('  ',x) for x in r]
