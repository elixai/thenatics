# ================================================================= on his side; push-ups with his hands on the box; calf raises at the wall, hops, toe touches, step-ups
UARM,FARM,LEGL=.25567,.26938,.86914          # his upper arm, his forearm to the wrist, his leg from hip to ankle
PROP=dict(hand=(.965,-.285),rest=.048,foot=.050,on=.110)          # where his left hand is (as when he sits), how high a resting elbow and a foot on its edge are, how far his feet are apart, one on the other
_aw=lambda v,s:np.array([v[0],-v[1] if s=='L' else v[1],v[2]])          # from the room to "outward"
def _onside(c,q,at,feet,b=0,arm=0):
    """on his left side, his chest to the left. c, q: how his chest and hips lean (180: level, less: head higher); at: where his shoulders are; feet: his ankles, or None when his legs are straight"""
    p=dict(S=(at[0],at[2]),y=at[1],chest=c,pelvis=q,head=c-4,twc=90,twp=90,twh=87,clav=(0,0),palm=(0,-1,0),turn=14,flat=0,rel=0,hx=0,pole=(1,0,0),wrist=(0,0,0),yaw=0,ankle=(0,0,0),foot=q,toe=q,twf=90)
    p['L']=dict(clav=(4,8+1.2*b),knee=(0,1,0)); p['R']=dict(clav=(2,6),knee=(0,-1,0)); return p
def _elbow(): hx,hy=PROP['hand']; return np.array([hx-.004,hy+np.sqrt(FARM**2-(PROP['rest']-WH)**2),PROP['rest']])
def _sideup(b=0,arm=0,low=0,hz=None,bend=0,feet=None):
    """on his left forearm and the edge of his left shoe. b: breathing; arm: how his free arm sways; low: how far his hips sink, in meters. hz, bend, feet: on the way there, with his hips at that height"""
    e=_elbow(); at=np.array([e[0]-.10,e[1],.50]); th=20.; lo,hi=0.,70.
    def fit(p,at):
        for _ in range(4): sh=solve2(p)[1]['upperarm01.L']; at=at+[e[0]-.012-sh[0],e[1]-.012-sh[1],e[2]+np.sqrt(UARM**2-.012**2*2)-sh[2]]; p['S']=(at[0],at[2]); p['y']=at[1]
        return p,at
    if feet and hz is None: th=feet[3]
    for _ in range(12 if hz is None else 16):
        if hz is not None: th=(lo+hi)/2
        p,at=fit(_onside(180-th+.5*b,180-th+bend-120*low,at,None,b),at); H=solve2(p)[1]; hL,hR=H['upperleg01.L'],H['upperleg01.R']; m=(hL+hR)/2
        if hz is not None: lo,hi=(th,hi) if m[2]>hz else (lo,th)
        if feet: continue
        L=LEGL*.994; aL=np.array([hL[0]-np.sqrt(L*L-(hL[2]-PROP['foot'])**2),hL[1],PROP['foot']]); r=np.radians(th); aR=aL+np.array([-np.sin(r),0,np.cos(r)])*PROP['on']; v=hR-aR; n=np.linalg.norm(v); aR=hR-v/n*min(L,n); v=m-(aL+aR)/2; th=np.degrees(np.arctan2(v[2],v[0]))
    if feet: aL,aR,f,_=feet; p['foot']=p['toe']=f
    H=solve2(p)[1]; sh,r=H['upperarm01.L'],H['upperarm01.R']; wL=np.array([*PROP['hand'],WH]); wR=r+np.array([-.02+.010*arm,-.030+.012*arm,.5185]); p['_at']=(aL,aR,p['foot'],th)
    p['L'].update(wrist=_aw(wL,'L'),pole=_aw(e-sh,'L'),flat=1,turn=88,ankle=_aw(aL,'L')); p['R'].update(wrist=_aw(wR,'R'),pole=_aw((0,1,-.2),'R'),hx=1,hf=(-.02,.02,1),hn=(0,-1,0),ankle=_aw(aR,'R')); return p
def _sidefeet():
    if 'sidefeet' not in _L: _L['sidefeet']=_sideup()['_at']
    return _L['sidefeet']
