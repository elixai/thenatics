# ================================================================= diamond push-ups: thumbs and forefingers together under his chest
# how the hands stand: half the distance between his wrists, how far the fingers turn out, and where the elbows point at the bottom
GEM=dict(y=.147,turn=-32,fold=(1,.80,.30)); OPEN=dict(y=.275,turn=14,fold=(1,1.07,.44))
HB=dict(x=-.345,h=.500)          # the box in front of him: its near edge and its height
DB_=dict(x=1.095,h=.450,toe=1.240)          # the bench behind him for his toes: its near edge and height, and where his toes are on it
# hand: where his hands are and how high; toe: the same for his toes; back: how far his shoulders are behind his hands on straight arms;
# low: his shoulders above his hands at the bottom; far: how much of the way they go forward as he goes down around his ankles
SPOT=dict(floor=dict(hand=(0,0),toe=(None,0),back=-.072,low=.212,far=1.,toes=(80,60)),
          incline=dict(hand=(-.420,HB['h']),toe=(.644,0),back=.110,low=.226,far=1.,toes=(84,72)),
          bench=dict(hand=(0,0),toe=(DB_['toe'],DB_['h']),back=-.030,low=.226,far=.5,toes=(86,78)),
          box=dict(hand=(XW,0),toe=(PT,BOX['h']),back=-.030,low=.226,far=.5,toes=(86,78)))
REACH=1.325; UPARM=.5250          # from shoulder to ankle, and to the wrist of a straight arm
def _straight(back,y): return WH+np.sqrt(UPARM**2-back**2-(y-.205)**2)*.997          # how high his shoulders are above his hands on straight arms
def _press(where,d,h=GEM,up=0,go=0,feet=0,lift=0,hz=0,pike=0,bow=0):
    """one moment of a push-up on straight legs. d: 0 at the top, 1 at the bottom; up: how far his shoulders are above that; go, feet: how far shoulders and feet moved forward; lift, hz: feet and hands off the floor; pike: hips up"""
    G=SPOT[where]; hx,hb=G['hand']; X,zb=G['toe']; X=XP['L'] if X is None else X; y=h['y']; top=hb+_straight(G['back'],y); z=top+(hb+G['low']-top)*d+up
    A=np.array([hx+G['back']+np.sqrt(REACH**2-(top-zb-.201)**2),zb+.201]); x=hx+G['back']+(A[0]-np.sqrt(REACH**2-(z-A[1])**2)-hx-G['back'])*G['far']
    c=np.degrees(np.arcsin((z-A[1])/REACH))+1.4; m=lambda a,b:np.array(a,float)*(1-d)+np.array(b,float)*d
    p=dict(S=(x-go,z),chest=c-14*pike,pelvis=c-2+3*d-24*pike-bow,head=c+7+9*d-4*pike,clav=(13-16*d,-3*d),pole=tuple(m((1,.14,.03),h['fold'])),wrist=(hx,y,hb+WH+hz),hz=hb,turn=h['turn'],palm=(0,-1,0),flat=1,knee=(0,0,-1),yaw=0)
    a,b=G['toes']; p['ankle']=planted(dict(L=X-feet,R=X-feet),a+(b-a)*d,base=zb+lift,wide=.095 if where!='box' else .100); return p
def _dreps(where,D,ks,deep=1): return lambda t:_press(where,deep*(seg(t,ks[0],ks[1])-seg(t,ks[2],ks[3])))          # deep: less with a vest, which would touch his hands
# ------- held at the top or the bottom
def dia_top(t,D=4.0): b=np.sin(2*np.pi*t/D); p=_press('floor',0); p['chest']+=.35*b; p['pelvis']-=.25*b; p['head']+=.6*b; p['clav']=(13+.8*b,0); return p
def dia_low(t,D=4.0): b=np.sin(2*np.pi*t/D); return _press('floor',.955+.018*b+.0035*np.sin(2*np.pi*t*9/D)*np.sin(np.pi*t/D)**2)
# ------- one leg stays up: three push-ups with each
def _legup(f,u,rise):
    def g(hp,L,s):
        an,ft,tt=f(hp,L,s); v=np.array(an)-hp; r=np.hypot(v[0],v[2]); a=np.arctan2(v[2],v[0])+np.radians(rise)*u; q=-np.degrees(a)-20
        return np.array([hp[0]+r*np.cos(a),an[1],hp[2]+r*np.sin(a)]),ft+(q-ft)*u,tt+(q+5-tt)*u
    return g
