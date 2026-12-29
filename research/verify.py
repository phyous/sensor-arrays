"""Cross-check census coverage, deletion robustness and independent searches.
No packages beyond Python 3.10+. Run at project root. Do not disable assertions.
"""
import re,itertools
from math import comb
from pathlib import Path
from census.reliability import mirror,naive
assert __debug__
def possible(n,L):
    # Different arithmetic for the Fourier bound: exact Gaussian fractions.
    from fractions import Fraction as F
    a,b=4*L,9
    c=F(a*a-b*b,a*a+b*b)
    x,y=F(1),c
    residual=F(n*n)
    for j in range(1,L+1):
        residual-=2*(1 if j==L else 2)*(1-y)
        x,y=y,2*c*y-x
    return residual>=0
def robust(A):
    # For any fixed positive difference store the positions common to all its
    # realizations. A nonempty intersection singles out an essential receiver.
    L=A[-1]; seen=[None]*L
    for j,b in enumerate(A):
        for a in A[:j]:
            d=b-a
            if d==L: continue
            t=seen[d]
            if t==0:continue
            p=(1<<a)|(1<<b)
            seen[d]=p if t==None else t&p
    return all(v==0 for v in seen[1:])
def summary():
    ans={};counts={};secondary={}
    for f in sorted(Path('crosscheck').glob('*.txt')):
        sol=None
        for line in f.read_text().splitlines():
            if line.startswith('S ='):
                sol=tuple(map(int,line.split()[2:]));assert robust(sol)
            else:
                n,L,ok=map(int,re.match(r'N=(\d+) L=(\d+) found=(\d+)',line).groups())
                assert bool(ok)==bool(sol)
                secondary[n,L]=sol;sol=None
    for n in range(6,22):
        logged=sorted([int(p.stem.split('-')[1]) for p in Path('census/results').glob(f'{n}-*.txt')])
        top=(comb(n,2)+1)//2
        assert logged==list(range(logged[0],logged[-1]+1))
        for L in range(logged[-1]+1,top+1):assert not possible(n,L)
        for L in logged:
            lines=Path(f'census/results/{n}-{L}.txt').read_text().splitlines()
            values=list(map(int,re.findall(r'=(\d+)',lines[-1])))
            assert values[:2]==[n,L] and len(values)==6
            A={tuple(map(int,s.split()[1:])) for s in lines[:-1]}
            assert len(A)==len(lines)-1==values[-1]
            assert all(len(s)==n and s==tuple(sorted(set(s))) and s[0]==0 and s[-1]==L and mirror(s) in A and robust(s) for s in A)
            reps=sorted(a for a in A if a<=mirror(a))
            if n==20 and L in (66,72):
                tab='all66.txt' if L==66 else 'max-layouts.txt'
                other=[tuple(map(int,line.split())) for line in Path('experiment',tab).read_text().splitlines()]
                assert sorted(min(s,mirror(s)) for s in other)==reps
            if n<=9:
                B=set()
                for t in itertools.combinations(range(1,L),n-2):
                    s=(0,)+t+(L,)
                    if all(len({x-y for x in s if x!=v for y in s if y!=v})==2*L+1 for v in t):B.add(s)
                assert B==A
            if A:
                ans[n]=L
                counts[n,L]=(len(A),len(reps))
                assert possible(n,L)
                if n==21 or (n!=20 or L==72):
                    assert all(naive(s,1)==n-2 for s in reps)
        assert ans.get(n)
        L=ans[n]
        if n>=11:
            for l in range(L,top+1):
                if not possible(n,l):continue
                assert (n,l) in secondary,(n,l)
                if l>L:assert secondary[n,l] is None
                else:assert secondary[n,l] in {tuple(map(int,line.split()[1:])) for line in Path(f'census/results/{n}-{l}.txt').read_text().splitlines()[:-1]}
        print(n,L,*counts[n,L])
    print('20-receiver classes',[(k,counts[20,k][1]) for k in range(66,73)])
if __name__=='__main__':summary()