def side_plank(t,D=4.0): a=2*np.pi*t/D; s=(1-np.cos(a))/2; return _sideup(np.sin(a),np.sin(a),.022*s,feet=_sidefeet())
def _toside():
    """from sitting he turns onto his left hip and forearm, stretches his legs, and pushes his hips up"""
    st=key(_sitting()); F=_sidefeet(); T=key(side_plank(0)); prop=lambda hz,b:key(_sideup(hz=hz,bend=b,feet=F)); hold=dict(wrist=_aw((.735,-.330,WH),'R'),flat=1,turn=-62,hx=0,palm=(0,-1,0),pole=(1,.0,.35),rel=0,clav=(8,-2))
    lie=prop(.212,21); mid=prop(.255,14); half=prop(.295,9); up=prop(.335,4); lie['R'].update(hold); reach=lambda q,at,hf,hn,**k:one(q,'R',wrist=_aw(at,'R'),flat=0,hx=1,hf=hf,hn=hn,**k)
    mid=reach(mid,(.745,-.400,.400),(-.15,-.90,-.10),(-.1,.1,-1),pole=(.3,.2,-1),turn=-20,clav=(6,2)); half=reach(half,(.750,-.490,.700),(-.10,-1,.15),(0,-.15,-1),pole=(.2,.4,-1),turn=-10,clav=(8,3)); up=reach(up,(.770,-.330,.960),(-.05,-.62,.78),(0,-.78,-.62),pole=(.2,.6,-.7),turn=0,clav=(4,4))
    k=dict(hip=(.590,.086),y=-.012,pelvis=112,chest=121,head=106,twc=52,twp=46,twh=30,clav=(0,4),palm=(0,-1,0),turn=14,flat=0,rel=0,yaw=0,wrist=(0,0,0),pole=(1,0,0),ankle=(0,0,0),foot=90,toe=90,knee=(-1,0,0),twf=0)
    k['L']=dict(wrist=_aw((*PROP['hand'],WH),'L'),flat=1,turn=52,pole=(1,-.25,-.35),clav=(-2,10),ankle=_aw((.115,-.120,.085),'L'),foot=128,toe=128,twf=62,knee=(-.4,1,.45)); k['R']=dict(wrist=_aw((.830,-.060,.300),'R'),flat=.1,turn=-20,pole=(.6,.6,-.5),clav=(6,2),ankle=_aw((.180,.090,.150),'R'),foot=104,toe=108,twf=22,knee=(-.8,.2,.7)); k=key(k)
    k2=lerp(k,lie,.55); k2['R']['ankle']=k2['R']['ankle']+np.array([0,0,.045])
    return Keys([0,.06,.54,.84,1.18,1.26,1.56,1.80,2.02,2.32,2.4],[st,st,k,k2,lie,lie,mid,half,up,T,T])
def to_side(t):
    if 'toside' not in _L: _L['toside']=_toside()
    return _L['toside'](t)
MOVES.update({'plank-side-hold':(side_plank,4.0),'to-side-plank':(to_side,2.4)})
# ------- hands on the box, a little wider than his shoulders
incline=lambda t:_press('incline',seg(t,.12,.98)-seg(t,1.10,1.88),OPEN)
MOVES.update({'incline-push-ups':(incline,2.0),'to-incline-plank':(_toincline('incline',OPEN,.255),2.3)})
# ------- at the wall: his heels come down and go up again
WCR=(.10,.68,.82,1.38,1.60)
def wall_calf(t): u=seg(t,WCR[0],WCR[1])-seg(t,WCR[2],WCR[3]); p=_wsit(0); f=p['foot']; p['hip']=(p['hip'][0],p['hip'][1]-.010*u); p.update(_heels(f+(90-f)*u)); return _ahead(p,0,0,-3)
# ------- feet apart and together, in the high plank and on the forearms
high_jacks=_hopping('oc',[.095,.300],.54)
def _lowhop(dc=0,dp=0,wide=.095,lift=None):
    """on his forearms; lift: both feet in the air, how far apart"""
    p=low(.205,.075); p['chest']+=dc; p['pelvis']+=dp; p['ankle']=planted(XP,72,wide=wide)
    if lift is not None: H=solve2({**p,'ankle':planted(XP,72,wide=lift)})[1]; a=H['foot.L']; p.update(ankle=(a[0]-.030,lift,a[2]+.052),foot=8,toe=20,knee=(-.35,.06,-1))
    return p
def _forearmhops(P):
    spots=(.095,.300); ts=[]; ks=[]
    for i,a in enumerate(spots): b=spots[1-i]; t=i*P; ts+=[t,t+.085,t+.20,t+.20+(P-.20)*.48]; ks+=[_lowhop(-2,-3.5,a),_lowhop(.8,1.5,a),_lowhop(-2.5,-4.5,a),_lowhop(-7,-10,lift=(a+b)/2)]
    return Keys(ts,ks,2*P)
