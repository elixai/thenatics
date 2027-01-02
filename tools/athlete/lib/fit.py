"""Fit a standard 4-influence skin to the full-quality deformation over all exercises."""
from skin import *; import json,multiprocessing,subprocess,pickle,time,os,sys
from scipy.optimize import nnls
import scene
reset(64,64,1); athlete(); prep()
par=po.par; names=po.names
def keep(n):
    if n.startswith(('finger','spine','neck','clavicle','shoulder01','upperarm','lowerarm','wrist','upperleg','lowerleg01','foot')) or n in('root','head','toe2-1.L','toe2-1.R'): return n
    if n.startswith('toe'): return 'toe2-1.'+n[-1]
    return keep(par[n])
MAP={n:keep(n) for n in names}; B=[n for n in names if MAP[n]==n]; bi={b:i for i,b in enumerate(B)}
def bpar(b): q=par[b]; return MAP[q] if q else None
print('bones',len(B))
A=np.zeros((len(names),len(B)))
for i,n in enumerate(names): A[i,bi[MAP[n]]]=1
def bonepose(name,p,R,H):
    off=offsets(name,p,R,H); H=dict(H)
    if off is not None:
        for b in B:
            if b.startswith('finger'): H[b]=H[b]+np.array([0,0,off[po.ix[b]]])
    return R,H
def tracks(only=()):
    """only: the movements that changed or are new; the others are taken from the last time"""
    want=[n for n in rig.CLIPS if n in only] if only else list(rig.CLIPS); lost=set(only)-set(want)
    if lost: sys.exit('no such movement: '+', '.join(sorted(lost)))
    if only and not os.path.exists('clips.pkl'): sys.exit('build all movements once first')
# ---- bone tracks of every clip
    FAST={'explosive-curtsy-lunges','high-leg-raise-pull-up','leg-raises-on-dip-bars-weighted-vest','butterflies','high-knee-raises-weighted-vest','hanging-knee-raises-weighted-vest','hanging-switching-knee-raises-weighted-vest','high-knee-raises-dip-bars','standing-knee-crunches','star-crunches','reverse-lunge-knee-raise','push-up-knee-raise','high-knee-raise-pull-up','straddle-planche-lean-kicks','side-hops','hanging-corner-raises','hanging-corner-raises-weighted-vest','jumping-commando-pull-ups','to-commando-hang','plank-side-to-side-weighted-vest','shoulder-to-shoulder','shoulder-to-shoulder-weighted-vest','push-up-pumps','explosive-knee-push-ups','incline-explosive-push-ups','incline-explosive-negative-push-ups','diamond-to-regular-push-ups','diamond-to-regular-push-up-weighted-vest','diamond-to-regular-push-ups-across','diamond-to-regular-push-up-across-weighted-vest','squat-lunge','squat-lunge-dumbbells','squat-lunge-weighted-vest','elevated-pike-shoulder-taps','elevated-pike-shoulder-taps-weighted-vest','handstand-shoulder-tap','handstand-shoulder-taps-weighted-vest','shoulder-taps','pike-shoulder-taps','switching-lunges','switching-lunges-dumbbells','switching-lunges-weighted-vest','russian-twist','russian-twists-weighted-vest','russian-twists-resistance-band','explosive-australian-pull-ups','explosive-australian-pull-ups-open-and-closed','plank-in-and-outs','plank-in-and-out-and-open-and-closed','switching-mountain-climbers','to-hang','burpees','butt-kicks','high-knee-taps','jumping-jacks','mountain-climbers','half-burpees','jump-squats','jump-pull-ups'}      # recorded at 30 frames per second instead of 24
    global track
    def track(n):
        f,d=rig.CLIPS[n]; N=int(round(d*(30 if n in FAST else 24))); fr=[]
        for i in range(N+1):
            t=min(i*d/N,d-1e-6) if n.startswith('to-') else (i%N)*d/N; p=f(t); R,H=bonepose(n,p,*rig.solve2(p)); fr.append((np.stack([R[b] for b in B]),np.stack([H[b] for b in B])))
        return dict(d=d,R=np.stack([x[0] for x in fr]),H=np.stack([x[1] for x in fr]))
    with multiprocessing.get_context('fork').Pool() as pool: CL=dict(zip(want,pool.map(track,want,chunksize=1)))          # one movement per processor
    if only: new,old=CL,pickle.load(open('clips.pkl','rb')); CL={n:new.get(n) or old[n] for n in rig.CLIPS if n in new or n in old}
    pickle.dump(CL,open('clips.pkl','wb')); print({k:v['R'].shape for k,v in CL.items()})
