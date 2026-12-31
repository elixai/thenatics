# ================================================================= six more from standard form: a handstand hold, two on his back, one from the bar, one on his seat, one at the wall
# ------- upside down against the wall he stands on his hands: he breathes and shifts his weight a little from hand to hand
def hs_hold(t,D=4.0):
    a=2*np.pi*t/D; q=_leaning('handstand',.14*np.sin(a)); q['chest']+=.7*np.sin(2*a); q['head']+=1.2*np.sin(a); return q
# ------- on his back, legs long, palms on the floor beside his hips
LEGLOW=4.5          # how far his straight legs are off the floor at the lowest, in degrees
def _onback(legs=None,curl=0,b=0):
    """legs: the two legs, or None when they are just above the floor; curl: how far his hips roll up with them, 0 to 1; b: breathing"""
    hip=(LX,HIPZ+.005); p=dict(hip=hip,pelvis=183-5*curl,chest=175+.6*b,head=162-.5*b,clav=(1,3),wrist=(.704,.300,WH),flat=1,turn=4,palm=(0,-1,0),rel=0,pole=(.25,1,.2)); p.update(_leg(LEGLOW,3,.070,hip,34)) if legs is None else p.update(legs); return p
_along=lambda th,kn,y=.070,pf=34:_leg(th,kn,y,(LX,HIPZ+.005),pf)
LR=dict(P=2.45,k=(.06,.88,1.02,2.33))
def leg_raise(t): k=LR['k']; u=seg(t,k[0],k[1])-seg(t,k[2],k[3]); return _onback(_along(LEGLOW+(88-LEGLOW)*u,3+4*u,pf=34-8*u),curl=u**3)
def flutter(t,P=.60):
    s=np.sin(2*np.pi*t/P); k=np.sin(2*np.pi*(t-.05)/P); return _onback(dict(L=_along(16+8.5*s,6-3.5*k,.080),R=_along(16-8.5*s,6+3.5*k,.080)))
def _flatten():
    """from sitting he rolls down onto his back; his hands slide forward to his hips and his legs stretch out"""
    st=key(_sitting()); T=key(_onback()); hand=lambda x,z=WH,f=1.:dict(wrist=(x,.292,z),flat=f,palm=(0,-1,0),turn=14,rel=0,pole=(1,.55,.1))
    a=key(dict(hip=(LX-.002,.084),pelvis=128,chest=128,head=112,clav=(-9,8),**hand(.955),**_along(40,66,.110,26))); b=key(dict(hip=(LX,HIPZ),pelvis=162,chest=153,head=134,clav=(-5,7),**hand(.850,WH+.012,.9),**_along(24,36,.090,30)))
    return Keys([0,.06,.52,.88,1.32,1.4],[st,st,a,b,T,T])
# ------- on his seat, body and legs a V, arms straight ahead
BOAT=dict(th=36,kn=4,pelvis=118,chest=121,head=103)
def _boat(b=0,w=0):
    """b: breathing; w: a little trembling to stay in balance"""
    B=BOAT; th=B['th']+.9*w; p=_seat(B['chest']+.5*b-.5*w,B['pelvis']-.4*w,B['head']-.5*b,(5,1+.8*b),_shins(th,B['kn'],34,.072),dict(wrist=(.4,.2,.5),flat=0,palm=(0,-1,0),turn=14,rel=0,pole=(0,1,-1)),_sz(B['th'])); H=solve2(p)[1]; sh=H['upperarm01.L']; r=.519; y=.205; dy=y+sh[1]; dz=-.045+.006*w; d=np.arcsin(dz/r)
    p.update(wrist=(sh[0]-np.sqrt(r*r-dy*dy-dz*dz),y,sh[2]+dz),hx=1,hf=(-np.cos(d),0,np.sin(d)),hn=(0,-1,0),fist=.06,grip=0,pole=(0,.8,-1)); return p
def boat(t,D=4.0): a=2*np.pi*t/D; return _boat(np.sin(a),np.sin(3*a)*.6+np.sin(2*a)*.4)
def _toboat():
    st=key(_sitting()); T=key(_boat()); m=key(_seat(112,110,97,(1,3),_shins(56,74,28,.090),dict(wrist=(.700,.300,.330),flat=0,palm=(0,-1,0),turn=14,rel=0,pole=(.6,.7,-.6),hx=.8,hf=(-.9,-.05,-.3),hn=(0,-1,0),fist=.10),_sz(56)))
    return Keys([0,.06,.50,1.02,1.1],[st,st,m,T,T])
# ------- hanging from the bar, his knees come up in front of him
KR=dict(P=1.95,k=(.08,.72,.86,1.72),th=121,kn=112)
def _kneesup(c,K=None):
    """c: 0 hanging loose, 1 with his knees as high as his belly and his hips rolled up under him"""
    p=_dead(.45*c); x,z=p['S']; p['S']=(x+.020*c,z); p['chest']+=3*c; p['pelvis']+=17*c; p['head']-=9*c; H=solve2(p)[1]; w=H['wrist.L']; sh=H['upperarm01.L']
    p['S']=(p['S'][0],p['S'][1]-(sh[2]-(w[2]-np.sqrt((.5251*.9975)**2-(w[0]-sh[0])**2-(w[1]-sh[1])**2)))); H=solve2(p)[1]; h=(H['upperleg01.L']+H['upperleg01.R'])/2
    K=K or KR; th0,kn0=KR['rest']; th=th0+(K['th']-th0)*c; kn=kn0+(K['kn']-kn0)*(seg(c,0,.45) if 'long' in K else c**.9); A,B=np.radians(th),np.radians(th-kn)
    an=h-np.array([np.sin(A)*.4223+np.sin(B)*.4464,0,np.cos(A)*.4223+np.cos(B)*.4464]); f=90+th-kn-7.6-K.get('long',18)*c; p.update(ankle=(an[0],.098,an[2]),foot=f,toe=f+10*(1-c)+4*c,knee=(-1,.10,.25*c)); return p
KR['rest']=(6.8,29.2)          # how his legs hang in _dead(0)
def knee_raise(t): k=KR['k']; return _kneesup(seg(t,k[0],k[1])-seg(t,k[2],k[3]))
def _once(n,make):
    def f(t):
        if n not in _L: _L[n]=make()
        return _L[n](t)
    return f
MOVES.update({'handstand-hold-against-the-wall':(hs_hold,4.0),'leg-raises':(leg_raise,LR['P']),'leg-flutters':(flutter,1.20),'to-flat':(_once('flat',_flatten),1.4),'boat-hold':(boat,4.0),'to-boat':(_once('boat',_toboat),1.1),'hanging-knee-raises':(knee_raise,KR['P']),
       'wall-sit':(lambda t:_wsit(t,up=90),4.0),'to-wall-sit-flat':(_once('wall-flat',lambda:_towall(90)),1.96)})
