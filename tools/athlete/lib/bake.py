"""Skin texture, normal map and soft shading for the light model."""
import numpy as np, pickle, ctypes, cv2, bpy, json, struct, os
from mathutils.bvhtree import BVHTree
import mhbody as mb
import hair as HR
FT=pickle.load(open('fit.pkl','rb')); G=FT['mesh']; B=FT['B']; Vf,Ff=FT['full']; bidx=FT['bidx']
rng=np.random.default_rng(1)
def vnorm(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V)
    for k in range(3): np.add.at(N,F[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
# ---------- ambient occlusion per vertex, standing pose
allV=[];allF=[];o=0
for k,g in G.items():
    if k=='eyes': continue
    allV.append(g['v']); allF.append(g['f']+o); o+=len(g['v'])
bvh=BVHTree.FromPolygons(np.vstack(allV).tolist(),np.vstack(allF).tolist())
u=rng.random((96,2)); r=np.sqrt(u[:,0]); th=2*np.pi*u[:,1]; HS=np.c_[r*np.cos(th),r*np.sin(th),np.sqrt(1-u[:,0])]
def ao(V,N,dist=.35,n=96):
    A=np.zeros(len(V))
    for i in range(len(V)):
        z=N[i]; a=np.array([1.,0,0]) if abs(z[0])<.8 else np.array([0,1.,0]); x=np.cross(a,z); x/=np.linalg.norm(x); y=np.cross(z,x); D=HS[:n]@np.stack([x,y,z]); p=(V[i]+z*.0025).tolist(); s=0
        for d in D.tolist():
            h=bvh.ray_cast(p,d,dist)[3]
            if h is not None: s+=1-(h/dist)**.6
        A[i]=1-s/n
    return A
# ---------- body: UVs from the open base mesh
P,F,Gp,raw,UV,FU=mb.build(mb.RECIPE); fu={tuple(f):u for f,g,u in zip(F,Gp,FU) if g=='body'}
AS=pickle.load(open('assets.pkl','rb')); COVER=AS['COVER']; body=AS['mesh']['body']; bf=[[int(bidx[i]) for i in f] for f in body[1]]
HIDE=lambda q:(q[:,2]<.184-.010*(q[:,1]<-.02))&(q[:,2]>-.080-.080*(abs(q[:,0])<.090))&(abs(q[:,0])<.25)          # a little further down between the legs
quads=[(l,fu[tuple(g)]) for l,g in zip(body[1],bf)]
Vb=np.asarray(body[0]); arm=np.zeros(len(Vb),bool); hid=HIDE(Vb)
cv_=COVER[bidx]; slv=(abs(Vb[:,0])>.215)&(Vb[:,2]<.62)
quads=[(l,t) for l,t in quads if not all(hid[i] for i in l) and not (np.mean([cv_[i] for i in l])>.030 and not any(slv[i] for i in l))]
key={}; vi=[];uv=[]; T=[]
for l,t in quads:
    c=[]
    for a,b in zip(l,t):
        k=(a,b)
        if k not in key: key[k]=len(vi); vi.append(a); uv.append(UV[b])
        c.append(key[k])
    T.append([c[0],c[1],c[2]])
    if len(c)==4: T.append([c[0],c[2],c[3]])
vi=np.array(vi); uv=np.array(uv); T=np.array(T); g=G['body']; bV=g['v'][vi]
# smooth normals from the complete body so seams and hidden parts leave no edge
FT3=np.array([t for f in Ff for t in ([f[0],f[1],f[2]],)+(([f[0],f[2],f[3]],) if len(f)==4 else ())]); NF=vnorm(Vf,FT3); bN=NF[bidx][vi]
# skin that clothing covers is tucked in a little, so its hidden edge never shows through the fabric
S3=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); cb=COVER[bidx][vi]; leg=S3(-.150,-.120,bV[:,2])*(bV[:,2]<.2)*(abs(bV[:,0])<.25); bV=bV-bN*(.011*S3(.001,.020,cb)+.006*leg*(cb<0))[:,None]
print('body',len(vi),'verts',len(T),'tris; uv range',uv.min(0).round(3),uv.max(0).round(3))
# ---------- fine version: subdivided, with the muscle forms sharpened
bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('h'); me.from_pydata(Vf.tolist(),[],[list(map(int,f)) for f in Ff]); ob=bpy.data.objects.new('h',me); bpy.context.scene.collection.objects.link(ob)
ul=me.uv_layers.new(name='uv'); ul.data.foreach_set('uv',np.array([UV[i] for f in Ff for i in fu[tuple(map(int,f))]],np.float32).ravel())
m=ob.modifiers.new('s','SUBSURF'); m.levels=2; e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); hv=np.zeros(len(e.vertices)*3); e.vertices.foreach_get('co',hv); hv=hv.reshape(-1,3); hf=np.array([list(p.vertices) for p in e.polygons]); hu=np.zeros(len(e.loops)*2,np.float32); e.uv_layers[0].data.foreach_get('uv',hu); hu=hu.reshape(-1,4,2)
hT=np.vstack([hf[:,[0,1,2]],hf[:,[0,2,3]]]); hU=np.vstack([hu[:,[0,1,2]],hu[:,[0,2,3]]])
import scipy.sparse as sp
E=np.vstack([hf[:,[0,1]],hf[:,[1,2]],hf[:,[2,3]],hf[:,[3,0]]]); n=len(hv); A=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); A.data[:]=1; A=sp.diags(1/np.asarray(A.sum(1)).ravel())@A
def sm(V,k):
    for _ in range(k): V=.5*V+.5*(A@V)
    return V
