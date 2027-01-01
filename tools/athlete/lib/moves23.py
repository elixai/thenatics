# ================================================================= knee raises: from the bar, between the dip bars, and in a reverse hang
_point=lambda a:np.array([-np.sin(np.radians(a)),0,-np.cos(np.radians(a))])          # where a thigh or a shin points: 0 down, 90 straight ahead, 180 up
def _limb(p,H,s,th,kn,pt=0.,y=.098,out=.10):
    """one leg from his hip: th where the thigh points, kn how far the knee is bent, pt how far the foot is pointed"""
    h=H['upperleg01.'+s]; t_,sh=_point(th),_point(th-kn); an=h+.4223*t_+.4464*sh; k=_point(th+30)-.25*sh; f=90+th-kn-7.6-pt
    p[s]={**p.get(s,{}),'ankle':(an[0],y,an[2]),'knee':(k[0],out,k[2]),'foot':f,'toe':f+max(0,10-.5*pt),'yaw':p.get('yaw',5)}; return p
_row_=lambda names,rows:(lambda f:(lambda c:dict(zip(names,map(float,f(float(np.clip(c,rows[0][0],rows[-1][0]))))))))(PchipInterpolator([r[0] for r in rows],np.array([r[1:] for r in rows],float)))          # a table whose first column is how far he is
HANGS=('dx','pel','ch','hd','cf','cu','th','kn','pt','bend'); LOOSE=(0,.030,90.5,91,94,4,27,6.8,29.2,0,0)          # hanging loose, as in _dead(0). dx: how far his shoulders are behind the bar; bend: 0 long arms, 1 pulled up
def _onbar(v,legs=None,low=.27,**turned):
    """hanging from the bar. v: one row of a table with HANGS; legs: (th, kn, pt) for each leg, or both as in the row; low: how far his shoulders are under his wrists when he has pulled himself up"""
    g=_bar(4*v['bend']); w=np.array(g['wrist'],float); b=v['bend']; m=lambda a,c:tuple(np.array(a)*(1-b)+np.array(c)*b)
    p=dict(S=(BAR[0]+v['dx'],1.6),pelvis=v['pel'],chest=v['ch'],head=v['hd'],clav=(v['cf'],v['cu']),pole=m((-.25,.9,-.35),(-.30,.80,-.85)),palm=(-1,0,0),turn=14,yaw=6,knee=(-1,.1,0),ankle=(.25,.1,.25),foot=60,toe=70,rollc=0,rollp=0,**g); p.update(turned)
    H=solve2(p)[1]; hi=min(w[2]-np.sqrt((.5251*.9975)**2-(w[0]-H['upperarm01.'+s][0])**2-(sg*w[1]-H['upperarm01.'+s][1])**2)-H['upperarm01.'+s][2] for s,sg in(('L',-1),('R',1))); p['S']=(p['S'][0],(p['S'][1]+hi)*(1-b)+(w[2]-low)*b)
    H=solve2(p)[1]
    for s in 'LR': _limb(p,H,s,*((v['th'],v['kn'],v['pt']) if legs is None else legs[s]))
    return p
_updown=lambda k:(lambda t:float(seg(t,k[0],k[1])-seg(t,k[2],k[3])))
KNEES=dict(          # P: seconds for one; k: he starts up, is up, starts down, is down; row: how he is at the top, and on the way
    high=dict(P=3.3,k=(.20,1.42,1.62,2.86),row=((.5,.115,118,107,98,0,21,104,112,14,0),(1,.235,176,151,126,-2,15,178,96,24,0))),
    vest=dict(P=1.33,k=(.03,.55,.64,1.20),row=((1,.075,115,103,92,-1,21,128,112,18,0),)),
    highvest=dict(P=1.55,k=(.03,.68,.78,1.42),row=((.5,.085,110,103,93,1,22,98,106,14,0),(1,.160,144,124,103,-2,17,156,96,22,0))),
    pull=dict(P=3.2,k=(.20,1.15,1.62,2.60),row=((.5,.110,120,108,101,-2,14,108,108,14,.30),(1,.215,171,146,124,-5,0,176,98,24,1))))
def _kneereps(kind):
    K=KNEES[kind]; row=_row_(HANGS,(LOOSE,)+K['row']); up=_updown(K['k']); return lambda t:_onbar(row(up(t)))
SWK=dict(T=1.17,up=(.02,.50),down=(.58,1.10),top=(124,112,16),rest=(6.8,29.2,0))          # one knee after the other; the other leg hangs long
def _switchknees(t):
    K=SWK; T=K['T']; i=int(t/T)%2; u=t-int(t/T)*T; c=float(seg(u,*K['up'])-seg(u,*K['down'])); s='LR'[i]; o='RL'[i]; m=lambda a,b,c:a+(b-a)*c; sg=1 if s=='L' else -1
    v=dict(zip(HANGS,[m(a,b,c) for a,b in zip(LOOSE[1:],(.060,101,97,92,1,23,0,0,0,0))])); q=tuple(m(a,b,c) for a,b in zip(K['rest'],K['top'])); r=tuple(m(a,b,c) for a,b in zip(K['rest'],(11,15,4)))
    return _onbar(v,{s:q,o:r},rollp=-5*sg*c,rollc=1.5*sg*c)
# ------- both knees over from one side to the other: low on his left, up in the middle, low on his right, and back
SSK=dict(P=3.72,side=66,twist=46,rows=[(0,-1,30,24,92,.040),(.16,-1,33,28,92,.040),(.56,-1,92,88,98,.062),(.95,0,139,130,113,.080),(1.32,1,92,88,98,.062),(1.70,1,33,28,92,.040)])          # when, which side (-1 his left), thighs, knees, hips, shoulders behind the bar
def _sideknees(t):
    """t=0: his legs are low on his left"""
    K=SSK; P=K['P']; h=P/2
    if 'ssk' not in _L: R=K['rows']; _L['ssk']=_table(('z','th','kn','pe','dx'),[*R,(h,1,30,24,92,.040),*[(h+a,-z,*r) for a,z,*r in R[1:]]],P)
    g={n:float(f(t%P)) for n,f in _L['ssk'].items()}; z=g['z']; u=float(np.clip((g['th']-30)/109,0,1)); v=dict(zip(HANGS,(g['dx'],g['pe'],91+7*u,94-6*u,4-3*u,27-6*u,0,0,0,0)))
    p=_onbar(v,twp=-K['twist']*z,twc=-12*z,twh=-10*z,rollc=-4*z,rollp=3*z*(1-u)); H=solve2(p)[1]; a=np.radians(-K['side']*z); T=lambda d:np.array([d[0]*np.cos(a),d[0]*np.sin(a),d[2]])          # both thighs point to the side, his shins hang down from his knees
    for s,sd in(('L',-1),('R',1)):
        lat=np.array([-np.sin(a),np.cos(a),0])*sd; th,kn=g['th'],g['kn']; an=H['upperleg01.'+s]+.4223*T(_point(th))+.4464*T(_point(th-kn))-.014*lat; f=90+th-kn-7.6-16*u-4; p[s]={**p.get(s,{}),'ankle':_world(an,s),'knee':_world(T(_point(th+30))-.25*T(_point(th-kn))+.05*lat,s),'foot':f,'toe':f+6,'yaw':-sd*np.degrees(a)+3}
    return p
