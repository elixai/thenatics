# ================================================================= the low bar: Australian pull-ups
LB=(-.10,1.10); LY=dict(regular=.250,wide=.430,close=.100)          # the bar in front of him, and how far out each hand holds it
HEEL=-.647; BOXH=.500; BOXX=-1.200                                  # where his heels stay: on the floor, or on the box
_ang=lambda a:(lambda r:(np.array([-np.cos(r),0,np.sin(r)]),np.array([-np.sin(r),0,-np.cos(r)])))(np.radians(a))
def _grip(y,e,under=0,at=None):
    """a hand closed over the bar; e: how steeply the forearm comes up to it; under=1 palm up"""
    hf,hn=_ang(e); hn=hn*(1-2*under); w=np.array([(at or LB)[0],y,(at or LB)[1]])-hf*.076-hn*.032
    return dict(wrist=w,hf=hf,hn=hn,hx=1.,grip=1.,fist=0.)
def _mix(a,b,u,lift=0):
    """from one hand position to another; lift: how far it clears the bar on its way"""
    q={k:np.array(a[k],float)*(1-u)+np.array(b[k],float)*u for k in a}; b_=np.sin(np.pi*np.clip(u,0,1)); q['wrist']=q['wrist']+np.array([.35*lift*b_,0,lift*b_]); q['grip']=q['grip']*(1-.55*b_*(lift>0))
    if np.dot(a['hn'],b['hn'])<-.5: q['hn']=np.array(a['hn'])*np.cos(np.pi*u)+np.array([0,-1.,0])*np.sin(np.pi*u)          # the palm turns over by way of facing the other hand
    for k in('hf','hn'): q[k]=q[k]/max(np.linalg.norm(q[k]),1e-6)
    return {k:(float(v) if np.ndim(v)==0 else v) for k,v in q.items()}
def _row(th,hands,phi=0,feet=.105,x=HEEL,z=0,out=.55,chest=0,head=4,clav=None,d=0,twist=0,pole=None):
    """Straight from the heels to the head, leaning back at th degrees above the floor, phi to his left.
    hands: for each side a function of (pose, joints, elevation of that forearm) that says where the hand is. d=0 arms long, d=1 pulled up."""
    c=180-th; ft=heel(172-th,x,feet,z,yaw=6,knee=(-.4,.05,1)); an=np.array(ft['ankle']); r=np.radians(th); f=np.radians(phi); m=lambda a,b:a+(b-a)*d
    p=dict(pelvis=c+m(1.5,2.5),chest=c-m(1,5)-chest,head=c+head,rollp=.35*phi,rollc=phi,rollh=.55*phi,clav=clav or (m(11,-10),m(5,-4)),pole=(1,out,-1),palm=(0,-1,0),turn=14,flat=0,rel=0,**ft)
    n=np.array([np.sin(r),out,-np.cos(r)]); p['pole']=(n[0]*.9-.35*np.cos(r),out,n[2]*.9-.35*np.sin(r))          # elbows go behind him, down along his sides
    if pole is not None: p['pole']=pole
    def put(D): p['hip']=(an[0]+D*np.cos(r),an[2]+D*np.sin(r)*np.cos(f*.8)); p['y']=-D*np.sin(r)*np.sin(f*.8)
    el={'L':m(20,48),'R':m(20,48)}; D=.866; put(D)
    for s in 'LR': p[s]=hands[s](p,None,el[s])
    for k in range(3):
        H=solve2(p)[1]; far=max(np.linalg.norm(H['upperleg01.'+s]-np.array([an[0],(-1 if s=='L' else 1)*an[1],an[2]])) for s in 'LR'); D+=.8665-far; put(D)
        for s in 'LR':
            v=H['wrist.'+s]-H['lowerarm01.'+s]; a=np.degrees(np.arctan2(v[2],-v[0])); el[s]=np.clip(.25*el[s]+.75*a,-25,100); p[s]=hands[s](p,H,el[s])
    return p
hold=lambda y,under=0:(lambda p,H,e:_grip(y,e,under))
def _body(p,H,s,v):
    """a point given from the middle between his shoulders for a man standing up"""
    m=(H['upperarm01.L']+H['upperarm01.R'])/2; sg=1 if s=='L' else -1; q=m+turned((v[0],-sg*v[1],v[2]),float(p['chest']),float(p.get('rollc',0))); return np.array([q[0],-sg*q[1],q[2]])