z=hv[:,2]; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
face=ss(.66,.72,z); hand=ss(.40,.47,abs(hv[:,0])); foot=ss(-.66,-.72,z); armz=ss(.20,.30,abs(hv[:,0]))*ss(.2,.3,z); mk=(1-face)*(1-.75*hand)*(1-foot)*(1-.55*armz)
s1=sm(hv,24); s2=sm(s1,90); d=(sm(hv,5)-s1)*.45+(s1-s2)*.62; nn=vnorm(hv,hT); hv2=hv+(d*nn).sum(1,keepdims=True)*nn*mk[:,None]
hN=vnorm(hv2,hT)
# ---------- rasterise into the texture
S=2048; L=ctypes.CDLL('./rast.so'); 
def rast(U,At,n):
    out=np.zeros((S*S,n),np.float32); mask=np.zeros(S*S,np.uint8); U=np.ascontiguousarray(U.reshape(-1,6),np.float32); At=np.ascontiguousarray(At,np.float32)
    L.rast(len(U),U.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),At.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),n,S,S,out.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),mask.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte))); return out,mask
# tangents of the light mesh, the same way three.js will rebuild them (per triangle from UV derivatives, averaged)
e1=bV[T[:,1]]-bV[T[:,0]]; e2=bV[T[:,2]]-bV[T[:,0]]; u1=uv[T[:,1]]-uv[T[:,0]]; u2=uv[T[:,2]]-uv[T[:,0]]; det=u1[:,0]*u2[:,1]-u2[:,0]*u1[:,1]; det=np.where(abs(det)<1e-12,1e-12,det)
tan=(e1*u2[:,1:2]-e2*u1[:,1:2])/det[:,None]; btn=(e2*u1[:,0:1]-e1*u2[:,0:1])/det[:,None]; Tn=np.zeros_like(bV); Bn=np.zeros_like(bV)
for k in range(3): np.add.at(Tn,T[:,k],tan); np.add.at(Bn,T[:,k],btn)
Tn-=bN*(Tn*bN).sum(1,keepdims=True); Tn/=np.maximum(np.linalg.norm(Tn,axis=1,keepdims=True),1e-12); hd=np.sign((np.cross(bN,Tn)*Bn).sum(1)); hd[hd==0]=1
print('ao...'); aoF=ao(Vf,NF); np.save('ao_body.npy',aoF)
lowA=np.c_[bN,Tn,hd,bV,aoF[bidx][vi]]; lo,lm=rast(uv[T],lowA[T].reshape(-1,lowA.shape[1]),lowA.shape[1])
hi,hm=rast(hU,hN[hT].reshape(-1,3),3)
nz=lambda a:a/np.maximum(np.linalg.norm(a,axis=1,keepdims=True),1e-9)
n_,t_=nz(lo[:,:3]),nz(lo[:,3:6]); b_=np.cross(n_,t_)*np.sign(lo[:,6:7]); H=nz(hi); ok=(lm>0)&(hm>0)
tn=np.zeros((S*S,3)); tn[:,2]=1; tn[ok]=np.c_[(H*t_).sum(1),(H*b_).sum(1),(H*n_).sum(1)][ok]; bad=tn[:,2]<.3; tn[bad]=[0,0,1]; print('normal deviation deg mean',np.degrees(np.arccos(np.clip(tn[ok][:,2],-1,1))).mean().round(2))
pos=lo[:,7:10]; aoT=lo[:,10]
# ---------- skin tone (gray): faint variation, lips, areolae, brows
def noise(p,f,o=4):
    v=np.zeros(len(p)); amp=1; tot=0
    for k in range(o):
        g3=rng.random((40,40,40)).astype(np.float32); q=(p*f*2**k)%39; i=np.floor(q).astype(int); w=q-i; w=w*w*(3-2*w); j=np.minimum(i+1,39); c=0
        for a in(0,1):
            for b in(0,1):
                for d_ in(0,1): c=c+g3[(j if a else i)[:,0],(j if b else i)[:,1],(j if d_ else i)[:,2]]*(w[:,0] if a else 1-w[:,0])*(w[:,1] if b else 1-w[:,1])*(w[:,2] if d_ else 1-w[:,2])
        v+=amp*c; tot+=amp; amp*=.55
    return v/tot
