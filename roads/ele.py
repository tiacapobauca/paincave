import json,numpy as np,math
from scipy.ndimage import map_coordinates
from scipy.sparse import diags,eye
from scipy.sparse.linalg import spsolve
z=np.load('dem.npz');A=z['a'].astype(float);T=z['t']
def dem(lon,lat): return map_coordinates(A,[(np.asarray(lat)-T[5])/T[4]-.5,(np.asarray(lon)-T[2])/T[0]-.5],order=1,mode='nearest')
def resample(P,ST=5):
    P=np.array(P);kx=111320*math.cos(math.radians(P[0,1]));d=np.hypot(np.diff(P[:,0])*kx,np.diff(P[:,1])*110574);c=np.r_[0,np.cumsum(d)]
    n=int(round(c[-1]/ST));s=np.linspace(0,c[-1],n+1);return s,np.interp(s,c,P[:,0]),np.interp(s,c,P[:,1])
def fit(s,lon,lat,gmax=13.,tunnels=()):
    z0=dem(lon,lat);n=len(s);st=s[1]
    D=diags([1,-2,1],[0,1,2],shape=(n-2,n));w=np.ones(n)
    for a,b in tunnels: w[(s>a-40)&(s<b+40)]=1e-3
    lam=(150/st)**4/ (2*np.pi)**0/16
    w0=w.copy()
    for it in range(12):                    # robust (IRLS), with smoothness; DSM bias (trees, cut slopes) handled by down-weighting
        e=spsolve((diags(w)+lam*D.T@D).tocsc(),w*z0);r=z0-e;sc=max(2,np.median(abs(r))*1.5);w=w0/(1+(r/sc)**2)
    return z0,e
if __name__=='__main__':
    R=json.load(open('paths.json'))
    for k,P in R.items():
        s,lo,la=resample(P);z0,e=fit(s,lo,la);g=np.gradient(e,s)*100
        g1=np.interp(np.arange(0,s[-1],100),s,g)
        print(k,round(s[-1]),'start %.0f max %.0f at %.0f end %.0f asc %.0f grade max %.1f min %.1f resid %.1f'%(e[0],e.max(),s[e.argmax()],e[-1],np.maximum(np.diff(e),0).sum(),g.max(),g.min(),np.abs(z0-e).mean()))
        print('  ',[int(v) for v in np.interp(np.arange(0,s[-1],500),s,e)])