if sys.argv[1:2]==['moves']: tracks(sys.argv[2:]); sys.exit()          # his body and clothes stay as they are
# sample poses
COUNT={'high-side-plank-raises':14,'reverse-plank':2,'high-leg-raise-pull-up':14,'explosive-curtsy-lunges':14,'lateral-lunge-and-curtsy-lunge':14,'alternating-curtsy-lunge':14,'curtsy-lunges-dumbbell':14,'corner-raises-dip-bar':12,'dragon-flag-hip-raises':10,'hip-raises':10,'to-bench-hold':14,'to-box-reverse':12,'hanging-l-sit-hold':2,'hanging-tuck-l-sit-hold':2,'butterflies':14,'to-reverse-hang':14,'to-straddle':12,'side-to-side-hanging-knee-raises':12,'standing-side-crunches':16,'standing-knee-crunches':10,'straddle-planche-lean-raises':10,'single-leg-romanian-deadlift-and-knee-raises':10,'incline-push-up-knee-raise':12,'push-up-knee-raise':12,'planche-lean-hold':2,'full-planche-lean-hold-dip-bars':2,'legs-down-hold':2,'hanging-bar-crunches':6,'hanging-bar-crunches-weighted-vest':6,'superman-pumps':10,'reverse-australian-chin-up':8,'to-reverse-bar-chin':10,'advanced-reverse-australian-chin-up':9,'to-bars-behind':9,'jump-negative-dips':14,'box-squats':12,'high-plank-hold':2,'pull-ups':6,'dips':6,'tricep-extension':4,'wall-walks':24,'to-support':8,'switching-mountain-climbers':10,'bicycles':16,'hanging-scapula-retractions':5,'to-lying':14,'to-hang':8,'burpees':20,'butt-kicks':10,'high-knee-taps':10,'stand':2,'squats':12,'push-ups':10,'90-degree-hold-toe-taps':12,'to-plank':14,'jumping-jacks':12,'mountain-climbers':12,'plank-knees-to-elbow':12,'half-burpees':16,'low-plank-to-high-plank':12,'jump-squats':9,'jump-pull-ups':15,'pike-push-up':6,'tuck-l-sit-hold':1,'to-forearm-plank':3,'to-pike':4,'to-tuck-hold':10,
       'plank-in-and-outs':8,'plank-in-and-out-and-open-and-closed':8,'seated-in-and-outs':6,'seated-in-and-out-dumbbell':3,'seated-in-and-outs-resistance-band':3,'seated-in-and-outs-weighted-vest':0,'beginner-bench-dips':2,'bench-dips':4,'supinated-bench-dips':4,'elevated-bench-dips':4,'one-arm-bench-dips':4,'elevated-bench-dip-lean-hold':1,
       'elevated-pike-push-up':4,'elevated-diamond-pike-push-up':4,'elevated-diamond-pike-push-ups-and-hold':0,'elevated-wide-pike-push-up':4,'elevated-pseudo-push-ups-to-pike-press':8,
       'australian-pull-ups':4,'australian-pull-ups-close-grip':2,'australian-pull-ups-weighted-vest':0,'australian-pull-up-close-grip-weighted-vest':0,'australian-pull-ups-archer-weighted-vest':0,'australian-pull-ups-wide-and-shoulder-and-closed-grip-weighted-vest':0,'wide-australian-pull-ups':3,'half-australian-pull-ups-bottom-half':0,'half-australian-pull-up-top-half':0,'archer-australian-pull-ups':4,'explosive-australian-pull-ups':2,'explosive-australian-pull-ups-open-and-closed':0,'commando-australian-pull-ups':2,'australian-pull-up-wide-and-shoulder-and-close-grip':0,
       'australian-one-arm-pull-up':4,'one-arm-australian-pull-up-negative':3,'one-arm-australian-pull-up-hold':2,'one-arm-australian-pull-up-hold-alternating':2,'typewriter-australian-pull-up':3,'side-to-side-australian-pull-up-negative':0,'around-the-world-australian-pull-up':0,'australian-face-pulls':5,'reverse-australian-pull-ups':6,'elevated-australian-pull-ups':4,'elevated-australian-one-arm-pull-up-negative':3,
       'to-low-bar':5,'to-low-bar-wide':0,'to-low-bar-close':0,'to-low-bar-mixed':0,'to-low-bar-one-arm':3,'to-low-bar-top':0,'to-low-bar-wide-top':0,'to-low-bar-close-top':0,'to-low-bar-box':4,'to-face-pull':2,'to-reverse-bar':12,
       'russian-twist':8,'russian-twists-weighted-vest':0,'russian-twists-resistance-band':5,'russian-twist-dumbbell':6,'russian-twist-dumbbell-upright':0,'to-twist':4,'to-twist-bent':0,'to-twist-hold':0,
       'tip-toe-wall-sit':2,'tip-toe-wall-sit-weighted-vest':0,'to-wall-sit':5,
       'bulgarian-split-squat':6,'bulgarian-goblet-split-squats-dumbbell':4,'bulgarian-split-squats-barbell':5,'bulgarian-split-squats-weighted-vest':0,'bulgarian-split-squats-dumbbell':3,'to-split':4,'to-split-box':0,'to-split-goblet':0,'to-split-barbell':4,'to-split-dumbbells':0,
       'switching-lunges':10,'switching-lunges-dumbbells':4,'switching-lunges-weighted-vest':0,'to-stand-head':4,'to-stand-guard':0,'to-stand-dumbbells':0,
       'shoulder-taps':8,'pike-shoulder-taps':6,'elevated-pike-shoulder-taps':6,'elevated-pike-shoulder-taps-weighted-vest':0,'elevated-shoulder-taps':4,'handstand-shoulder-tap':6,'handstand-shoulder-taps-weighted-vest':0,'to-box-plank':3,'to-handstand':0,
       'alternating-side-lunges':10,'side-lunges':0,'side-lunge-weighted-vest':6,
       'squat-lunge':12,'squat-lunge-dumbbells':4,'squat-lunge-weighted-vest':2,'dumbbell-squats-and-lunge':8,'to-stand-goblet':3,
       'diamond-push-ups':5,'diamond-push-ups-weighted-vest':0,'diamond-push-ups-resistance-band':0,'diamond-push-up-top-hold':0,'diamond-push-up-low-hold':0,'diamond-push-ups-feet-raised':9,'diamond-knee-push-ups-weighted-vest':5,
       'diamond-to-regular-push-ups':0,'diamond-to-regular-push-up-weighted-vest':0,'diamond-to-regular-push-ups-across':4,'diamond-to-regular-push-up-across-weighted-vest':0,'incline-diamond-push-ups':3,'incline-diamond-push-up-resistance-band':0,'incline-diamond-push-ups-weighted-vest':0,
       'elevated-diamond-push-ups-feet-raised':5,'elevated-diamond-push-ups-weighted-vest':3,'elevated-diamond-to-regular-push-ups':5,'to-diamond-plank':0,'to-diamond-low':0,'to-diamond-knees':4,'to-box-diamond':0,'to-incline-diamond':6,
       'elevated-diamond-push-up':0,'pistol-squats':6,'pistol-squats-weighted-vest':5,'assisted-pistol-squat':4,'assisted-pistol-squats-weighted-vest':0,'box-pistol-squat-weighted-vest':4,'assisted-pistol-squats-elevated':4,'to-pistol':3,'to-pistol-post':3,
       'australian-chin-ups':4,'australian-chin-ups-weighted-vest':0,'australian-chin-up-close-grip':3,'australian-chin-ups-close-grip-weighted-vest':0,'australian-chin-up-wide-grip':3,'australian-chin-ups-wide-grip-weighted-vest':0,'australian-chin-up-wide-and-shoulder-and-close-grip':2,'australian-chin-ups-wide-and-shoulder-and-close-grip-weighted-vest':0,'archer-australian-chin-ups':3,'half-australian-chin-ups-bottom-half':0,'elevated-australian-chin-ups':3,
       'chin-ups':5,'chin-ups-weighted-vest':0,'chin-ups-close-grip':4,'chin-ups-wide-grip':4,'chin-ups-wide-grip-weighted-vest':0,'chin-ups-wide-and-shoulder-and-close-grip-and-hold':2,'chin-ups-wide-and-shoulder-and-close-grip-weighted-vest':0,'behind-the-head-chin-ups':4,'behind-the-back-chin-ups-weighted-vest':5,'one-arm-chin-ups':5,'explosive-chin-ups-to-one-arm':4,'inverted-row-chin-ups':6,'inverted-row-chin-ups-weighted-vest':0,
       'jump-chin-ups':5,'jumping-close-grip-chin-ups':2,'jumping-wide-chin-ups':2,'jump-negative-chin-ups':0,'jump-negative-chin-ups-weighted-vest':0,'jump-negative-chin-ups-wide-shoulder-close':0,
       'plank-open-and-closed-weighted-vest':0,'high-plank-jacks':0,'lunges':4,'decline-push-up':2,'to-decline-plank':3,'hanging-leg-raises':4,'jump-negative-pull-ups':0,'broad-jumps':7,
    'to-hang-wide':2,'pull-ups-wide-and-shoulder-and-close-grip':5,'jump-negative-pull-ups-wide-shoulder-close':4,'to-dip-stand':3,'jump-dips':5,'l-sit-hold':1,'to-l-sit':3,'box-jumps':8,'calf-raises':3,
    'to-low-bar-curl':3,'to-incline-bench':0,'bar-curls':4,'bar-curls-weighted-vest':0,'bar-curls-beginner':4,'to-knee-plank':2,'explosive-knee-push-ups':5,'incline-explosive-push-ups':5,'incline-explosive-negative-push-ups':0,'to-pull-top':2,'pull-up-hold':0,'plank-hold':0,
    'to-stand-narrow':2,'narrow-squats':4,'goblet-squat-dumbbell':4,'to-one-leg':2,'single-leg-calf-raises':2,'side-plank-hip-raises':4,
    'to-box-tricep':3,'to-tall-tricep':3,'incline-tricep-extension':3,'incline-tricep-extensions-resistance-band':2,'to-low-pike':3,'low-pike-hold':0,'to-reverse-plank':3,'reverse-plank-leans':4,'to-low-plank':0,'push-up-pumps':2,
    'to-fold':3,'hand-walks':6,'side-hops':10,'hanging-corner-raises':8,'hanging-corner-raises-weighted-vest':0,'to-crab':2,'to-crab-goblet':1,'crab-walks':6,'crab-walks-weighted-vest':0,'crab-walks-dumbbell':3,'l-sit-walks':6,'to-tuck-sit':3,'tucked-l-sit-walks':6,'to-prone':5,'back-squeeze':4,
    'plank-side-to-side':8,'plank-side-to-side-weighted-vest':8,'to-hips-high':1,'commando-pull-up-one-arm-negative':6,'commando-pull-ups-weighted-vest':5,'jumping-commando-pull-ups':5,'to-bar-support':4,'straight-bar-dips':5,'to-bar-lean':3,'skull-crushers':4,'to-commando-hang':2,'commando-pull-up':5,'to-bench-dumbbells':3,'dumbbell-flys':4,'to-stand-band':1,'squats-resistance-band':3,
    'shoulder-to-shoulder':6,'shoulder-to-shoulder-weighted-vest':0,'to-bench-barbell':4,'bench-press-barbell':4,'to-sit-dumbbells':3,'military-press-sitting-dumbbell':5,'to-stand-barbell':2,'squats-barbell':4,'to-boat-weight':2,'boat-hold-dumbbell':0,
       'handstand-hold-against-the-wall':0,'leg-raises':4,'leg-flutters':2,'to-flat':3,'boat-hold':1,'to-boat':2,'hanging-knee-raises':5,'wall-sit':0,'to-wall-sit-flat':0,
       'wall-sit-calf-raises':2,'plank-open-and-closed':2,'toe-touches':4,'to-legs-up':4,'box-step-up':8,
       'plank-side-hold':3,'to-side-plank':7,'incline-push-ups':3,'to-incline-plank':0,
       'chin-up-hold':0,'to-chin-top':0,'hanging-on-the-bar':0,
       'to-low-bar-chin':2,'to-low-bar-chin-wide':0,'to-low-bar-chin-close':0,'to-low-bar-chin-box':0,'to-chin-hang':2,'to-chin-hang-wide':0,'to-chin-hang-close':0,'to-chin-hang-one-arm':3,'to-inverted-hang':5,
       'to-seated':2,'to-seated-hold':4,'to-stool':2,'to-bench':5,'to-bench-reversed':3,'to-two-benches':8,'to-one-arm-bench':6,'to-lean-hold':8,'to-box-pike':8,'to-diamond-pike':2,'to-wide-pike':2,'to-bench-plank':6}   # how many moments of each movement the clothes are fitted to; 8 when not listed
