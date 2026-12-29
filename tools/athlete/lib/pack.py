"""Writes the light model and one animation file per movement (glTF binary)."""
import numpy as np, pickle, json, struct, cv2, os
from scipy.spatial.transform import Rotation as Ro
R=pickle.load(open('light.pkl','rb')); FT=pickle.load(open('fit.pkl','rb')); CL=pickle.load(open('clips.pkl','rb')); B=FT['B']; par=FT['par']; head=FT['head']; bi={b:i for i,b in enumerate(B)}
C=np.array([[1,0,0],[0,0,1],[0,-1,0]],float); cv=lambda V:np.asarray(V)@C.T
class G:
    def __init__(s): s.b=bytearray(); s.j=dict(asset=dict(version='2.0',generator='thenatics'),buffers=[{}],bufferViews=[],accessors=[],nodes=[],scenes=[dict(nodes=[])],scene=0)
    def view(s,data,target=None):
        while len(s.b)%4: s.b.append(0)
        v=dict(buffer=0,byteOffset=len(s.b),byteLength=len(data)); 
        if target: v['target']=target
        s.b+=data; s.j['bufferViews'].append(v); return len(s.j['bufferViews'])-1
    def acc(s,A,typ,target=None,norm=False,mm=False):
        A=np.ascontiguousarray(A); ct={'float32':5126,'uint16':5123,'uint8':5121,'int16':5122,'uint32':5125,'int8':5120}[str(A.dtype)]; a=dict(bufferView=s.view(A.tobytes(),target),componentType=ct,count=len(A),type=typ)
        if norm: a['normalized']=True
        if mm: a['min']=np.atleast_1d(A.min(0)).astype(float).tolist(); a['max']=np.atleast_1d(A.max(0)).astype(float).tolist()
        s.j['accessors'].append(a); return len(s.j['accessors'])-1
    def save(s,p):
        while len(s.b)%4: s.b.append(0)
        s.j['buffers'][0]['byteLength']=len(s.b); js=json.dumps(s.j,separators=(',',':')).encode(); js+=b' '*(-len(js)%4)
        open(p,'wb').write(struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(s.b))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(s.b),0x004E4942)+bytes(s.b)); return os.path.getsize(p)
safe=lambda b:b.replace('.','_')
def skeleton(g):
    base=len(g.j['nodes'])
    for b in B: g.j['nodes'].append(dict(name=safe(b),translation=cv(head[b]-(head[par[b]] if par[b] else 0)).round(6).tolist()))
    for b in B:
        if par[b]: g.j['nodes'][base+bi[par[b]]].setdefault('children',[]).append(base+bi[b])
        else: g.j['scenes'][0]['nodes'].append(base+bi[b])
    return base
# ---------------- character
s=cv2.imread('skin.jpg',0).astype(float)/255; e=np.where(s<=.0031308,12.92*s,1.055*s**(1/2.4)-.055); cv2.imwrite('skin_s.jpg',(e*255).round().astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,84])
g=G(); b0=skeleton(g); 
g.j['materials']=[dict(name='skin',pbrMetallicRoughness=dict(baseColorFactor=[.30,.30,.30,1],metallicFactor=0,roughnessFactor=.56)),dict(name='gear',doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.82))]
def prim(v,n,f,j,w,mat,uv=None,c=None,hem=None,shape=None):
    wq=np.round(w*255).astype(int); wq[np.arange(len(w)),w.argmax(1)]+=255-wq.sum(1); j=np.where(wq>0,j,0)
    a=dict(POSITION=g.acc(cv(v).astype(np.float32),'VEC3',34962,mm=True),NORMAL=g.acc(cv(n).astype(np.float32),'VEC3',34962),JOINTS_0=g.acc(j.astype(np.uint8),'VEC4',34962),WEIGHTS_0=g.acc(wq.astype(np.uint8),'VEC4',34962,norm=True))
    if uv is not None: a['TEXCOORD_0']=g.acc(np.c_[uv[:,0],1-uv[:,1]].astype(np.float32),'VEC2',34962)
    if c is not None: a['COLOR_0']=g.acc((np.c_[c,c,c,np.ones(len(c)) if hem is None else 1-hem]*65535).round().astype(np.uint16),'VEC4',34962,norm=True)
    o=dict(attributes=a,indices=g.acc(f.ravel().astype(np.uint16),'SCALAR',34963),material=mat)
    if shape is not None: o['targets']=[dict(POSITION=g.acc(cv(shape[0]).astype(np.float32),'VEC3',34962,mm=True),NORMAL=g.acc(np.clip(cv(shape[1]),-1,1).astype(np.float32),'VEC3',34962))]
    return o
