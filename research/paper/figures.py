# /// script
# dependencies = ["matplotlib", "numpy"]
# ///
"""Read the census and simulation tables from the adjacent directories."""
import csv
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
mpl.rcParams.update({'font.family':'STIXGeneral','font.size':11,'pdf.fonttype':42,'axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':'#63727e','text.color':'#172b37','axes.labelcolor':'#172b37','xtick.color':'#384959','ytick.color':'#384959'})
teal='#006777';rust='#a54223';ink='#213e53'
def read(f):
    with open(f) as s:return list(csv.DictReader(s))
f,ax=plt.subplots(figsize=(6.2,1.85),layout='constrained')
for j,row in enumerate(read('../census/reliability.csv')[:4]):
    a=list(map(int,row['layout'].split()))
    ax.hlines(3-j,0,72,color='#bac8cc',lw=.9)
    ax.scatter(a,[3-j]*20,marker='o',s=18,linewidths=0,color=teal)
    ax.scatter([0,72],[3-j]*2,marker='s',s=21,linewidths=0,color=ink)
ax.set(yticks=range(4),yticklabels=['D','C','B','A'],xticks=range(0,73,6),ylim=(-.45,3.45),xlim=(-1,73),xlabel='Receiver position in half-wavelengths')
ax.spines['left'].set_visible(False);ax.tick_params(axis='y',length=0)
f.savefig('layouts.pdf');plt.close()
f,(ax,bx)=plt.subplots(1,2,figsize=(6.2,2.28),layout='constrained',gridspec_kw={'wspace':.08})
tab=read('../experiment/catalog.csv')
for k,m,c,l in [('scale','o',teal,'Fixed spacing unit'),('span','^',rust,'Fixed length')]:
    rows=[r for r in tab if r[k]==('1.0' if k=='scale' else '66.0')]
    ax.plot([int(r['L']) for r in rows],[1e6*float(r['min']) for r in rows],m+'-',color=c,label=l,ms=5)
ax.legend(frameon=False,fontsize=9,loc='lower left')
ax.set(xlabel='Integer aperture',xticks=range(66,73,2),ylim=(615,845))
ax.set_title('(a)  Best worst-case bound '+r'$(\times 10^6)$',loc='left',fontsize=11)
rows=read('../experiment/holdout.csv')
for j,(case,color,label) in enumerate([('clean',teal,'Calibrated'),('phase',rust,'Phase errors')]):
    scores=[100*np.mean([float(r[key])<=.002 for r in rows if r['case']==case]) for key in ('J66','B66','N72','B72')]
    bx.bar(np.arange(4)+.18*(2*j-1),scores,width=.34,color=color,label=label)
bx.set(xticks=np.arange(4),xticklabels=['J','F','A','B'],xlabel='Receiver layout',ylim=(0,129),yticks=[0,25,50,75,100])
bx.set_title('(b)  Resolved pairs (%)',loc='left',fontsize=11)
bx.legend(frameon=False,fontsize=9,ncol=2,loc='upper center',handlelength=1.2,columnspacing=.9)
for ax in (ax,bx):ax.grid(axis='y',color='#8ba4a5',alpha=.25);ax.set_axisbelow(True)
f.savefig('comparison.pdf')
