"""Full-quality skin, cloth and floor contact for any pose (used as the target that the light web version is fitted to)."""
from anim import *; import rig
W0=M['body_full'][2]; IX=po.ix; NB=len(po.names); HB=[i for n,i in IX.items() if n.startswith(('finger','metacarpal'))]
OFF={}
def pose_arrays(R,H): return np.stack([R[n] for n in po.names]),np.stack([H[n]-R[n]@po.head[n] for n in po.names])
def press_for(R,H,key):
    if key not in OFF:
        f=Mu['body'](*pose_arrays(R,H)); off=np.zeros(NB)
        for n,i in IX.items():
            if n.startswith(('finger','metacarpal')):
                v=W0[:,i]>.45
                if v.sum()<4: v=W0[:,i]>=np.sort(W0[:,i])[-6]
                off[i]=(-.0022 if n[-3]=='3' and 'finger' in n else -.0032)-f[v][:,2].min()
                if n.startswith('metac'): off[i]=max(off[i],-.012)
        OFF[key]=off
    return OFF[key]
EA={}
def edgeA(k):
    """neighbour average in which an open edge is only averaged along itself, so hems stay clean"""
    if k not in EA:
        import scipy.sparse as sp
        F=np.array(M[k][1]); n=len(M[k][0]); e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),axis=1); u,c=np.unique(e,axis=0,return_counts=True); be=u[c==1]; b=np.zeros(n,bool); b[be]=1
        mk=lambda E:sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); A=mk(u); B=mk(be); X_=sp.diags((~b).astype(float))@A+sp.diags(b.astype(float))@B; EA[k]=sp.diags(1/np.maximum(np.asarray(X_.sum(1)).ravel(),1))@X_
    return EA[k]
def over(V,A,B,F,gap,it=2):
    """keep one garment outside another"""
    b=BVHTree.FromPolygons(B.tolist(),[list(map(int,f)) for f in F]); V=V.copy(); sel=np.nonzero((M['tee'][0][:,2]<.24)&(abs(M['tee'][0][:,0])<.27))[0]
    for _ in range(it):
        d=np.zeros_like(V)
        for i in sel:
            c,n,_i,q=b.find_nearest(V[i].tolist())
            if c is not None and q<.04:
                h=(V[i]-np.array(c))@np.array(n)
                if h<gap: d[i]=np.array(n)*(gap-h)
        for _k in range(3): e=A@d; m=np.linalg.norm(e,axis=1)>np.linalg.norm(d,axis=1); d[m]=.5*d[m]+.5*e[m]
        V+=d
    return V
def deform_pose(R,H,flat=0,off=None):
    Rm,T=pose_arrays(R,H); out={}
    full=Mu['body'](Rm,T)
    if off is not None: full[:,2]+=(W0@off)*flat
    lo=full[:,2]<0; full[:,2]=np.where(lo,soft(full[:,2],.0009),full[:,2]); fr=Mu['body'].fr(Mu['body'].smooth(full.copy())); Q=np.einsum('vij,vkj->vik',fr,Mu['restfr'])
    bind=lambda k:(lambda j,w,d:((full[j]+np.einsum('vkij,vkj->vki',Q[j],d))*w[:,:,None]).sum(1))(*Mu['bind_'+k])
    for k in OBJ:
        V,F,W=M[k]
        if k=='body': out[k]=full[Mu['bidx']]
        elif k=='shorts':
            q=Mu[k](Rm,T); wl=D['WST']-V[:,2]-.012*np.clip(-V[:,1]/.1,-1,1); u=(1-np.clip((wl-.03)/.07,0,1))[:,None]; q=q*(1-u)+bind(k)*u
            h=np.clip((.09-V[:,2])/.25,0,1); g=-R['root'][:,1]*0+np.array([0,0,-1.]); q=q+g*(.013*h*abs(R['root'][2,1]))[:,None]; out[k]=pushout(q,Mu['sA'],full,.0036)
        elif k in('tee','collar'):
            q=bind(k); sm_=edgeA(k)
            for _ in range(8): q=.5*q+.5*(sm_@q)
            lo=np.clip((.42-V[:,2])/.25,0,1)*(abs(V[:,0])<.27); q=q+np.array([0,0,-1.])*(.010*lo*np.clip(abs(R['root'][2,1]),0,1))[:,None]
            if k=='tee':
                for _ in range(2):
                    q2=over(q,Mu[k].A,out['shorts'],M['shorts'][1],.0050,1)-q
                    for _k in range(10): q2=np.where(np.linalg.norm(sm_@q2,axis=1,keepdims=True)>.7*np.linalg.norm(q2,axis=1,keepdims=True),.5*q2+.5*(sm_@q2),q2)
                    q=q+q2
                for _ in range(3): q=.6*q+.4*(sm_@q)
            out[k]=q
        elif 'bind_'+k in Mu: q=bind(k); out[k]=pushout(q,Mu[k].A,full,.0058) if k=='band' else q
        else: out[k]=ground(po.skin(V,W/np.maximum(W.sum(1,keepdims=True),1e-9),Rm,T))
    out['_full']=full; return out
def show(R,H,flat,off):
    o=deform_pose(R,H,flat,off)
    for k in OBJ: setv(k,o[k])
    import mathutils,scene; A=np.eye(4); A[:3,:3]=R['head']; A[:3,3]=H['head']-R['head']@po.head['head']
    for h in scene.HAIR: h.matrix_world=mathutils.Matrix(A.tolist())
    return o
SFX={s:np.array([1. if n.endswith('.'+s) else 0. for n in po.names]) for s in 'LR'}
def offsets(name,p,R,H):
    """how far finger and palm bones come down to press on the floor, per hand, only while that hand is flat on it"""
    key='taps' if name=='90-degree-hold-toe-taps' else 'floor'
    if key not in OFF:
        q=(rig.toe_taps(1.3) if key=='taps' else rig.pushup(0)); press_for(*rig.solve2(q),key)
    fl={s:float({**p,**p.get(s,{})}['flat'])*float(np.clip(1-(H['wrist.'+s][2]-{**p,**p.get(s,{})}.get('hz',0)-rig.WH-.004)/.03,0,1)) for s in 'LR'}
    if max(fl.values())<.01: return None
    return OFF[key]*(SFX['L']*fl['L']+SFX['R']*fl['R'])
