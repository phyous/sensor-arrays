# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.3.4"]
# ///
"""Rank the aperture-66 and -72 catalogs by a Woodbury-reduced Fisher matrix."""
from experiment import *
def verify(x):
    assert len(x)==len(set(x))==20 and x[0]==0 and np.all(np.diff(x)>0)
    for i in range(1,19):
        t=np.delete(x,i)
        assert len(np.unique(t[:,None]-t[None,:]))==2*x[-1]+1
def metric(x):
    return np.array([crb(np.delete(x,i),.008,1) for i in range(1,19)])
def score(x):
    m=metric(x)
    return m[:,0].max(),m[:,0].mean(),m[:,1].max(),m[:,1].mean()
def lowrank(X,d=.008,scale=1.):
    # A contains the response columns followed by their direction derivatives.
    lookup=np.arange(73)*scale
    A=steer(lookup,[-d/2,d/2])
    A=np.column_stack((A,1j*np.pi*lookup[:,None]*A))
    terms=np.einsum('pi,pj->pij',A.conj(),A)
    G=terms[X].sum(axis=1)[:,None,:,:]-terms[X[:,1:-1]]
    G=G.reshape(-1,4,4)
    C=np.linalg.inv(np.eye(2)+G[:,:2,:2])
    W=G-(G[:,:,:2]@C)@G[:,:2,:]
    Q=W-W[:,:,:2]@W[:,:2,:]
    F=np.zeros((len(G),5,5))
    F[:,:2,:2]=2*(W[:,:2,:2]*W[:,2:,2:].conj()+W[:,:2,2:]*W[:,2:,:2].conj()).real
    F[:,:2,2:4]=2*(W[:,:2,:2]*W[:,2:,:2].conj()).real
    F[:,2:4,:2]=F[:,:2,2:4].swapaxes(1,2)
    F[:,2:4,2:4]=abs(W[:,:2,:2])**2
    F[:,4,4]=17+(abs(C)**2).sum(axis=(1,2))
    for i in (0,1):
        F[:,i,4]=F[:,4,i]=2*Q[:,i,i+2].real
        F[:,2+i,4]=F[:,4,2+i]=Q[:,i,i].real
    Z=np.linalg.inv(T*F)[:,:2,:2]
    rms=np.sqrt((Z[:,0,0]+Z[:,1,1])/2).reshape(len(X),18)
    sep=np.sqrt(Z[:,0,0]+Z[:,1,1]-2*Z[:,0,1]).reshape(len(X),18)
    return np.stack((rms,sep),axis=-1)
def calc(path):
    X=np.loadtxt(path,dtype=int,ndmin=2)
    for x in X[::max(1,len(X)//20)]:
        assert np.allclose(lowrank(x[None,:])[0],metric(x),rtol=2e-10,atol=1e-15)
    scores=np.concatenate([lowrank(X[i:i+512])[:,:,0].max(axis=1) for i in range(0,len(X),512)])
    i=scores.argmin()
    verify(X[i])
    print(path,len(X),'winner',i+1,X[i],'best',scores[i], 'quantiles',np.quantile(scores,[.25,.5,.75,1]))
    print('runner-up',np.sort(scores)[1],'worse than July',np.sum(scores>score(JULY)[0]+1e-14))
    np.savetxt('best%d.txt'%X[i,-1],X[i][None,:],fmt='%d')
if __name__=='__main__':
    calc('max-layouts.txt')
    calc('all66.txt')
