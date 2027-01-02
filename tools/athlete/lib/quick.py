"""Fast look at any pose: python3 quick.py out.jpg az el "clip:t,t,t" ...   az 0 = seen from his left side, -90 = from the front"""
from skin import *; from pose import nz; import ctypes,cv2,time
L=ctypes.CDLL('./zb.so'); fp=np.ctypeslib.ndpointer(np.float32,flags='C')
L.zb.argtypes=[ctypes.c_int,fp,fp,ctypes.c_int,ctypes.c_int,fp,fp]
prep_=prep
TR={k:np.array([t for f in M[k][1] for t in ([f[0],f[1],f[2]],)+(([f[0],f[2],f[3]],) if len(f)==4 else ())]) for k in M}
BASEC=dict(body=.62,shorts=.20,tee=.13,collar=.16)
def col(k): return BASEC.get(k,.86 if k.startswith(('upper','sock')) else .3)
def cyl(a,b,r,n=14):
    a,b=np.array(a,float),np.array(b,float); d=nz(b-a); u=nz(np.cross(d,[.3,.2,.9])); v=np.cross(d,u); th=np.linspace(0,2*np.pi,n,endpoint=False); c=np.outer(np.cos(th),u)*r+np.outer(np.sin(th),v)*r
    P=np.vstack([a+c,b+c]); F=[[i,(i+1)%n,n+i] for i in range(n)]+[[(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]; return P,np.array(F)
def gear(name):
    if name in('dips','to-support','jump-dips','to-dip-stand','jump-negative-dips','advanced-reverse-australian-chin-up','to-bars-behind','knee-raises-dip-bars','high-knee-raises-dip-bars','alternating-knee-raises-dip-bar','to-support-lean','full-planche-lean-hold-dip-bars','corner-raises-dip-bar','hip-raises-dip-bars','leg-raises-on-dip-bars','leg-raises-on-dip-bars-weighted-vest'): return [cyl((rig.DX-.55,y,rig.DZ),(rig.DX+.55,y,rig.DZ),.019) for y in(-rig.DY,rig.DY)]
    box=lambda x0,x1,h,w=.45,t=None:(lambda P:(P,np.array([[0,1,2],[0,2,3],[4,5,6],[4,6,7],[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7]])))(np.array([[x,y,z] for z in(h if t is None else t+0,0 if t is None else h-t) for x,y in((x0,-w),(x1,-w),(x1,w),(x0,w))]) if t is None else np.array([[x,y,z] for z in(h,h-t) for x,y in((x0,-w),(x1,-w),(x1,w),(x0,w))]))
    if name.startswith('elevated-planche') or 'feet-in' in name or 'resistance-band' in name and 'planche-lean' in name:
        def up(R,H,p): return [cyl(H['foot.'+s]+[0,0,-.02],[H['foot.'+s][0]*.5+.5,(-1 if s=='L' else 1)*.11,2.3],.008) for s in 'LR']
        return [up]+([cyl((rig.PX-.24,y,rig.PZ),(rig.PX+.24,y,rig.PZ),.019) for y in(-rig.PY,rig.PY)] if 'parallettes' in name or 'high' in name else [])
    if name in('laying-knee-raises-hold-on-resistance-band','to-post-hold'): return [cyl((rig.HPO['x'],0,0),(rig.HPO['x'],0,1.2),rig.HPO['r'])]
    if name in('seated-alternating-knee-raises-dumbbell',): return [lambda R,H,p: rig.dumbbell(p,cyl)]
    if name in('incline-tricep-extension','to-tall-tricep'): return [box(-.75,-.20,rig.TXB['tall']['h'],.38)]
    if name in('incline-tricep-extensions-resistance-band','to-box-tricep'): return [box(-.895,rig.HB['x'],rig.HB['h'],.38)]
    if name in('straight-bar-dips','to-bar-support','skull-crushers','to-bar-lean'): return [cyl((rig.LB[0],-.85,rig.LB[1]),(rig.LB[0],.85,rig.LB[1]),.016)]
    if 'commando' in name and 'australian' not in name: return [cyl((rig.BAR[0]-.78,0,rig.BAR[1]),(rig.BAR[0]+.78,0,rig.BAR[1]),.016)]
    if name in('bench-press-barbell','to-bench-barbell','dumbbell-flys','to-bench-dumbbells','dragon-flag-hip-raises','to-bench-hold'): return [box(.50,1.56,.45,.14,.08)]
    if name in('military-press-sitting-dumbbell','to-sit-dumbbells'): return [box(.50,.80,.45,.43,.08)]
    if name in('bench-dips','supinated-bench-dips','one-arm-bench-dips','to-bench','to-bench-reversed','to-one-arm-bench'): return [box(rig.BX,rig.BX+.32,rig.BH,.55,.08)]
    if name in('beginner-bench-dips','to-stool'): return [box(rig.BX,rig.BX+.36,rig.SH,.30,.05)]
    if name in('elevated-bench-dips','to-two-benches'): return [box(rig.BX,rig.BX+.32,rig.BH,.55,.08),box(rig.FX-.32,rig.FX,rig.FH,.55,.08)]
    if name in('elevated-bench-dip-lean-hold','to-lean-hold'): return [box(rig.FX-.32,rig.FX,rig.FH,.55,.08)]
    if name in('elevated-pseudo-push-ups-to-pike-press','to-bench-plank'): return [box(rig.FAR['x'],rig.FAR['x']+.32,rig.FAR['h'],.55,.08)]
    if name in('assisted-pistol-squat','assisted-pistol-squats-weighted-vest','to-pistol-post'): return [cyl((rig.PO['x'],rig.PO['y'],0),(rig.PO['x'],rig.PO['y'],2),rig.PO['r'],20)]
    if name in('box-pistol-squat-weighted-vest','box-squats'): return [box(rig.SAT['x'],rig.SAT['x']+.55,rig.SAT['box'],.38)]
    if name=='assisted-pistol-squats-elevated': return [box(rig.SAT['x'],rig.SAT['x']+.30,rig.SAT['bench'],.55,.08)]
    if name in('decline-push-up','to-decline-plank'): return [box(rig.DB_['x'],rig.DB_['x']+.30,rig.DB_['h'],.55,.08)]
    if name in('box-step-up','box-jumps'): return [box(rig.SB['x']-.55,rig.SB['x'],rig.SB['h'],.38)]
    if name in('incline-explosive-negative-push-ups','incline-archer-push-ups','to-incline-wide'): return [box(rig.HB['x']-.30,rig.HB['x'],rig.HB['h'],.56,.08)]
    if 'incline' in name or name=='elevated-diamond-push-ups-feet-raised': return [box(rig.HB['x']-.55,rig.HB['x'],rig.HB['h'],.38)]
    if name in('elevated-reverse-plank-raises','to-box-reverse'): return [box(rig.HB['x']-.55,rig.HB['x'],rig.HB['h'],.38)]
    if (name.startswith('elevated-') and 'australian' not in name) or name in('to-box-pike','to-box-plank','to-box-diamond','to-diamond-pike','to-wide-pike'): return [box(rig.BOX['x'],rig.BOX['x']+.55,rig.BOX['h'],.36)]
    if 'split' in name or name in('switching-lunges-dumbbells','to-stand-dumbbells','dumbbell-squats-and-lunge'):
        g=[] if 'split' not in name else [box(rig.BOX['x'],rig.BOX['x']+.55,rig.BOX['h'],.36)] if any(k in name for k in('goblet','vest','box')) else [box(rig.BX,rig.BX+.32,rig.BH,.55,.08)]
        def held(R,H,p):
            if '_db' in p: return rig.dumbbell_ends(p,cyl)
            if '_bar' in p: c=p['_bar']; y=np.array([0,1.,0]); return [cyl(c-y*.85,c+y*.85,.014)]+[cyl(c+y*(k*.60),c+y*(k*.65),.225,20) for k in(-1,1)]
            if 'dumbbell' in name:
                o=[]
                for s,sd in(('L',-1),('R',1)):
                    B=R['wrist.'+s]; q=p[s]; w=H['wrist.'+s]; hf=np.array([q['hf'][0],sd*q['hf'][1],q['hf'][2]]); hn=np.array([q['hn'][0],sd*q['hn'][1],q['hn'][2]]); m=w+hf*.076+hn*.032; ax=np.cross(hf,hn); o+=[cyl(m-ax*.075,m+ax*.075,.016),cyl(m-ax*.115,m-ax*.055,.046,6),cyl(m+ax*.055,m+ax*.115,.046,6)]
                return o
            return []
        return g+[held]
    if name.startswith('russian-twist-dumbbell') or name in('squat-lunge-dumbbells','crab-walks-dumbbell','to-crab-goblet'): return [lambda R,H,p: rig.dumbbell_ends(p,cyl)]
    if name in('seated-in-and-out-dumbbell','to-seated-hold'): return [lambda R,H,p: rig.dumbbell(p,cyl)]
    rail=lambda b,h=.85:[cyl((b[0],-h,b[1]),(b[0],h,b[1]),.016)]+[cyl((b[0],y,0),(b[0],y,b[1]+.12),.034) for y in(-h,h)]
    if name in('reverse-australian-pull-ups','to-reverse-bar','to-reverse-bar-chin','reverse-australian-chin-up'): return rail(rig.RB)
    if name.startswith('bar-curls'): return rail(rig.LB)
    if 'australian' in name or name.startswith(('to-low-bar','to-face')): return rail(rig.LB)+([box(rig.BOXX-.42,rig.BOXX+.13,rig.BOXH,.38)] if 'elevated' in name or name=='to-low-bar-box' else [])
    if 'wall-sit' in name: return [cyl((rig.WX+.02,y,0),(rig.WX+.02,y,1.9),.02) for y in(-.7,-.35,0,.35,.7)]
    if name=='wall-walks' or 'handstand' in name: return [cyl((rig.WALL+.02,y,0),(rig.WALL+.02,y,2.3),.02) for y in(-.6,0,.6)]
    if 'knee-raise' in name and ('hang' in name or 'high' in name) or name in('high-leg-raise-pull-up','to-reverse-hang','to-hanging-l','hanging-l-sit-hold','to-hanging-tuck','hanging-tuck-l-sit-hold') or name.startswith('hanging-corner') or name.startswith('hanging-bar-crunches') or name in('jump-pull-ups','hanging-scapula-retractions','to-hang','pull-ups','to-inverted-hang','to-chin-top','hanging-on-the-bar','to-pull-top','pull-up-hold','to-hang-wide','pull-ups-wide-and-shoulder-and-close-grip','jump-negative-pull-ups-wide-shoulder-close') or 'chin-up' in name or 'chin-hang' in name: return [cyl((rig.BAR[0],-.75,rig.BAR[1]),(rig.BAR[0],.75,rig.BAR[1]),.016)]+[cyl((rig.BAR[0],y,0),(rig.BAR[0],y,rig.BAR[1]+.05),.03) for y in(-.75,.75)]
    if name in('tuck-l-sit-hold','to-tuck-hold') or 'straddle' in name or name.endswith('on-parallettes'): return [cyl((rig.PX-.24,y,rig.PZ),(rig.PX+.24,y,rig.PZ),.019) for y in(-rig.PY,rig.PY)]
    return []
def shot(o,G,az,el,cx,cz,h,W,Hh,cy=0):
    a,e=np.radians(az),np.radians(el); f=np.array([-np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),-np.sin(e)]); r=nz(np.cross(f,[0,0,1])); u=np.cross(r,f)
    z=np.full((Hh,W),1e9,np.float32); im=np.full((Hh,W),.84,np.float32); s=Hh/h; c=np.array([cx,cy,cz]); lt=nz(-f+u*.8-r*.5)
    def draw(V,F,b,flr=False):
        q=(V-c); P=np.stack([W/2+q@r*s,Hh/2-q@u*s,q@f],1); t=V[F]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12); sh=b*(.35+.75*np.clip(abs(n@lt),0,1))
        if flr: sh=np.full(len(F),b)
        L.zb(len(F),np.ascontiguousarray(P[F].reshape(-1,9),np.float32),sh.astype(np.float32),W,Hh,z,im)
    draw(np.array([[-3,-3,0],[3,-3,0],[3,3,0],[-3,3,0.]]),np.array([[0,1,2],[0,2,3]]),.76,True)
    for k in OBJ: draw(o[k],TR[k],col(k))
    for V,F in G: draw(V,F,.35)
    return (np.clip(im,0,1)*255).astype(np.uint8)