S=[]
for n,(f,d) in rig.CLIPS.items():
    for t in np.linspace(0,d,COUNT.get(n,8),endpoint=False):
        p=f(t); R,H=rig.solve2(p); S.append((n,t,p,R,H))
t0=time.time(); Y={k:[] for k in('body','shorts','tee','collar','sockL','sockR')}; BT=[]; X=[]; deform_full=[]; BV=[]
for n,t,p,R,H in S:
    o=deform_pose(R,H,1,offsets(n,p,R,H))
    for k in Y: Y[k].append(o[k].astype(np.float32))
    deform_full.append(o['_full'].astype(np.float32))
    R2,H2=bonepose(n,p,R,H); X.append((np.stack([R2[b] for b in B]),np.stack([H2[b]-R2[b]@po.head[b] for b in B])))
print('poses',len(S),round(time.time()-t0,1),'s')
class Trees:
    def __getitem__(s,q): return BVHTree.FromPolygons(deform_full[q].tolist(),D['BF'])
BV=Trees()
RX=np.stack([x[0] for x in X]); TX=np.stack([x[1] for x in X])
# lighter clothing and shoes: keep a subset of the original vertices
V_,F_={},{}
for k in OBJ:
    V,F,W=M[k]; V_[k]=np.asarray(V,float); F_[k]=np.array([t for f in F for t in ([f[0],f[1],f[2]],)+(([f[0],f[2],f[3]],) if len(f)==4 else ())])
