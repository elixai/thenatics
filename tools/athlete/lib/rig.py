"""Movement library for the live character: one solver for standing and floor work, one function per exercise."""
import os
import numpy as np, motion as mo
from pose import *
from motion import shoe, tip, seg, e5, M
FPS=30; WH=.0265; YAX=[0,1,0]; ZAX=[0,0,1]
mir=lambda v,sg:np.array([v[0],-sg*v[1],v[2]],float)          # y given as "outward"
CURL=dict(g={1:42,2:112,3:165},gt={1:26,2:44,3:70},f={1:72,2:160,3:225},ft={1:38,2:62,3:92})   # degrees from straight, per finger bone
def solve2(p):
    R={};H={}; XA=[1,0,0]; tn=lambda k:rx([-1,0,0],p.get(k,0))@BASE          # turned about his own spine, + is to his left: twc his chest, twh his head, twp his hips
    Rc=rx(ZAX,p.get('yawc',0))@rx(XA,p.get('rollc',0))@rx(YAX,p['chest'])@tn('twc'); Rp=rx(ZAX,p.get('yawp',0))@rx(XA,p.get('rollp',0))@rx(YAX,p['pelvis'])@tn('twp'); Rh=rx(ZAX,p.get('yawh',0))@rx(XA,p.get('rollh',p.get('rollc',0)*.5))@rx(YAX,p['head'])@tn('twh')
    R['root']=Rp; H['root']=np.zeros(3)
    def put(n): q=par[n]; H[n]=R[q]@(head[n]-head[q])+H[q]
    for k,n in enumerate(SP): put(n); R[n]=slerp(Rp,Rc,[.12,.35,.6,.85,1][k])
    for k,n in enumerate(['neck01','neck02','neck03','head']): put(n); R[n]=slerp(Rc,Rh,[.3,.55,.8,1][k])
    for s,sg in (('L',1),('R',-1)):
        fwd,up=p.get(s,{}).get('clav',p['clav'])
        C=Rc@rx(ZAX,-fwd*sg)@rx(YAX,-up*sg); n='clavicle.'+s; put(n); R[n]=slerp(Rc,C,.75); n='shoulder01.'+s; put(n); R[n]=C; put('upperarm01.'+s)
        n='pelvis.'+s; put(n); R[n]=Rp; put('upperleg01.'+s)
    a,b=('upperarm01','S') if 'S' in p else ('upperleg01','hip')
    off=np.array([p[b][0],p.get('y',0),p[b][1]])-(H[a+'.L']+H[a+'.R'])/2
    for n in H: H[n]=H[n]+off
    for s,sg in (('L',1),('R',-1)):
        P_=p; p={**P_,**P_.get(s,{})}; sh=H['upperarm01.'+s]; w=mir(p['wrist'],sg); rl=p.get('rel',0); w=w*(1-rl)+(sh+mir(p.get('wr',(0,0,0)),sg))*rl; a0,e0,w0=head['upperarm01.'+s],head['lowerarm01.'+s],head['wrist.'+s]
        l1=np.linalg.norm(e0-a0); l2=np.linalg.norm(w0-e0); d=w-sh; L=min(np.linalg.norm(d),(l1+l2)*.9985); dn=nz(d)
        pole=mir(p['pole'],sg); pole=nz(pole-dn*(pole@dn)); ca=(l1*l1+L*L-l2*l2)/(2*l1*L); e=sh+dn*l1*ca+pole*l1*np.sqrt(max(0,1-ca*ca)); wr=sh+dn*L
        dr=nz(w0-a0); pr=(e0-a0)-dr*((e0-a0)@dr); n0=nz(np.cross(pr,dr)); n1=nz(np.cross(pole,dn))
        RU=frame(e-sh,n1)@frame(e0-a0,n0).T; RL=frame(wr-e,n1)@frame(w0-e0,n0).T
        C=R['shoulder01.'+s]; sw=align(C@(e0-a0),e-sh)@C
        R['upperarm01.'+s]=slerp(sw,RU,.45); R['upperarm02.'+s]=RU; H['upperarm02.'+s]=sh+nz(e-sh)*np.linalg.norm(head['upperarm02.'+s]-a0)
        H['lowerarm01.'+s]=e; R['lowerarm01.'+s]=RL
        # hand: blend of flat-on-the-floor and hanging naturally in line with the forearm
        f0=nz(head['finger3-1.'+s]-w0); k0=head['finger2-1.'+s]-head['finger5-1.'+s]; pn0=nz(np.cross(f0,k0))*sg
        t=np.radians(p['turn']); f1=np.array([-np.cos(t),-sg*np.sin(t),0]); RF=frame(f1,np.array([0,0,-1.]))@frame(f0,pn0).T
        fa=nz(wr-e); med=mir(p['palm'],sg); RN=frame(fa,med)@frame(f0,pn0).T
        u=p['flat']; hx=p.get('hx',0); gr=p.get('grip',0); fi=p.get('fist',0)
        if hx>0: RN=slerp(RN,frame(mir(p['hf'],sg),mir(p['hn'],sg))@frame(f0,pn0).T,hx)
        RW=slerp(RN,RF,u)
        ax=nz(wr-e); q=Ro.from_matrix(RW@RL.T).as_quat(); tw=2*np.arctan2(q[:3]@ax,q[3]); tw=(tw+np.pi)%(2*np.pi)-np.pi
        R['lowerarm02.'+s]=Ro.from_rotvec(ax*tw*.6).as_matrix()@RL; H['lowerarm02.'+s]=e+RL@(head['lowerarm02.'+s]-e0); H['wrist.'+s]=wr; R['wrist.'+s]=RW
        def fing(n):
            put(n); d0=nz(tail[n]-head[n]); q=RW@d0
            if 'metac' in n: R[n]=RW
            else:
                # relaxed: fingers come together and curl a little
                lat=nz(np.cross(f0,pn0)); pn=nz(np.cross(lat,f0)); pn=pn if pn@pn0>0 else -pn; th='finger1' in n; k=int(n.split('-')[1][0])
                a,b,c=d0@f0,d0@pn,(d0@lat)*(.62 if th else .22); cu=np.radians({1:3,2:9,3:12}[k] if not th else 4-p.get('thumb',0)*(k==1)); r_=np.hypot(a,b); an_=np.arctan2(b,a)+cu
                if gr>0 or fi>0:      # curl round a bar (grip) or into a fist
                    G=(CURL['gt'] if th else CURL['g'])[k]*gr+(CURL['ft'] if th else CURL['f'])[k]*fi; w_=min(1,gr+fi); an_=an_*(1-w_)+np.radians(G); c*=1-.5*w_*th
                RC=RW@align(d0,f0*r_*np.cos(an_)+pn*r_*np.sin(an_)+lat*c)
                k=int(n.split('-')[1][0]); fl=nz(np.array([q[0],q[1],0])); fl=nz(fl+np.array([0,0,{1:-.10,2:-.12,3:-.05}[k] if 'finger1' not in n else {1:-.25,2:-.12,3:.0}[k]]))
                fl=rx(ZAX,-{'1':14,'2':7,'3':0,'4':-6,'5':-13}[n[6]]*sg)@fl
                R[n]=slerp(RC,align(q,fl)@RW,u)
            for c in children[n]: fing(c)
        for c in children['wrist.'+s]: fing(c)
        # legs: straight planes for floor work, knees over turned-out toes when standing
        hp=H['upperleg01.'+s]; a0,k0,an0=head['upperleg01.'+s],head['lowerleg01.'+s],head['foot.'+s]; l1=np.linalg.norm(k0-a0); l2=np.linalg.norm(an0-k0)
        if callable(p['ankle']): an,fp,tp=p['ankle'](hp,l1+l2,s)
        else: an,fp,tp=mir(p['ankle'],sg),p['foot'],p['toe']
        yaw=p.get('yaw',0)*sg; Y=rx(ZAX,yaw)
        d=an-hp; L=min(np.linalg.norm(d),(l1+l2)*.9995); dn=nz(d); an=hp+dn*L
        kp=mir(p['knee'],sg); kp=nz(kp-dn*(kp@dn)); ca=(l1*l1+L*L-l2*l2)/(2*l1*L); kn=hp+dn*l1*ca+kp*l1*np.sqrt(max(0,1-ca*ca))
        latr=np.array([1.,0,0]); latp=nz(np.cross(dn,kp)); latp=latp if (latp@Rp@latr>0 if p.get('twp',0) else latp[1]<0) else -latp          # lying on his side: by his pelvis
        RU=frame(kn-hp,latp)@frame(k0-a0,latr).T; RL=frame(an-kn,latp)@frame(an0-k0,latr).T
        R['upperleg01.'+s]=slerp(align(Rp@(k0-a0),kn-hp)@Rp,RU,.5); put('upperleg02.'+s); R['upperleg02.'+s]=RU; H['lowerleg01.'+s]=kn; R['lowerleg01.'+s]=RL; put('lowerleg02.'+s); R['lowerleg02.'+s]=RL
        H['foot.'+s]=an; R['foot.'+s]=Y@rx(YAX,fp)@tn('twf'); n='toe2-1.'+s; put(n); R[n]=Y@rx(YAX,tp)@tn('twf'); P_['_foot'+s]=(an,fp,tp); p=P_
    def rest(n):
        if n not in R: q=par[n]; R[n]=R[q]; H[n]=R[q]@(head[n]-head[q])+H[q]
        for c in children[n]: rest(c)
    rest('root'); return R,H
