# ================================================================= on his side; push-ups with his hands on the box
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