# ------- between the dip bars, on straight arms
def _armsup(dx,pel,ch,hd,cl,legs): p=_sup(dx,None,pel,ch,hd,cl,(.075,.862),62); H=solve2(p)[1]; [_limb(p,H,s,*legs[s],y=.095,out=.08) for s in 'LR']; return p
BARUP=dict(zip(('dx','pel','ch','hd','cf','cu','th','kn','pt'),(.045,87,83,85,4,-13,.5,10.7,10.2)))          # how he stands on the bars in _dp()[0]
DKN=dict(          # the same columns at the top
    both=dict(P=2.1,k=(.06,.72,.86,1.72),low=(2.,14.,8.),top=dict(dx=.018,pel=101,ch=89,hd=83,cf=3,cu=-12,th=101,kn=103,pt=14)),
    high=dict(P=2.2,k=(.06,.86,1.02,1.74),low=(-8.,8.,10.),top=dict(dx=-.110,pel=143,ch=106,hd=94,cf=5,cu=-11,th=167,kn=70,pt=10)))
def _dipknees(kind):
    K=DKN[kind]; up=_updown(K['k'])
    def f(t):
        c=up(t); e=float(seg(t,K['k'][3]-.35,K['k'][3]+.05)-seg(t,K['k'][3]+.12,K['P'])); v={n:BARUP[n]+(K['top'][n]-BARUP[n])*c for n in BARUP}; leg=(v['th']+(K["low"][0]-.5)*e*(1-c),v['kn']+(K["low"][1]-10.7)*e*(1-c),v['pt']); return _armsup(v['dx'],v['pel'],v['ch'],v['hd'],(v['cf'],v['cu']),{s:leg for s in 'LR'})
    return f
DKA=dict(P=1.80,top=(99,101,10),low=(17,34,12))          # one knee up while the other goes down
def _dipswitch(t):
    K=DKA; P=K['P']; w=lambda x:(lambda v:float(np.clip(1.28*v-.28*v**3,-1,1)))(np.sin(2*np.pi*x/P)); a=(1+w(t))/2; m=lambda c:tuple(l+(h-l)*c for l,h in zip(K['low'],K['top'])); g=w(t)
    p=_armsup(.036,93,83.5,68,(4,-12.5),{'L':m(a),'R':m(1-a)}); return p
def _dipready(t,D=.5): u=seg(t,.03,D-.03); a=key(_armsup(**{'dx':.045,'pel':87,'ch':83,'hd':85,'cl':(4,-13),'legs':{s:(.5,10.7,10.2) for s in 'LR'}})); return lerp(a,key(_dipswitch(0)),u)
# ------- leaning forward on the dip bars, his body one line
LNB=dict(dx=.300,ch=47.,pel=49.,hd=58.,leg=54.,clav=(13,-13))
def _barlean(d,b=0,w=0):
    K=LNB; m=lambda a,c:a+(c-a)*d; lg=np.radians(m(85.03,K['leg']+.5*b)); return _sup(m(.045,K['dx']+.003*w),None,m(87,K['pel']+.3*b),m(83,K['ch']+.5*b),m(85,K['hd']-.6*b),(m(4,K['clav'][0]),m(-13,K['clav'][1])),(.8653*np.cos(lg),.8653*np.sin(lg)),m(62,24))
def bar_lean(t,D=4.0): a=2*np.pi*t/D; return _barlean(1,np.sin(a),np.sin(3*a)*.6+np.sin(2*a)*.4)
to_barlean=lambda t:_barlean(float(seg(t,.04,1.06)))
# ------- hanging with his arms behind him: how he gets there, heels over head, and his knees up in front of him
RVH=dict(P=2.2,k=(.14,.86,1.00,1.84),rest=(1,-.262,425,415,402,-6,20,357,13,14,0),top=(1,-.245,379,389,384,-4,18,436,108,12,0))
SKIN=(LOOSE,(.16,.085,108,102,98,1,22,84,104,10,0),(.34,.225,186,156,132,-2,15,196,118,18,0),(.50,.190,246,206,186,-3,13,272,136,18,0),(.64,.040,306,262,244,-4,13,330,140,16,0),(.80,-.150,372,336,322,-5,16,402,128,12,0),RVH['rest'])
def _skin(u):
    if 'skin' not in _L: _L['skin']=_row_(HANGS,SKIN)
    return _onbar(_L['skin'](u))
def to_revhang(t,D=3.0): v=float(np.clip((t-.05)/(D-.12),0,1)); return _skin(.5*float(_soft(v))+.5*float(seg(v,0,1)))
def _revhang(t):
    c=_updown(RVH['k'])(t); v={n:a+(b-a)*c for n,a,b in zip(HANGS,RVH['rest'][1:],RVH['top'][1:])}; v.update({n:v[n]-360 for n in('pel','ch','hd','th')}); return _onbar(v)
MOVES.update({'hanging-high-knee-raises':(_kneereps('high'),KNEES['high']['P']),'hanging-knee-raises-weighted-vest':(_kneereps('vest'),KNEES['vest']['P']),'high-knee-raises-weighted-vest':(_kneereps('highvest'),KNEES['highvest']['P']),'high-knee-raise-pull-up':(_kneereps('pull'),KNEES['pull']['P']),
       'hanging-switching-knee-raises-weighted-vest':(_switchknees,2*SWK['T']),'side-to-side-hanging-knee-raises':(_sideknees,SSK['P']),'to-reverse-hang':(to_revhang,3.0),'reverse-hang-knee-raises':(_revhang,RVH['P']),
       'knee-raises-dip-bars':(_dipknees('both'),DKN['both']['P']),'high-knee-raises-dip-bars':(_dipknees('high'),DKN['high']['P']),'alternating-knee-raises-dip-bar':(_dipswitch,DKA['P']),'to-support-lean':(to_barlean,1.1),'full-planche-lean-hold-dip-bars':(bar_lean,4.0)})
# ================================================================= push-ups with a knee to the chest, to one side on the bench, and with his hands by his waist
def _kneein(p,s,u,top,out=.10):
    """from a plank one knee comes to his chest and goes back; u: how far it is, top: (th, kn, pt) of _limb there"""
    if u<=0: return p
    p=dict(p); H=solve2(p)[1]; an,f0,t0=p['_foot'+s]; v=np.array(an)-H['upperleg01.'+s]; r=np.hypot(v[0],v[2]); th=np.degrees(np.arctan2(-v[0],-v[2])); kn=float(np.degrees(2*np.arccos(np.clip(r/.8687,0,1)))); a=seg(u,0,1); b=float(np.clip(1.95*u-.95*u*u,0,1)); th=th+.5*kn
    q=_limb({**p,s:{}},H,s,th+(top[0]-th)*u,kn+(top[1]-kn)*b,top[2]*a,y=.095,out=out)[s]; w=float(seg(u,0,.70)); q['foot']=f0+(q['foot']-f0)*w; q['toe']=t0+(q['toe']-t0)*w; q['yaw']=5*a; q['knee']=tuple(np.array((0,0,-1.))*(1-w)+np.array(q['knee'])*w); p[s]=q; return p