def _lowhopping(name,P):
    def f(t):
        if name not in _L: _L[name]=_forearmhops(P)
        t=t%(2*P); i=int(t/P); q=_L[name](t)
        if t-i*P>.20: return q
        g=planted(XP,float(q['L']['toe']),wide=(.095,.300)[i]); p={k:v for k,v in q.items() if k[0]!='_'}
        for s in 'LR': p[s]={**q[s]}; p[s].pop('ankle')
        p['ankle']=g; return key(p)
    return f
open_closed=_lowhopping('ocl',.54); open_closed_vest=_lowhopping('ocv',.62)
# ------- on his back, legs straight up: his hands go up to his toes
TT=dict(P=1.70,ks=(.08,.68,.80,1.52),leg=(91,6,.074,22))
def _touch(c):
    """c: 0 with his shoulders on the floor, 1 with his fingertips at his toes"""
    hip=(LX,HIPZ); m=lambda a,b:a+(b-a)*c; p=dict(hip=hip,pelvis=m(183,177),chest=m(176,127),head=m(166,106),clav=(m(2,13),m(4,2)),palm=(0,-1,0),turn=14,flat=0,rel=0,wrist=(0,0,0),pole=(.2,1,.1),hx=0,fist=.04); th,kn,y,pf=TT['leg']; p.update(_leg(th+2.5*c,kn,y,hip,pf),knee=(1,.05,.2))
    R,H=solve2(p)
    for s,sg in(('L',-1),('R',1)):
        sh=H['upperarm01.'+s]; A=R['toe2-1.'+s]; q=H['toe2-1.'+s]+A@(TTIP); v0=np.array([-.10,sg*-.02,1.]); v0/=np.linalg.norm(v0); v1=q-sh; r1=np.linalg.norm(v1); v1/=r1; v=v0*(1-c)+v1*c; v/=np.linalg.norm(v); w=sh+v*min(.5225,.5225*(1-c)+(r1-.200)*c); n=np.array([-1.,sg*-.9,0]); n-=v*(n@v); n/=np.linalg.norm(n)
        p[s]=dict(wrist=_aw(w,s),hf=_aw(v,s),hn=_aw(n,s),hx=1); p['_reach']=r1-.5225-.200
    return p
TTIP=np.array([0,-.068,.012])          # the tip of his shoe, seen from where the toes bend
def toe_touch(t): k=TT['ks']; return _touch(seg(t,k[0],k[1])-seg(t,k[2],k[3]))
def _legsup():
    """from lying with his hands behind his head: his legs go up one after the other, then his arms"""
    a=key(_lie()); T=key(_touch(0)); m=lerp(a,T,.5); hip=(LX,HIPZ)
    for s,d in(('L',.10),('R',0)): m[s].update({k:(np.array(v,float) if np.ndim(v) else float(v)) for k,v in _leg(72,88-60*d,.090,hip,24).items()}); m[s].update(rel=1.,wr=np.array([.12,.16,.27]),hx=.7,pole=np.array([.2,1,.2]),fist=.10,hf=np.array([-.1,-.35,.9]),hn=np.array([-.9,-.4,-.1]))
    return Keys([0,.06,.58,1.14,1.2],[a,a,m,T,T])
def legs_up(t):
    if 'legsup' not in _L: _L['legsup']=_legsup()
    return _L['legsup'](t)
# ------- up onto the box and down again, his left foot first both times it goes up
SB=dict(x=-.055,h=.500)          # the box he steps on: its near edge and its height
SX_=SB['x']-.075                 # where his ankles are on it
def _swinging(p,l,r):
    """arms swing from the shoulders; l, r: how far forward each one is, in degrees"""
    a0=STAND0
    for s,a in(('L',l),('R',r)):
        f=np.clip(a/45,0,1); v=np.array(a0[s]['wr'],float); n=np.linalg.norm(v)*(1-.09*f); b=np.radians(a); q=np.array([-np.sin(b)*n,v[1]*(1-.35*f),-np.cos(b)*n*.985]); p[s].update(rel=1.,wr=q,wrist=np.zeros(3),flat=0,hx=0,palm=np.array([-.35+.35*f,-1,.15*f]),pole=np.array([1,.35-.15*f,-.9*f]),fist=.22*f+.04)
    return p