def lerp(a,b,u): return {k:(lerp(a[k],b[k],u) if isinstance(a[k],dict) else np.array(a[k],float)*(1-u)+np.array(b[k],float)*u) for k in a}
SIDE=dict(wrist=(0,0,0),pole=(1,0,0),turn=14,palm=(0,-1,0),flat=0,grip=0,fist=0,hx=0,hf=(0,0,1),hn=(-1,0,0),ankle=(0,0,0),foot=90,toe=90,yaw=0,knee=(-1,0,0),clav=(0,0),rel=0,wr=(0,0,0),hz=0,thumb=0,twf=0)      # twf: how far the foot is turned with a body that is turned about its own length; hz: height of the surface a flat hand presses on; thumb: degrees it is held away from the palm
def key(p):
    """turn any pose into plain numbers (feet and hips where they really ended up), so poses can be blended"""
    p=dict(p); R,H=solve2(p); h=(H['upperleg01.L']+H['upperleg01.R'])/2; q=dict(hip=(h[0],h[2]),y=h[1],pelvis=p['pelvis'],chest=p['chest'],head=p['head'],clav=p['clav'],rollc=p.get('rollc',0),rollp=p.get('rollp',0),twc=p.get('twc',0),twh=p.get('twh',0),yawp=p.get('yawp',0),twp=p.get('twp',0),yawc=p.get('yawc',0),yawh=p.get('yawh',0))
    for s,sg in (('L',1),('R',-1)):
        m={**p,**p.get(s,{})}; an,ft,tt=p['_foot'+s]; q[s]={k:m.get(k,d) for k,d in SIDE.items()}; sh,w=H['upperarm01.'+s],H['wrist.'+s]; o=lambda v:(v[0],-sg*v[1],v[2]); q[s].update(ankle=o(an),foot=ft,toe=tt,wrist=o(w),wr=o(w-sh))
    return q