def lows(o,p): return {k:round(float(o[k][:,2].min())*1000,1) for k in('soleL','soleR','_full')}
CAM={}
def main(out,az,el,specs,cols=6,W=300,Hh=300,h=2.0,cx=.2,cz=.9,cy=0):
    T=[]
    for sp in specs:
        n,ts=sp.split(':'); f,d=rig.CLIPS[n]
        for t in ts.split(','):
            t=float(t); p=f(t); R,H=rig.solve2(p); o=deform_pose(R,H,1,offsets(n,p,R,H)); im=shot(o,[y for g in gear(n) for y in(g(R,H,p) if callable(g) else [g])],az,el,cx,cz,h,W,Hh,cy); l=lows(o,p)
            cv2.putText(im,f'{n} {t:.2f}',(5,14),0,.42,0,1); cv2.putText(im,f"{l['soleL']:.0f} {l['soleR']:.0f} {l['_full']:.0f}",(5,Hh-6),0,.4,0,1); T.append(im)
    while len(T)%cols: T.append(np.full((Hh,W),255,np.uint8))
    cv2.imwrite(out,np.vstack([np.hstack(T[i:i+cols]) for i in range(0,len(T),cols)]),[cv2.IMWRITE_JPEG_QUALITY,85])
if __name__=='__main__':
    import sys,argparse; a=argparse.ArgumentParser(); a.add_argument('out'); a.add_argument('specs',nargs='+')
    for k,v in dict(az=-20,el=8,cols=6,W=300,H=300,h=2.0,cx=.2,cz=.9,cy=0).items(): a.add_argument('--'+k,type=float,default=v)
    q=a.parse_args(); reset(64,64,1); athlete(); prep(); main(q.out,q.az,q.el,q.specs,int(q.cols),int(q.W),int(q.H),q.h,q.cx,q.cz,q.cy)
