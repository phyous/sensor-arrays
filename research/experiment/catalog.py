# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.3.4"]
# ///
"""Compare the independent census via exact sets. Sweep actual and fixed span."""
import gzip
from rankall import *
def load(L):
    f=Path('../census/results')/f'20-{L}.txt'
    fo=open(f) if f.exists() else gzip.open(str(f)+'.gz','rt')
    with fo: rows=[tuple(map(int,s.split()[1:])) for s in fo if s.startswith('S ')]
    st=set(rows)
    assert len(st)==len(rows)
    refl=lambda x:tuple(L-y for y in x[::-1])
    assert all(refl(x) in st for x in st)
    H=sorted(x for x in rows if x<=refl(x))
    if L in (66,72):
        file='all66.txt' if L==66 else 'max-layouts.txt'
        if Path(file).exists():
            Z=np.loadtxt(file,dtype=int,ndmin=2)
            assert set(H)==set(map(tuple,Z)) and len(H)==len(Z)
            print('exact canonical agreement',L,len(H))
    return np.array(H)
def audit():
    with open('catalog.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['L','classes','self_mirror','scale','span','min','runner_up','median','max','best_layout'])
        for L in range(66,73):
            X=load(L);assert X.shape[1]==20
            for scale in ([1.,66/L] if L>66 else [1.]):
                groups=[lowrank(X[j:j+512],scale=scale) for j in range(0,len(X),512)]
                costs=np.concatenate([q[:,:,0].max(axis=1) for q in groups])
                order=np.argsort(costs)
                i=order[0]
                verify(X[i])
                if L==66:print('July at maximum',sum(abs(costs-score(JULY)[0])<1e-14),'ties')
                assert abs(costs[i]-score(scale*X[i])[0])<1e-12
                w.writerow([L,len(X),int(np.all(X==L-X[:,::-1],axis=1).sum()),scale,L*scale,
                            costs[i],costs[order[1]],np.median(costs),costs[order[-1]],' '.join(map(str,X[i]))])
if __name__=='__main__':audit()
