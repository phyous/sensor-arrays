"""Count ways to lose k interior receivers while preserving every spacing."""
from itertools import combinations
from math import comb
from pathlib import Path
import csv
def read(n,L):
    return sorted(tuple(map(int,r.split()[1:])) for r in Path(f'results/{n}-{L}.txt').read_text().splitlines() if r.startswith("S "))
def mirror(A):return tuple(A[-1]-x for x in reversed(A))
def classes(n,L):return [S for S in read(n,L) if S<=mirror(S)]
def covered(a):
    mask=sum(1<<x for x in a)
    seen=0
    for x in a:
        seen |= mask>>x
    return seen==2**(a[-1]+1)-1
def coefficients(a):
    n=len(a)
    # For survivors smaller than the pair bound, zero by counting.
    return [sum(covered((0,)+c+(a[-1],)) for c in combinations(a[1:-1],n-k-2))
            if comb(n-k,2)>=a[-1] else 0 for k in range(n-1)]
def naive(a,k):
    return sum(len({y-x for x in a if x not in bad for y in a if y>x and y not in bad})==a[-1]
               for bad in combinations(a[1:-1],k))
if __name__=='__main__':
    tab=classes(20,72)
    july=tuple(range(12))+(24,26,39,41,53,54,65,66)
    best=(0,1,2,3,4,5,21,25,26,35,36,46,51,52,57,58,63,64,65,66)
    with open('reliability.csv','w') as f:
        w=csv.writer(f)
        w.writerow(['label','layout']+['k'+str(k) for k in range(19)])
        for label,a in list(zip('ABCD',tab))+[('july',july),('crb66',best)]:
            row=coefficients(a)
            assert row[:2]==[1,18] and row[2]==naive(a,2)
            w.writerow([label,' '.join(map(str,a)),*row])
            print(label,a,row[:9], [round(sum(v*p**k*(1-p)**(18-k) for k,v in enumerate(row)),6) for p in (.02,.1,.2)])