def _dir(p,s,v): sg=1 if s=='L' else -1; q=turned((v[0],-sg*v[1],v[2]),float(p['chest']),float(p.get('rollc',0))); return np.array([q[0],-sg*q[1],q[2]])
def onback(s):
    """the back of the free hand rests on the small of his back"""
    def f(p,H,e):
        H=H or solve2({**p,'wrist':(0,.3,.8),'pole':(1,1,0)})[1]; return dict(wrist=_body(p,H,s,(.098,.085,-.325)),hf=_dir(p,s,(.06,-1,.12)),hn=_dir(p,s,(1,.06,.05)),hx=1.,grip=0.,fist=.30,pole=_dir(p,s,(.55,1,-.1)))
    return f
def onbelly(s,off=0.):
    def f(p,H,e):
        H=H or solve2({**p,'wrist':(0,.3,.8),'pole':(1,1,0)})[1]; return dict(wrist=_body(p,H,s,(-.150-off,.120,-.300)),hf=_dir(p,s,(-.05-off*2,-1,.05)),hn=_dir(p,s,(1,-.05,.05)),hx=1.,grip=0.,fist=.18,pole=_dir(p,s,(.25,1,-.5)))
    return f
def reach(y,z=1.205):
    """the free arm stretched out over the bar"""
    def f(p,H,e,s='R'):
        H=H or solve2({**p,'wrist':(0,.3,.8),'pole':(1,1,0)})[1]; sg=1 if s=='L' else -1; a=H['upperarm01.'+s]; dy=y+sg*a[1]; dz=z-a[2]; x=np.sqrt(max(.506**2-dz*dz-dy*dy,.01)); hf,hn=_ang(np.degrees(np.arctan2(dz,x))-14); return dict(wrist=np.array([a[0]-x,y,z]),hf=hf,hn=hn,hx=1.,grip=0.,fist=.20)
    return f
def change(a,b,u,lift=0):
    if u<=0: return a
    if u>=1: return b
    def f(p,H,e):
        q0,q1=a(p,H,e),b(p,H,e); pl=np.array(p['pole'],float)
        if 'pole' in q0 or 'pole' in q1: q0={'pole':pl,**q0}; q1={'pole':pl,**q1}
        return _mix(q0,q1,u,lift)
    return f
def _reachable(hands,lo,hi,**k):
    """how far he can lean back until the arms that hold on are long: the lowest th"""
    for _ in range(14):
        m=(lo+hi)/2; p=_row(m,hands,d=0,**k); H=solve2(p)[1]; miss=max(np.linalg.norm(mir(p[s]['wrist'],1 if s=='L' else -1)-H['upperarm01.'+s]) for s in 'LR' if p[s]['grip']>.5); lo,hi=(lo,m) if miss<.5225 else (m,hi)
    return hi
TH={}; TOP=52.2; VEST=1.4          # how upright he is when the bar touches his chest, and how much less with the weighted vest on
def bottom(kind,hands,**k):
    if kind not in TH: TH[kind]=_reachable(hands,k.pop('lo',22),k.pop('hi',60),**k)
    return TH[kind]
GR={k:{s:hold(y) for s in 'LR'} for k,y in LY.items()}; OUT=dict(regular=.62,wide=1.05,close=.16)
def _pull(kind,d,phi=0,top=None,hands=None,more=0,**k):
    """d=0 hanging back on long arms, d=1 chest at the bar"""
    b=bottom(kind,GR[kind]); return _row(b+((top or TOP)+more-b)*d,hands or GR[kind],phi,out=k.pop('out',OUT[kind]),d=d,**k)
def _reps(kind,D,ks,lo=0,hi=1,**k):
    """down at t=0; up between ks[0] and ks[1], down between ks[2] and ks[3]"""
    return lambda t:_pull(kind,lo+(hi-lo)*(seg(t,ks[0],ks[1])-seg(t,ks[2],ks[3])),**k)