tg=dict(shorts=5800,tee=5600,collar=420,upperL=1700,upperR=1700,soleL=700,soleR=700,sockL=620,sockR=620,laceL=620,laceR=620)
json.dump({k:dict(v=V_[k].round(6).tolist(),f=F_[k].tolist(),target=t,lock=int(k in('tee','collar','shorts'))) for k,t in tg.items()},open('simp_in.json','w')); print(subprocess.run(['node',os.path.join(os.path.dirname(os.path.abspath(__file__)),'simp.mjs')],capture_output=True,text=True).stdout)
for k,r in json.load(open('simp_out.json')).items(): F_[k]=np.array(r).reshape(-1,3)
OUT={}; err={}
for k in OBJ:
    V,F=V_[k],F_[k]; W=np.asarray(M[k][2],float); W=(W/np.maximum(W.sum(1,keepdims=True),1e-9))@A; use=np.unique(F); m=-np.ones(len(V),int); m[use]=np.arange(len(use)); J=np.zeros((len(use),4),int); WW=np.zeros((len(use),4))
    if k in Y:
        y=np.stack(Y[k])[:,use]; v=V[use]; PP=lambda i,c:np.einsum('fbij,j->fbi',RX[:,c],v[i])+TX[:,c]                     # v,f,b,3
        nb=np.argsort(-W[use],1)[:,:9]; Wn=W[use]
        # let a vertex also borrow bones used by its neighbourhood
        from scipy.spatial import cKDTree
        nn=cKDTree(v).query(v,24)[1]; pool=Wn[nn].mean(1); nb=np.argsort(-pool,1)[:,:9]
        lam=.004; e0=[]; cloth=k in('tee','collar','shorts')
        fm=m[F]; Eg=np.vstack([fm[:,[0,1]],fm[:,[1,2]],fm[:,[2,0]]]); import scipy.sparse as sp; nn_=len(use); Ag=sp.coo_matrix((np.ones(2*len(Eg)),(np.r_[Eg[:,0],Eg[:,1]],np.r_[Eg[:,1],Eg[:,0]])),(nn_,nn_)).tocsr(); Ag.data[:]=1; Ag=sp.diags(1/np.maximum(np.asarray(Ag.sum(1)).ravel(),1))@Ag; DW=np.zeros((nn_,len(B)))
        if k in('tee','collar'): lam=.03
        for i in range(len(use)):
            c=nb[i]
            def fit(c):
                Q=PP(i,c).transpose(0,2,1).reshape(-1,len(c)); r=y[:,i].reshape(-1); sc_=np.sqrt(len(r)); K=np.vstack([Q/sc_,lam*np.eye(len(c)),10*np.ones((1,len(c)))]); w,_=nnls(K,np.r_[r/sc_,lam*Wn[i][c],10.]); return w
            if cloth: DW[i,c]=fit(c); continue
            w=fit(c); c4=c[np.argsort(-w)[:4]]; w=fit(c4); w/=w.sum(); J[i]=c4; WW[i]=w
            e0.append(np.linalg.norm(np.einsum('b,fbi->fi',w,PP(i,c4))-y[:,i],axis=1))
        if cloth:
            if k in('tee','collar'):      # the lower shirt hangs from the hips; a raised thigh comes out from under it instead of crumpling it
                a_=np.clip((.32-v[:,2])/.09,0,1)*(abs(v[:,0])<.27)
                for b_ in B:
                    if b_.startswith(('upperleg','lowerleg')): m_=DW[:,bi[b_]]*a_; DW[:,bi['root']]+=m_; DW[:,bi[b_]]-=m_
            D0=DW.copy()
            for _ in range(14): DW=.5*DW+.5*(Ag@DW)
            if k=='shorts':
                a_=np.clip((v[:,2]-.02)/.07,0,1)[:,None]; D1=D0.copy(); e_=np.sort(Eg,axis=1); u_,c_=np.unique(e_,axis=0,return_counts=True); be=u_[c_==1]; isb=np.zeros(nn_,bool); isb[be]=1; Be=sp.coo_matrix((np.ones(2*len(be)),(np.r_[be[:,0],be[:,1]],np.r_[be[:,1],be[:,0]])),(nn_,nn_)).tocsr(); hemA=sp.diags((~isb).astype(float))@Ag+sp.diags(isb/np.maximum(np.asarray(Be.sum(1)).ravel(),1))@Be
                for _ in range(10): D1=np.where(isb[:,None],.5*D1+.5*(hemA@D1),D1)          # a clean hem line
                for _ in range(3): D1=.6*D1+.4*(hemA@D1)
                DW=D1*(1-a_)+DW*a_          # only the waist, which the shirt hangs over
            J=np.argsort(-DW,1)[:,:4]; WW=np.take_along_axis(DW,J,1); WW/=WW.sum(1,keepdims=True)
            for i in range(nn_): e0.append(np.linalg.norm(np.einsum('b,fbi->fi',WW[i],PP(i,J[i]))-y[:,i],axis=1))
        e0=np.array(e0)*1000; err[k]=(e0.mean().round(2),np.percentile(e0,95).round(2),e0.max().round(1))
    else:
        o=np.argsort(-W[use],1)[:,:4]; WW=np.take_along_axis(W[use],o,1); WW/=WW.sum(1,keepdims=True); J=o
    fn=np.array([t for f in M[k][1] for t in ([f[0],f[1],f[2]],)+(([f[0],f[2],f[3]],) if len(f)==4 else ())]); cr=np.cross(V[fn[:,1]]-V[fn[:,0]],V[fn[:,2]]-V[fn[:,0]]); N0=np.zeros_like(V)
    for q in range(3): np.add.at(N0,fn[:,q],cr)
    N0/=np.maximum(np.linalg.norm(N0,axis=1,keepdims=True),1e-12); OUT[k]=dict(v=V[use],f=m[F],j=J,w=WW,use=use,n0=N0[use])