PUK=dict(incline=dict(T=3.0,ks=(.04,.72,.84,1.44),kk=(1.42,1.98,2.08,2.72),top=(70,124,10),pike=.30),floor=dict(T=2.40,ks=(.03,.56,.64,1.14),kk=(1.10,1.58,1.66,2.16),top=(38,130,10),pike=.34))
def _pushknee(where):
    K=PUK[where]; T=K['T']; d=_updown(K['ks']); u=_updown(K['kk'])
    def f(t): s='LR'[int(t/T)%2]; v=t%T; c=u(v); g=-1 if s=='L' else 1; p=_press(where,d(v),OPEN,pike=K['pike']*c,bow=0); p.update(rollp=2.0*g*c); return _kneein(_settle(p) if c>0 else p,s,c,K['top'])
    return f
# ------- archer push-up on the bench: he goes down to one hand, the other arm stays long
ARP=dict(P=2.4,y=.455,turn=24,shift=.235,yaw=8.5,k=(.10,.92,1.10,2.00),low=.205)
WIDE_=dict(y=ARP['y'],turn=ARP['turn'],fold=(1,.9,.35))
def _archer(d):
    """d: 0 at the top, -1 down at his left hand, 1 at his right one"""
    K=ARP; e=abs(d); q=_press('incline',e,WIDE_); sh=K['shift']*d; p=dict(q); p.update(y=sh,yawp=-K['yaw']*d,yawc=-K['yaw']*d,yawh=-K['yaw']*.4*d,rollc=3*d,rollp=1.5*d); p['S']=(q['S'][0]+.02*e,q['S'][1]-(SPOT['incline']['low']-K['low'])*e)
    near,far=('L','R') if d<0 else('R','L'); m=lambda a,b:tuple(np.array(a,float)*(1-e)+np.array(b,float)*e); p[near]=dict(pole=m((1,.14,.03),(1,.55,.55)),clav=(13-17*e,-3*e)); p[far]=dict(pole=m((1,.14,.03),(1,.10,.35)),clav=(13-3*e,2*e)); return p
archer_push=lambda t:_archer(-_updown(ARP['k'])(t))
# ------- hands on the edge of the box next to his waist, shoulders well in front of them
PSU=dict(P=2.5,k=(.12,1.10,1.20,2.28)); WAIST=dict(y=.235,turn=34,fold=(1,.34,.42))
SPOT['pseudo']=dict(hand=(-.420,HB['h']),toe=(.415,0),back=-.105,low=.232,far=1.,toes=(84,70))
pseudo_incline=lambda t:_press('pseudo',_updown(PSU['k'])(t),WAIST)
def _walkback2(where,h,y,up):
    """as _walkback for another place of hands and feet; up: where a foot is halfway back"""
    T=key(_press(where,0,h)); hx,hb=SPOT[where]['hand']; H=dict(wrist=(hx,h['y'],hb+WH),turn=h['turn'],flat=1,hz=hb,palm=(0,-1,0),pole=(1,.3,.05)); on={k:T['L'][k] for k in('ankle','foot','toe','yaw','knee')}; f0=ball(90,90); f1=dict(ankle=(AX,AY-.02,ANK+.018),foot=78,toe=90,yaw=14,knee=(-1,.30,0)); up=dict(ankle=up,foot=52,toe=70,yaw=6,knee=(-1,.12,-.2))
    body=lambda S,c,pe,hd,f:key(dict(S=S,chest=c,pelvis=pe,head=hd,clav=(13,2),**H,**f)); st=STAND0; w=both(key(dict(hip=(.410,.905),pelvis=62,chest=52,head=60,clav=(9,0),wrist=(-.200,y,.760),turn=0,flat=.35,palm=(0,-1,0),pole=(1,.35,0),**f0)))
    a=body((-.068,.868),6,14,24,f0); b=body((-.180,.945),18,24,34,f1); c=body((-.330,1.010),32,34,42,f1); S=lambda q,l,r:_step(_step(q,'L',**l),'R',**r)
    return Keys([0,.05,.42,.78,.88,1.12,1.34,1.44,1.68,1.92,2.14,2.2],[st,st,w,a,a,S(b,f1,up),S(c,f1,on),S(c,f1,on),S(lerp(c,T,.45),up,on),S(lerp(c,T,.8),on,on),T,T])
MOVES.update({'incline-push-up-knee-raise':(_pushknee('incline'),2*PUK['incline']['T']),'push-up-knee-raise':(_pushknee('floor'),2*PUK['floor']['T']),'incline-archer-push-ups':(archer_push,ARP['P']),'incline-pseudo-push-ups':(pseudo_incline,PSU['P']),
       'to-incline-pseudo':(_once('topsu',lambda:_walkback2('pseudo',WAIST,.235,(.345,.120,.155))),2.2),'to-incline-wide':(_once('towid',lambda:_walkback2('incline',WIDE_,.40,(.52,.120,.215))),2.2)})
# ================================================================= planche leans: straight arms, his shoulders in front of his hands
FLOORH=dict(wrist=(0,.215,WH),turn=62,palm=(0,-1,0),flat=1,hz=0)          # flat on the floor, fingers out to the sides
def _overhands(hand,lean,c,rnd=(0,0),head=20,clav=(15,-2)):
    """his body on straight arms. lean: how far his shoulders are in front of his hands; c: how his back lies (0 level, more: head end up); rnd: how much his chest and his hips turn from that, so that his back is round"""
    w=np.array(hand['wrist'],float); p=dict(S=(w[0]-lean,.5),chest=c+rnd[0],pelvis=c+rnd[1],head=c+head,clav=clav,pole=(1,.20,.05),knee=(0,0,-1),yaw=0,ankle=(1.2,.095,.2),foot=5,toe=60,**hand)
    a=solve2(p)[1]['upperarm01.L']; p['S']=(p['S'][0],.5+w[2]+np.sqrt((.5251*.9975)**2-(a[0]-w[0])**2-(-a[1]-w[1])**2)-a[2]); return p
_hipz=lambda p:solve2(p)[1]['upperleg01.L']
def _ontoes(hand,lean,X,f,tt,wide=.095,yaw=0,base=0,**k):
    """the same with his toes on the spot X: f how his feet stand on them (90 flat, 0 upright). His hips go as high as his straight legs need"""
    z=base-shoe(f,tt,'L')[1]-mo.SINK; x=X-tip(f,tt,'L')*np.cos(np.radians(yaw)); A=np.array([x,-wide,z]); r=lambda c:np.linalg.norm(_hipz(_overhands(hand,lean,c,**k))-A)-.8683
    S=np.array(_overhands(hand,lean,0,**k)['S']); hi=float(np.degrees(np.arctan2(S[1]-z,x-S[0]))); lo=hi-75
    if r(hi)>0: c=hi
    else:
        for _ in range(13): m=(lo+hi)/2; lo,hi=(m,hi) if r(m)>0 else (lo,m)
        c=(lo+hi)/2
    p=_overhands(hand,lean,c,**k); p.update(ankle=(x,wide,z),foot=f,toe=tt,yaw=yaw,_c=c); return p