# ---------------------------------------------------------------- planted toes for floor work
def planted(X,toe,up=None,ref=None,base=0,wide=.095):
    """toes stay on the spot X of a surface at height base, whatever the straight legs do"""
    def f(hp,L,s):
        sg=1 if s=='L' else -1; y=-sg*wide; u=(up or {}).get(s,0)
        def at(ft,tt,uu):
            gz=shoe(ft,tt,s)[1]; zf=base-gz-mo.SINK*(1-uu); zu=hp[2]+L*np.sin(np.radians(9.5)); z=zf+(zu-zf)*uu
            return np.array([hp[0]+np.sqrt(max((L*.9992)**2-(z-hp[2])**2-(y-hp[1])**2,0)),y,z])
        if ref is not None: X[s]=at(*ref,0)[0]+tip(*ref,s)
        lo,hi=-45.,55.; g=lambda q:at(q,toe,0)[0]+tip(q,toe,s)-X[s]
        for _ in range(16):
            m=(lo+hi)/2; lo,hi=(m,hi) if g(m)>0 else (lo,m)
        f0=(lo+hi)/2; ft=f0+(6-f0)*u; tt=toe+(4-toe)*u; return at(ft,tt,u),ft,tt
    return f
FL=dict(palm=(0,-1,0),flat=1,knee=(0,0,-1),yaw=0)
# ---------------------------------------------------------------- exercises
def toe_taps(t):
    q=mo.params(t); up={'L':0,'R':0}; k=dict(S=q['S'],chest=q['chest'],pelvis=q['pelvis'],head=q['head'],clav=q['clav'],pole=q['pole'],wrist=(0,mo.WY,WH),turn=q['turn'],**FL)
    k['ankle']=lambda hp,L,s:q['ankle'+s](hp,L); return k