LEGUP=dict(floor=dict(T=1.95,ks=(.15,.90,1.02,1.72),rise=28,up=.62,down=.66,rest=.36),incline=dict(T=2.30,ks=(.20,1.05,1.28,2.02),rise=36,up=.62,down=.70,rest=.34))
def _perside(G): return G['up']+3*G['T']+G['down']+G['rest']
def _oneleg(where):
    G=LEGUP[where]; W=_perside(G); k=G['ks']
    def f(t):
        t=t%(2*W); s='L' if t<W else 'R'; t=t%W; r=t-G['up']; v=r%G['T']; on=0<=r<3*G['T']; d=seg(v,k[0],k[1])-seg(v,k[2],k[3]) if on else 0; e=G['up']+3*G['T']; u=seg(t,.04,G['up']+.06)-seg(t,e-.04,e+G['down']); g=-1 if s=='L' else 1
        p=_press(where,d,bow=5*u); p[s]={'ankle':_legup(p['ankle'],u,G['rise'])}; p.update(rollp=3.5*g*u,y=-.022*g*u); return _settle(p)
    return f
# ------- on his knees, feet up behind him
SHIN=.447
def _kz(d,a): return .0472-.0145*np.clip(a/62,0,1)+.018*d          # how high the middle of his knee is while its front rests on the floor
def _knee():
    """where his knees come down when his toes stay where they are in the plank"""
    if 'kn' not in _L: f,tt=20.,62.; z=-shoe(f,tt,'L')[1]-mo.SINK; x=XP['L']-tip(f,tt,'L'); _L['kn']=(x-np.sqrt(SHIN**2-(z-_kz(0,0))**2),dict(ankle=(x,.095,z),foot=f,toe=tt))
    return _L['kn']
def _kneel(d,a=None,on=0,h=GEM,low=.236,up=0):
    """a: how far his shins are up from the floor; on: 1 while his toes still stand on it; h: how his hands stand; low: how high his shoulders are at the bottom; up: how far they are above straight arms"""
    a=62+17*d if a is None else a; K=_knee()[0]; kz=_kz(d,a); top=_straight(.03,h['y']); z=top+(low-top)*d+up; m=lambda u,v:np.array(u,float)*(1-d)+np.array(v,float)*d
    p=dict(chest=0,pelvis=0,head=0,clav=(13-16*d,-3*d),pole=tuple(m((1,.14,.03),h['fold'])),wrist=(0,h['y'],WH),turn=h['turn'],palm=(0,-1,0),flat=1,knee=(0,0,-1),yaw=0); x=.03-.12*d
    p['ankle']=lambda hp,L,s:(np.array([K+SHIN*np.cos(np.radians(a)),(-1 if s=='L' else 1)*(.095-.020*np.clip(a/62,0,1)),kz+SHIN*np.sin(np.radians(a))]),(-a-25)*(1-on)+_knee()[1]['foot']*on,(-a-18)*(1-on)+_knee()[1]['toe']*on)
    for _ in range(7):          # his knees stay where they are, so his shoulders go forward as he goes down
        c=np.degrees(np.arctan2(z-kz,K-x)); p.update(S=(x,z),chest=c+1-4*d,pelvis=c-3-1*d,head=c+5+11*d); H=solve2(p)[1]; h=(H['upperleg01.L']+H['upperleg01.R'])/2; e=np.hypot(h[0]-K,h[2]-kz)-.4215; x+=e/np.cos(np.radians(c))
    p['S']=(x,z); return p