row=_reps('regular',2.2,(.10,.95,1.08,2.10)); row_close=_reps('close',2.15,(.10,.93,1.05,2.05)); row_wide=_reps('wide',1.75,(.06,.76,.86,1.68))
row_vest=_reps('regular',1.75,(.06,.76,.86,1.68),more=-VEST); close_vest=_reps('close',1.75,(.06,.76,.86,1.68),more=-VEST)
half_low=_reps('regular',1.55,(.06,.68,.76,1.48),0,.50); half_top=lambda t:_pull('regular',1-.52*(seg(t,.06,.60)-seg(t,.66,1.24)))
def archer(t,D=1.75,less=0):
    """pulls himself over to one hand while the other arm stays long"""
    d=seg(t,.08,.80)-seg(t,.92,1.68); return _pull('wide',d,phi=15.5*d**1.15,more=.3-less,out=1.0-.25*d)
def _hop_off(u,s,y,to=None,h=.055):
    """for a moment the hand is off the bar, open: u runs from 0 to 1"""
    a,b=hold(y),hold(y if to is None else to)
    def f(p,H,e):
        q=_mix(a(p,H,e),b(p,H,e),seg(u,0,1)); k=np.sin(np.pi*np.clip(u,0,1)); q['wrist']=q['wrist']+np.array([.030*k,0,h*k]); q['grip']=1-.80*k**.6; return q
    return f
def explosive(t,D=1.32):
    d=seg(t,.05,.58)-seg(t,.70,1.29); u=(t-.47)/.33; pop=np.sin(np.pi*np.clip(u,0,1)); return _pull('regular',d,hands={s:_hop_off(u,s,LY['regular'],h=.075) for s in 'LR'} if 0<u<1 else None)
def open_closed(t,D=2.70):
    """at the top both hands leave the bar and land wide, then close"""
    h=D/2; m=t>=h; v=t-h if m else t; d=seg(v,.05,.60)-seg(v,.74,1.32); a,b=(LY['close'],LY['wide']) if m else (LY['wide'],LY['close']); u=(v-.48)/.36; w=seg(u,0,1); y=a+(b-a)*w; pop=np.sin(np.pi*np.clip(u,0,1)); k=(y-LY['close'])/(LY['wide']-LY['close'])
    lo=bottom('close',GR['close'])*(1-k)+bottom('wide',GR['wide'])*k; hands={s:(_hop_off(u,s,a,b,h=.075) if 0<u<1 else hold(y)) for s in 'LR'}; return _row(lo+(TOP-lo)*d,hands,out=OUT['close']*(1-k)+OUT['wide']*k,d=d)
def commando(t,D=7.4):
    """one palm up, one palm down; after two pulls the hands trade places"""
    h=D/2; m=t>=h; v=t-h if m else t; r=1.50; w=v%r if v<2*r else 0; d=seg(w,.06,.64)-seg(w,.74,1.44); o=('R','L') if m else ('L','R')          # o[0] has its palm up
    y=.185; H={o[0]:hold(y,1),o[1]:hold(y,0)}
    if v>2*r: a,b=2*r,2*r+.36; H[o[0]]=change(hold(y,1),hold(y,0),seg(v,a,b),.055); H[o[1]]=change(hold(y,0),hold(y,1),seg(v,a+.34,b+.34),.055)
    lo=bottom('mixed',{'L':hold(y,1),'R':hold(y,0)}); return _row(lo+(TOP-lo)*d,H,out=.38,d=d)
def three_grips(t,D=6.6,less=0):
    """one pull wide, one at shoulder width, one close; the hands move while he hangs back"""
    r=D/3; i=int(t/r)%3; v=t-i*r; n=['wide','regular','close']; a,b=n[i],n[(i+1)%3]; d=seg(v,.06,.80)-seg(v,.90,1.70); q={'L':seg(v,1.60,1.92),'R':seg(v,1.86,2.18)}
    H={s:change(hold(LY[a]),hold(LY[b]),q[s],.055) for s in 'LR'}; k=(q['L']+q['R'])/2; A,B=bottom(a,GR[a]),bottom(b,GR[b]); lo=A*(1-k)+B*k
    lo=max(lo,A,B) if 0<k<1 else lo; w=np.sin(np.pi*k)**.5; lo=(A*(1-k)+B*k)*(1-w)+max(A,B)*w; return _row(lo+(TOP-less-lo)*d,H,out=OUT[a]*(1-k)+OUT[b]*k,d=d)