XP={}
def pushup(t,D=3.0,ref=False):
    d=seg(t,.25,1.35)-seg(t,1.50,2.55); wy=.275; b=.0
    Sx=-.075-.030*d; zt=WH+np.sqrt(.525**2-.075**2-(wy-.205)**2)*.997; Sz=zt+(.212-zt)*d
    c=16.3-14.6*d; toe=80-22*d
    k=dict(S=(Sx,Sz),chest=c,pelvis=c-2+3*d,head=c+7+9*d,clav=(13-19*d,-3*d),pole=(1,.12+.95*d,.02+.42*d),wrist=(0,wy,WH),turn=14,**FL)
    k['ankle']=planted(XP,toe,ref=(26,80) if (ref or not XP) else None); return k
AX=.30; AY=.165; ANK=.0955; YAW=20
KN=(-1,np.tan(np.radians(YAW+4)),0)
def stand(t,D=4.0):
    br=np.sin(2*np.pi*t/D); sw=np.sin(2*np.pi*t/D-.6)
    return dict(hip=(AX+.006+.0015*sw,.9655+.0006*br),pelvis=90,chest=90+.7*br,head=88.5-.5*br,clav=(1,-1.2-1.0*br),pole=(1,.35,0),wrist=(AX-.055,.318+.002*br,.897+.003*br),palm=(-.35,-1,0),flat=0,turn=14,
        ankle=(AX,AY,ANK),foot=90,toe=90,yaw=YAW,knee=KN)
def squat(t,D=3.6):
    d=seg(t,.25,1.60)-seg(t,1.80,3.15); a=e5(d)*.35+d*.65; s=stand(0); 
    h=.9655+(.455-.9655)*d; x=AX+.006+(.205-.006)*np.sin(d*np.pi/2)**1.2
    s.update(hip=(x,h),pelvis=90-41*d,chest=90-31*d,head=88.5-10*d,clav=(1+12*a,-1.2+3*a))
    sh=solve2(s)[1]['upperarm01.L']; th=a*np.radians(92); w0=np.array(stand(0)['wrist'])
    r=.512; out=-sh[1]*(1-a)+.150*a; w=np.array([sh[0]-np.sin(th)*r,out,sh[2]-np.cos(th)*r]); w=w0*(1-min(a/.25,1))+w*min(a/.25,1)
    s.update(wrist=w,pole=(1-.75*a,.35+.25*a,-.9*a),palm=(-.35*(1-a),-1,-.45*a)); return s
