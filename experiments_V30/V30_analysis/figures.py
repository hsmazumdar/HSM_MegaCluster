import pandas as pd, numpy as np, json, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon
import sys; sys.path.insert(0,'src/Step8_full/scripts'); import honeycomb_metrics as hm
plt.rcParams.update({'font.size':9,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False})
O='out/figures/'
T=pd.read_csv('out/derived_step8_summary.csv'); L=pd.read_csv('src/Step8_full/largestN/results/largestN_hsm2mar_C100.csv')
H=T[(T.method=='hsm2mar')&(T.C==100)].sort_values('N'); sl=json.load(open('out/derived_slopes.json'))
# ---- Fig 1 pipeline
fig,ax=plt.subplots(figsize=(7.4,2.9)); ax.axis('off'); ax.set_xlim(0,10.4); ax.set_ylim(0,3.2)
boxes=[(0.05,'Input','N points\n(float32 x, y)\nC clusters\nseed','#f2f2f2','#555'),
 (2.15,'Pass 2a: head','g = 1: point far\nfrom a random\nreference point.\ng > 1: unassigned\npoint farthest from\nthe previous head','#dbe9d6','#2e7d32'),
 (4.25,'Pass 2b: fill','head takes the\nfloor/ceil(N/C)\nnearest unassigned\npoints; head :=\nmember nearest\nthe cluster mean','#dbe9d6','#2e7d32'),
 (6.35,'Pass 3: refine','up to 50 rounds:\neach point → nearest\nof all C heads\n(no size check);\nhead := member\nnearest the mean;\nstop: no gain\nand no move','#f7e0cf','#c05a10'),
 (8.45,'Output','labels and\nC heads;\nsizes near, but\nnot equal to, N/C','#fff6e0','#c05a10')]
for x,t,s_,fc,ec in boxes:
    ax.add_patch(FancyBboxPatch((x,0.45),1.85,2.5,boxstyle='round,pad=0.03,rounding_size=0.12',fc=fc,ec=ec,lw=1.3))
    ax.text(x+0.925,2.72,t,ha='center',va='center',fontsize=7.6,fontweight='bold',color=ec)
    ax.text(x+0.925,1.5,s_,ha='center',va='center',fontsize=6.3,linespacing=1.22)