def _atbox():
    """what the moments on and around the box are made of: standing, a foot on it, on the floor, in the air, his height on it, and one moment"""
    st=STAND0; on=dict(ankle=(SX_,.112,ANK+SB['h']),foot=90,toe=90,yaw=12,knee=(-1,.30,0)); fl=lambda f=90,t=90:{**ball(f,t),'knee':(-1,.34,0)}; air=lambda x,y,z,f,k=.30,up=0,yaw=14:dict(ankle=(x,y,z),foot=f,toe=f+4,yaw=yaw,knee=(-1,k,up)); top=.9655+SB['h']
    def k(x,z,y,pe,ch,hd,l,r,al,ar,clav=(2,-1)):
        q=key(dict(hip=(x,z),y=y,pelvis=pe,chest=ch,head=hd,clav=clav,palm=(0,-1,0),turn=14,flat=0,rel=0,wrist=(.2,.3,.9),pole=(1,.35,0),L=l,R=r,ankle=(0,0,0),foot=90,toe=90,yaw=0,knee=KN)); return _swinging(q,al,ar)
    return st,on,fl,air,top,k
def _stepmoments():
    st,on,fl,air,top,k=_atbox()
    K=[(0,st),(.05,st),
       (.25,k(.310,.9610,.050,89,87,87,air(.222,.130,.340,84,.28,.5),fl(),-14,16)),
       (.36,k(.306,.9605,.058,89,86,86,air(.125,.125,.632,93,.26,.7),fl(),-18,24)),
       (.46,k(.300,.9600,.062,90,85,86,air(-.040,.118,.672,88,.24,.8),fl(),-20,30)),
       (.58,k(.262,.9570,.052,86,79,84,on,fl(88,90),-20,34)),
       (.80,k(.110,1.055,.000,80,70,79,on,fl(58,86),-10,22)),
       (1.00,k(-.020,1.225,-.045,81,72,80,on,air(.215,.140,.470,48,.26,.2),8,0)),
       (1.18,k(-.095,1.375,-.045,86,81,84,on,air(.030,.125,.690,72,.24,.4),16,-10)),
       (1.36,k(SX_+.004,top-.006,-.018,89,88,88,on,on,6,-2)),
       (1.52,k(SX_+.006,top,0,90,90,88.5,on,on,0,0,(1,-1.2))),(1.60,k(SX_+.006,top,0,90,90,88.5,on,on,0,0,(1,-1.2))),
       (1.78,k(-.112,top-.040,-.050,86,83,83,on,air(.010,.125,.668,88,.26,.2),14,-8)),
       (1.91,k(-.085,1.350,-.054,82,77,79,on,air(.160,.132,.600,80,.26,.2),18,-6)),
       (2.04,k(-.025,1.235,-.052,80,71,76,on,air(.240,.142,.470,62,.26,.1),20,-4)),
       (2.24,k(.105,1.050,-.020,79,70,77,on,air(.300,.160,.222,58,.30,0),16,6)),
       (2.36,k(.180,.9700,.018,82,75,80,on,fl(64,87),8,14)),
       (2.51,k(.262,.9560,.050,87,82,84,air(.020,.120,.672,92,.24,.7),fl(84,90),-4,18)),
       (2.62,k(.290,.9590,.052,88,85,86,air(.165,.127,.570,92,.26,.5),fl(),-9,16)),
       (2.76,k(.302,.9610,.044,89,88,87,air(.232,.140,.290,84,.29,.3),fl(),-10,10)),
       (2.94,k(.306,.9630,.018,90,89.5,88,fl(82,90),fl(),-3,4)),(3.05,st),(3.10,st)]
    return [(a,both(b,rel=1.) if b is st else b) for a,b in K]
def _stepup_keys(): K=_stepmoments(); return Keys([a for a,_ in K],[b for _,b in K])
def step_up(t):
    if 'stepup' not in _L: _L['stepup']=_stepup_keys()
    return _L['stepup'](t*3.10/2.80)
MOVES.update({'wall-sit-calf-raises':(wall_calf,WCR[4]),'plank-open-and-closed':(open_closed,1.08),'plank-open-and-closed-weighted-vest':(open_closed_vest,1.24),'high-plank-jacks':(high_jacks,1.08),'toe-touches':(toe_touch,TT['P']),'to-legs-up':(legs_up,1.2),'box-step-up':(step_up,2.80)})
