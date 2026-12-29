"""Smooth skinning and cloth that stays outside the body."""
from scene import *; import motion as mo, pose as po
Mu={}
from mathutils.bvhtree import BVHTree
def pushout(V,A,body,gap,it=2):
    b=BVHTree.FromPolygons(body.tolist(),D['BF']); V=np.array(V,float)
    for _ in range(it):
        d=np.zeros(len(V))[:,None]*np.zeros(3)
        for i,v in enumerate(V.tolist()):
            c,n,_,q=b.find_nearest(v)
            if c is not None and q<.05:
                h=(v[0]-c[0])*n[0]+(v[1]-c[1])*n[1]+(v[2]-c[2])*n[2]
                if h<gap: d[i]=(n[0]*(gap-h),n[1]*(gap-h),n[2]*(gap-h))
        for _k in range(3):
            e=A@d; m=np.linalg.norm(e,axis=1)>np.linalg.norm(d,axis=1); d[m]=.5*d[m]+.5*e[m]
        V+=d
    return V
def prep():
    for k,(V,F,W) in M.items():
        if k in('body','shorts','band','sockL','sockR','tee','collar'):
            src=M['body_full'] if k=='body' else (V,F,W)
            V0,F0,W0=src; W0=W0/np.maximum(W0.sum(1,keepdims=True),1e-9)
            mask=None
            if k=='body':
                hf=[i for n,i in po.ix.items() if n.startswith(('finger','metac','wrist','toe','foot')) or n.startswith(('head','jaw','oris','orbi','levator','special','temporal','oculi','risor','tongue','eye'))]
                mask=1-np.clip(W0[:,hf].sum(1)*1.0,0,1)
                hfw=[i for n,i in po.ix.items() if n.startswith(('finger','metac'))]; mask=np.maximum(mask,.0)
            Mu[k]=po.Mush(V0,[list(map(int,f)) for f in F0],W0,it={'body':11,'tank':14,'shorts':16,'band':4,'tee':10,'collar':4}.get(k,6),mask=mask)
    from scipy.spatial import cKDTree
    # tank, waistband and socks ride on the moving body surface
    Vb,Fb,Wb=M['body_full']; kd=cKDTree(Vb); mb=Mu['body']; Mu['restfr']=mb.fr(mb.smooth(Vb.copy()))
    for k in('band','sockL','sockR','shorts'):
        V=M[k][0]; d,j=kd.query(V,8); w=1/(d**2+.004**2); w/=w.sum(1,keepdims=True); Mu['bind_'+k]=(j,w,V[:,None]-Vb[j]); 
    # the shirt hangs from the torso: its hem follows the waist, not the thighs
    for k in('tee','collar'):
        V=M[k][0]; A_=V.copy(); A_[:,2]=np.where(abs(V[:,0])<.27,np.maximum(V[:,2],.17),V[:,2]); d,j=kd.query(A_,12); w=1/(d**2+.008**2); w/=w.sum(1,keepdims=True); Mu['bind_'+k]=(j,w,V[:,None]-Vb[j])
    Mu['sA']=Mu['shorts'].A
    Mu['bidx']=cKDTree(M['body_full'][0]).query(M['body'][0])[1]
def soft(z,p): return np.where(z<0,-p*(1-np.exp(np.minimum(z,0)/p)),z)
def ground(V): V[:,2]=soft(V[:,2],.0016); return V