for x in [1.92,4.02,6.12,8.22]: ax.annotate('',xy=(x+0.2,1.7),xytext=(x,1.7),arrowprops=dict(arrowstyle='-|>',color='#444'))
ax.annotate('',xy=(2.6,0.42),xytext=(5.6,0.42),arrowprops=dict(arrowstyle='-|>',color='#2e7d32',connectionstyle='arc3,rad=0.25'))
ax.text(4.2,0.02,'repeat 2a-2b for g = 1..C  (equal sizes at the end of Pass 2)',ha='center',fontsize=6.6,style='italic',color='#2e7d32')
plt.savefig(O+'Fig1_pipeline.png',dpi=300,bbox_inches='tight'); plt.close()
# ---- Fig 3 scaling time + RAM
fig,(a,b)=plt.subplots(1,2,figsize=(7.2,2.9))
a.errorbar(H.N,H.t_clustering_s_mean,yerr=H.t_clustering_s_sd,fmt='o',color='#1f4e79',ms=4,capsize=2,label='1M–35M (mean ± sd, 3–5 reps)')
a.plot(L.N,L.t_clustering_s,'s',color='#c05a10',ms=5,label='130M, 400M (1 run each)')
xx=np.logspace(6,np.log10(4e8),50); 
d=pd.concat([pd.read_csv(f) for f in __import__('glob').glob('src/Step8_full/results/N*_C0100_hsm2mar_*.csv')]).drop_duplicates(['N','seed'])
c=np.polyfit(np.log10(d.N),np.log10(d.t_clustering_s),1)
a.plot(xx,10**np.polyval(c,np.log10(xx)),'--',color='#888',lw=1,label=f'fit 1M–35M: b = {sl["slope"]:.2f} [{sl["lo"]:.2f}, {sl["hi"]:.2f}]')
a.set_xscale('log'); a.set_yscale('log'); a.set_xlabel('N (points)'); a.set_ylabel('Clustering time (s)'); a.legend(fontsize=6.5,frameon=False); a.set_title('(a) Runtime, C = 100',fontsize=9)
NN=np.concatenate([H.N.values,L.N.values]); RR=np.concatenate([H.peak_ws_gb_max.values,L.peak_ws_gb.values])
b.plot(H.N/1e6,H.peak_ws_gb_max,'o',color='#1f4e79',ms=4,label='1M–35M (max over reps)'); b.plot(L.N/1e6,L.peak_ws_gb,'s',color='#c05a10',ms=5,label='130M, 400M')
k=np.polyfit(NN/1e6,RR,1); xs=np.linspace(0,400,10); b.plot(xs,np.polyval(k,xs),'--',color='#888',lw=1,label=f'linear fit: {k[0]*1000:.1f} MB per 10^6 points')
b.axhline(63.7,color='r',lw=0.8,ls=':'); b.text(5,60.5,'installed RAM 63.7 GB',fontsize=6.5,color='r')
b.set_xlabel('N (millions)'); b.set_ylabel('Peak working set (GB)'); b.legend(fontsize=6.5,frameon=False,loc='center right'); b.set_title('(b) Peak RAM of the C# process',fontsize=9)
plt.tight_layout(); plt.savefig(O+'Fig2_scaling_time_ram.png',dpi=300); plt.close()
json.dump(dict(ram_slope_gb_per_M=k[0],ram_icpt=k[1]),open('out/derived_ramfit.json','w'))
# ---- Fig 4 CV and outside vs N
fig,(a,b)=plt.subplots(1,2,figsize=(7.2,2.8))
a.errorbar(H.N,H.size_cv_all_mean,yerr=H.size_cv_all_sd,fmt='o-',color='#1f4e79',ms=4,capsize=2,label='HSM (2 Mar build)')
a.plot(L.N,L.size_cv_all,'s',color='#c05a10',ms=5,label='HSM 130M / 400M (1 run)')
for m,col,lab in [('kpp','#2e7d32','k-means++'),('lloyd','#7b1fa2','Lloyd')]:
    q=T[T.method==m].sort_values('N'); a.errorbar(q.N*(1.06 if m=='kpp' else 0.94),q.size_cv_all_mean,yerr=q.size_cv_all_sd,fmt='^' if m=='kpp' else 'v',color=col,ms=4,capsize=2,label=lab)
    q2=q; b.errorbar(q2.N*(1.06 if m=='kpp' else 0.94),q2.out_pm5pct_mean,yerr=q2.out_pm5pct_sd,fmt='^' if m=='kpp' else 'v',color=col,ms=4,capsize=2,label=lab)
a.set_xscale('log'); a.set_xlabel('N (points)'); a.set_ylabel('Cluster-size CV'); a.set_title('(a) Size CV, C = 100',fontsize=9); a.legend(fontsize=6.5,frameon=False)
b.errorbar(H.N,H.out_pm5pct_mean,yerr=H.out_pm5pct_sd,fmt='o-',color='#1f4e79',ms=4,capsize=2,label='HSM'); b.plot(L.N,L.out_pm5pct,'s',color='#c05a10',ms=5,label='HSM 130M / 400M')
b.set_xscale('log'); b.set_xlabel('N (points)'); b.set_ylabel('Clusters outside ±5% of N/C (of 100)'); b.set_title('(b) Clusters outside ±5%',fontsize=9); b.legend(fontsize=6.5,frameon=False)
plt.tight_layout(); plt.savefig(O+'Fig3_balance_vs_N.png',dpi=300); plt.close()
# ---- Fig 5 baseline comparison 5M/7M + 1M C sweep (17 Feb build)
A3=pd.read_csv('src/HSM_Cluster_Step3_Baselines_2026-11-30/results/metrics_all_baselines_225918.csv'); A4=pd.read_csv('src/HSM_Cluster_Step4_LargeC_2026-11-30/results/metrics_all_baselines.csv')
A=pd.concat([A3,A4]); A=A[(A.dataset=='1M')&(A.method.isin(['hsm','kpp','lloyd']))]
fig,ax=plt.subplots(1,4,figsize=(7.4,2.6))
meth=[('hsm2mar','HSM','#1f4e79'),('kpp','k-means++','#2e7d32'),('lloyd','Lloyd','#7b1fa2')]
for j,(col,yl) in enumerate([('size_cv_all','Size CV'),('out_pm5pct','Outside ±5% (of 100)'),('frac6_interior','Interior 6-neighbour share')]):
    for i,(m,lab,cc) in enumerate(meth):
        q=T[(T.method==m)&(T.N.isin([5e6,7e6]))&(T.C==100)].sort_values('N')
        ax[j].bar(np.arange(2)+(i-1)*0.27,q[col+'_mean'],0.27,yerr=q[col+'_sd'],color=cc,capsize=2,label=lab,error_kw=dict(lw=0.8))
    ax[j].set_xticks([0,1]); ax[j].set_xticklabels(['5M','7M']); ax[j].set_title(yl,fontsize=8)
