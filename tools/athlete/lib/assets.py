import numpy as np, bpy, pickle
from scipy.spatial import cKDTree, ConvexHull
import scipy.sparse as sp
from mhbody import *
P,F,G,raw,UV,FU=build(RECIPE); names,par,head,tail,W=rig(P)
W/=np.maximum(W.sum(1,keepdims=True),1e-9)
ix={n:i for i,n in enumerate(names)}
ss=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# --- definition: exaggerate the mid-size forms of the body a little (not face, hands, feet)
def define(P,F,G,W,k=1.15,it=9):
    B=P[:13380].copy(); E=[]
    for f,g in zip(F,G):
        if g=='body':
            for a,b in zip(f,f[1:]+f[:1]): E+=[(a,b),(b,a)]
    E=np.unique(np.array(E),axis=0); A=sp.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(13380,13380)).tocsr(); A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    S=B.copy()
    for _ in range(it): S=.5*S+.5*(A@S)
    soft=[i for n,i in ix.items() if n.startswith(('finger','metac','wrist','toe','foot','head','jaw','oris','orbi','levator','special','temporal','oculi','risor','tongue','eye','neck03'))]
    m=1-np.clip(W[:13380][:,soft].sum(1)*1.5,0,1)
    for _ in range(6): m=np.minimum(m,A@m)
    m*=1-np.exp(-((B[:,0])**2+(B[:,2]-.02)**2)/.006)
    m*=.45+.55*ss(.0,.2,B[:,2])
    d=B-S; P=P.copy(); P[:13380]+=k*d*m[:,None]; return P
P=define(P,F,G,W)
BF=[f for f,g in zip(F,G) if g=='body']
from mathutils.bvhtree import BVHTree
def pushout(V,F,gap,Bv=None,it=4,keepb=True):
    """keep cloth at least `gap` outside the body"""
    n=len(V); A=adj(n,np.array(F)); g=np.broadcast_to(gap,(n,)); b=BVHTree.FromPolygons((P[:13380] if Bv is None else Bv).tolist(),BF)
    V=V.copy()
    for _ in range(it):
        d=np.zeros((n,3))
        for i in range(n):
            c,nn,_i,_d=b.find_nearest(V[i])
            if c is None: continue
            h=(V[i]-np.array(c))@np.array(nn)
            if h<g[i] and _d<.06: d[i]=np.array(nn)*(g[i]-h)
        for _k in range(2): d=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9)**0*(.5*d+.5*np.where(np.linalg.norm(A@d,axis=1,keepdims=True)>np.linalg.norm(d,axis=1,keepdims=True),A@d,d))
        V+=d
    return V
def edgesmooth(v,f,it=40):
    e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1); u,c=np.unique(e,axis=0,return_counts=True); be=u[c==1]; n=len(v)
    A=sp.coo_matrix((np.ones(2*len(be)),(np.r_[be[:,0],be[:,1]],np.r_[be[:,1],be[:,0]])),(n,n)).tocsr(); dg=np.asarray(A.sum(1)).ravel(); q=dg==2; L=sp.diags(1/np.maximum(dg,1))@A; v=v.copy()
    for i in range(it): w=L@v; v[q]+=(.5 if i%2==0 else -.505)*(w[q]-v[q])
    return v
def hug(V,F,gap,w,it=14):
    """pull cloth onto the skin at distance gap, by weight w"""
    b=BVHTree.FromPolygons(P[:13380].tolist(),BF); A=adj(len(V),np.array(F)); d=np.zeros((len(V),3))
    for i in range(len(V)):
        c,n,_i,_d=b.find_nearest(V[i]); d[i]=np.array(c)+np.array(n)*gap-V[i]
    for _ in range(it): d=.5*d+.5*(A@d)
    return V+d*w[:,None]