def _flat(): return float(np.degrees(np.arcsin((_knee()[1]['ankle'][2]-_kz(0,0))/SHIN)))          # his shins while his toes still stand on the floor
def _knees(D,ks): return lambda t:_kneel(seg(t,ks[0],ks[1])-seg(t,ks[2],ks[3]))
# ------- from diamond to regular and back: his hands leave the floor and land in their other place
JUMP=dict(plain=dict(T=1.035,air=.150,down=.45,low=.07,h=.045),vest=dict(T=1.165,air=.190,down=.50,low=.11,h=.055,deep=.95))
def _herm(t,a,b,za,zb,va,vb): L=b-a; u=np.clip((t-a)/L,0,1); return za*(2*u**3-3*u*u+1)+zb*(3*u*u-2*u**3)+va*L*(u**3-2*u*u+u)+vb*L*(u**3-u*u)
def _bounce(G,t):
    """from one landing to the next: how deep he is (0 to 1), how far above straight arms, and how much of the flight is over"""
    T,air=G['T'],G['air']; c=T-air; v=4*G['h']/air/.30
    if t>=c: w=(t-c)/air; return 0.,4*G['h']*w*(1-w),w
    return (_herm(t,0,G['down'],0,1,v,0) if t<G['down'] else 1. if t<G['down']+G['low'] else _herm(t,G['down']+G['low'],c,1,0,0,-v)),0.,0.
def _between(a,b,u): return {k:tuple(np.array(a[k],float)*(1-u)+np.array(b[k],float)*u) if np.ndim(a[k]) else a[k]*(1-u)+b[k]*u for k in a}
def _jumping(kind):
    G=JUMP[kind]; T=G['T']
    def f(t):
        t=t%(2*T); a,b=(GEM,OPEN) if t<T else (OPEN,GEM); d,up,w=_bounce(G,t%T); p=_press('floor',d*G.get('deep',1),_between(a,b,seg(w,.04,.96)),up=up,hz=(G['h']+.012)*np.sin(np.pi*w)); p['flat']=1-.22*np.sin(np.pi*w); return p
    return f
