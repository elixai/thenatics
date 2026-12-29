"""The weighted vest: a stiff shell over his T-shirt with a front and a back panel, shoulder straps, a belt and pockets for the weights.
Cut from the shirt itself, so it bends with him. Writes glb/vest.glb, which publish.mjs compresses."""
import numpy as np, pickle, sys, scipy.sparse as sp
FT=pickle.load(open(sys.argv[1] if len(sys.argv)>1 else 'fit.pkl','rb')); g=FT['mesh']['tee']; nb=len(FT['B']); V=g['v'].copy(); F=g['f']; W=np.zeros((len(V),nb)); np.put_along_axis(W,g['j'],g['w'],1)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def adj(F,n):
    E=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); A=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); A.data[:]=1; return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def vnorm(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V)
    for k in range(3): np.add.at(N,F[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
A=adj(F,len(V)); S=V.copy()
for _ in range(12): S=.5*S+.5*(A@S)           # stiffer than the shirt: no folds
N=vnorm(S,F); lift=np.maximum(((V-S)*N).sum(1),0)   # but nowhere under it
for _ in range(6): lift=np.maximum(lift,A@lift)
for _ in range(8): W=.6*W+.4*(A@W)
# where there is vest: positive inside, in meters from its edge
def field(P):
    x,y,z=abs(P[:,0]),P[:,1],P[:,2]; front=y<-.02
    panel=np.minimum(np.minimum(.128-.10*np.clip(z-.47,0,1)-x,z-.305),np.where(front,.545,.560)-z)
    strap=np.minimum(np.minimum(.140-x,x-.072),z-.50)
    belt=np.minimum(z-.322,.366-z)
    return np.maximum(np.maximum(panel,strap),belt)
P=np.c_[S+N*lift[:,None],N,W]                 # everything a point carries, so it can be cut and divided evenly
tri=[P[f] for f in F if field(P[f])[:].max()>-.03]
def split(T):
    a,b,c=T; ab,bc,ca=(a+b)/2,(b+c)/2,(c+a)/2; return [np.stack(q) for q in((a,ab,ca),(ab,b,bc),(ca,bc,c),(ab,bc,ca))]
tri=[q for t in tri for q in split(t)]
out=[];rim=[]
for T in tri:                                  # cut along the edge
    f=field(T); k=(f>0).sum()
    if k==0: continue
    if k==3: out.append(T); continue
    i=int(np.nonzero((f>0)==(k==1))[0][0]); a,b,c=T[i],T[(i+1)%3],T[(i+2)%3]; fa,fb,fc=f[i],f[(i+1)%3],f[(i+2)%3]; p=a+(b-a)*(fa/(fa-fb)); q=a+(c-a)*(fa/(fa-fc))
    if k==1: out.append(np.stack([a,p,q])); rim.append((p,q))
    else: out+=[np.stack([p,b,c]),np.stack([p,c,q])]; rim.append((q,p))
X=np.concatenate(out); key=np.round(X[:,:3]*2e4).astype(int); _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); X=X[ix]; T=inv.ravel().reshape(-1,3); T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,2]!=T[:,0])]
p,n,w=X[:,:3],X[:,3:6],X[:,6:]; n/=np.linalg.norm(n,axis=1,keepdims=True); x,y,z=p.T; e=field(p)
# pockets
bump=np.zeros(len(p)); seam=np.zeros(len(p))
for front,rows,cols in((True,((.345,.405),(.425,.485)),((-.112,-.042),(-.035,.035),(.042,.112))),(False,((.345,.405),(.425,.485)),((-.112,-.042),(-.035,.035),(.042,.112)))):
    m=(y<-.02) if front else (y>.0)
    for z0,z1 in rows:
        for x0,x1 in cols:
            d=np.minimum(np.minimum(x-x0,x1-x),np.minimum(z-z0,z1-z)); b=ss(-.002,.010,d)*m; bump=np.maximum(bump,b); seam=np.maximum(seam,np.exp(-((d-.001)/.004)**2)*m)
t=.0075+.0035*ss(0,.012,e)+.017*bump
q=p+n*t[:,None]; NN=vnorm(q,T); shade=np.clip(.80+.35*bump-.45*seam-.25*(1-ss(0,.008,e)),.30,1.15)
# the cut edge, folded down onto the shirt
km={tuple(k):i for i,k in enumerate(np.round(p*2e4).astype(int))}; at=lambda v:km.get(tuple(np.round(v[:3]*2e4).astype(int)))
R=[(at(a),at(b)) for a,b in rim]; R=[(a,b) for a,b in R if a is not None and b is not None and a!=b]; us=sorted({i for r in R for i in r}); lo={i:len(q)+len(us)+k for k,i in enumerate(us)}; hi={i:len(q)+k for k,i in enumerate(us)}
side=np.zeros((len(q),3))
for a,b in R: d=np.cross(q[b]-q[a],n[a]); d/=max(np.linalg.norm(d),1e-9); side[a]+=d; side[b]+=d
cen=side/np.maximum(np.linalg.norm(side,axis=1,keepdims=True),1e-9); g_=np.array([field((p[i]+cen[i]*.004)[None])[0]-field(p[i][None])[0] for i in us]); cen[us]*=np.where(g_>0,-1,1)[:,None]
VV=np.vstack([q,q[us],p[us]-n[us]*.004]); NV=np.vstack([NN,cen[us],cen[us]]); WW=np.vstack([w,w[us],w[us]]); C=np.r_[shade,shade[us]*.9,shade[us]*.55]
RT=[]
for a,b in R:
    f=[(hi[a],hi[b],lo[b]),(hi[a],lo[b],lo[a])]; s=np.cross(VV[hi[b]]-VV[hi[a]],VV[lo[b]]-VV[hi[a]])@cen[a]; RT+=[t if s>0 else t[::-1] for t in f]
T=np.vstack([T,np.array(RT)]); J=np.argsort(-WW,1)[:,:4]; Q=np.take_along_axis(WW,J,1); Q/=Q.sum(1,keepdims=True)
pickle.dump(dict(v=VV,n=NV,f=T,j=J,w=Q,c=C*.040),open('vest.pkl','wb')); print('vest',len(VV),'points',len(T),'triangles; thickness mm',(t.min()*1000).round(1),(t.max()*1000).round(1))