WST=.208
wlf=lambda V:WST-V[:,2]-.012*np.clip(-V[:,1]/.1,-1,1)
def tidy(V,F,Wt,dist=.0032):
    import bmesh
    bm=bmesh.new(); me=bpy.data.meshes.new('q'); me.from_pydata(V.tolist(),[],F.tolist()); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=dist); bmesh.ops.dissolve_degenerate(bm,dist=.0005,edges=bm.edges[:]); bmesh.ops.triangulate(bm,faces=bm.faces[:]); bm.verts.ensure_lookup_table()
    v=np.array([q.co[:] for q in bm.verts]); f=np.array([[a.index for a in t.verts] for t in bm.faces])
    be=np.array([[e.verts[0].index,e.verts[1].index] for e in bm.edges if len(e.link_faces)==1]); bm.free()
    if len(be):
        n=len(v); A=sp.coo_matrix((np.ones(2*len(be)),(np.r_[be[:,0],be[:,1]],np.r_[be[:,1],be[:,0]])),(n,n)).tocsr(); dg=np.asarray(A.sum(1)).ravel(); q=dg==2; L=sp.diags(1/np.maximum(dg,1))@A
        for it in range(24):
            w=L@v; v[q]=v[q]+(.5 if it%2==0 else -.51)*(w[q]-v[q])
    return v,f,Wt[cKDTree(V).query(v)[1]]
def sub(PP,FF,WW=None):
    u=np.unique([i for f in FF for i in f]); m=-np.ones(len(PP),int); m[u]=np.arange(len(u))
    return PP[u],[[int(m[i]) for i in f] for f in FF],u
def tri(F): return np.array([t for f in F for t in ([f[0],f[1],f[2]],)+(([f[0],f[2],f[3]],) if len(f)==4 else ())])
def subdiv(V,F,l=1):
    me=bpy.data.meshes.new('t'); me.from_pydata(V.tolist(),[],F); o=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(o)
    s=o.modifiers.new('s','SUBSURF'); s.levels=l; s.render_levels=l
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    v=np.zeros(len(e.vertices)*3); e.vertices.foreach_get('co',v); f=[list(p.vertices) for p in e.polygons]
    bpy.data.objects.remove(o); return v.reshape(-1,3),f