# ---------------------------------------------------------------- one arm
ONE=dict(feet=.175); OY=.115
def _free(kind,s): return onback(s) if kind=='back' else onbelly(s) if kind=='belly' else reach(OY+.03)
def _oneb(): return bottom('one',{'L':hold(OY),'R':hold(OY)},feet=ONE['feet'])
def one_arm(t,D=1.68):
    d=seg(t,.06,.74)-seg(t,.84,1.62); lo=_oneb()+.4; return _row(lo+(TOP-lo)*d,{'L':hold(OY),'R':onback('R')},phi=2.5,feet=ONE['feet'],out=.42,d=d,twist=0)
def one_negative(t,D=2.7):
    """up with both hands, down slowly with one"""
    d=seg(t,.34,.98)-seg(t,1.22,2.62); g=seg(t,.02,.30)-seg(t,1.02,1.36); lo=_oneb()+.4; return _row(lo+(TOP-lo)*d,{'L':hold(OY),'R':change(reach(OY+.03),hold(OY),g)},phi=2.2*(1-g),feet=ONE['feet'],out=.36,d=d)
def _alt(f,h):
    """the second half mirrors the first"""
    def g(t):
        if t<h: return f(t)
        p=dict(f(t-h)); p['L'],p['R']=p['R'],p['L']
        for k in('rollc','rollp','rollh','y'): p[k]=-p.get(k,0)
        return p
    return g
def _holdside(t):
    """both hands up, then one arm holds him at the bar"""
    d=seg(t,.12,.92)-seg(t,4.62,5.62); g=seg(t,1.0,1.42)-seg(t,4.10,4.50); s=np.sin(2*np.pi*t*5)*.10*g; return _pull('close',d,phi=2.4*g+s,hands={'L':hold(LY['close']),'R':change(hold(LY['close']),onbelly('R',.032),g)},out=.30)
one_hold=_alt(_holdside,6.0)
def _swaphold(t):
    """stays up; one arm at a time reaches out"""
    g=seg(t,.10,.42)-seg(t,1.36,1.70); return _pull('close',1-.05*g,phi=2.6*g,hands={'L':hold(LY['close']),'R':change(hold(LY['close']),reach(.15,1.27),g)},out=.30)
swap_hold=_alt(_swaphold,1.83)
# ---------------------------------------------------------------- side to side, high up
def _over(phi,d=1,off=1):
    """chest at the bar, body over to one side; the long arm's hand opens"""
    u=np.clip((abs(phi)-9)/6,0,1); lo='R' if phi>0 else 'L'
    def hand(s):
        y=LY['wide']
        if s!=lo or u<=0 or not off: return hold(y)
        def f(p,H,e): q=_grip(y,e*(1-.5*u)); q['grip']=1-.72*u; q['wrist']=q['wrist']+np.array([.004,0,.010])*u; return q
        return f
    return _pull('wide',d,phi=phi,out=.95,hands={s:hand(s) for s in 'LR'})
def typewriter(t,D=3.8): return _over(15.5*np.tanh(2.3*np.sin(2*np.pi*t/D))/np.tanh(2.3))
def _sideneg(t):
    """up in the middle, over to one side, and down slowly on that arm"""
    d=seg(t,.20,1.05)-seg(t,2.35,4.25); f=seg(t,1.0,1.85)-seg(t,3.05,4.30); return _over(15.5*f,d)
side_negative=_alt(_sideneg,4.8)
_side=PchipInterpolator([0,.05,.1,.2,.35,.5,.65,.8,1],[0,1.9,3.9,7.9,12.0,14.4,15.9,16.8,17.5])          # how far over he is at each height when that arm stays long
def _circle(t):
    """up on his right with the left arm long, across the bar, down on his left; both hands hold on"""
    d=seg(t,.10,1.12)-seg(t,2.70,4.02); f=1-2*seg(t,1.00,2.70); return _pull('wide',d,phi=-f*_side(d),more=.3*f*f*d,out=1.0-.25*d*f*f)