def _legsswing(p,u,th,pt,wide,c1,hand,lean,**k):
    """from his toes both straight legs swing up; u: how far, th: where they point then (-90 straight back), c1: how his back lies then"""
    if u<=0: return p
    h0=_hipz(p); a=np.array([p['ankle'][0],-p['ankle'][1],p['ankle'][2]]); th0=np.degrees(np.arctan2(-(a-h0)[0],-(a-h0)[2])); w=p['ankle'][1]+(wide-p['ankle'][1])*u
    q=_overhands(hand,lean,p['_c']+(c1-p['_c'])*u,**k); h=_hipz(q); d=_point(th0+(th-th0)*u); r=np.sqrt(.8683**2-(w+h[1])**2); v=seg(u,0,.55); f1=90+th0+(th-th0)*u-7.6-pt
    q.update(ankle=(h[0]+r*d[0],w,h[2]+r*d[2]),foot=p['foot']+(f1-p['foot'])*v,toe=p['toe']+(f1+4-p['toe'])*v,yaw=p['yaw'],knee=(0,.15,-1)); return q
# on the floor: back over his hands, and forward
PLN=dict(P=3.53,X=.985,k=(.20,1.62,1.86,3.36))
def _planche(u,b=0):
    """u: 0 his arms upright, 1 leaning far forward"""
    m=lambda a,c:a+(c-a)*u; return _ontoes(FLOORH,m(.000,.265)+.003*b,PLN['X'],m(44,5),m(86,64),rnd=(m(-5,-9)+.4*b,m(5,10)),head=m(24,34)-.6*b,clav=(m(13,17),-2))
planche_leans=lambda t:_planche(_updown(PLN['k'])(t))
def planche_hold(t,D=4.0): a=2*np.pi*t/D; return _planche(1,np.sin(a)+.35*np.sin(3*a))
PRL=dict(_on(at=(PX,PY,PZ)),palm=(0,-1,0),turn=14); PRL['wrist']=tuple(map(float,PRL['wrist']))          # his hands around the parallettes
# legs wide on the parallettes: kicks, and slow raises
SKK=dict(P=1.83,X=1.070,wide=.440)
def _straddle(lean,f,tt,rnd=(-8,8),head=30,**k): return _ontoes(PRL,lean,SKK['X'],f,tt,wide=SKK['wide'],yaw=10,rnd=rnd,head=head,**k)
def straddle_kicks(t):
    u=float(seg(t,.34,.80)-seg(t,.82,1.28)); g=float(seg(t,.10,.62)-seg(t,1.00,1.74)); lean=.205+.065*g; k=dict(rnd=(-8,8),head=30); p=_straddle(lean,8-10*g,66); return _legsswing(p,u,-76,26,.400,7,PRL,lean,**k)
SRS=dict(P=4.73,rows=[(0,-.170,79,90,-4,0,16),(.13,-.170,79,90,-4,0,16),(.84,.040,32,82,-7,5,26),(1.42,.200,8,66,-8,8,31),(1.98,.315,-4,60,-9,9,34),(2.80,.315,-4,60,-9,9,34),(3.38,.190,8,66,-8,8,31),(3.94,.010,40,84,-6,4,24),(4.60,-.170,79,90,-4,0,16)])
def straddle_raises(t):
    """t=0: hips back, his heels down"""
    if 'srs' not in _L: _L['srs']=_table(('lean','f','tt','rc','rp','hd'),SRS['rows'],SRS['P'])
    v={n:float(f(t%SRS['P'])) for n,f in _L['srs'].items()}; u=float(seg(t,1.68,2.46)-seg(t,2.62,3.36)); k=dict(rnd=(v['rc'],v['rp']),head=v['hd']); p=_straddle(v['lean'],v['f'],v['tt'],**k); return _legsswing(p,u,-95,28,.400,-3,PRL,v['lean'],**k)
# feet held up: in the bands on the floor or on the parallettes, in the rings
HUP=dict(band=dict(P=3.2,k=(.10,1.45,1.62,3.05),hand=FLOORH,rows=((.000,-2,-6,7,24,13,-65,30),(.290,2,-8,9,36,17,-88,34))),
         bars=dict(P=5.2,k=(.40,2.20,2.72,4.75),hand=PRL,rows=((-.020,-4,-7,6,22,13,-49,24),(.300,1,-9,9,36,17,-90,34))),
         rings=dict(P=3.5,k=(.14,1.58,1.82,3.34),hand=FLOORH,rows=((-.045,-5,-5,5,-10,13,0,20),(.255,4,-8,8,40,17,0,20)),ring=(.90,.470,1.75)))
def _hungup(kind,u,b=0):
    """his feet held by bands or rings. u: 0 over his hands, 1 leaning forward"""
    K=HUP[kind]; lean,c,rc,rp,hd,cf,th,pt=[a+(z-a)*u for a,z in zip(*K['rows'])]; p=_overhands(K['hand'],lean,c,rnd=(rc,rp),head=hd,clav=(cf,-2)); h=_hipz(p)
    if 'ring' in K:          # the rings swing with his feet
        x0,z0,L=K['ring']
        for _ in range(3): x=h[0]-.8683*_point(th)[0]*-1; z=z0+L-np.sqrt(L*L-(x-x0)**2); th=-np.degrees(np.arccos((h[2]-z)/.8683))
    d=_point(th); f=90+th-7.6-pt; p.update(ankle=(h[0]+.8683*d[0],.095,h[2]+.8683*d[2]),foot=f,toe=f+4); return p
_hungreps=lambda kind:(lambda t:_hungup(kind,_updown(HUP[kind]['k'])(t)))
MOVES.update({'planche-leans':(planche_leans,PLN['P']),'planche-lean-hold':(planche_hold,4.0),'straddle-planche-lean-kicks':(straddle_kicks,SKK['P']),'straddle-planche-lean-raises':(straddle_raises,SRS['P']),
       'assisted-planche-leans-resistance-band':(_hungreps('band'),HUP['band']['P']),'full-planche-lean-raises-with-resistance-band-on-parallettes':(_hungreps('bars'),HUP['bars']['P']),'elevated-planche-leans-rings':(_hungreps('rings'),HUP['rings']['P'])})
# ------- and how he gets there
def _reached(q):
    """his hips go where straight arms and legs still reach hands and feet"""
    q={**q,'L':dict(q['L']),'R':dict(q['R'])}; h=np.array(q['hip'],float); want={(s,k):np.array(q[s][k],float) for s in 'LR' for k in('ankle','wrist')}
    for _ in range(12):
        q['hip']=h; H=solve2({**q,'L':dict(q['L']),'R':dict(q['R'])})[1]; far=0
        for s,sg in(('L',-1),('R',1)):
            for j,k,r in(('upperleg01.','ankle',.8683),('upperarm01.','wrist',.5243)):
                v=want[s,k]*[1,sg,1]-H[j+s]; d=np.linalg.norm(v)
                if d>r: h=h+(v/d*(d-r))[[0,2]]*.9; far=max(far,d-r)
        if far<2e-4: break
    q['hip']=h; return q
def _bound(build,name):
    """through positions that he can reach, and every moment in between as well"""
    def f(t):
        if name not in _L: ts,ps=build(); _L[name]=Keys(ts,[_reached(key(p) if 'hip' not in p or 'S' in p or not isinstance(p.get('L'),dict) else p) for p in ps])
        return _reached(_L[name](t))
    return f
