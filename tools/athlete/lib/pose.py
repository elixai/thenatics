import numpy as np, pickle
from scipy.spatial.transform import Rotation as Ro, Slerp
import scipy.sparse as sp
D=pickle.load(open('assets.pkl','rb')); names,par,head,tail=D['names'],D['par'],D['head'],D['tail']; ix={n:i for i,n in enumerate(names)}
nz=lambda v:v/np.linalg.norm(v)
def frame(a,n):  # orthonormal frame: a = main axis, n = approx normal
    a=nz(a); n=nz(n-a*np.dot(a,n)); return np.stack([a,n,np.cross(a,n)],1)
def slerp(A,B,t): 
    r=Ro.from_matrix(A.T@B).as_rotvec(); return A@Ro.from_rotvec(r*t).as_matrix()
rx=lambda axis,deg:Ro.from_rotvec(np.array(axis,float)*np.radians(deg)).as_matrix()
def align(a,b):
    a=nz(a);b=nz(b);c=np.cross(a,b);s=np.linalg.norm(c)
    return np.eye(3) if s<1e-8 else Ro.from_rotvec(c/s*np.arctan2(s,a@b)).as_matrix()
BASE=np.stack([[0,-1,0],[0,0,1],[-1,0,0]],1).astype(float)  # rest x->-Y (his left is nearest the camera), y->+Z, z->-X
children={n:[m for m in names if par[m]==n] for n in names}
SP=['spine05','spine04','spine03','spine02','spine01']
WRIST_H=.0
def solve(p):
    """p: S (shoulder midpoint x,z), chest pitch, pelvis pitch, head pitch, wrists, foot specs -> bone rotation and head position"""
    R={};H={}
    Rc=rx([0,1,0],p['chest'])@BASE; Rp=rx([0,1,0],p['pelvis'])@BASE
    R['root']=Rp; H['root']=np.zeros(3)
    def put(n): q=par[n]; H[n]=R[q]@(head[n]-head[q])+H[q]
    for k,n in enumerate(SP): put(n); R[n]=slerp(Rp,Rc,[.12,.35,.6,.85,1][k])
    Rh=rx([0,1,0],p['head'])@BASE
    for k,n in enumerate(['neck01','neck02','neck03','head']): put(n); R[n]=slerp(Rc,Rh,[.3,.55,.8,1][k])
    for s,sg in (('L',1),('R',-1)):
        # clavicle: fwd = toward the chest side, up = toward the head
        fwd,up=p.get('clav',(0,0))
        C=Rc@rx([0,0,1],-fwd*sg)@rx([0,1,0],-up*sg)
        n='clavicle.'+s; put(n); R[n]=slerp(Rc,C,.75); n='shoulder01.'+s; put(n); R[n]=C; put('upperarm01.'+s)
    mid=(H['upperarm01.L']+H['upperarm01.R'])/2
    off=np.array([p['S'][0],0,p['S'][1]])-mid
    for n in H: H[n]=H[n]+off
    for s,sg in (('L',1),('R',-1)):
        sh=H['upperarm01.'+s]; w=np.array(p['wrist'+s]); 
        a0,e0,w0=head['upperarm01.'+s],head['lowerarm01.'+s],head['wrist.'+s]
        l1=np.linalg.norm(e0-a0); l2=np.linalg.norm(w0-e0); d=w-sh; L=min(np.linalg.norm(d),(l1+l2)*.9985); dn=nz(d)
        pole=np.array(p['pole'])*[1,-sg,1]; pole=nz(pole-dn*(pole@dn))
        ca=(l1*l1+L*L-l2*l2)/(2*l1*L); e=sh+dn*l1*ca+pole*l1*np.sqrt(max(0,1-ca*ca)); wr=sh+dn*L
        n0=nz(np.cross(e0-a0,w0-e0)); n1=nz(np.cross(pole,dn))
        # rest elbow: pole direction is a0->e0 side; make both normals follow cross(pole, reach)
        dr=nz(w0-a0); pr=(e0-a0)-dr*((e0-a0)@dr); n0=nz(np.cross(pr,dr))
        RU=frame(e-sh,n1)@frame(e0-a0,n0).T; RL=frame(wr-e,n1)@frame(w0-e0,n0).T
        # half of the shoulder twist near the joint
        C=R['shoulder01.'+s]; sw=align(C@(e0-a0),e-sh)@C
        R['upperarm01.'+s]=slerp(sw,RU,.45); put('upperarm02.'+s); R['upperarm02.'+s]=RU
        # keep the elbow exact
        H['lowerarm01.'+s]=e; R['lowerarm01.'+s]=RL
        H['upperarm02.'+s]=sh+nz(e-sh)*np.linalg.norm(head['upperarm02.'+s]-a0)
        # hand flat on the floor, turned out
        f0=nz(head['finger3-1.'+s]-w0); k0=head['finger2-1.'+s]-head['finger5-1.'+s]; pn0=nz(np.cross(f0,k0))*sg  # back-of-hand / palm normal
        t=np.radians(p['turn']); f1=np.array([-np.cos(t),-sg*np.sin(t),0]); f1=nz(f1+[0,0,-p.get('palm',.0)])
        RW=frame(f1,np.array([0,0,p['pnsign']]))@frame(f0,pn0).T
        swl=align(RL@(w0-e0),wr-e)@RL
        mid2=slerp(RL,RW,.5); 
        # only the twist part about the forearm goes to lowerarm02
        ax=nz(wr-e); rv=Ro.from_matrix(RW@RL.T).as_rotvec(); q=Ro.from_matrix(RW@RL.T).as_quat(); tw=2*np.arctan2(q[:3]@ax,q[3]); tw=(tw+np.pi)%(2*np.pi)-np.pi
        R['lowerarm02.'+s]=Ro.from_rotvec(ax*tw*.6).as_matrix()@RL; H['lowerarm02.'+s]=e+RL@(head['lowerarm02.'+s]-e0)
        H['wrist.'+s]=wr; R['wrist.'+s]=RW
        def fing(n):
            put(n); d0=nz(tail[n]-head[n]); q=R['wrist.'+s]@d0
            if 'metac' in n: R[n]=RW
            else:
                k=int(n.split('-')[1][0]); fl=nz(np.array([q[0],q[1],0])); 
                fl=nz(fl+np.array([0,0,{1:-.10,2:-.12,3:-.05}[k] if 'finger1' not in n else {1:-.25,2:-.12,3:.0}[k]]))
                g=n[6]; spread={'1':14,'2':7,'3':0,'4':-6,'5':-13}[g]*sg*p.get('spread',1)
                fl=rx([0,0,1],-spread*p['pnsign']*-1)@fl
                R[n]=align(q,fl)@R['wrist.'+s]
            for c in children[n]: fing(c)
        for c in children['wrist.'+s]: fing(c)
        # legs
        n='pelvis.'+s; put(n); R[n]=Rp; put('upperleg01.'+s); hp=H['upperleg01.'+s]
        a0,k0,an0=head['upperleg01.'+s],head['lowerleg01.'+s],head['foot.'+s]; l1=np.linalg.norm(k0-a0); l2=np.linalg.norm(an0-k0)
        an,p['foot'+s],p['toe'+s]=p['ankle'+s](hp,l1+l2); an=np.array(an); d=an-hp; L=min(np.linalg.norm(d),(l1+l2)*.9995); dn=nz(d); an=hp+dn*L
        pole=nz(np.array([0,0,-1.])-dn*(-dn[2])); ca=(l1*l1+L*L-l2*l2)/(2*l1*L); kn=hp+dn*l1*ca+pole*l1*np.sqrt(max(0,1-ca*ca))
        latr=np.array([1.,0,0]); latp=np.array([0,-1.,0])
        RU=frame(kn-hp,latp)@frame(k0-a0,latr).T; RL=frame(an-kn,latp)@frame(an0-k0,latr).T
        R['upperleg01.'+s]=slerp(align(Rp@(k0-a0),kn-hp)@Rp,RU,.5); put('upperleg02.'+s); R['upperleg02.'+s]=RU; H['lowerleg01.'+s]=kn; R['lowerleg01.'+s]=RL; put('lowerleg02.'+s); R['lowerleg02.'+s]=RL
        H['foot.'+s]=an; R['foot.'+s]=rx([0,1,0],p['foot'+s])@BASE
        for t_ in [n for n in names if n.startswith('toe') and n.endswith('.'+s)]:
            pass
        n='toe2-1.'+s; put(n); R[n]=rx([0,1,0],p['toe'+s])@BASE
    def rest(n):
        if n not in R: 
            q=par[n]; R[n]=R[q]; H[n]=R[q]@(head[n]-head[q])+H[q]
        for c in children[n]: rest(c)
    rest('root')
    Rm=np.stack([R[n] for n in names]); T=np.stack([H[n]-R[n]@head[n] for n in names]); return Rm,T,R,H