around=_alt(_circle,4.2)          # the second circle goes the other way
# ---------------------------------------------------------------- face pulls: feet further out, the bar comes to the forehead, elbows high and wide
FHEEL=-1.285
def _face(d):
    hands={s:hold(.085) for s in 'LR'}; lo=TH.get('face')
    if lo is None:
        lo=TH['face']=_reachable(hands,12,40,x=FHEEL,clav=(6,16),head=10)
    th=lo+(33.3-lo)*d; p=_row(th,hands,x=FHEEL,d=0,clav=(6-10*d,16-4*d),head=10-7*d); r=np.radians(th); p['pole']=(.30*d-.1,1.4,.15-.05*d); H=None
    return p
def face_pulls(t,D=2.25): return _face(seg(t,.08,.92)-seg(t,1.08,2.16))
# ---------------------------------------------------------------- reverse: the bar behind his back, facing the floor
RB=(.500,1.10); RT=dict(L=.955,R=.955)
RL=dict(lo=None,hi=53.4)
def _rev(d,th=None):
    if th is None:
        if RL['lo'] is None:
            a,b=28,56
            for _ in range(14):
                c=(a+b)/2; p=_rev(0,c); H=solve2(p)[1]; miss=np.linalg.norm(mir(p['wrist'],1)-H['upperarm01.L']); a,b=(a,c) if miss<.5215 else (c,b)
            RL['lo']=b
        th=RL['lo']+(RL['hi']-RL['lo'])*d
    m=lambda a,b:a+(b-a)*d; r=np.radians(th)
    def g(e): hf=np.array([np.cos(np.radians(e)),0,np.sin(np.radians(e))]); hn=np.array([np.sin(np.radians(e)),0,-np.cos(np.radians(e))]); w=np.array([RB[0],m(.205,.185),RB[1]])-hf*.076-hn*.032; return dict(wrist=w,hf=hf,hn=hn,hx=1.,grip=1.,fist=0.)
    p=dict(S=(0,0),pelvis=th-m(1,0),chest=th+m(-3,3),head=th+m(8,14),clav=(m(-14,-9),m(2,-4)),pole=(.6,m(.35,.42),m(.9,.35)),palm=(0,-1,0),turn=14,flat=0,rel=0,yaw=0,knee=(-.3,.03,-1)); e=m(2,-8); p.update(g(e)); p['ankle']=planted(RT,88,wide=.100); an=np.array([RT['L']+.060,.100,.165])
    for _ in range(3): p.pop('S',None); p['hip']=(an[0]-.866*np.cos(r),an[2]+.866*np.sin(r)); H=solve2(p)[1]; an=np.array([p['_footL'][0][0],.1,p['_footL'][0][2]])
    v=H['wrist.L']-H['lowerarm01.L']; e=.3*e+.7*np.degrees(np.arctan2(v[2],v[0])); p.update(g(float(np.clip(e,-40,30)))); return p
def reverse_row(t,D=2.35): return _rev(seg(t,.10,1.0)-seg(t,1.15,2.25))
# ---------------------------------------------------------------- heels on a box
def _elev(d,hands=None,phi=0):
    h=hands or GR['regular']; lo=TH.get('box')
    if lo is None: lo=TH['box']=_reachable(GR['regular'],-6,20,x=BOXX,z=BOXH)
    return _row(lo+(17.2-lo)*d,h,phi,x=BOXX,z=BOXH,out=OUT['regular'],d=d,head=3+8*d)
def row_box(t,D=2.3): return _elev(seg(t,.10,.98)-seg(t,1.12,2.20))
def _boxneg(t):
    d=seg(t,.40,1.18)-seg(t,1.50,3.45); g=seg(t,1.16,1.52)-seg(t,3.50,3.86); y=LY['regular']; p=_elev(d,{'L':hold(y),'R':change(hold(y),onbelly('R'),g)},phi=-1.5*g); return p
box_negative=_alt(_boxneg,3.95)
# ---------------------------------------------------------------- getting there
def _k(p): return key(p)
def _within(build,name):
    """in between two positions the hips stay where straight legs still reach both feet"""
    def f(t):
        if name not in _L: _L[name]=build()
        q=_L[name](t); h=np.array([q['hip'][0],q.get('y',0),q['hip'][1]],float)
        for _ in range(12):
            for s,sg in(('L',-1),('R',1)):
                a=np.array(q[s]['ankle'],float)*[1,sg,1]; v=a-h-[0,sg*.109,0]; d=np.linalg.norm(v)
                if d>.8662: h=h+v/d*(d-.8662)*np.array([1,0,1])
        q['hip']=np.array([h[0],h[2]]); return q
    return f