def crouch():
    return dict(hip=(.385,.62),pelvis=-6,chest=-24,head=4,clav=(10,-2),pole=(1,.35,.1),wrist=(0,.275,WH),palm=(0,-1,0),flat=1,turn=14,ankle=(AX+.0,AY,ANK+.028),foot=74,toe=88,yaw=YAW*.7,knee=(-1,.42,.0))
def plank_keys():
    p=pushup(0); R,H=solve2(p); h=(H['upperleg01.L']+H['upperleg01.R'])/2; an,ft,tt=p['_footL']
    q=dict(hip=(h[0],h[2]),ankle=(an[0],-an[1],an[2]),foot=ft,toe=tt); 
    for k in('pelvis','chest','head','clav','pole','wrist','palm','flat','turn','yaw','knee'): q[k]=p[k]
    return q
_K={}
def down(t,D=1.75):
    """standing to high plank"""
    if not _K: _K.update(a=stand(0),b=crouch(),c=plank_keys())
    u=seg(t,.0,.80); v=seg(t,.88,1.45)
    if v<=0:
        q=lerp(_K['a'],_K['b'],u)
        w0,w1=np.array(_K['a']['wrist']),np.array(_K['b']['wrist']); w=w0*(1-u)+w1*u; w[0]-=.13*np.sin(np.pi*u); w[2]+=.02*np.sin(np.pi*u); q['wrist']=w
        q['flat']=seg(t,.38,.78); q['foot']=90-16*seg(t,.35,.8); q['ankle']=np.array([AX,AY,ANK+.028*seg(t,.35,.8)]); q['hip']=np.array(q['hip'])+[.10*np.sin(np.pi*u),0]
    else:
        q=lerp(_K['b'],_K['c'],v); an=np.array(q['ankle']); an[2]+=.115*np.sin(np.pi*v)**1.0; q['ankle']=an
        q['foot']=74+(_K['c']['foot']-74)*seg(t,.86,1.30); q['toe']=88+(4-88)*np.sin(np.pi*v)**2*.55+(_K['c']['toe']-88)*v; q['hip']=np.array(q['hip'])+[0,.03*np.sin(np.pi*v)]
    return q
for f_ in('moves.py','moves2.py','moves3.py','moves4.py','moves5.py','moves6.py','moves7.py','moves8.py','moves9.py','moves10.py','moves11.py','moves12.py','moves13.py','moves14.py','moves15.py','moves16.py','moves17.py','moves18.py','moves19.py','moves20.py','moves21.py','moves22.py','moves23.py','moves24.py','moves25.py'): exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),f_)).read())
CLIPS={'stand':(stand,4.0),'squats':(squat,3.6),'push-ups':(pushup,3.0),'90-degree-hold-toe-taps':(toe_taps,5.2),'to-plank':(down,1.75),**MOVES}
pushup(0,ref=True); solve2(pushup(0,ref=True))
if __name__=='__main__':
    for n,(f,d) in CLIPS.items():
        print(n)
        for t in np.linspace(0,d,8):
            p=f(t); R,H=solve2(p); u=nz(H['upperarm01.L']-H['lowerarm01.L']); v=nz(H['wrist.L']-H['lowerarm01.L']); a=nz(H['upperleg01.L']-H['lowerleg01.L']); b=nz(H['foot.L']-H['lowerleg01.L'])
            print(f'  {t:.2f} elbow {np.degrees(np.arccos(u@v)):.0f} knee {np.degrees(np.arccos(a@b)):.0f} hip',H['upperleg01.L'].round(3),'knee',H['lowerleg01.L'].round(3),'ankle',H['foot.L'].round(3),'wrist',H['wrist.L'].round(3),'shoulder',H['upperarm01.L'].round(3))
