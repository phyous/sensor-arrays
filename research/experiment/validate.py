# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.3.4"]
# ///
"""Independent implementation checks against direct matrix definitions."""
from holdout import ALL
from experiment import *
from rankall import lowrank
def fd(x,d):
    pars=np.array([-.5*d,.5*d,1.,1.,1.])
    def R(t):
        U1,U2,P1,P2,V=t
        phase=np.pi*np.subtract.outer(x,x)
        return P1*np.exp(1j*phase*U1)+P2*np.exp(1j*phase*U2)+np.eye(len(x))*V
    H=np.stack([(R(pars+y)-R(pars-y))/(2e-7) for y in 1e-7*np.eye(5)])
    Z=np.linalg.solve(R(pars),H)
    F=np.array([[np.trace(u@v).real for u in Z] for v in Z])*T
    C=np.linalg.inv(F)[:2,:2]
    return np.array([np.sqrt(np.trace(C)/2),np.sqrt(np.array([1,-1])@C@np.array([1,-1]))])
def test():
    rng=np.random.default_rng(871991)
    worst_fd=worst_smooth=worst_score=0.
    for x,sc,name in ALL:
        for r in range(1,19):
            loc=np.delete(x,r);z=sc*loc
            truth=np.array([-.079,-.071])
            d=.008
            if sc==1:
                reduced=lowrank(x[None,:])[0,r-1]
                np.testing.assert_allclose(reduced,crb(z,d,1.),rtol=2e-10)
            estimate=fd(z,d)
            err=np.max(np.abs(estimate/np.array(crb(z,d,1.))-1))
            worst_fd=max(worst_fd,err)
            assert err<1e-7
            H=exact_R(z,truth,np.ones(2))
            ok=resolve(H[None,:,:],loc,sc,truth[None,:],d,nfft=8192)
            assert np.all(ok)
            if r not in (1,7,18):continue
            Y=steer(z,truth)@normal(rng,(2,T))+normal(rng,(len(z),T))
            H=Y@Y.conj().T/T
            N=loc[-1]+1
            # Form signed-lag observations by direct averaging, slide a
            # unit-spaced window over them, then form the smoothed matrix.
            diff=np.subtract.outer(loc,loc)
            lags=[np.mean(H[diff==q]) for q in range(-N+1,N)]
            windows=np.stack([lags[j:j+N] for j in range(N)],axis=1)
            S=windows@windows.conj().T/N
            W=np.linalg.eigh(S)[1][:,-2:]
            E=vectors(embed(H[None,:,:],loc),True)[0]
            error=np.linalg.norm(W@W.conj().T-E@E.conj().T)
            assert error<1e-9
            worst_smooth=max(worst_smooth,error)
            # Compare all bins against explicit steering-vector inner products.
            for P,xx in [(W,np.arange(N)),(np.linalg.eigh(H)[1][:,-2:],loc)]:
                g=np.fft.fftfreq(2048,d=sc/2)
                direct=steer(xx*sc,g).conj().T@P
                score=abs(direct[:,0])**2+abs(direct[:,1])**2
                C=np.zeros((2048,2),complex)
                C[xx]=P
                computed=np.sum(abs(np.fft.fft(C,axis=0))**2,axis=1)
                err=np.max(abs(score-computed))
                worst_score=max(worst_score,err)
                assert err<1e-9
                score[abs(g)>1]=-np.inf
                peaks=[i for i,v in enumerate(score) if v>score[i-1] and v>score[(i+1)%len(g)]]
                top=sorted(peaks,key=lambda j:-score[j])[:2]
                np.testing.assert_allclose(np.sort(g[top]),estimates(P[None,:,:],xx,sc)[0])
    print('108 design/deletion cases. Population MUSIC resolved all, raw and virtual.')
    print('largest relative error of finite-difference CRB',worst_fd)
    print('18 sample cases. Worst SS-MUSIC projector discrepancy (Frobenius)',worst_smooth)
    print('worst direct vs FFT score discrepancy',worst_score)
if __name__=='__main__':test()
