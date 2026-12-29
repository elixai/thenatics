"""How his clothes give when both thighs come up to his chest: the front of the shirt gathers above his lap instead of hanging
through his legs, and the seam between the legs of the shorts stays smooth. Stored as one shape ('tuck') that the site blends in
with the angle of his hips (viewer.ts, TUCK). Adds it to light.pkl."""
import sys; sys.argv=['x']
from skin import *; from pose import nz; import rig,pickle,scipy.sparse as sp
reset(64,64,1); athlete(); prep()
LT=pickle.load(open('light.pkl','rb')); B=pickle.load(open('fit.pkl','rb'))['B']; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
R,H=rig.solve2(rig.seat_io(0)); RR=np.stack([R[b] for b in B]); TT=np.stack([H[b]-R[b]@po.head[b] for b in B])
def flexion(R,H): return [np.degrees(np.arccos(np.clip(nz(H['lowerleg01.'+s]-H['upperleg01.'+s])@(R['root']@np.array([0,0,-1.])),-1,1))) for s in 'LR']
blend=lambda g:np.einsum('vk,vkij->vij',g['w'],RR[g['j']]); place=lambda g:np.einsum('vij,vj->vi',blend(g),g['v'])+np.einsum('vk,vki->vi',g['w'],TT[g['j']])
def adj(F,n):
    E=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); A=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); A.data[:]=1; return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def vnorm(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V)
    for k in range(3): np.add.at(N,F[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
full=deform_pose(R,H,1,None)['_full']; body=BVHTree.FromPolygons(full.tolist(),D['BF'])
def finish(g,q0,q1):
    """from the tucked pose back to how he stands, positions and shading"""
    M_=blend(g); Mt=M_.transpose(0,2,1); Bi=Mt@np.linalg.inv(M_@Mt+.02*np.eye(3)); a,b=vnorm(q0,g['f']),vnorm(q1,g['f']); g['d']=np.einsum('vij,vj->vi',Bi,q1-q0); g['dn']=np.einsum('vij,vj->vi',Bi,b-a); g['dn'][np.linalg.norm(g['d'],axis=1)<1e-5]*=0
    print('largest shift mm',(np.linalg.norm(g['d'],axis=1).max()*1000).round(1),'points moved',int((np.linalg.norm(g['d'],axis=1)>1e-4).sum()))
# the shorts between the legs
g=LT['shorts']; v=g['v']; q0=place(g); A=adj(g['f'],len(v)); m=(1-ss(.030,.085,abs(v[:,0])))*(1-ss(.085,.125,v[:,2]))*ss(-.150,-.075,v[:,2]); q1=q0.copy()
for _ in range(160): q1=q1+(A@q1-q1)*(m*.95)[:,None]
for i in np.nonzero(m>.01)[0]:
    c,n,_,d=body.find_nearest(q1[i].tolist())
    if c is not None and d<.03:
        h=(q1[i]-np.array(c))@np.array(n)
        if h<.006: q1[i]+=np.array(n)*(.006-h)*min(1,2*m[i])
for _ in range(3): q1=q1+(A@q1-q1)*(m*.6)[:,None]
finish(g,q0,q1)
# the front of the shirt goes up over his lap and in against his belly
g=LT['tee']; v=g['v']; q0=place(g); front=ss(.000,-.075,v[:,1]); lo=ss(.285,.215,v[:,2])*(abs(v[:,0])<.27); k=front*lo
t=v.copy(); t[:,2]=np.maximum(v[:,2],.205+.45*(v[:,2]-.205)); out=v[:,:2]-[0,-.01]; t[:,:2]=[0,-.01]+out*np.array([.80,.40]); rest=v+(t-v)*k[:,None]
g2=dict(g,v=rest); finish(g,q0,place(g2)); g['d']=(rest-v)
print('hips bent',np.round(flexion(R,H)),'degrees here; for comparison: squat',np.round(flexion(*rig.solve2(rig.squat(1.7)))),'pike',np.round(flexion(*rig.solve2(rig.pike(0)))),'bench dip',np.round(flexion(*rig.solve2(rig.bench_dip(.95)))))
pickle.dump(LT,open('light.pkl','wb'))
