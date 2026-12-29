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
    if name in('dips','to-support'): return [cyl((rig.DX-.55,y,rig.DZ),(rig.DX+.55,y,rig.DZ),.019) for y in(-rig.DY,rig.DY)]
    if name=='wall-walks': return [cyl((rig.WALL+.02,y,0),(rig.WALL+.02,y,2.3),.02) for y in(-.6,0,.6)]
    if name in('jump-pull-ups','hanging-scapula-retractions','to-hang','pull-ups'): return [cyl((rig.BAR[0],-.75,rig.BAR[1]),(rig.BAR[0],.75,rig.BAR[1]),.016)]+[cyl((rig.BAR[0],y,0),(rig.BAR[0],y,rig.BAR[1]+.05),.03) for y in(-.75,.75)]
    if name in('tuck-l-sit-hold','to-tuck-hold'): return [cyl((rig.PX-.24,y,rig.PZ),(rig.PX+.24,y,rig.PZ),.019) for y in(-rig.PY,rig.PY)]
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
            t=float(t); p=f(t); R,H=rig.solve2(p); o=deform_pose(R,H,1,offsets(n,p,R,H)); im=shot(o,gear(n),az,el,cx,cz,h,W,Hh,cy); l=lows(o,p)
            cv2.putText(im,f'{n} {t:.2f}',(5,14),0,.42,0,1); cv2.putText(im,f"{l['soleL']:.0f} {l['soleR']:.0f} {l['_full']:.0f}",(5,Hh-6),0,.4,0,1); T.append(im)
    while len(T)%cols: T.append(np.full((Hh,W),255,np.uint8))
    cv2.imwrite(out,np.vstack([np.hstack(T[i:i+cols]) for i in range(0,len(T),cols)]),[cv2.IMWRITE_JPEG_QUALITY,85])
if __name__=='__main__':
    import sys,argparse; a=argparse.ArgumentParser(); a.add_argument('out'); a.add_argument('specs',nargs='+')
    for k,v in dict(az=-20,el=8,cols=6,W=300,H=300,h=2.0,cx=.2,cz=.9,cy=0).items(): a.add_argument('--'+k,type=float,default=v)
    q=a.parse_args(); reset(64,64,1); athlete(); prep(); main(q.out,q.az,q.el,q.specs,int(q.cols),int(q.W),int(q.H),q.h,q.cx,q.cz,q.cy)
