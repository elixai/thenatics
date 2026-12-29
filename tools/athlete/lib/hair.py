import numpy as np, pickle, bpy
from scipy.spatial import cKDTree
D=pickle.load(open('assets.pkl','rb')); V,F,W=D['mesh']['body_full']
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def hairline(y): return np.interp(y,[-.16,-.14,-.118,-.098,-.086,-.079,-.062,-.052,-.02,-.005,.02,.06],[.885,.881,.879,.868,.852,.800,.796,.828,.830,.790,.762,.755])
def fh(p):   # scalp hair coverage
    x,y,z=p.T; ax=abs(x); m=ss(-.005,.010,z-hairline(y)); ear=(ax>.0735)&(y>-.066)&(y<.0)&(z<.832); return m*(~ear)*(z>.74)
def fb(p):   # beard coverage
    x,y,z=p.T; ax=abs(x)
    cheek=np.interp(y,[-.155,-.145,-.12,-.09,-.078],[.7485,.753,.757,.772,.80]); m=ss(.004,-.004,z-cheek)*(y<-.060)*(z>.690)*ss(-.055,-.068,y)
    lips=(ax<.0245)&(z>.7335)&(z<.7575)&(y<-.140); m=m*(~lips)
    mus=(ax<.026)&(z>=.7565)&(z<.7675)&(y<-.145); m=np.maximum(m,mus*1.)
    return m*(ax<.08)
def browmask(p):
    x,y,z=p.T; ax=abs(x); c=np.interp(ax,[.010,.020,.034,.046,.053],[.8335,.8365,.8405,.8395,.8345]); w=np.interp(ax,[.010,.03,.053],[.0040,.0036,.0014]); return (abs(z-c)<w)&(ax>.010)&(ax<.053)&(y<-.10)
def strands(seed=3):
    r=np.random.default_rng(seed); f=[t for q in F for t in ([q[0],q[1],q[2]],[q[0],q[2],q[3]]) if V[q].mean(0)[2]>.68 and abs(V[q].mean(0)[0])<.1]; f=np.array(f)
    a=V[f[:,1]]-V[f[:,0]];b=V[f[:,2]]-V[f[:,0]];n=np.cross(a,b);A=np.linalg.norm(n,axis=1)/2;n/=2*A[:,None]+1e-12
    vn=np.zeros_like(V)
    for k in range(3): np.add.at(vn,f[:,k],n*A[:,None])
    vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12
    def samp(N):
        i=r.choice(len(f),N,p=A/A.sum()); u=r.random((N,2)); q=u.sum(1)>1; u[q]=1-u[q]; w=np.c_[1-u.sum(1),u]
        return (V[f[i]]*w[:,:,None]).sum(1),(lambda q:q/np.linalg.norm(q,axis=1,keepdims=True))((vn[f[i]]*w[:,:,None]).sum(1))
    out=[]
    def make(p,n,L,dirn,rad,bend=.3,jit=.25,seg=4):
        d=n*.75+dirn+r.normal(0,jit,p.shape); d/=np.linalg.norm(d,axis=1,keepdims=True); t=np.linspace(0,1,seg)[None,:,None]
        c=dirn+r.normal(0,jit*.6,p.shape)-n*.15
        out.append((p[:,None]-n[:,None]*.0012+d[:,None]*t*L[:,None,None]+c[:,None]*t*t*L[:,None,None]*bend,np.full((len(p),seg),rad)*np.linspace(1,.45,seg)))
    p,n=samp(90000); m=fh(p)>r.random(len(p)); p,n=p[m],n[m]; topw=ss(.836,.900,p[:,2]); L=.0028+.0145*topw*(.75+.5*r.random(len(p))); keep=r.random(len(p))<(1-.62*topw); p,n,L,topw=p[keep],n[keep],L[keep],topw[keep]
    g=topw[:,None]; dirn=g*np.array([0,-.75,.10])+(1-g)*np.array([0,.02,-.45]); make(p,n,L,dirn*1.,.00030)
    p,n=samp(120000); m=fb(p)*.55>r.random(len(p)); make(p[m],n[m],.0035+.0025*r.random(m.sum()),np.tile([0,-.05,-.8],(m.sum(),1)),.00022)
    p,n=samp(400000); m=browmask(p); q=p[m]; k=min(len(q),700); q,nn=q[:k],n[m][:k]; make(q,nn*.25,.0050+.002*r.random(k),np.c_[np.sign(q[:,0])*.9,np.full(k,.35),np.full(k,.12)],.00026,jit=.12)
    print('strands',[len(o[0]) for o in out]); return out
def build(material,only=(0,1,2)):
    objs=[]
    for i,(P,R) in enumerate(strands()):
        if i not in only: continue
        c=bpy.data.hair_curves.new(f'hair{i}'); c.add_curves([P.shape[1]]*len(P))
        c.attributes['position'].data.foreach_set('vector',P.astype(np.float32).ravel())
        a=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',R.astype(np.float32).ravel())
        c.materials.append(material); o=bpy.data.objects.new(f'hair{i}',c); bpy.context.scene.collection.objects.link(o); objs.append(o)
    return objs
