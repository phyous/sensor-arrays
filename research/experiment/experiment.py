# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.3.4"]
# ///
"""Two-source simulation. Run from this directory. Inputs and checks in README."""
import os
for k in ('MKL_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ[k]='1'
import numpy as np
import csv, math, sys
from pathlib import Path
JULY=np.array([0,1,2,3,4,5,6,7,8,9,10,11,24,26,39,41,53,54,65,66])
NEW=np.array([0,1,2,3,4,10,12,14,21,29,36,43,48,51,56,61,66,67,71,72])
DESIGNS=[(JULY,1.,'J66'),(NEW,1.,'N72'),(NEW,66/72,'N66')]
# Name, separation, source SNR, per-channel phase RMS in degrees
CASES=[('primary',.016,0,0),('small',.008,0,0),('mid',.012,0,0),
       ('wide',.020,0,0),('wider',.024,0,0),('noisy',.016,-6,0),
       ('phase',.016,0,10)]
B=128
T=128
NFFT=2048
SEED=202612293
def normal(rng,shape):
    return (rng.standard_normal(shape)+1j*rng.standard_normal(shape))/math.sqrt(2)
def steer(x,u):
    return np.exp(1j*np.pi*x[:,None]*np.asarray(u)[...,None,:])
def exact_R(x,u,p):
    A=steer(x,u)
    return (A*p)@A.conj().T+np.eye(len(x))
def crb(x,d,p):
    A=steer(x,[-d/2,d/2])
    M=np.einsum('ik,jk->kij',A,A.conj())
    dx=x[:,None]-x[None,:]
    R=p*M.sum(axis=0)+np.eye(len(x))
    H=np.concatenate((1j*np.pi*p*dx*M,M,np.eye(len(x))[None,:,:]))
    W=np.linalg.inv(R)@H
    info=T*np.einsum('aij,bji->ab',W,W).real
    bound=np.linalg.inv(info)[:2,:2]
    return np.sqrt(np.trace(bound)/2),np.sqrt(bound[0,0]+bound[1,1]-2*bound[0,1])
def embed(R,x):
    """Equal average per signed lag, positive and zero lags first, then negative."""
    lag=x[:,None]-x[None,:]
    L=int(x[-1])
    counts=np.bincount(lag.ravel()+L)
    assert np.min(counts)>=1
    order=np.argsort(lag.ravel(),kind='stable')
    inds=np.cumsum(counts)-counts
    groups=R.reshape(len(R),-1)[:,order]
    z=np.add.reduceat(groups,inds,axis=1)/counts
    ii=np.arange(L+1)
    return z[:,L+ii[:,None]-ii[None,:]]
def vectors(H,signed=False):
    values,V=np.linalg.eigh(H)
    if not signed:return V[:,:,-2:]
    idx=np.argsort(abs(values),axis=1)[:,-2:]
    return np.take_along_axis(V,idx[:,None,:],axis=2)
def estimates(vec,x,scale,nfft=NFFT):
    """Two highest local peaks across visible sine space, no oracle window."""
    E=np.zeros((len(vec),2,int(x[-1])+1),complex)
    E[:,:,x]=vec.transpose(0,2,1)
    grid=np.fft.fftfreq(nfft,d=scale/2)
    score=np.sum(np.abs(np.fft.fft(E,n=nfft,axis=-1))**2,axis=1)
    score[:,np.abs(grid)>1]=-np.inf
    mask=(score>np.roll(score,-1,axis=1)) & (score>np.roll(score,1,axis=1))
    score[~mask]=-np.inf
    idx=np.argpartition(score,-2,axis=1)[:,-2:]
    pred=grid[idx]
    pred[np.take_along_axis(score,idx,axis=1)==-np.inf]=np.inf
    return np.sort(pred,axis=1)
def resolve(R,x,scale,u,d,nfft=NFFT):
    result=[]
    for vec,locations in [(vectors(embed(R,x),True),np.arange(x[-1]+1)),(vectors(R),x)]:
        pred=estimates(vec,locations,scale,nfft)
        result.append(np.max(np.abs(pred-u),axis=1)<=d/4)
    return np.stack(result)
def run_case(ci,r,seed=SEED,nfft=NFFT):
    case,d,snr,phase=CASES[ci]
    p=10.**(snr/10)
    rng=np.random.default_rng(np.random.SeedSequence([seed,ci,r]))
    u=rng.uniform(-.35,.35,(B,1))+np.array([[-d/2,d/2]])
    S=normal(rng,(B,2,T))*math.sqrt(p)
    noise=normal(rng,(B,19,T))
    offsets=np.exp(1j*np.deg2rad(phase)*rng.standard_normal((B,19,1)))
    out=[]
    for layout,scale,name in DESIGNS:
        x=np.delete(layout,r)
        Z=offsets*(steer(x*scale,u)@S)+noise
        R=(Z@Z.conj().transpose(0,2,1))/T
        out.append(resolve(R,x,scale,u,d,nfft))
    return np.stack(out)
def row(ci,r,seed=SEED,nfft=NFFT):
    case,d,snr,phase=CASES[ci]
    resolutions=run_case(ci,r,seed,nfft)
    record=dict(case=case,delta=d,snr_db=snr,phase_sd_deg=phase,rank=r,
        lost_july=JULY[r],lost_new=NEW[r],trials=B)
    for i,(a,scale,tag) in enumerate(DESIGNS):
        for method,j in [('co',0),('physical',1)]:
            record[tag+'_'+method]=int(resolutions[i,j].sum())
            if i:
                record[tag+'_'+method+'_wins']=int((resolutions[i,j]&~resolutions[0,j]).sum())
                record[tag+'_'+method+'_losses']=int((~resolutions[i,j]&resolutions[0,j]).sum())
        if phase==0:
            rms,sep=crb(np.delete(a,r)*scale,d,10.**(snr/10))
            record[tag+'_crb_rms']=rms
            record[tag+'_crb_sep']=sep
    return record
def main():
    with open('trials.csv','w',newline='') as f:
        for ci in range(len(CASES)):
            rows=[row(ci,r) for r in range(1,19)]
            if not ci:
                writer=csv.DictWriter(f,fieldnames=list(rows[0]))
                writer.writeheader()
            writer.writerows(rows);f.flush()
            print(CASES[ci][0],{k:round(np.mean([r[k] for r in rows])/B,4) for k in rows[0] if k.endswith(('_co','_physical'))},flush=True)
if __name__=='__main__':main()