r=R['body']; body=prim(r['v'],r['n'],r['f'],r['j'],r['w'],0,uv=r['uv'])
base=dict(shorts=.040,tee=.0115,collar=.017,upperL=.052,upperR=.052,soleL=.74,soleR=.74,laceL=.72,laceR=.72,sockL=.52,sockR=.52,eyes=1); acc=[[] for _ in range(9)]; o=0; R.pop('flex',None)
for k,q in R.items():
    if k=='body': continue
    for a,x in zip(acc,(q['v'],q['n'],q['f']+o,q['j'],q['w'],q['c']*base[k],np.clip((.33-q['v'][:,2])/.10,0,1)*(abs(q['v'][:,0])<.27)*.5 if k=='tee' else np.zeros(len(q['v'])),q.get('d',0*q['v']),q.get('dn',0*q['v']))): a.append(x)
    o+=len(q['v'])
v,n,f,j,w,c,hm,d,dn=[np.concatenate(a) for a in acc]; gear=prim(v,n,f,j,w,1,c=c,hem=hm,shape=(d,dn))   # hem: how far the lower shirt is drawn in front of the shorts (alpha of the vertex color)
ibm=np.tile(np.eye(4),(len(B),1,1)); ibm[:,:3,3]=-cv(np.stack([head[b] for b in B])); g.j['skins']=[dict(joints=[b0+i for i in range(len(B))],inverseBindMatrices=g.acc(ibm.transpose(0,2,1).reshape(-1,16).astype(np.float32),'MAT4'),skeleton=b0+bi['root'])]
g.j['meshes']=[dict(name='body',primitives=[body]),dict(name='gear',primitives=[gear],weights=[0],extras=dict(targetNames=['tuck']))]
for i,nm in enumerate(('body','gear')): g.j['nodes'].append(dict(name=nm,mesh=i,skin=0)); g.j['scenes'][0]['nodes'].append(len(g.j['nodes'])-1)
print('athlete raw',g.save('athlete_raw.glb'))
# ---------------- the weighted vest, on the same bones
r=pickle.load(open('vest.pkl','rb')); g=G(); b0=skeleton(g); g.j['materials']=[dict(name='vest',doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.78))]
ibm=np.tile(np.eye(4),(len(B),1,1)); ibm[:,:3,3]=-cv(np.stack([head[b] for b in B])); vest=prim(r['v'],r['n'],r['f'],r['j'],r['w'],0,c=r['c'])
g.j['skins']=[dict(joints=[b0+i for i in range(len(B))],inverseBindMatrices=g.acc(ibm.transpose(0,2,1).reshape(-1,16).astype(np.float32),'MAT4'),skeleton=b0+bi['root'])]; g.j['meshes']=[dict(name='vest',primitives=[vest])]; g.j['nodes'].append(dict(name='vest',mesh=0,skin=0)); g.j['scenes'][0]['nodes'].append(len(g.j['nodes'])-1); print('vest raw',g.save('vest_raw.glb'))
# ---------------- one small file per exercise
for name,cl in CL.items():
    g=G(); b0=skeleton(g); N=len(cl['R']); ti=np.linspace(0,cl['d'],N); tA=g.acc(ti.astype(np.float32),'SCALAR',mm=True); t1=g.acc(np.array([0],np.float32),'SCALAR',mm=True); ch=[];sa=[]
    for i,b in enumerate(B):
        Rw=C@cl['R'][:,i]@C.T; Hw=cv(cl['H'][:,i])
        if par[b]: p=bi[par[b]]; Rp=C@cl['R'][:,p]@C.T; q=Ro.from_matrix(np.einsum('fji,fjk->fik',Rp,Rw)).as_quat(); tr=np.einsum('fji,fj->fi',Rp,Hw-cv(cl['H'][:,p]))
        else: q=Ro.from_matrix(Rw).as_quat(); tr=Hw
        for k in range(1,N):
            if q[k]@q[k-1]<0: q[k]=-q[k]
        for path,A,tol in (('rotation',q,2e-4),('translation',tr,2e-4)):
            rest=np.array([0,0,0,1.]) if path=='rotation' else cv(head[b]-(head[par[b]] if par[b] else 0)); const=np.abs(A-A[0]).max()<tol
            if path=='translation' and const and np.abs(A[0]-rest).max()<tol: pass     # still written: a blended clip must bring the joint home
            X=A[:1] if const else A
            if path=='rotation': oa=g.acc((X*32767).round().astype(np.int16),'VEC4',norm=True)
            else: oa=g.acc(X.astype(np.float32),'VEC3')
            sa.append(dict(input=t1 if const else tA,output=oa,interpolation='LINEAR')); ch.append(dict(sampler=len(sa)-1,target=dict(node=b0+i,path=path)))
    g.j['animations']=[dict(name=name,channels=ch,samplers=sa)]; g.save(f'glb/{name}.glb')