fig.legend(*ax[0].get_legend_handles_labels(),fontsize=7,frameon=False,loc='upper center',ncol=3)
for i,(m,lab,cc) in enumerate([('hsm','HSM','#1f4e79'),('kpp','k-means++','#2e7d32'),('lloyd','Lloyd','#7b1fa2')]):
    q=A[A.method==m].sort_values('C'); ax[3].errorbar(q.C,q.size_cv_all_mean,yerr=q.size_cv_all_std,fmt='o-',color=cc,ms=3,capsize=2,label=lab)
ax[3].set_xscale('log'); ax[3].set_xlabel('C'); ax[3].set_title('Size CV, 1M, C sweep\n(17 Feb build, 10 starts)',fontsize=8)
plt.tight_layout(rect=(0,0,1,0.9)); plt.savefig(O+'Fig5_baselines.png',dpi=300); plt.close()
# ---- Fig 6 Voronoi of heads 1M / 130M / 400M
BOX=(0,1000,0,1000)
src=[('10⁶ points','src/Step8_full/largestN/validate_1M/validate_1M_chunked_N1000000_s0_heads.csv'),
     ('1.3 × 10⁸ points','src/Step8_full/largestN/heads_meta/N130000000_C0100_hsm2mar_s0_heads.csv'),('4 × 10⁸ points','src/Step8_full/largestN/heads_meta/N400000000_C0100_hsm2mar_s0_heads.csv')]
fig,ax=plt.subplots(1,3,figsize=(7.4,2.9)); chk={}
cmap={5:'#e57373',6:'#f2c66d',7:'#4db6ac'}
for k,(t,f) in enumerate(src):
    Hh=pd.read_csv(f); G=Hh[['head_x','head_y']].values.astype(float)
    nn,interior,deep,area,nb=hm.cell_metrics(G,BOX)
    from scipy.spatial import Voronoi
    far=1e6; vor=Voronoi(np.vstack([G,[[-far,-far],[far,-far],[far,far],[-far,far]]]))
    for i in range(len(G)):
        V=vor.vertices[vor.regions[vor.point_region[i]]]; ang=np.arctan2(V[:,1]-G[i,1],V[:,0]-G[i,0]); V=V[np.argsort(ang)]
        Pc=hm.clip_rect(V,*BOX)
        if Pc is None: continue
        fc=cmap.get(nn[i],'#64b5f6') if interior[i] else '#e0e0e0'
        ax[k].add_patch(Polygon(Pc,closed=True,fc=fc,ec='k',lw=0.4))
    ax[k].plot(G[:,0],G[:,1],'k.',ms=1.5); ax[k].set_xlim(0,1000); ax[k].set_ylim(0,1000); ax[k].set_aspect('equal'); ax[k].set_xticks([]); ax[k].set_yticks([])
    f6=float((nn[interior]==6).mean()); acv=hm.cv(area[interior]); chk[t]=dict(frac6=f6,area_cv=acv,n_int=int(interior.sum()))
    ax[k].set_title(f'{t}\n6-nbr share {f6:.3f}, area CV {acv:.3f}',fontsize=7.5)
plt.tight_layout(rect=(0,0,1,0.97)); plt.savefig(O+'Fig4_voronoi_1M_130M_400M.png',dpi=300); plt.close()
print(chk); json.dump(chk,open('out/derived_fig6_check.json','w'))
