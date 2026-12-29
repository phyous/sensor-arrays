# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.3.4"]
# ///
"""Fresh data for the closer source case. Never choose layouts using this simulation."""
from experiment import *
from rankall import verify
B66=np.loadtxt('best66.txt',dtype=int)
B72=np.loadtxt('best72.txt',dtype=int)
verify(B66);verify(B72)
ALL=DESIGNS+[(B66,1.,'B66'),(B72,1.,'B72'),(B72,66/72,'B66s')]
def compute(label,ci,r,phase,weak):
    d=.008
    rng=np.random.default_rng(np.random.SeedSequence([3117400,ci,r]))
    u=rng.uniform(-.35,.35,(B,1))+np.array([[-d/2,d/2]])
    S=normal(rng,(B,2,T))
    S[:,1,:]*=10**(weak/20)
    noise=normal(rng,(B,19,T))
    offsets=np.exp(1j*np.deg2rad(phase)*rng.standard_normal((B,19,1)))
    for layout,scale,name in ALL:
        x=np.delete(layout,r)
        Z=offsets*(steer(x*scale,u)@S)+noise
        R=(Z@Z.conj().transpose(0,2,1))/T
        E=vectors(embed(R,x),True)
        pred=estimates(E,np.arange(x[-1]+1),scale,nfft=8192)
        err=np.max(np.abs(pred-u),axis=1)
        yield name,err
def main():
    with open('holdout.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['case','rank','trial']+[name for _,_,name in ALL])
        for ci,(key,phase,weak) in enumerate([('clean',0,0),('phase',10,0),('unequal',0,-6)]):
            for r in range(1,19):
                vals=dict(compute(key,ci,r,phase,weak))
                for j,row in enumerate(zip(*vals.values())): w.writerow([key,r,j,*row])
                f.flush()
            print('finished',key,flush=True)
if __name__=='__main__':main()
