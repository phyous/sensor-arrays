# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.3.4"]
# ///
"""Stratified paired estimates by case, including sensitivity to event threshold."""
import csv,math
from collections import defaultdict
from statistics import mean,stdev
import numpy as np
def pairs(W,L,B):
    ws=np.asarray(W);ls=np.asarray(L)
    dif=(ws-ls)/B
    errors=((ws+ls)/B-dif**2)/(B-1)
    return np.mean(dif),np.sqrt(np.sum(errors))/len(errors)
def first():
    rr=defaultdict(list)
    for r in csv.DictReader(open('trials.csv')):
        rr[r['case']].append(r)
    print('Initial sweep. Method, case, J66 N72 N66, N72-J66 paired difference ± 1.96 SE')
    for c in rr:
        def ints(key):return [int(r[key]) for r in rr[c]]
        for estimator in ('_co','_physical'):
            pr=[mean(ints(tag+estimator))/128 for tag in ('J66','N72','N66')]
            diff,se=pairs(ints('N72'+estimator+'_wins'),ints('N72'+estimator+'_losses'),128)
            assert abs(pr[1]-pr[0]-diff)<1e-10
            print(estimator,c,*('%.5f'%x for x in (*pr,diff,1.96*se)))
def heldout():
    rr=defaultdict(list)
    for r in csv.DictReader(open('holdout.csv')):
        rr[r['case']].append(r)
    print('Fresh cases. Rank-specific rates over 128 trials. Pointwise 1.96SE.')
    for c in rr:
        assert len(rr[c])==18*128
        print(c)
        names=['J66','N72','N66','B66','B72','B66s']
        for cut in [.001,.002,.003]:
            Y=np.array([[float(r[s]) for s in names] for r in rr[c]]).reshape(18,128,-1)<=cut
            R=Y.mean(axis=1)
            print('cutoff',cut,'rates',' '.join(s+'=%.5f'%x for s,x in zip(names,R.mean(axis=0))))
            if cut==.002:
                for j,s in enumerate(names):print('  ',s,int(Y[:,:,j].sum()),'min %.5f'%R[:,j].min(),'max %.5f'%R[:,j].max())
                for i,j in [(1,0),(2,0),(4,3),(5,3),(4,1),(4,5),(1,3),(2,3)]:
                    a=Y[:,:,i];b=Y[:,:,j]
                    x,se=pairs((a&~b).sum(axis=1),(b&~a).sum(axis=1),128)
                    print('  %s vs %s %+.6f ± %.6f, wins %d losses %d'%(names[i],names[j],x,1.96*se,(a&~b).sum(),(b&~a).sum()))
if __name__=='__main__':
    first();heldout()