alb=np.ones(S*S); q=lm>0; pq=pos[q]; x,y,zz=pq.T; ax=abs(x)
t=1+.16*(noise(pq,14)-.5)+.07*(noise(pq,70,3)-.5)
el=lambda cx,cz,rx_,rz:np.clip(1-np.sqrt(((x-cx)/rx_)**2+((zz-cz)/rz)**2),0,1)
t*=1-.26*ss(0,.35,el(0,.745,.026,.0125))*(y<-.135)                       # lips
# areolae: most forward chest point on each side
c=Vf[(abs(abs(Vf[:,0])-.105)<.02)&(Vf[:,2]>.40)&(Vf[:,2]<.47)&(Vf[:,1]<-.09)]; c0=c[c[:,1].argmin()] if len(c) else np.array([.105,-.14,.43]); cx,cz=abs(c0[0]),c0[2]; print('areola at',cx.round(3),cz.round(3))
rr=np.sqrt((ax-cx-.012)**2+(zz-cz)**2); t*=1-.30*ss(.0135,.0105,rr)*(y<-.08)
t*=1-.10*ss(.66,.74,zz)*0
alb[q]=t*(.42+.58*np.clip(aoT[q],0,1)**1.15)                              # occlusion shading goes into the tone
img=(np.clip(alb,0,1.25)/1.25); 
# brows: draw each hair into the texture through the nearest triangle
st=HR.strands()[2][0]; kb=BVHTree.FromPolygons(bV.tolist(),T.tolist()); canvas=(img.reshape(S,S)*255).astype(np.uint8); mm=(lm>0).astype(np.uint8).reshape(S,S)
bk=cv2.dilate(canvas,np.ones((9,9),np.uint8)); canvas=np.where(mm>0,canvas,bk); ov=np.zeros((S*2,S*2),np.uint8)
for s in st:
    pts=[]
    for p in s:
        c_,n__,i,d__=kb.find_nearest(p.tolist()); a,b,c3=bV[T[i]]; M_=np.stack([b-a,c3-a],1); w=np.linalg.lstsq(M_,np.array(c_)-a,rcond=None)[0]; U=uv[T[i]]; pts.append(U[0]*(1-w.sum())+U[1]*w[0]+U[2]*w[1])
    pts=np.array(pts)
    if np.abs(np.diff(pts,axis=0)).max()<.02: cv2.polylines(ov,[np.round(np.c_[pts[:,0]*S*2,(1-pts[:,1])*S*2]*16).astype(np.int32)],False,255,2,cv2.LINE_AA,4)