print('fit error mm (mean, 95%, max)',err)
def flex(R,H):
    out=0
    for s in 'LR': a=H['lowerleg01.'+s]-H['upperleg01.'+s]; b=R['root']@(po.head['lowerleg01.'+s]-po.head['upperleg01.'+s]); out=max(out,np.degrees(np.arccos(np.clip(a@b/np.linalg.norm(a)/np.linalg.norm(b),-1,1))))
    return out
CALM=np.array([flex(R,H)<32 for n,t,p,R,H in S]); print('poses with the hips fairly straight',CALM.sum(),'of',len(S))
# ---- relief: where the simplified cloth would still let skin through in some pose, puff it out a little at rest
FULL=[deform_full[i] for i in range(len(S))]
BS=[]
for k,gap,cap in (('shorts',.0032,.010),('tee',.0042,.016)):
    if k=='tee':
        gs=OUT['shorts']
        for q in range(len(S)): BS.append(BVHTree.FromPolygons((np.einsum('vk,vkij,vj->vi',gs['w'],RX[q][gs['j']],gs['v'])+np.einsum('vk,vki->vi',gs['w'],TX[q][gs['j']])).tolist(),gs['f'].tolist()))
    g=OUT[k]; v=g['v'].copy(); f=g['f']; n=len(v); E_=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); import scipy.sparse as sp
    Ad=sp.coo_matrix((np.ones(2*len(E_)),(np.r_[E_[:,0],E_[:,1]],np.r_[E_[:,1],E_[:,0]])),(n,n)).tocsr(); Ad.data[:]=1; Ad=sp.diags(1/np.asarray(Ad.sum(1)).ravel())@Ad; tot=np.zeros((n,3))
    if k=='tee':     # near the collar and sleeve ends some skin is still there: clear that as well
        ee=np.sort(E_,axis=1); uu,cc=np.unique(ee,axis=0,return_counts=True); bd=np.unique(uu[cc==1]); bd=bd[(v[bd][:,2]>.30)]; from scipy.spatial import cKDTree as KT
        edge=(KT(v[bd]).query(v)[0]<.045); hemz=(v[:,2]<.24)&(abs(v[:,0])<.27)
    for it in range(10 if k=='tee' else 5):
        need=np.zeros((n,3)); big=np.zeros(n); bad=0
        for q in range(len(S)):
            Rb=np.einsum('vk,vkij->vij',g['w'],RX[q][g['j']]); p=np.einsum('vij,vj->vi',Rb,v+tot)+np.einsum('vk,vki->vi',g['w'],TX[q][g['j']]); bv=BV[q]; b=BS[q] if k=='tee' else bv
            for i in (np.nonzero(edge if it>4 or not CALM[q] else edge|hemz)[0] if k=='tee' else range(n)):
                c,nn,_,d=(bv if k=='tee' and edge[i] else b).find_nearest(p[i].tolist())
                if c is None or d>.05: continue
                h=(p[i]-np.array(c))@np.array(nn)
                if h<gap:
                    bad+=h<0; u=np.array(nn)*(gap-h)
                    if gap-h>big[i]: big[i]=gap-h; need[i]=Rb[i].T@u
        for _s in range((26 if it<=4 else 5) if k=='tee' else 1): need=.5*need+.5*(Ad@need)
        need*=(2.2 if it<=4 else 1.5) if k=='tee' else 1.; tot+=need*(.45 if k=='tee' else .7); L=np.linalg.norm(tot,axis=1,keepdims=True); tot*=np.minimum(1,cap/np.maximum(L,1e-9)); print(k,'pass',it,'vertices under the skin over all poses',bad,'of',n*len(S))
    if k=='shorts': ee=np.sort(E_,axis=1); uu,cc=np.unique(ee,axis=0,return_counts=True)
    if 1:
        be=uu[cc==1]; Be=sp.coo_matrix((np.ones(2*len(be)),(np.r_[be[:,0],be[:,1]],np.r_[be[:,1],be[:,0]])),(n,n)).tocsr(); isb=np.zeros(n,bool); isb[be]=1; X_=sp.diags((~isb).astype(float))@Ad+sp.diags(isb/np.maximum(np.asarray(Be.sum(1)).ravel(),1))@Be
        for _s in range(4): tot=.5*tot+.5*(X_@tot)
    if k=='shorts':  # seam: the two legs of the shorts never cross the middle
        Lb=[i for i,b_ in enumerate(B) if b_.startswith(('upperleg','lowerleg')) and b_.endswith('.L')]; Rb_=[i for i,b_ in enumerate(B) if b_.startswith(('upperleg','lowerleg')) and b_.endswith('.R')]
        sd=(g['w']*np.isin(g['j'],Lb)).sum(1)-(g['w']*np.isin(g['j'],Rb_)).sum(1); z_=v+tot; q_=(abs(sd)>.12)&(z_[:,2]<.03); z_[q_,0]=np.sign(sd[q_])*np.maximum(z_[q_,0]*np.sign(sd[q_]),.0022); tot=z_-v
    g['v']=v+tot
# ---- the skin that goes on under the collar lies a little deeper, so it stays under the shirt when he turns at the waist
from scipy.spatial import cKDTree as KT
g=OUT['tee']; v=g['v']; ee=np.sort(np.vstack([g['f'][:,[0,1]],g['f'][:,[1,2]],g['f'][:,[2,0]]]),1); uu,cc=np.unique(ee,axis=0,return_counts=True); bd=np.unique(uu[cc==1]); bd=bd[(v[bd][:,2]>.55)&(abs(v[bd][:,0])<.13)]
g=OUT['body']; x=g['v']; d=KT(v[bd]).query(x)[0]; near=KT(v).query(x)[0]; q=np.clip((d-.018)/.020,0,1); g['v']=x-g['n0']*(.009*q*q*(3-2*q)*((near<.5*d)&(d<.2)&(x[:,2]>.35)))[:,None]
pickle.dump(dict(mesh=OUT,B=B,par={b:bpar(b) for b in B},head={b:po.head[b] for b in B},bidx=Mu['bidx'],full=(M['body_full'][0],M['body_full'][1])),open('fit.pkl','wb'))
tracks()