def adj(n,F):
    E=np.concatenate([np.stack([F[:,a],F[:,b]],1) for a,b in ((0,1),(1,2),(2,0))]); 
    A=sp.coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); A.data[:]=1
    return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def normals(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V)
    for k in range(3): np.add.at(N,F[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def clip(V,F,Wt,f):
    """keep f>0; triangles split along f=0"""
    V=list(V);Wt=list(Wt);f=list(np.where(np.abs(f)<1e-7,1e-7,f)); cache={};out=[]
    def cut(a,b):
        k=(min(a,b),max(a,b))
        if k not in cache:
            t=f[a]/(f[a]-f[b]); V.append(V[a]*(1-t)+V[b]*t); Wt.append(Wt[a]*(1-t)+Wt[b]*t); f.append(0); cache[k]=len(V)-1
        return cache[k]
    for t in F:
        t=list(map(int,t)); s=[f[i]>0 for i in t]
        if all(s): out.append(t); continue
        if not any(s): continue
        poly=[]
        for a,b in zip(t,t[1:]+t[:1]):
            if f[a]>0: poly.append(a)
            if (f[a]>0)!=(f[b]>0): poly.append(cut(a,b))
        for k in range(1,len(poly)-1): out.append([poly[0],poly[k],poly[k+1]])
    V=np.array(V);Wt=np.array(Wt);F=np.array(out); u=np.unique(F); m=-np.ones(len(V),int); m[u]=np.arange(len(u))
    return V[u],m[F],Wt[u]
ss=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
OUT={}
# ---- body
body=[f for f,g in zip(F,G) if g=='body']
# ---- tights shell, basis of all clothing
tV,tF,tu=sub(P,[f for f,g in zip(F,G) if g=='helper-tights'])
sV,sF=subdiv(tV,tF,2); sF=tri(sF)
kd=cKDTree(tV); d,j=kd.query(sV,6); w=1/(d+1e-3)**2; w/=w.sum(1,keepdims=True)
sW=(W[tu][j]*w[:,:,None]).sum(1); A=adj(len(sV),sF)
for _ in range(6): sW=.5*sW+.5*(A@sW)
def smooth(V,n,l=.5):
    for _ in range(n): V=(1-l)*V+l*(A@V)
    return V
x,y,z=sV.T; ax=abs(x)
# --- tank top: fitted, bridges the hollow between the pecs
N=normals(sV,sF); T=smooth(sV,9)
def tankf(V):
    x,y,z=V.T; ax=abs(x)
    arm=.130+.105*ss(.60,.43,z)**1.15
    q=np.clip(ax/.079,0,1.6)**3.0; nf=np.where(y<-.02,.505+.15*q,.575+.085*q); k=ss(-.035,-.005,y); nf=(.505+.15*q)*(1-k)+(.575+.085*q)*k
    return np.minimum(np.minimum(arm-ax,(nf-z)*.6),z-.130)
fld=tankf(T); T=T+normals(T,sF)*((.0042+.0050*ss(.0,.04,fld))*(.5+.5*ss(.14,.19,T[:,2])))[:,None]
Tv,Tf,Tw=clip(T,sF,sW,fld); Tv,Tf,Tw=tidy(Tv,Tf,Tw); Tv=pushout(Tv,Tf,.0045); OUT['tank']=(Tv,Tf,Tw)
# --- shorts: loose at the hem
S=smooth(sV,40); S=.35*smooth(sV,10)+.65*S
S=S+normals(S,sF)*(.0095+.010*ss(.135,.06,z)+.016*ss(.05,-.16,z))[:,None]
from legsplit import apart,legsplit; S=apart(S,sV)
hem=-.175+.02*(y>0)*0
Sx,Sy,Sz=S.T; Sm=np.where(abs(Sx)<.27,1,-1)*1.; wl=WST-Sz+.012*np.clip(-Sy/.1,-1,1)*-1
f_s=np.minimum(np.minimum(Sz-hem-.012*np.clip((abs(Sx)-.10)/.1,0,1),wl-.009),(.262-abs(Sx)))
Sv,Sf,Sw=clip(S,sF,sW,f_s); Sv,Sf,Sw=tidy(Sv,Sf,Sw,.0045); Sw=legsplit(Sv,Sw,names); Sv=hug(Sv,Sf,.0046,1-ss(.02,.075,wlf(Sv))); Sv=pushout(Sv,Sf,.0038+.0047*ss(.02,.08,wlf(Sv))); OUT['shorts']=(Sv,Sf,Sw)
wb=np.minimum(wl+.0025,.036-wl); wb=np.minimum(wb,.262-abs(Sx))
WB=S+normals(S,sF)*.0022; Bv,Bf,Bw=clip(WB,sF,sW,wb); Bv,Bf,Bw=tidy(Bv,Bf,Bw,.003); Bv=hug(Bv,Bf,.0062,np.ones(len(Bv)),60); Bv=edgesmooth(Bv,np.array(Bf)); Bv=pushout(Bv,Bf,.0060); Bv=edgesmooth(Bv,np.array(Bf),12); OUT['band']=(Bv,Bf,Bw)
# --- T-shirt: crew neck, short sleeves, hem hanging over the shorts
UA=[ix[n] for n in names if n.startswith(('upperarm','lowerarm','wrist','metacarpal','finger'))]
ax0,ax1=head['upperarm01.L'],head['lowerarm01.L']; adir=(ax1-ax0)/np.linalg.norm(ax1-ax0)
def along(V): return np.c_[abs(V[:,0]),V[:,1],V[:,2]]@adir-ax0@adir            # distance down the upper arm
def necky(V): return .612+.467*(V[:,1]+.085)+.028*np.minimum(abs(V[:,0])/.075,1.5)**2-V[:,2]
def teef(V,wa,sleeve=.142,hem=.112):
    return np.minimum(np.minimum(necky(V)*.8,(sleeve-along(V))+.5*(1-ss(.35,.8,wa))),V[:,2]-(hem+.014*np.clip(-V[:,1]/.1,-.6,1))+.5*(wa>.5))
def folds(V,seed=4):
    r=np.random.default_rng(seed); t=np.zeros(len(V))
    for i in range(16):
        a=np.radians(r.uniform(20,90)); b=r.uniform(-.5,.5); k=np.array([np.cos(a)*np.cos(b)*r.choice([-1,1]),np.sin(b)*.6,np.sin(a)]); k/=np.linalg.norm(k); lam=r.uniform(.045,.10); t+=np.sin(2*np.pi*(V@k)/lam+r.uniform(0,6.28)+1.6*np.sin(V@r.normal(0,14,3)))
    t/=2.6; return np.sign(t)*abs(t)**1.15
wa=sW[:,UA].sum(1); Q=.45*smooth(sV,12)+.55*smooth(sV,34); Q[:,:]=Q
sl=ss(.02,.13,along(sV))*ss(.3,.8,wa); low=ss(.36,.16,z)*(1-wa); armpit=np.exp(-((ax-.19)**2+(z-.44)**2)/.006)
gapT=.0085+.0075*low+.0085*sl+.0045*ss(.20,.12,z)*(1-wa)
fo=folds(sV)*(.0011+.0022*low+.0016*armpit+.0013*sl)*(1-.75*ss(.50,.58,z)*(1-sl))
Q=Q+normals(Q,sF)*(gapT+fo)[:,None]
fq=teef(Q,wa); Ev,Ef,Ew=clip(Q,sF,sW,fq); Ev,Ef,Ew=tidy(Ev,Ef,Ew,.0062); Ev=pushout(Ev,Ef,.0055)
# keep the shirt outside the shorts and waistband
sb=BVHTree.FromPolygons(np.vstack([OUT['shorts'][0]]).tolist(),OUT['shorts'][1].tolist()); At=adj(len(Ev),np.array(Ef))
for _ in range(5):
    dd=np.zeros_like(Ev)
    for i in np.nonzero((Ev[:,2]<WST+.02)&(abs(Ev[:,0])<.26))[0]:
        c,nn,_i,_d=sb.find_nearest(Ev[i].tolist())
        if c is not None and _d<.05:
            h=(Ev[i]-np.array(c))@np.array(nn)
            if h<.0045: dd[i]=np.array(nn)*(.0045-h)
    e=At@dd; m=np.linalg.norm(e,axis=1)>np.linalg.norm(dd,axis=1); dd[m]=.5*dd[m]+.5*e[m]; Ev+=dd
for _ in range(2): Ev=.6*Ev+.4*(At@Ev)
Ev=edgesmooth(Ev,np.array(Ef),60); OUT['tee']=(Ev,Ef,Ew)
# ribbed collar
C0=Q+normals(Q,sF)*(.0016); Cv,Cf,Cw=clip(C0,sF,sW,np.minimum(np.minimum(necky(C0)*.8+.0015,.0135-necky(C0)*.8),.2-ax)); Cv,Cf,Cw=tidy(Cv,Cf,Cw,.0026); Cv=pushout(Cv,Cf,.0074); Cv=edgesmooth(Cv,np.array(Cf),30); OUT['collar']=(Cv,Cf,Cw)
Bwa=W[:13380][:,UA].sum(1); COVER=teef(P[:13380],Bwa)                              # >0: skin under the shirt
# --- hidden body faces are dropped so skin cannot poke through
B=P[:13380]; bx,by,bz=B.T; bax=abs(bx)
noarm=(W[:13380][:,[ix[n] for n in names if 'arm' in n or 'wrist' in n or 'finger' in n or 'metac' in n]].sum(1)<.35)
under=np.zeros(len(B),bool); under|=COVER>np.where(Bwa>.5,.050,.036)
under|=(bz<WST-.028)&(bz>-.125)&(bax<.25)&noarm
shoeline=-.752
under|=(bz<shoeline-.004)
keep=[f for f in body if not all(under[i] for i in f)]
bV,bF,bu=sub(P,keep); OUT['body']=(bV,bF,W[bu]); OUT['body_full']=(B.copy(),body,W[:13380])
# --- shoes, socks
def wfoot(V,side):
    w=np.zeros((len(V),len(names))); t=ss(-.118,-.176,V[:,1])
    w[:,ix['toe2-1.'+side]]=t; w[:,ix['foot.'+side]]=1-t; return w
for side,sg in (('L',1),('R',-1)):
    m=(x*sg>0)
    U=smooth(sV,10)+0; nU=normals(U,sF)
    U=U+nU*.0085
    # roomier toe box
    tb=ss(-.12,-.2,y)*m; U[:,2]+=tb*.006*(sV[:,2]>-.80); U[:,1]-=tb*.006
    line=-.738+.020*ss(.0,.045,y)+.034*ss(-.03,-.062,y)*(y>-.12)
    f_u=np.where(m,line-z,-1)
    Uv,Uf,Uw=clip(U,sF,sW,f_u); Uv[:,2]=np.maximum(Uv[:,2],-.826); OUT['upper'+side]=(Uv,Uf,wfoot(Uv,side))
    # sole from the outline of the upper
    q=Uv[Uv[:,2]<-.775][:,:2]; h=q[ConvexHull(q).vertices]; 
    # resample outline evenly, smooth
    c=np.vstack([h,h[:1]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; n=120
    o=np.stack([np.interp(np.linspace(0,s[-1],n,endpoint=False),s,c[:,k]) for k in (0,1)],1)
    for _ in range(12): o=.5*o+.25*(np.roll(o,1,0)+np.roll(o,-1,0))
    cen=o.mean(0); on=np.stack([np.gradient(o[:,1]),-np.gradient(o[:,0])],1); on/=np.linalg.norm(on,axis=1,keepdims=True)
    if ((o-cen)*on).sum()<0: on=-on
    # slight waist under the arch
    ring=[(-.003,-.8125),(.0012,-.8135),(.0026,-.8175),(.0032,-.833),(.0018,-.8405),(-.002,-.8435),(-.009,-.8445)]
    v=[];
    for off,zz in ring:
        r=o+on*(off+.001); up=ss(-.17,-.225,r[:,1])*.014+ss(.03,.06,r[:,1])*.005
        v.append(np.c_[r,zz+up*(1 if zz<-.82 else .55)])
    v=np.vstack(v+[np.r_[cen,-.8445][None],np.r_[cen,-.806][None]]); f=[]
    for a in range(len(ring)-1):
        for b in range(n): p=a*n+b;q1=a*n+(b+1)%n; f+= [[p,q1,q1+n],[p,q1+n,p+n]]
    L=(len(ring)-1)*n
    # bottom as strips toward the centre line for clean bending
    for b in range(n): f+=[[L+b,L+(b+1)%n,len(ring)*n],[(b+1)%n,b,len(ring)*n+1]]
    f=np.array(f)
    N0=normals(v,f); 
    if ((v[:L+n]-np.r_[cen,-.825])*N0[:L+n]).sum()<0: f=f[:,::-1]
    OUT['sole'+side]=(v,f,wfoot(v,side))
    # sock
    K=smooth(sV,4)+normals(sV,sF)*.0035; f_k=np.where(m,np.minimum(np.minimum(-.672-z,z+.775),y+.072),-1)
    OUT['sock'+side]=clip(K,sF,sW,f_k)
    # laces across the instep
    lv=[];lf=[];tk=cKDTree(Uv); Un=normals(Uv,Uf)
    fx=np.median(Uv[(Uv[:,1]<-.05)&(Uv[:,1]>-.12)][:,0])
    for kk,yy in enumerate(np.linspace(-.068,-.122,6)):
        pts=[]
        for s_ in np.linspace(-1,1,13):
            xx=fx+s_*.021; cand=Uv[(abs(Uv[:,0]-xx)<.006)&(abs(Uv[:,1]-(yy+.004*s_*(-1)**kk))<.007)]
            if len(cand)==0: continue
            c_=cand[cand[:,2].argmax()]; pts.append([xx,yy+.004*s_*(-1)**kk,c_[2]+.0006])
        pts=np.array(pts)
        if len(pts)<5: continue
        for _ in range(3): pts[1:-1]=.5*pts[1:-1]+.25*(pts[2:]+pts[:-2])
        b0=len(lv)
        for p in pts:
            for a in np.linspace(0,2*np.pi,8,endpoint=False): lv.append(p+np.array([0,np.cos(a)*.0034,np.sin(a)*.0018]))
        for a in range(len(pts)-1):
            for b in range(8): p=b0+a*8+b;q1=b0+a*8+(b+1)%8; lf+=[[p,q1,q1+8],[p,q1+8,p+8]]
    lv=np.array(lv); OUT['lace'+side]=(lv,np.array(lf),wfoot(lv,side))
# --- eyes
eV,eI=mhclo(D+'eyes/high-poly/high-poly.mhclo',raw); ev0,eF,_,eUV,eFU=load_obj(D+'eyes/high-poly/high-poly.obj')
OUT['eyes']=(eV,eF,W[eI]); eyeuv=(eUV,eFU)
from collections import OrderedDict
hj=lambda n:(head[n],tail[n])
pickle.dump(dict(mesh=OUT,names=names,par=par,head=head,tail=tail,eyeuv=eyeuv,WST=WST,COVER=COVER,P=P,BF=BF,helpers={g:np.unique([i for f,gg in zip(F,G) if gg==g for i in f]) for g in set(G) if 'joint' not in g}),open('assets.pkl','wb'))
print({k:(len(v[0]),len(v[1])) for k,v in OUT.items()})