def _own(q,s): return {k:q[s][k] for k in('ankle','foot','toe','yaw','knee')}
def _tobar():
    y=LY['regular']; T=_k(_pull('regular',0)); st=both(STAND0,hf=_grip(y,-32)['hf'],hn=_grip(y,-32)['hn']); F=ball(90,90); no=dict(palm=(0,-1,0),turn=14,flat=0,rel=0); g=_grip(y,-32); g0={**g,'wrist':np.array(g['wrist'])+[.045,.020,.070],'grip':.15}; pl=(.5,.6,-1)
    r0=dict(hip=(AX+.006,.962),pelvis=90,chest=89,head=80,clav=(6,0),pole=pl,**g0,**no,**F); r1={**r0,**g,'hip':(AX+.004,.958),'chest':88}
    a=_k(dict(hip=(.215,.885),pelvis=102,chest=100,head=92,clav=(4,2),pole=(.6,.6,-1),**_grip(y,-10),**no,**F)); b=_k(dict(hip=(.105,.790),pelvis=117,chest=113,head=108,clav=(7,3),pole=(.7,.6,-1),**_grip(y,3),**no,**F)); c=_k(dict(hip=(.050,.680),pelvis=133,chest=130,head=132,clav=(9,4),pole=(.8,.6,-1),**_grip(y,13),**no,**F))
    own=_own(a,'L'); on=_own(T,'L'); half={**ball(94,92,0,-.215,.120,10),'knee':(-1,.14,.3)}; up=dict(ankle=(.050,.140,.190),foot=100,toe=100,yaw=14,knee=(-1,.2,.4)); mid=dict(ankle=(-.200,.125,.200),foot=112,toe=114,yaw=12,knee=(-1,.14,.8)); m2=dict(ankle=(-.440,.112,.180),foot=122,toe=124,yaw=8,knee=(-1,.1,.8)); S=lambda q,l,r:_step(_step(q,'L',**l),'R',**r)
    return Keys([0,.08,.44,.60,.80,.98,1.03,1.22,1.42,1.47,1.62,1.80,2.04,2.1],[st,st,r0,r1,S(lerp(_k(r1),a,.7),own,up),S(a,own,half),S(a,own,half),S(b,mid,half),S(c,on,half),S(c,on,half),S(lerp(c,T,.35),on,m2),S(lerp(c,T,.7),on,on),T,T])
to_bar=_within(_tobar,'lb')
def _handover(A,B,D,name,extra=None):
    """one hand after the other goes to its new place on the bar; extra: the moment in between, when a mix of both ends won't do"""
    def f(t):
        if name not in _L:
            a,b=_k(A()),_k(B()); arm=('wrist','hf','hn','hx','grip','fist','pole','clav'); half={**lerp(a,b,.5)}; half['L']={**half['L'],**{k:b['L'][k] for k in arm}}; half['R']={**half['R'],**{k:a['R'][k] for k in arm}}; half=extra(half) if extra else half; _L[name]=Keys([0,.06,.06+(D-.12)*.48,.06+(D-.12)*.54,D-.06,D],[a,a,half,half,b,b])
        q=_L[name](t)
        for s,x,y in(('L',.06,.06+(D-.12)*.48),('R',.06+(D-.12)*.54,D-.06)):
            u=(t-x)/(y-x)
            if 0<u<1: k=np.sin(np.pi*u); w=np.array(q[s]['wrist'],float); q[s]['wrist']=w+np.array([.015*k,0,.050*k]); q[s]['grip']=float(q[s]['grip'])*(1-.55*k)
        return q
    return f
def to_bar_mixed(t):
    """hands a little closer, one of them palm up"""
    a=seg(t,.06,.46); b=seg(t,.48,.86); y=LY['regular']; k=(a+b)/2; H={'L':change(hold(y),hold(.185,1),a,.055),'R':change(hold(y),hold(.185,0),b,.050)}; lo=bottom('regular',GR['regular'])*(1-k)+bottom('mixed',{'L':hold(.185,1),'R':hold(.185,0)})*k; return _row(lo,H,out=OUT['regular']*(1-k)+.38*k)