_footat=lambda q,s,at,**k:{**_own(q,s),'ankle':np.array(at,float),**k}
def _toplanche():
    a=key(pushup(0)); b=key(_planche(0)); arm=('wrist','turn','pole','clav','palm','flat'); L,R='L','R'; m=lambda u,**o:{**lerp(a,b,u),**{s:{**lerp(a,b,u)[s],**o[s]} for s in 'LR'}}; A=lambda q,s:{k:q[s][k] for k in arm}; up=lambda q,s:{**A(q,s),'wrist':np.array(q[s]['wrist'],float)+[0,.01,.05],'flat':.85}; F=lambda s:_footat(lerp(a,b,.5),s,(1.15,.10,.245))
    return ([0,.05,.19,.33,.38,.52,.66,.72,.88,1.04,1.10,1.26,1.42,1.5],[a,a,m(.05,L={**up(lerp(a,b,.5),L),**_own(a,L)},R={**A(a,R),**_own(a,R)}),*[m(.08,L={**A(b,L),**_own(a,L)},R={**A(a,R),**_own(a,R)})]*2,m(.14,L={**A(b,L),**_own(a,L)},R={**up(lerp(a,b,.5),R),**_own(a,R)}),*[m(.20,L={**A(b,L),**_own(a,L)},R={**A(b,R),**_own(a,R)})]*2,
        m(.42,L=F(L),R=_own(a,R)),*[m(.62,L=_own(b,L),R=_own(a,R))]*2,m(.85,L=_own(b,L),R=F(R)),b,b])
def _tohung(a,b,mid,T=1.5):
    """from his toes one foot after the other goes up into its band or ring"""
    a,b=key(a),key(b); m=lambda u,l,r:{**lerp(a,b,u),'L':{**lerp(a,b,u)['L'],**l},'R':{**lerp(a,b,u)['R'],**r}}; F=lambda s:_footat(lerp(a,b,.6),s,mid); k=T/1.5
    return ([0,.05*k,.38*k,.68*k,.76*k,1.10*k,1.42*k,T],[a,a,m(.25,F('L'),_own(a,'R')),*[m(.45,_own(b,'L'),_own(a,'R'))]*2,m(.75,_own(b,'L'),F('R')),b,b])
def _tostraddle():
    """from standing he crouches, takes the parallettes and steps back, legs wide"""
    st=STAND0; g={k:PRL[k] for k in('wrist','hf','hn','hx','grip','flat','rel')}; f=ball(90,90,knee=(-1,.30,0)); be=base((AX+.165,.60),38,34,60,clav=(8,1),pole=(1,.35,.0),**{**f,'wr':(0,0,0)}); be.update(g); be['wrist']=tuple(np.array(g['wrist'])+[0,-.005,.17]); be['grip']=.25; be['hx']=.8
    cr=dict(hip=(AX+.165,.420),pelvis=26,chest=28,head=52,clav=(8,2),pole=(1,.30,0),palm=(0,-1,0),turn=14,**g,**ball(76,90,knee=(-1,.24,0))); T=key(straddle_raises(0)); c=key(cr); m=lambda u,l,r:{**lerp(c,T,u),'L':{**lerp(c,T,u)['L'],**l},'R':{**lerp(c,T,u)['R'],**r}}; F=lambda s:_footat(lerp(c,T,.5),s,(.790,.320,.190),foot=58,toe=72,knee=np.array((-.6,.35,-.7)))
    return ([0,.58,.86,.96,1.24,1.52,1.60,1.88,2.16,2.32,2.4],[st,be,c,c,m(.28,F('L'),_own(c,'R')),*[m(.48,_own(T,'L'),_own(c,'R'))]*2,m(.76,_own(T,'L'),F('R')),T,T,T])
def to_straddlelean(t,D=.95): u=float(seg(t,.03,D-.03)); m=lambda a,b:a+(b-a)*u; r=SRS['rows'][0]; return _straddle(m(r[1],.205),m(r[2],8),m(r[3],66),rnd=(m(r[4],-8),m(r[5],8)),head=m(r[6],30))
MOVES.update({'to-planche':(_bound(_toplanche,'topl'),1.5),'to-planche-lean':(lambda t:_planche(float(seg(t,.03,.97))),1.0),'to-feet-in-bands':(_bound(lambda:_tohung(_planche(0),_hungup('band',0),(1.110,.100,.350)),'tofb'),1.5),
       'to-feet-in-rings':(_bound(lambda:_tohung(_planche(0),_hungup('rings',0),(1.110,.100,.480),1.7),'tofr'),1.7),'to-straddle':(_bound(_tostraddle,'tostr'),2.4),'to-straddle-lean':(to_straddlelean,.95),
       'to-feet-in-bands-high':(_bound(lambda:_tohung(straddle_raises(0),_hungup('bars',0),(1.230,.240,.330)),'tofbh'),1.5)})
# ================================================================= standing: a knee to his elbow, to the front and to the side; on one leg
def _facing(R,n):
    """how his head ('head') or his chest ('spine01') is turned from standing upright"""
    if 'upr' not in _L: q=dict(stand(0)); q.update(chest=90,pelvis=90,head=90); _L['upr']=solve2(q)[0]
    return R[n]@_L['upr'][n].T
def _headhands(p,fwd=dict(L=0,R=0),low=dict(L=0,R=0)):
    """hands at the back of his head, whatever way he bends and turns; fwd: how far an elbow comes forward (0 wide, 1 in front of his face), low: how far it drops"""
    p={**p,'L':dict(p.get('L',{})),'R':dict(p.get('R',{}))}; R,H=solve2({**p,'wrist':(1.,.3,.2),'rel':0}); h,c=_facing(R,'head'),_facing(R,'spine01')
    for s,sd in(('L',-1),('R',1)):
        f=fwd[s]; l=low[s]; w=H['head']+h@np.array([.070,sd*.150,.018]); o=lambda m,v:_world(m@np.array(v,float),s)
        p[s].update(wrist=_world(w,s),rel=0,hx=1,flat=0,fist=.12,hf=o(h,(.30,-sd*.95,.22)),hn=o(h,(-1,-sd*.30,0)),pole=o(c,(-.10-1.0*f,sd*(1-.35*f),.10-.25*f-l)),palm=(0,-1,0))
    return p
def _limb2(h,th,kn,phi,sd):
    """ankle and bend of a leg whose thigh points th up from straight down, phi out to its own side; the knee bent by kn"""
    c,s_=np.cos(np.radians(phi)),np.sin(np.radians(phi)); T=lambda v:np.array([v[0]*c,-sd*v[0]*s_,v[2]]); t_,sh=T(_point(th)),T(_point(th-kn)); return h+.4223*t_+.4464*sh,T(_point(th+30))-.25*sh