# ------- the same across the room: hands and feet leave the floor and he lands further on; two forward, two back
ACROSS=dict(plain=dict(T=1.44,air=.240,down=.50,low=.24,h=.075,feet=.37,step=.31),vest=dict(T=1.50,air=.235,down=.52,low=.26,h=.070,feet=.36,step=.31,deep=.95))
def _traverse(kind):
    G=ACROSS[kind]; T=G['T']; at=[(GEM,0),(OPEN,1),(GEM,2),(OPEN,1)]
    def f(t):
        i=int(t//T)%4; t=t%T; (a,x0),(b,x1)=at[i],at[(i+1)%4]; d,up,w=_bounce(G,t); s=G['step']; F=T-G['feet']; wf=np.clip((t-F)/G['feet'],0,1); mv=lambda u:s*(x0+(x1-x0)*u); pk=seg(t,F-.16,F+.10)-seg(t,F+.13,T+.0)
        p=_press('floor',d*G.get('deep',1),_between(a,b,seg(w,.04,.96)),up=up,go=mv(seg(t,T-G['air']-.05,T+.02)),feet=mv(seg(wf,.02,.98)),lift=.080*np.sin(np.pi*wf),hz=(G['h']+.010)*np.sin(np.pi*w),pike=.95*pk)
        p['wrist']=(p['wrist'][0]-mv(seg(w,.02,.98)),*p['wrist'][1:]); p['flat']=1-.22*np.sin(np.pi*w); return p
    return f
# ------- toes on the box: one hand after the other goes out, and in again
def _settle(p,on=dict(L=1,R=1)):
    """his shoulders come down until his arms still reach their hands; on: how much each hand has to stay where it is"""
    p=dict(p); S=np.array(p['S'],float); low=0
    for s,c in on.items():
        z=0
        for _ in range(5):
            p['S']=S-[0,z]; H=solve2(p)[1]; m={**p,**p.get(s,{})}; v=H['upperarm01.'+s]-np.array(_world(m['wrist'],s)); n=np.linalg.norm(v); e=(n-.5243)/max(v[2]/n,.5)
            if z==0 and e<=0: break
            z+=e
        low=max(low,z*c)
    p['S']=S-[0,low]; return p
ED=dict(P=6.07,push=((.12,.88,1.00,1.56),(3.16,3.88,3.98,4.52)),out=dict(L=(1.76,2.26),R=(2.44,2.94)),back=dict(L=(4.80,5.26),R=(5.38,5.84)))
def _handwalk(t):
    t=t%ED['P']; d=sum(seg(t,a,b)-seg(t,c,e) for a,b,c,e in ED['push']); q={}; w=0; m=0; on={}
    for s,g in(('L',1),('R',-1)):
        a,b=ED['out'][s]; c,e=ED['back'][s]; u=seg(t,a,b)-seg(t,c,e); q[s]=(u,np.sin(np.pi*seg(t,a,b))+np.sin(np.pi*seg(t,c,e))); k=lambda a,b:seg(t,a-.30,a+.05)-seg(t,b-.05,b+.23); w+=g*(k(a,b)+k(c,e))
        on[s]=1-seg(q[s][1],0,.75)
    m=seg(t,1.5,1.95)-seg(t,2.75,3.2)+seg(t,4.5,4.95)-seg(t,5.7,6.05); h=_between(GEM,OPEN,min(q['L'][0],q['R'][0])); p=_press('box',d,h,up=.02*(1-d),bow=0); p.update(chest=p['chest']-5*m,pelvis=p['pelvis']-15*m,head=p['head']-4*m,y=.050*w,rollc=-3.0*w,rollp=-2.0*w)
    for s in 'LR': u,z=q[s]; hh=_between(GEM,OPEN,u); p[s]=dict(wrist=(p['wrist'][0],hh['y'],WH+.055*z),turn=hh['turn'],flat=1-.22*z)
    return _settle(p,on)
# ------- into position
def _handmove(a,b,X=None,base=0,wide=.095,D=.95):
    """each hand in turn moves to its new place"""
    arm=('wrist','turn','pole','clav'); n='hm%.2f'%base
    def f(t):
        if n not in _L:
            A,B=key(a()),key(b()); h=lerp(A,B,.5); h={**h,'L':{**h['L'],**{k:B['L'][k] for k in arm}},'R':{**h['R'],**{k:A['R'][k] for k in arm}}}; _L[n]=Keys([0,.08,.44,.50,.86,D],[A,A,h,h,B,B])
        q=_L[n](t)
        for s,u in(('L',(t-.08)/.36),('R',(t-.50)/.36)):
            if 0<u<1: w=np.array(q[s]['wrist'],float); w[2]+=.050*np.sin(np.pi*u); q[s]['wrist']=w; q[s]['flat']=1-.2*np.sin(np.pi*u)
        return _toes(q,wide,base,X)
    return f
to_gem=_handmove(lambda:pushup(0),lambda:_press('floor',0)); to_gem_box=_handmove(_boxplank,lambda:_press('box',0),TOE,BOX['h'],.100)
def to_gem_low(t,D=.95): return _press('floor',seg(t,.03,.92)*.955)
def _toknees(n,h):
    """from the plank his knees come down, then his feet up"""
    def f(t):
        if n not in _L: a=key(_press('floor',0,h)); _L[n]=(a,key(_kneel(0,_flat(),1,h)))
        a,m=_L[n]; return lerp(a,m,seg(t,.04,.60)) if t<.54 else _kneel(0,_flat()+(62-_flat())*seg(t,.52,1.09),1-seg(t,.50,.92),h)
    return f
to_gem_knees=_toknees('gk',GEM)
def _toincline(n,h,y):
    """from standing he puts his hands on the box and walks his feet back; h: how his hands stand, y: how far apart they are on the way down"""
    def f(t):
        if n not in _L: _L[n]=_walkback(h,y)
        return _L[n](t)
    return f
def _walkback(h,y):
    T=key(_press('incline',0,h)); hx,hb=SPOT['incline']['hand']; H=dict(wrist=(hx,h['y'],hb+WH),turn=h['turn'],flat=1,hz=hb,palm=(0,-1,0),pole=(1,.3,.05)); on={k:T['L'][k] for k in('ankle','foot','toe','yaw','knee')}; f0=ball(90,90); f1=dict(ankle=(AX,AY-.02,ANK+.018),foot=78,toe=90,yaw=14,knee=(-1,.30,0)); up=dict(ankle=(.52,.120,.215),foot=40,toe=58,yaw=5,knee=(-1,.12,-.2))
    body=lambda S,c,pe,hd,f,**k:key(dict(S=S,chest=c,pelvis=pe,head=hd,clav=(13,2),**H,**f)); st=STAND0
    w=both(key(dict(hip=(.410,.905),pelvis=62,chest=52,head=60,clav=(9,0),wrist=(-.200,y,.760),turn=0,flat=.35,palm=(0,-1,0),pole=(1,.35,0),**f0)))
    a=body((-.068,.868),6,14,24,f0); b=body((-.120,.925),16,20,32,f1); c=body((-.215,.985),27,28,38,f1); S=lambda q,l,r:_step(_step(q,'L',**l),'R',**r)
    return Keys([0,.05,.42,.78,.88,1.12,1.34,1.44,1.68,1.92,2.24,2.3],[st,st,w,a,a,S(b,f1,up),S(c,f1,on),S(c,f1,on),S(lerp(c,T,.45),up,on),S(lerp(c,T,.8),on,on),T,T])
to_gem_incline=_toincline('gi',GEM,.190)
MOVES.update({'to-diamond-plank':(to_gem,.95),'to-diamond-low':(to_gem_low,.95),'to-diamond-knees':(to_gem_knees,1.1),'to-box-diamond':(to_gem_box,.95),'to-incline-diamond':(to_gem_incline,2.3),
       'diamond-push-ups':(_dreps('floor',2.05,(.12,.96,1.08,1.92)),2.05),'diamond-push-ups-weighted-vest':(_dreps('floor',1.55,(.10,.73,.80,1.43),deep=.95),1.55),'diamond-push-ups-resistance-band':(_dreps('floor',1.95,(.10,.92,1.02,1.80)),1.95),
       'diamond-push-up-top-hold':(dia_top,4.0),'diamond-push-up-low-hold':(dia_low,4.0),'diamond-push-ups-feet-raised':(_oneleg('floor'),2*_perside(LEGUP['floor'])),'diamond-knee-push-ups-weighted-vest':(_knees(2.03,(.08,.88,1.10,1.90)),2.03),
       'diamond-to-regular-push-ups':(_jumping('plain'),2*JUMP['plain']['T']),'diamond-to-regular-push-up-weighted-vest':(_jumping('vest'),2*JUMP['vest']['T']),'diamond-to-regular-push-ups-across':(_traverse('plain'),4*ACROSS['plain']['T']),'diamond-to-regular-push-up-across-weighted-vest':(_traverse('vest'),4*ACROSS['vest']['T']),
       'incline-diamond-push-ups':(_dreps('incline',1.80,(.10,.84,.94,1.66)),1.80),'incline-diamond-push-up-resistance-band':(_dreps('incline',2.45,(.25,1.15,1.35,2.18)),2.45),'incline-diamond-push-ups-weighted-vest':(_dreps('incline',2.65,(.15,1.10,1.50,2.32),.96),2.65),
       'elevated-diamond-push-ups-feet-raised':(_oneleg('incline'),2*_perside(LEGUP['incline'])),'elevated-diamond-push-ups-weighted-vest':(_dreps('box',1.60,(.08,.74,.84,1.48),.96),1.60),'elevated-diamond-to-regular-push-ups':(_handwalk,ED['P'])})