to_bar_wide=_handover(lambda:_pull('regular',0),lambda:_pull('wide',0),.90,'lw'); to_bar_close=_handover(lambda:_pull('regular',0),lambda:_pull('close',0),.90,'lc')
def to_bar_one(t,D=1.15):
    """feet step apart, one hand goes to his back"""
    if 'l1' not in _L:
        A=_k(_pull('close',0)); B=_k(one_arm(0)); o,n=_own(A,'L'),_own(B,'L'); up=lambda a,b:{**{k:(np.array(a[k],float)+np.array(b[k],float))/2 for k in a},'ankle':(np.array(a['ankle'])+np.array(b['ankle']))/2+[0,0,.045]}; S=lambda q,l,r:_step(_step(q,'L',**l),'R',**r); out=dict(wrist=(.250,.420,.760),grip=0,hx=.6,fist=.2,pole=(.8,1,-.6)); keep={k:A['R'][k] for k in('wrist','hf','hn','hx','grip','fist','pole')}
        _L['l1']=Keys([0,.05,.17,.29,.33,.45,.57,.62,.86,1.10,D],[A,A,S(A,up(o,n),o),S(A,n,o),S(A,n,o),S(A,n,up(o,n)),S(A,n,n),S(A,n,n),_step(S(lerp(A,B,.5),n,n),'R',**out),B,B])
    return _L['l1'](t)
to_bar_top=lambda t:_pull('regular',seg(t,.04,.92)); to_wide_top=lambda t:_pull('wide',seg(t,.04,.92)); to_close_top=lambda t:_pull('close',seg(t,.04,.92),out=OUT['close']+(.30-OUT['close'])*seg(t,.04,.92))
def _tobox():
    A=_k(_pull('regular',0)); T=_k(_elev(0)); o,n=_own(A,'L'),_own(T,'L'); S=lambda q,l,r:_step(_step(q,'L',**l),'R',**r); y=LY['regular']
    up=dict(ankle=(-.700,.115,.560),foot=135,toe=138,yaw=6,knee=(-1,.12,1)); ov=dict(ankle=(-1.060,.108,.690),foot=158,toe=160,yaw=5,knee=(-.8,.08,1)); a,b,c=[lerp(A,T,u) for u in(.12,.35,.62)]
    return Keys([0,.05,.36,.60,.78,.84,1.12,1.34,1.50,1.72,1.8],[A,A,S(a,o,up),S(a,o,ov),S(b,o,n),S(b,o,n),S(b,up,n),S(c,ov,n),S(lerp(A,T,.85),n,n),T,T])
to_bar_box=_within(_tobox,'lx')
def _toface():
    A=_k(_pull('close',0)); T=_k(_face(0)); o,n=_own(A,'L'),_own(T,'L'); S=lambda q,l,r:_step(_step(q,'L',**l),'R',**r); w=lambda u,h=0:heel(float(o['foot']*(1-u)+n['foot']*u),HEEL+(FHEEL-HEEL)*u,.105,h,yaw=6,knee=(-.6,.05,1)); q=lambda u:lerp(A,T,u)
    return Keys([0,.05,.20,.35,.50,.65,.80,.95,1.10,1.25,1.4],[A,A,S(q(.08),o,w(.28,.06)),S(q(.2),o,w(.55)),S(q(.35),w(.28,.06),w(.55)),S(q(.45),w(.55),w(.55)),S(q(.6),w(.55),w(.8,.05)),S(q(.72),w(.55),n),S(q(.86),w(.8,.05),n),T,T])