def _stands(p,s,hy,u=1,top=(0,0,0,0),leg=.8683,on=None):
    """he stands on the other leg, his hips hy over to it; leg s comes up: u from 0 (still on the floor) to 1, top: (th, kn, pt, phi) there; leg: how long the leg is that he stands on"""
    o='R' if s=='L' else 'L'; sd=-1 if s=='L' else 1; so=-sd; p={**p,'L':dict(p.get('L',{})),'R':dict(p.get('R',{}))}; p['y']=so*hy; a=(AX,AY,ANK)
    fl=dict(ankle=a,foot=90.,toe=90.,yaw=YAW,knee=KN); p[o].update(fl); p[s].update(fl); H=solve2({**p,'L':dict(p['L']),'R':dict(p['R'])})[1]; h=H['upperleg01.'+o]; p['hip']=(p['hip'][0],p['hip'][1]+ANK+np.sqrt(leg**2-(AX-h[0])**2-(so*AY-h[1])**2)-h[2])
    if u<=0: return p
    h=solve2({**p,'L':dict(p['L']),'R':dict(p['R'])})[1]['upperleg01.'+s]; v=np.array([AX,sd*AY,ANK])-h; r=min(np.hypot(v[0],v[2]),.868); kn=float(np.degrees(2*np.arccos(np.clip(r/.8687,0,1)))); th=np.degrees(np.arctan2(-v[0],-v[2]))+.5*kn; b=float(np.clip(1.95*u-.95*u*u,0,1)) if top[0]>0 else u
    q0=_limb2(h,th,kn,YAW,sd)[0]; an,k=_limb2(h,th+(top[0]-th)*u,kn+(top[1]-kn)*b,YAW+(top[3]-YAW)*u,sd); an=an+(v+h-q0)*(1-seg(u,0,.8)); w=float(seg(u,0,.65)); T,K=th+(top[0]-th)*u,kn+(top[1]-kn)*b; f=90+(90+T-K-7.6-top[2]*u-90)*w
    p[s].update(ankle=_world(an,s),foot=f,toe=f+(90-f)*(1-w)*.6+4*w,yaw=YAW+(top[3]-YAW)*u,knee=tuple(np.array(KN)*(1-w)+np.array(_world(k,s))*w)); return p
CRU=dict(knee=dict(T=1.05,k=(.02,.50,.56,1.02),order='LR',hy=.108,top=(126,118,14,-22),body=dict(pelvis=10,chest=-38,head=-32),twc=38,twp=7,twh=12,rc=-9,rp=-3,rh=-10),
         side=dict(T=1.70,k=(.10,.74,.84,1.50),order='LLRR',hy=.118,top=(108,100,12,54),body=dict(pelvis=2,chest=-9,head=-14),twc=3,twp=0,twh=4,rc=30,rp=-8,rh=37))
def _crunching(kind):
    K=CRU[kind]; T=K['T']; up=_updown(K['k'])
    def f(t):
        s=K['order'][int(t/T)%len(K['order'])]; c=up(t%T); w=float(seg(c,0,.45)); g=1 if s=='L' else -1; o='R' if s=='L' else 'L'; B=K['body']
        p=dict(key(STAND0),pelvis=90+B['pelvis']*c,chest=90+B['chest']*c,head=88.5+B['head']*c,clav=(2,14),twc=g*K['twc']*c,twp=g*K['twp']*c,twh=g*K['twh']*c,rollc=g*K['rc']*c,rollp=g*K['rp']*c,rollh=g*K['rh']*c); p=both(p,clav=(2,14))
        p=_stands(p,s,K['hy']*w,c,K['top']); return _headhands(p,{s:.15*c,o:1.15*c},{s:0,o:1.1*c}) if kind=='knee' else _headhands(p,{s:.25*c,o:0},{s:.95*c,o:0})
    return f
# ------- a band under his right foot, its end in his right hand; he leans away from it
def _handonchest(p,s='L'):
    R,H=solve2(p); c=_facing(R,'spine01'); m=(H['upperarm01.L']+H['upperarm01.R'])/2; sd=-1 if s=='L' else 1; o=lambda v:_world(c@np.array(v,float),s); p[s].update(wrist=_world(m+c@np.array([-.172,sd*.095,-.135]),s),rel=0,hx=1,flat=0,fist=.06,hf=o((-.10,-sd*.97,.18)),hn=o((.97,-sd*.12,.02)),pole=o((-.30,sd*.75,-.75)),clav=(8,0)); return p
def _sideband(c,b=0):
    """c: how far he leans over to his left"""
    p=both(dict(key(STAND0),chest=90-1*c,head=88.5-2*c,rollc=27*c,rollp=6*c,rollh=31*c)); p=_stands(p,'L',.012*c,0); H=solve2(p)[1]; q=p['R']; sh=H['upperarm01.R']; q.update(rel=1.,wr=(-.045,.075+.140*c,-np.sqrt(.512**2-.045**2-(.075+.140*c)**2)),wrist=(0,0,0),hx=.8,hf=(0,0,-1),hn=(0,-1,0),fist=.95,grip=0,pole=(1,.30,0),clav=(1,-3)); return _handonchest(p)
SDB=dict(P=1.93,k=(.16,.86,.96,1.66)); side_band=lambda t:_sideband(_updown(SDB['k'])(t))
def _tosideband(): st=both(STAND0,hf=(0,0,-1),hn=(0,-1,0)); b=key(_sideband(0)); m=lerp(st,b,.5); m['L']['wrist']=np.array(m['L']['wrist'])+[-.10,.03,-.03]; return Keys([0,.05,.42,.75,.8],[st,st,m,b,b])
# ------- on his left leg, the other knee up: into a lunge and back, and down with his hands to the floor
def _reachout(p,a):
    """both arms straight in front of him, a degrees below level"""
    c,s_=np.cos(np.radians(a)),np.sin(np.radians(a)); return both(p,rel=1.,wr=(-.508*c,-.045,-.508*s_),wrist=(0,0,0),hx=1,hf=(-c,-.04,-s_),hn=(s_,0,-c),fist=.04,flat=0,grip=0,pole=(0,.75,-.7),clav=(7,1))
RLK=dict(P=1.80,hx=.303,X=.872,top=(98,98,14,2))
def _rlkeys():
    K=RLK; o=lambda hx,y,pe,ch,hd,u,top,a,leg=.8683:_reachout(_stands(both(dict(key(STAND0),hip=(hx,.95),pelvis=pe,chest=ch,head=hd)),'R',y,u,top,leg),a)
    def low(hip,y,pe,ch,hd,f,a):          # his toes on the floor behind him
        t_=90-.25*(60-f); p=both(dict(key(STAND0),hip=hip,y=-y,pelvis=pe,chest=ch,head=hd)); p['L'].update(ankle=(AX,AY,ANK),foot=90.,toe=90.,yaw=YAW*.7,knee=(-1,.28,0)); p['R'].update(ankle=(K['X']-tip(f,t_,'R'),.120,-shoe(f,t_,'R')[1]-mo.SINK),foot=f,toe=t_,yaw=4,knee=(-.6,.08,-.8)); return _reachout(p,a)
    T=o(K['hx'],.128,95,89,86,1,K['top'],27); return Keys([0,.28,.50,.68,.90,1.12,1.30,1.52],[T,o(.312,.122,91,88,86,1,(14,72,20,2),12),o(.350,.100,86,85,85,1,(-34,46,18,2),4,.845),low((.415,.735),.075,86,83,84,46,2),low((.455,.560),.060,86,82,83,34,2),low((.418,.735),.075,86,83,84,46,2),o(.350,.100,86,84,85,1,(-34,46,18,2),4,.845),o(.312,.122,90,87,86,1,(14,74,20,2),12)],loop=K['P'])
def rev_lunge_knee(t):
    if 'rlk' not in _L: _L['rlk']=_rlkeys()
    return _reached(_L['rlk'](t%RLK['P']))