ov=cv2.resize(ov,(S,S),interpolation=cv2.INTER_AREA).astype(np.float32)/255; canvas=(canvas*(1-.86*np.clip(ov*1.3,0,1))).astype(np.uint8)
cv2.imwrite('skin.jpg',canvas,[cv2.IMWRITE_JPEG_QUALITY,86])
nm=((tn*.5+.5)*255).round().astype(np.uint8).reshape(S,S,3); msk=(ok).reshape(S,S).astype(np.uint8); bk=nm.copy()
for _ in range(6): d2=cv2.dilate(bk,np.ones((3,3),np.uint8)); g2=cv2.dilate(msk,np.ones((3,3),np.uint8)); bk=np.where((msk==0)[...,None]&(g2>0)[...,None],d2,bk); msk=g2
nm=cv2.resize(bk,(1024,1024),interpolation=cv2.INTER_AREA); cv2.imwrite('normal.jpg',nm[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,88,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
R={'body':dict(v=bV,n=bN,uv=uv,f=T,j=g['j'][vi],w=g['w'][vi])}
for k,g in G.items():
    if k=='body': continue
    v,f=g['v'],g['f']; N=vnorm(v,f)
    if k in('collar',): N=g['n0']
    if k=='shorts': f=f[~(v[f][:,:,2]>.140).all(1)]
    if k.startswith('upper'): f=f[~(v[f][:,:,2]<-.813).all(1)]
    if k=='eyes':
        # outer shell only; iris and pupil by angle from straight ahead
        import scipy.sparse.csgraph as cg; n=len(v); C=cg.connected_components(sp.coo_matrix((np.ones(len(f)*3),(np.r_[f[:,0],f[:,1],f[:,2]],np.r_[f[:,1],f[:,2],f[:,0]])),(n,n)),directed=False)[1]; col=np.zeros(n); keepf=np.zeros(len(f),bool)
        for sgn in(1,-1):
            cs=[c for c in np.unique(C) if (v[C==c][:,0].mean()*sgn)>0]; big=max(cs,key=lambda c:np.ptp(v[C==c],axis=0).max()+ (C==c).sum()*1e-6); q=C==big; cen=(v[q].max(0)+v[q].min(0))/2; dr=v[q]-cen; dr/=np.linalg.norm(dr,axis=1,keepdims=True); an=np.degrees(np.arccos(np.clip(-dr[:,1],-1,1))); col[q]=np.where(an<11,.01,np.where(an<25,.07,.42)); keepf|=q[f[:,0]]
        f=f[keepf]; us=np.unique(f); m_=-np.ones(n,int); m_[us]=np.arange(len(us)); R[k]=dict(v=v[us],n=vnorm(v,g['f'])[us],f=m_[f],j=g['j'][us],w=g['w'][us],c=col[us])
    else:
            a=ao(v,N,.25,48); c_=np.clip(.35+.65*a,0,1)
            if k=='shorts':
                e_=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); n_v=len(v); Q_=sp.coo_matrix((np.ones(2*len(e_)),(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),(n_v,n_v)).tocsr(); Q_.data[:]=1; Q_=sp.diags(1/np.maximum(np.asarray(Q_.sum(1)).ravel(),1))@Q_; c_=np.maximum(c_,.80); N=N.copy()
                for _ in range(4): c_=.5*c_+.5*(Q_@c_); N=.5*N+.5*(Q_@N)
                # between the legs both sides are shaded like the cloth in front of or behind them, so no dark notch opens up when the thighs part widely
                z_=v[:,2]; k_=(1-np.clip((abs(v[:,0])-.012)/.045,0,1))*np.clip((.035-z_)/.02,0,1)*np.clip((z_+.13)/.05,0,1); k_=(k_*k_*(3-2*k_))[:,None]; y0=np.median(v[abs(v[:,0])<.05][:,1]); fb=np.clip((v[:,1]-y0)/.05,-1,1); side_=np.stack([0*fb,np.where(abs(fb)<.35,np.where(fb<0,-.35,.35),fb),-.55+0*fb],1); side_/=np.linalg.norm(side_,axis=1,keepdims=True); N=N*(1-k_)+side_*k_
                N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
            R[k]=dict(v=v,n=N,f=f,j=g['j'],w=g['w'],c=c_)
pickle.dump(R,open('light.pkl','wb')); print({k:(len(r['v']),len(r['f'])) for k,r in R.items()},'total tris',sum(len(r['f']) for r in R.values()))