def skin(V,W,Rm,T): return np.einsum('vb,bij,vj->vi',W,Rm,V,optimize=True)+W@T
class Mush:
    """smooth skinning: removes creases while keeping the sculpted detail"""
    def __init__(s,V,F,W,it=10,mask=None):
        s.V=V;s.W=W;s.it=it; n=len(V); E=[]
        for f in F:
            f=list(f)
            for a,b in zip(f,f[1:]+f[:1]): E+= [(a,b),(b,a)]
        E=np.unique(np.array(E),axis=0); A=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)).tocsr(); s.A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
        s.tri=np.array([t for f in F for t in ([f[0],f[1],f[2]],)+(([f[0],f[2],f[3]],) if len(f)==4 else ())]); s.nb=np.array([A[i].indices[0] if A[i].nnz else i for i in range(n)])
        # fixed boundary
        b=np.zeros(n,bool); from collections import Counter
        c=Counter(tuple(sorted(e)) for f in F for e in zip(list(f),list(f[1:])+[f[0]]))
        for e,k in c.items():
            if k==1: b[list(e)]=1
        s.b=b; S=s.smooth(V); s.d=np.einsum('vji,vj->vi',s.fr(S),V-S); s.mask=np.ones(n) if mask is None else mask
    def smooth(s,V):
        o=V
        for _ in range(s.it): V=.5*V+.5*(s.A@V); V[s.b]=o[s.b]
        return V
    def fr(s,V):
        n=np.cross(V[s.tri[:,1]]-V[s.tri[:,0]],V[s.tri[:,2]]-V[s.tri[:,0]]); N=np.zeros_like(V)
        for k in range(3): np.add.at(N,s.tri[:,k],n)
        N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12); t=V[s.nb]-V; t-=N*(t*N).sum(1,keepdims=True); t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-12)
        return np.stack([t,N,np.cross(t,N)],2)
    def __call__(s,Rm,T):
        P=skin(s.V,s.W,Rm,T); S=s.smooth(P.copy()); Q=S+np.einsum('vij,vj->vi',s.fr(S),s.d); return P+(Q-P)*s.mask[:,None]