RDK=dict(P=2.62,rows=[(0,.300,.8683,94,88,82,98,88,14),(.34,.305,.868,90,84,78,44,82,16),(.62,.322,.866,74,64,64,-12,58,14),(.95,.364,.856,34,14,28,-58,24,18),(1.28,.398,.842,-2,-29,-2,-86,14,18),(1.42,.398,.842,-4,-31,-4,-88,14,18),(1.74,.367,.855,30,10,24,-60,24,18),(2.04,.325,.866,71,59,58,-16,56,14),(2.30,.305,.868,90,84,77,44,82,16)])
def _hinge(v):
    p=both(dict(key(STAND0),hip=(v['hx'],.95),pelvis=v['pe'],chest=v['ch'],head=v['hd'])); p=_stands(p,'R',.128,1,(v['th'],v['kn'],v['pt'],3),v['leg']); d=float(np.clip((88-v['ch'])/100,0,1)); w=np.array(STAND0['L']['wr'],float); g=np.array([-.045,-.075,-.512]); q=w+(g-w)*d; q*=.512/np.linalg.norm(q)
    return both(p,rel=1.,wr=tuple(q),wrist=(0,0,0),hx=0,fist=.12,flat=0,palm=(-.35+.35*d,-1,.0),pole=(1,.35,0),clav=(1+5*d,-1-5*d))
def rdl_knee(t):
    if 'rdk' not in _L: _L['rdk']=_table(('hx','leg','pe','ch','hd','th','kn','pt'),RDK['rows'],RDK['P'])
    return _hinge({n:float(f(t%RDK['P'])) for n,f in _L['rdk'].items()})
def _tokneeup(T):
    """from standing he shifts onto his left leg and the other knee comes up"""
    T=key(T); o=lambda w,u:_stands(both(dict(key(STAND0),hip=(AX+.005,.95))),'R',.128*w,u,(98,90,14,2)); st=both(STAND0,rel=1.); arm=lambda q,u:{**q,**{s:{**q[s],**{k:np.array(st[s][k],float)*(1-u)+np.array(T[s][k],float)*u for k in('wr','hf','hn','hx','pole','clav','fist','palm')},'rel':1.} for s in 'LR'}}
    return Keys([0,.05,.28,.52,.80,.85],[st,st,arm(key(o(.6,0)),.15),arm(key(o(1,.45)),.55),T,T])
MOVES.update({'standing-knee-crunches':(_crunching('knee'),2*CRU['knee']['T']),'standing-side-crunches':(_crunching('side'),4*CRU['side']['T']),'to-side-band':(_once('tosdb',_tosideband),.8),'standing-side-crunches-resistance-band':(side_band,SDB['P']),
       'to-knee-up-reach':(_once('tokur',lambda:_tokneeup(rev_lunge_knee(0))),.85),'reverse-lunge-knee-raise':(rev_lunge_knee,RLK['P']),'to-knee-up':(_once('toku',lambda:_tokneeup(rdl_knee(0))),.85),'single-leg-romanian-deadlift-and-knee-raises':(rdl_knee,RDK['P'])})
# ================================================================= on his back and on his seat
def _legsat(p,**legs):
    """legs=(a, kn, pt) for both, or L and R apart: a how far the thigh is raised from flat on the floor"""
    p={**dict(flat=0,palm=(0,-1,0),turn=14,pole=(0,1,0),wrist=(1.1,.3,.2)),**p}; H=solve2({**p,'L':dict(p.get('L',{})),'R':dict(p.get('R',{}))})[1]; p={**p,'L':dict(p.get('L',{})),'R':dict(p.get('R',{}))}; y=legs.pop('y',.085); out=legs.pop('out',.10)
    for s in 'LR': a,kn,pt=legs.get(s,legs.get('both')); _limb(p,H,s,90+a,kn,pt,y=y if not isinstance(y,dict) else y[s],out=out); p[s]['yaw']=2
    return p
# ------- straight legs just above the floor, head and shoulders up, hands under his hips
def _hollow(b=0,w=0): return _legsat(dict(hip=(LX,HIPZ+.018),pelvis=180,chest=160+.7*b,head=131+.5*b,clav=(3,4),wrist=(.735,.165,WH-.002),flat=1,turn=2,palm=(0,-1,0),rel=0,pole=(.35,1,.15),ankle=(0,.1,.2),foot=170,toe=170,knee=(0,0,1)),both=(5.6+.25*w,2,22),y=.070)
def legs_down(t,D=4.0): a=2*np.pi*t/D; return _hollow(np.sin(a),np.sin(3*a)*.6+np.sin(2*a)*.4)
# ------- on his elbows: both knees up over his chest
ELBO=dict(P=2.60,k=(.12,1.08,1.26,2.46),S=(1.176,.308))
def _onelbows(u):
    e=float(seg(u,.35,1)); p=dict(S=(ELBO['S'][0]-.012*e,ELBO['S'][1]),pelvis=163+40*e+4*u,chest=152-3*u,head=116-4*u,clav=(-3,9),wrist=(.945,.238,WH),flat=1,turn=6,palm=(0,-1,0),rel=0,pole=(1,.28,-.75),ankle=(0,.1,.2),foot=170,toe=170,knee=(0,0,1)); return _legsat(p,both=(6+138*u,5+111*float(np.clip(1.35*u-.35*u*u,0,1)),18-6*u),y=.080)
lay_knees=lambda t:_onelbows(_updown(ELBO['k'])(t))
# ------- a band over his feet: knees in and out, with a crunch, or holding on to a post behind his head
LCB=dict(P=1.77,k=(.22,.92,1.02,1.66))
def _crunchin(u):
    p=dict(hip=(LX,HIPZ-.009*u),pelvis=183-3*u,chest=167-34*u,head=149-38*u,clav=(-2,13),palm=(0,-1,0),turn=14,pole=(0,1,0),wrist=(1,.3,.2),ankle=(0,.1,.2),foot=170,toe=170,knee=(0,0,1)); return _headhands(_legsat(p,both=(39+63*u,39+60*u,4),y=.070),dict(L=.25+.65*u,R=.25+.65*u),dict(L=.5*u,R=.5*u))
lay_crunch=lambda t:_crunchin(_updown(LCB['k'])(t))
HPO=dict(x=1.640,r=.034,z=(.125,.215)); LHB=dict(P=2.04,k=(.10,.86,1.00,1.86))
def _holdon(u):
    p=dict(S=(1.236,.1005),pelvis=183+13*float(seg(u,.45,1)),chest=176,head=170,clav=(2,14),palm=(0,-1,0),turn=14,flat=0,wrist=(HPO['x']-.072,HPO['r']+.016,.15),hx=1,grip=1,fist=0,hf=(1,0,0),hn=(0,-1,0),pole=(-.25,.75,1),rel=0,ankle=(0,.1,.2),foot=170,toe=170,knee=(0,0,1)); p=_legsat(p,both=(4.5+97*u,3+95*u,4),y=.070)
    for s,z in zip('LR',HPO['z']): p[s]['wrist']=(HPO['x']-.072,HPO['r']+.016,z)
    return p