to_face=_within(_toface,'lf')
def _torev():
    T=_k(_rev(0)); st=both(STAND0,hf=T['L']['hf'],hn=T['L']['hn']); F=ball(90,90); no=dict(palm=(0,-1,0),turn=14,flat=0,rel=0); w=np.array(T['L']['wrist']); G={k:T['L'][k] for k in('hf','hn')}; n=_own(T,'L'); S=lambda q,l,r:_step(_step(q,'L',**l),'R',**r)
    r0=dict(hip=(AX-.020,.950),pelvis=84,chest=80,head=80,clav=(-6,2),wrist=w+np.array([-.030,.030,.060]),hx=1.,grip=.15,fist=0.,pole=(.6,1,.2),**G,**no,**F); r1={**r0,'wrist':w,'grip':1.,'hip':(AX-.030,.945)}
    a=_k(dict(hip=(.255,.905),pelvis=77,chest=72,head=74,clav=(-8,2),wrist=w,hx=1.,grip=1.,fist=0.,pole=(.6,.7,.4),**G,**no,**F)); b=_k(dict(hip=(.300,.835),pelvis=62,chest=58,head=66,clav=(-11,2),wrist=w,hx=1.,grip=1.,fist=0.,pole=(.6,.55,.6),**G,**no,**F)); c=_k(dict(hip=(.345,.765),pelvis=50,chest=47,head=58,clav=(-13,2),wrist=w,hx=1.,grip=1.,fist=0.,pole=(.6,.4,.8),**G,**no,**F))
    o=_own(a,'L'); up=dict(ankle=(.480,.130,.240),foot=62,toe=72,yaw=12,knee=(-1,.2,-.1)); half={**ball(58,90,0,.640,.125,8),'knee':(-1,.14,-.2)}; roll={**ball(62,90),'knee':KN}; mid=dict(ankle=(.660,.120,.250),foot=52,toe=62,yaw=8,knee=(-1,.12,-.3)); m2=dict(ankle=(.850,.108,.240),foot=46,toe=58,yaw=4,knee=(-1,.08,-.5))
    return Keys([0,.08,.46,.62,.82,1.00,1.05,1.24,1.44,1.49,1.64,1.82,2.06,2.1],[st,st,r0,r1,S(lerp(_k(r1),a,.7),o,up),S(a,o,half),S(lerp(a,b,.3),roll,half),S(b,mid,half),S(c,n,half),S(c,n,half),S(lerp(c,T,.35),n,m2),S(lerp(c,T,.7),n,n),T,T])
to_rev=_within(_torev,'lr')
MOVES.update({'to-low-bar':(to_bar,2.1),'to-low-bar-wide':(to_bar_wide,.90),'to-low-bar-close':(to_bar_close,.90),'to-low-bar-mixed':(to_bar_mixed,.90),'to-low-bar-one-arm':(to_bar_one,1.15),'to-low-bar-top':(to_bar_top,.95),'to-low-bar-wide-top':(to_wide_top,.95),'to-low-bar-close-top':(to_close_top,.95),'to-low-bar-box':(to_bar_box,1.8),'to-face-pull':(to_face,1.4),'to-reverse-bar':(to_rev,2.1),
       'australian-pull-ups':(row,2.2),'australian-pull-ups-close-grip':(row_close,2.15),'australian-pull-ups-weighted-vest':(row_vest,1.75),'australian-pull-up-close-grip-weighted-vest':(close_vest,1.75),'australian-pull-ups-archer-weighted-vest':(lambda t:archer(t,less=VEST),1.75),'australian-pull-ups-wide-and-shoulder-and-closed-grip-weighted-vest':(lambda t:three_grips(t,less=VEST),6.6),'wide-australian-pull-ups':(row_wide,1.75),'half-australian-pull-ups-bottom-half':(half_low,1.55),'half-australian-pull-up-top-half':(half_top,1.30),'archer-australian-pull-ups':(archer,1.75),'explosive-australian-pull-ups':(explosive,1.32),'explosive-australian-pull-ups-open-and-closed':(open_closed,2.70),'commando-australian-pull-ups':(commando,7.4),'australian-pull-up-wide-and-shoulder-and-close-grip':(three_grips,6.6),
       'australian-one-arm-pull-up':(one_arm,1.68),'one-arm-australian-pull-up-negative':(one_negative,2.7),'one-arm-australian-pull-up-hold':(one_hold,12.0),'one-arm-australian-pull-up-hold-alternating':(swap_hold,3.66),'typewriter-australian-pull-up':(typewriter,3.8),'side-to-side-australian-pull-up-negative':(side_negative,9.6),'around-the-world-australian-pull-up':(around,8.4),
       'australian-face-pulls':(face_pulls,2.25),'reverse-australian-pull-ups':(reverse_row,2.35),'elevated-australian-pull-ups':(row_box,2.3),'elevated-australian-one-arm-pull-up-negative':(box_negative,7.9)})