lay_hold=lambda t:_holdon(_updown(LHB['k'])(t))
# ------- arms and legs spread: up with one hand to the foot of the other side
STC=dict(P=2.0,k=(.10,.84,.94,1.84),hand=(1.205,.690),wide=.42)
def _star(u):
    """u: how far he is up; his left hand goes to his right foot"""
    H0=STC['hand']; m=lambda a,b:a+(b-a)*u; fl=dict(wrist=(H0[0],H0[1],WH),flat=1,turn=72,palm=(0,-1,0),rel=0,pole=(.55,.5,.35))
    p=dict(hip=(LX,HIPZ+.004-.010*u),pelvis=m(183,152),chest=m(175,124),head=m(162,106),twc=-34*u,twp=-5*u,twh=-8*u,rollc=-5*u,clav=(1,3),ankle=(0,.1,.2),foot=170,toe=170,knee=(0,0,1),**fl); wd=STC['wide']; p=_legsat(p,L=(4.5+1.5*u,2,22),R=(4.5+63.5*u,2+3*u,22-8*u),y=dict(L=wd-.02*u,R=wd-.26*u))
    for s in 'LR': h=solve2({**p,'L':dict(p['L']),'R':dict(p['R'])})[1]['upperleg01.'+s]; a=np.array(p[s]['ankle'],float); d=np.array([a[0]-h[0],0,a[2]-h[2]]); dy=a[1]-abs(h[1]); d*=np.sqrt(.867**2-dy*dy)/np.linalg.norm(d); p[s]['ankle']=(h[0]+d[0],a[1],h[2]+d[2])
    p['L']['clav']=(1+10*u,3+3*u); H=solve2({**p,'L':dict(p['L']),'R':dict(p['R'])})[1]['upperarm01.L']; sh=np.array([H[0],-H[1],H[2]]); f=np.array(p['R']['ankle'],float)          # his left arm swings from the shoulder, always long
    if 'star' not in _L and u<=0: v=np.array([H0[0],H0[1],WH])-sh; _L['star']=v
    if u<=0: return p
    if 'star' not in _L: _star(0)
    v0=_L['star']; v1=np.array([f[0]+.075,-f[1]-.010,f[2]+.050])-sh; n=lambda v:np.array(v,float)/np.linalg.norm(v); d=n(PchipInterpolator([0,.30,.62,1],np.array([n(v0),n((.22,.70,.68)),n((-.50,.10,.86)),n(v1)]))(u)); r=np.linalg.norm(v0)+(min(np.linalg.norm(v1),.521)-np.linalg.norm(v0))*float(seg(u,0,1)); g=float(seg(u,0,.22)); k=float(seg(u,.15,.85))
    p['L'].update(wrist=(0,0,0),rel=1.,wr=tuple(d*r),flat=1-g,hx=g,hf=tuple(np.array((-.1,1,.1))*(1-k)+np.array((-.85,-.15,.30))*k),hn=tuple(np.array((-.15,0,-1.))*(1-k)+np.array((-.30,.1,-.9))*k),fist=.06*g,pole=tuple(np.array((.55,.5,.35))*(1-k)+np.array((.45,.8,-.35))*k)); return p
star=lambda t:_star(_updown(STC['k'])(t))
# ------- leaning back with a dumbbell at his chest, one knee after the other
SAK=dict(T=1.5,k=(.18,.72,.82,1.40))
def seat_alt(t):
    K=SAK; T=K['T']; s='LR'[int(t/T)%2]; u=_updown(K['k'])(t%T); a={q:(7+56*(u if q==s else 0),5+88*(u if q==s else 0)) for q in 'LR'}; p=dict(hip=(SX,_sz(7)-.0125),pelvis=127-2*u,chest=129-4*u,head=107-2*u,clav=(4,0),ankle=(0,.1,.2),foot=170,toe=170,knee=(0,0,1)); return hold_db(_legsat(p,**{q:(*a[q],16) for q in 'LR'},y=.090))
MOVES.update({'legs-down-hold':(legs_down,4.0),'laying-knee-raises':(lay_knees,ELBO['P']),'laying-knee-raise-crunches-resistance-band':(lay_crunch,LCB['P']),'laying-knee-raises-hold-on-resistance-band':(lay_hold,LHB['P']),'star-crunches':(star,STC['P']),'seated-alternating-knee-raises-dumbbell':(seat_alt,2*SAK['T'])})
# ------- and how he gets there: from flat on his back, from lying with his knees up, and from sitting
def _tohollow():
    a,b=key(_onback()),key(_hollow()); m=lerp(a,b,.45); m['hip']=np.array(m['hip'])+[0,.035]; m=both(m,wrist=(.720,.265,WH+.030),flat=.8); n=lerp(a,b,.85); n['hip']=np.array(n['hip'])+[0,.022]; n=both(n,wrist=(.735,.168,WH+.002),flat=1.); return Keys([0,.05,.40,.68,.90,.95],[a,a,m,n,b,b])
def _toelbows():
    """from sitting he leans back onto his elbows and stretches his legs"""
    a,b=key(_sitting()),key(_onelbows(0)); el=lambda x,y,**k:dict(wrist=(x,y,WH),flat=1.,pole=(1,.30,-.55),**k); L=lambda q,th,kn,pf:{**q,**{s:{**q[s],**{k:np.array(v,float) if np.ndim(v) else float(v) for k,v in _leg(th,kn,.095,tuple(q['hip']),pf).items()}} for s in 'LR'}}
    m=key(both(lerp(a,b,.38),**el(.962,.262))); m=L(m,46,72,26); n=key(both(lerp(a,b,.78),**el(.950,.244))); n=L(n,24,32,24); return Keys([0,.05,.46,.86,1.16,1.2],[a,a,m,n,b,b])
def _tolegsin():
    a,b=key(_lie()),key(_crunchin(0)); m=lerp(a,b,.5)
    for s,u in(('L',.72),('R',.34)): m[s].update({k:np.array(a[s][k],float)*(1-u)+np.array(b[s][k],float)*u for k in('ankle','foot','toe','yaw','knee')}); m[s]['ankle']=np.array(m[s]['ankle'])+[.04,0,.05]
    return Keys([0,.05,.36,.68,.72],[a,a,m,b,b])
def _topost():
    """from flat his arms go out along the floor and over his head, to the post behind it"""
    a,b=key(_onback()),key(_holdon(0)); o=lambda u,w,hf,hn,pole,f:both(lerp(a,b,u),wrist=w,hf=hf,hn=hn,hx=1.,flat=0.,grip=0.,fist=f,pole=pole,turn=14.)
    return Keys([0,.05,.34,.66,.96,1.20,1.25],[a,a,o(.2,(.860,.560,.190),(-.35,.90,.25),(-.1,-.3,-.95),(.3,1,.2),.1),o(.5,(1.260,.660,.290),(.50,.85,.12),(-.05,-.10,-1),(-.2,.9,-.4),.1),o(.9,(1.545,.150,.250),(.95,-.25,.10),(-.25,-.88,-.42),(-.25,.9,.8),.15),b,b])
def _tostar():
    a,b=key(_onback()),key(_star(0)); m=both(lerp(a,b,.5),wrist=(.960,.600,.075),flat=.75,pole=(.4,1,.35)); return Keys([0,.05,.48,.88,.95],[a,a,m,b,b])
MOVES.update({'to-hollow':(_once('tohol',_tohollow),.95),'to-elbows':(_once('toelb',_toelbows),1.2),'to-legs-in':(_once('tolin',_tolegsin),.72),'to-post-hold':(_once('topho',_topost),1.25),'to-star':(_once('tosta',_tostar),.95)})
