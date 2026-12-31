# ================================================================= tricep extensions at a box, a low pike, leans and pumps on the floor, shoulder to shoulder, and with weights: on the bench, sitting, squatting, in the boat
# ------- tricep extensions with his hands on a box: forearms down on it, then long arms; his body one line that tips over his toes
# x, h: where his wrists are and how high the box is; foot: how his shoes stand when he is down
TXB=dict(box=dict(x=-.600,h=HB['h'],foot=38.),tall=dict(x=-.455,h=.900,foot=46.))
def _txspots(kind):
    """where his shoulders are down and up, and where his toes stay"""
    k='txb-'+kind
    if k not in _L:
        G=TXB[kind]; hx,hb=G['x'],G['h']; S0=np.array([hx+.266,hb+.304]); za=-shoe(G['foot'],72,'L')[1]-mo.SINK; A=np.array([S0[0]+np.sqrt(REACH**2-(S0[1]-za)**2),za]); c0=np.arcsin((S0[1]-za)/REACH); lo,hi=c0,c0+.35; W=np.array([hx,hb+WH])
        for _ in range(40): m=(lo+hi)/2; r=np.linalg.norm(A+REACH*np.array([-np.cos(m),np.sin(m)])-W); lo,hi=(m,hi) if r<.524 else (lo,m)
        p=_txline(hx,hb,S0,np.degrees(c0),0); H=solve2({**p,'ankle':(A[0],.095,za)})[1]; h=H['upperleg01.L']; X=h[0]+np.sqrt((.8683*.9992)**2-(za-h[2])**2-(.095+h[1])**2)+tip(G['foot'],72,'L'); _L[k]=(A,c0,lo,X)
    return _L[k]
def _txline(hx,hb,S,c,d):
    m=lambda a,b:a+(b-a)*d; return dict(S=tuple(S),chest=c+m(-.2,2.2),pelvis=c+m(-.7,.2),head=c+m(12,11),clav=(m(7,12),m(-2,5)),pole=(1,.06,-1.0),wrist=(hx,.205,hb+WH),hz=hb,turn=5,palm=(0,-1,0),flat=1,knee=(0,0,-1),yaw=0,ankle=(0,0,0),foot=30,toe=72)
def _txbox(kind,d):
    """d=0 forearms on the box, d=1 arms straight"""
    G=TXB[kind]; A,c0,c1,X=_txspots(kind); c=c0+(c1-c0)*d; p=_txline(G['x'],G['h'],A+REACH*np.array([-np.cos(c),np.sin(c)]),np.degrees(c),d); p['ankle']=planted(dict(L=X,R=X),72+6*d); return p
def _txreps(kind,ks): return lambda t:_txbox(kind,1-seg(t,ks[0],ks[1])+seg(t,ks[2],ks[3]))
def _towardbox(kind):
    """from standing his hands go onto the box and his feet walk back"""
    G=TXB[kind]; hx,hb=G['x'],G['h']; T=key(_txbox(kind,1)); H=dict(wrist=(hx,.205,hb+WH),turn=5,flat=1,hz=hb,palm=(0,-1,0),pole=(1,.10,-.6)); on=_own(T,'L'); on={k:on[k] for k in('ankle','foot','toe','yaw','knee')}; f0=ball(90,90); f1=dict(ankle=(AX,AY-.02,ANK+.018),foot=78,toe=90,yaw=14,knee=(-1,.30,0)); st=STAND0
    x1=float(on['ankle'][0]); up=dict(ankle=((AX+x1)/2,.120,.200),foot=46,toe=62,yaw=6,knee=(-1,.12,-.2)); low=kind=='box'; S=lambda q,l,r:_step(_step(q,'L',**l),'R',**r); body=lambda S_,c,pe,hd,f,**k:key(dict(S=S_,chest=c,pelvis=pe,head=hd,clav=(13,2),**H,**f))
    w=both(key(dict(hip=(.400,.905) if low else (.330,.955),pelvis=60 if low else 82,chest=48 if low else 74,head=56 if low else 74,clav=(9,0),wrist=(hx+.170,.225,hb+.170),turn=0,flat=.35,palm=(0,-1,0),pole=(1,.35,0),**f0)))
    s1=np.array(T['hip'],float); a=body((hx+.360,hb+.375),*((8,18,26) if low else (52,58,58)),f0); b=body((hx+.330,hb+.425),*((18,24,34) if low else (54,58,60)),f1); c=body((hx+.300,hb+.450),*((28,31,42) if low else (55,57,64)),f1)
    return Keys([0,.05,.42,.78,.88,1.12,1.34,1.44,1.68,1.92,2.24,2.3],[st,st,w,a,a,S(b,f1,up),S(c,f1,on),S(c,f1,on),S(lerp(c,T,.45),up,on),S(lerp(c,T,.8),on,on),T,T])
# ------- the bottom of a pike push-up, held: his feet closer to his hands, his head just off the floor
LPK=dict(x=.770,S=((.105,.536),(-.030,.312)),chest=(-60,-67),pelvis=(-58,-61),head=(-62,-48),pole=((1,.25,.1),(1,.60,.25)),clav=((8,10),(2,8)))
def _lowpike(d,b=0):
    m=lambda k:np.array(LPK[k][0],float)*(1-d)+np.array(LPK[k][1],float)*d; S=m('S')+[0,.0025*b]
    p=dict(S=tuple(S),chest=float(m('chest')),pelvis=float(m('pelvis')),head=float(m('head'))+.8*b,clav=tuple(m('clav')),pole=tuple(m('pole')),wrist=(0,.275,WH),turn=14,palm=(0,-1,0),flat=1,knee=(-1,0,0),yaw=0,ankle=(LPK['x'],.11,.15),foot=60,toe=88)
    H=solve2(p)[1]; h=(H['upperleg01.L']+H['upperleg01.R'])/2; f=stance((h[0],h[2]),LPK['x'],.11); f['knee']=(-1,.05,0); p.update(f); return p
def low_pike(t,D=4.0): a=2*np.pi*t/D; return _lowpike(1,np.sin(a)+.18*np.sin(9*a)*np.sin(a/2)**2)
def _tolowpike():
    """from the high plank his feet hop in, his hips go up, and he lets his head down between his hands"""
    a=key(pushup(0)); b=key(_lowpike(0)); m=lerp(a,b,.52)
    for s in 'LR': m[s]['ankle']=np.array(m[s]['ankle'])+[0,0,.075]; m[s]['foot']=30; m[s]['toe']=34
    return Keys([0,.08,.42,.78,.92,1.24,1.60,1.7],[a,a,m,b,b,key(_lowpike(.5)),key(_lowpike(1)),key(_lowpike(1))])
# ------- from the reverse plank to a table and back: his hands and heels stay, his shoulders lean toward his feet and his knees bend
RPL=dict(hx=.965,reach=.5195,lean=(-1.,24.),pitch=(156.5,170.),head=(147,124),foot=(150,106),leg=.8560,P=4.4,k=(.30,2.02,2.24,4.10))
def _rleans(u):
    G=RPL; m=lambda k:G[k][0]+(G[k][1]-G[k][0])*u; y=.285; H=None; a=np.radians(m('lean')); p=dict(chest=m('pitch')+2*u,pelvis=m('pitch')-2+3*u,head=m('head'),clav=(-9+3*u,2),pole=(1,.35,0),wrist=(G['hx'],y,WH),turn=20,palm=(0,-1,0),flat=1,rel=0,knee=(-.4,.05,1),yaw=6,ankle=(0,.1,.1),foot=140,toe=140)
    r=np.sqrt(G['reach']**2-(y-.209)**2); T=np.array([G['hx']-r*np.sin(a),WH+r*np.cos(a)]); S=T.copy()
    for _ in range(4): sh=solve2({**p,'S':tuple(S)})[1]['upperarm01.L']; S=S+T-sh[[0,2]]
    p['S']=tuple(S)
    if 'rplx' not in _L:          # where his heels are: as far out as straight legs reach
        _L['rplx']=0.; q=_rleans(0); h=solve2(q)[1]['upperleg01.L']; lo,hi=h[0]-1.1,h[0]-.4
        for _ in range(40):
            x=(lo+hi)/2; an=np.array(heel(G['foot'][0],x,.105)['ankle'],float)*[1,-1,1]; lo,hi=(lo,x) if np.linalg.norm(an-h)<G['leg'] else (x,hi)
        _L['rplx']=x
    p.update(heel(float(m('foot')),_L['rplx'],.105,0,yaw=6,knee=(-.4,.05,1))); return p
def reverse_leans(t): k=RPL['k']; return _rleans(seg(t,k[0],k[1])-seg(t,k[2],k[3]))
def _toreverse():
    """from sitting one foot after the other goes out onto its heel, then his hips come up"""
    st=key(_sitting()); T=key(_rleans(0)); o=_own(st,'L'); n=_own(T,'L'); x=_L['rplx']; S=lambda q,l,r:_step(_step(q,'L',**l),'R',**r); hl=lambda u,h=0:heel(float(o['foot']+(n['foot']-o['foot'])*u),float(o['ankle'][0])+.06+(x-float(o['ankle'][0])-.06)*u,.105+.03*(1-u),h,yaw=6,knee=(-.6,.10,1))
    s2=lerp(st,T,.05); s2['hip']=np.array(st['hip'],float)+[.004,.004]; up=both(s2); up.update(hip=np.array([.655,.128]),pelvis=127.,chest=122.,head=112.,clav=np.array([-9.,3.]))          # his chest leans back first, so his arms still reach the floor
    return Keys([0,.05,.24,.46,.64,.86,1.16,1.50,1.6],[st,st,S(st,hl(.5,.05),o),S(s2,n,o),S(s2,n,hl(.5,.05)),S(lerp(s2,up,.25),n,n),S(up,n,n),T,T])
# ------- short, quick push-ups near the floor
PUMP=dict(P=1.64,hi=(.56,.60),lo=.965)
def _pump(d): return _press('floor',d,OPEN)
def pumps(t):
    if 'pumps' not in _L: P=PUMP; h,l=P['hi'],P['lo']; T=P['P']; ts=np.array([0,.40,.45,.80,.84,1.23,1.28,T]); _L['pumps']=PchipInterpolator(np.r_[ts[:-1]-T,ts,ts[1:]+T],np.r_[[h[0],l,l,h[1],h[1],l-.01,l-.01],[h[0],l,l,h[1],h[1],l-.01,l-.01,h[0]],[l,l,h[1],h[1],l-.01,l-.01,h[0]]])
    return _pump(float(_L['pumps'](t)))
def to_pumps(t,D=.75):
    if 'topump' not in _L: _L['topump']=key(pushup(0))
    q=key(_pump(PUMP['hi'][0]*seg(t,.05,D-.05))); return lerp(_L['topump'],q,seg(t,0,.25))
# ------- shoulder to shoulder: ten taps, left and right in turn, each round lower down: the other shoulder, chest, waist, bent knee and toe
TAPS['ten']=dict(TAPS['plank'],T=1.70,k=(.29,.05,.29)); TAPS['ten-vest']=dict(TAPS['plank'],T=1.94,k=(.33,.06,.33)); BASES['ten']=BASES['ten-vest']=BASES['plank']
# where the wrist goes, as in TAPS: from the joint of the other shoulder, in front of it, toward the middle, up
SPOTS=dict(shoulder=dict(turns=(0,.9,0,1),rise=.75),chest=dict(turns=(0,.9,0,1),rise=.65,at=(.127,.215,-.055),hf=(-.02,.97,.22),hn=(1.,.05,.02),thumb=40,pole=(-.55,-.80,-.35)),waist=dict(turns=(0,.7,0,1),rise=.55,at=(.108,.140,-.350),hf=(.24,.94,-.22),hn=(.97,.10,.10),thumb=40,pole=(-.35,-.90,-.10)))
# the last two, with the leg bent under him. up, hip: how his chest and hips tip up; back: his shoulders go back; yaw: his hips turn with the leg; to: where the knee comes to, from the hip (ahead, toward the middle, down)
# shin: how far its foot is above level with the knee; foot, toe: their angles; at: the wrist, from the knee or the toe joint; hf, hn: where fingers and palm point; k: seconds to go there, stay and come back
LEGS=dict(knee=dict(turns=(0,.9,0,1),up=9.,hip=15.,back=.070,yaw=0,to=(None,.035,.385),shin=12,foot=-22,toe=-14,joint='lowerleg01.',at=(-.083,.052,.044),hf=(.27,-.60,-.75),hn=(.92,.05,.40),fist=.05,k=(.29,.05,.29)),
    toe=dict(turns=(0,.9,0,1),up=12.,hip=22.,back=.105,yaw=12,to=(.365,.075,.225),shin=-1,foot=24,toe=16,joint='toe2-1.',at=(-.112,-.004,.050),hf=(.50,0,-.86),hn=(.86,0,.50),fist=.02,k=(.34,.05,.34)))
def _driven(kind,w,v,K,s=None,yw=0):
    """as _leaning, his hips up by v, his shoulders back just as far as the leg he stands on allows"""
    if v<=0: return _leaning(kind,w)
    G=TAPS[kind]; q0=_leaning(kind,w); b,e,S,_=_L['tp-'+kind]; z='R' if w>=0 else 'L'; p={**b,'L':dict(b.get('L',{})),'R':dict(b.get('R',{}))}; p.update(y=G['y']*w,rollc=G['roll'][0]*w,rollp=G['roll'][1]*w,S=S.copy(),yawp=yw); p['chest']=p['chest']-K['up']*v; p['pelvis']=p['pelvis']-K['hip']*v; p['head']=p['head']-4*v; p['S'][0]+=K['back']*v
    for _ in range(6):
        H=solve2(p)[1]; d=H['upperarm01.'+z]-H['wrist.'+z]; n=np.linalg.norm(d); p['S'][1]+=(e[z]-n)/max(d[2]/n,.5)
    return key(p)
def _tolow(q,s,a,K):
    """hand s goes to the knee or the toe of the other leg, which comes in under him to meet it"""
    if a<=0: return q
    o='R' if s=='L' else 'L'; sd=-1 if s=='L' else 1; R,H=solve2(q); h=H['upperleg01.'+o]; g=seg(a,0,1); f,i,z=K['to']; dz=min(h[2]-.150,z); fx=np.sqrt(.4215**2-i**2-dz**2); kn=h+np.array([-fx,sd*i,-dz]); A0=np.array(q[o]['ankle'],float)*[1,-sd,1]; c=np.radians(K['shin'])
    An=kn+.4469*np.array([np.cos(c),-sd*.05,np.sin(c)]); an=A0+(An-A0)*g+np.array([0,0,.035])*np.sin(np.pi*g); k=_own(q,o)
    q[o]={**q[o],'ankle':_world(an,o),'foot':float(k['foot'])*(1-g)+K['foot']*g-14*np.sin(np.pi*g)*(1-.5*g),'toe':float(k['toe'])*(1-min(1,1.5*g))+K['toe']*min(1,1.5*g),'knee':(-1.6*g,.10*g,-1)}
    H=solve2(q)[1]; J=H[K['joint']+o]; W0=H['wrist.'+s]; x,y,z=K['at']; T=J+np.array([x,sd*y,z]); sh=H['upperarm01.'+s]; v=T-sh; n=np.linalg.norm(v)
    if n>.518: T=sh+v*.518/n
    e=seg(a,.05,.85); w=W0+(T-W0)*np.array([a**1.1,a**1.2,a**K.get('rise',.75)])+np.array([0,0,.030])*np.sin(np.pi*a); hf=np.array(K['hf'])*[1,sd,1]; hf/=np.linalg.norm(hf); hn=np.array(K['hn'])*[1,sd,1]; hn=hn-hf*(hn@hf); hn/=np.linalg.norm(hn); m={**q,**q[s]}
    q[s]={**q[s],'wrist':_world(w,s),'rel':0,'flat':1-seg(a,.04,.50),'hx':seg(a,.10,.88),**_turning(K,a),'hf':_world(hf,s),'hn':_world(hn,s),'fist':K.get('fist',.12)*seg(a,.1,.6),'thumb':20*seg(a,.4,.9),'grip':0,'pole':tuple(np.array(m['pole'],float)*(1-e)+np.array([.3,.8,.2])*e),'palm':(0,-1,0),'clav':tuple(np.array(m['clav'],float)*(1-e)+np.array([10,-3 if K['joint'][0]=='l' else -9])*e)}
    return q
TENVEST=dict(chest=dict(at=(.134,.215,-.055)))          # the same spots with the vest on: a little farther out
def _tentaps(kind):
    G=TAPS[kind]; h=G['T']/2; slow=h/.85; vest={k:{**v,**TENVEST.get(k,{})} for k,v in SPOTS.items()} if 'vest' in kind else SPOTS
    def f(t):
        t=t%(10*h); i=min(int(t/h),9); u=t-i*h; s='L' if i%2==0 else 'R'; k='tw-'+kind; n=('shoulder','chest','waist','knee','toe')[i//2]
        if k not in _L: _tapping(kind)(0)
        w=float(_L[k](t%G['T'])); up,on,dn=[x*slow for x in LEGS[n]['k']] if i>5 else G['k']; r=(h-up-on-dn)/2; a=seg(u,r,r+up)-seg(u,r+up+on,h-r)
        if i<6: return _reach(_leaning(kind,w),{**G,**vest[n]},s,a)
        K=LEGS[n]; v=.25*seg(t,5.95*h,6.3*h)*(1-seg(t,9.55*h,9.98*h)); d=seg(u,.03,r+up)-seg(u,r+up+on,h-.03); return _tolow(_driven(kind,w,v+(1-v)*d,K,s,K['yaw']*d*(1 if s=='L' else -1)),s,a,K)
    return f

# ------- on his back on the bench, a barbell over his chest
BPR=dict(hip=(.665,.546),pel=181,chest=176.5,head=171,y=.370,e=107,top=(.012,.560),low=(-.105,.158),P=2.9,k=(.16,1.30,1.44,2.66))          # top, low: the bar, from the middle between his shoulders: toward his head, and up
def _bpbody(): f=ball(90,90); f['knee']=(-1,.36,.9); return dict(hip=BPR['hip'],pelvis=BPR['pel'],chest=BPR['chest'],head=BPR['head'],clav=(-6,-2),rollc=0,rollp=0,palm=(0,-1,0),turn=14,flat=0,rel=0,wrist=(1.1,.36,1.),pole=(-.55,.85,-1),**f)
def _benchpress(d):
    p=_bpbody(); H=solve2(p)[1]; m=(H['upperarm01.L']+H['upperarm01.R'])/2; (a,b),(c,e)=BPR['top'],BPR['low']; th=d*np.pi/2; x=a+(c-a)*(d**1.25); z=b+(e-b)*d; p['_bar']=np.array([m[0]+x,0,m[2]+z]); g=_grip(BPR['y'],BPR['e']-6*d,at=(p['_bar'][0],p['_bar'][2])); return dict(p,**{s:dict(g) for s in 'LR'})
def bench_press(t): k=BPR['k']; return _benchpress(seg(t,k[0],k[1])-seg(t,k[2],k[3]))
def _liesback():
    """he sits down on the end of the bench, lies back and reaches up"""
    st=both(STAND0); T=key(_tidy2(_benchpress(0))); f=dict(ball(90,90)); fk=lambda u:{**f,'knee':tuple(np.array(KN,float)*(1-u)+np.array([-1,.36,.9])*u)}
    sq=key(dict(hip=(.520,.745),pelvis=66,chest=60,head=72,clav=(3,0),wrist=(.300,.255,.700),turn=0,flat=.2,rel=0,palm=(0,-1,0),pole=(1,.5,-.1),**fk(.2))); on=key(dict(hip=(.655,.546),pelvis=84,chest=82,head=84,clav=(2,0),wrist=(.420,.240,.640),turn=0,flat=.3,rel=0,palm=(0,-.6,-.8),pole=(.8,.7,-.2),**fk(.6)))
    b1=key(dict(hip=(.662,.547),pelvis=132,chest=126,head=112,clav=(0,0),wrist=(.560,.300,.840),flat=0,rel=0,turn=0,palm=(0,-1,0),hx=.7,hf=(-.75,0,.65),hn=(-.5,-.5,-.6),fist=.15,pole=(.2,.9,-.7),**fk(1.)))
    b2=key({**{k:v for k,v in _bpbody().items() if k not in('ankle','foot','toe','yaw','knee')},'clav':(-3,0),'wrist':(.980,.330,.900),'hx':1,'hf':(-.10,0,1.),'hn':(-1,0,-.1),'fist':.25,'pole':(-.4,.9,-.9),**fk(1.)})
    return Keys([0,.06,.46,.86,.94,1.30,1.68,2.02,2.1],[st,st,sq,on,on,b1,b2,T,T])
# ------- sitting on the bench: a dumbbell in each hand from his shoulders up over his head
MP=dict(hip=(.660,.545),top=(.200,-.010,.500),low=(.300,-.070,.020),P=2.5,k=(.12,1.02,1.16,2.36))          # how far out, ahead and up from his shoulder joint his wrists are
def _onseat(d=0): f=ball(90,90); f['knee']=(-1,.42,.7); return dict(hip=MP['hip'],pelvis=91,chest=91.5-1.0*d,head=88,clav=(-3,1+15*d),rollc=0,rollp=0,palm=(0,-1,0),turn=14,flat=0,rel=0,wrist=(.5,.3,1.),pole=(.1,1,-.6),**f)
def _overhead(d):
    """d=0 at his shoulders, d=1 over his head"""
    p=_onseat(d); H=solve2(p)[1]; sh=H['upperarm01.L']; (a,b,c),(e,f,g)=MP['low'],MP['top']; m=lambda u,v:u+(v-u)*d; y=m(a,e)+.030*np.sin(np.pi*d); hf=np.array([.14-.02*d,0,1.]); hf/=np.linalg.norm(hf); hn=np.array([-1,0,hf[0]]); hn/=np.linalg.norm(hn)
    p.update(wrist=(sh[0]+m(b,f)-.018*np.sin(np.pi*d),y,sh[2]+m(c,g)),hx=1,hf=tuple(hf),hn=tuple(hn),grip=1.,fist=0,pole=(-.35+.2*d,1,-.8)); return p
def overhead(t): k=MP['k']; return _overhead(seg(t,k[0],k[1])-seg(t,k[2],k[3]))
def _sitwith():
    """he sits down with his hands at his sides and brings the dumbbells up to his shoulders"""
    st=both(STAND0,hf=(0,0,-1),hn=(0,-1,0)); T=key(_overhead(0)); f=dict(ball(90,90)); fk=lambda u:{**f,'knee':tuple(np.array(KN,float)*(1-u)+np.array([-1,.42,.7])*u)}
    side=dict(turn=0,flat=0,rel=0,palm=(0,-1,0),hx=1,hf=(-.05,0,-1),hn=(0,-1,0),grip=.8,pole=(1,.35,0)); sq=key(dict(hip=(.520,.745),pelvis=68,chest=62,head=74,clav=(3,-2),wrist=(.215,.330,.690),**side,**fk(.2))); on=key(dict(hip=(.655,.550),pelvis=86,chest=84,head=86,clav=(1,-2),wrist=(.560,.360,.560),**side,**fk(.7)))
    u1=key(dict(hip=MP['hip'],pelvis=90,chest=89,head=88,clav=(0,0),wrist=(.400,.335,.800),turn=0,flat=0,rel=0,palm=(0,-1,0),hx=1,hf=(-.85,0,.45),hn=(-.25,-.80,-.45),grip=1.,pole=(.5,.7,-1),**fk(1)))
    return Keys([0,.06,.48,.88,.96,1.26,1.60,1.7],[st,st,sq,on,on,u1,T,T])
# ------- squats with the barbell on his back
SQB=dict(low=(.505,.455),chest=(86,63),pelvis=(87,52),head=(86,80),P=2.7,k=(.16,1.28,1.42,2.56))
def _barsquat(d):
    m=lambda k:SQB[k][0]+(SQB[k][1]-SQB[k][0])*d; x0=AX+.012; f=ball(90,90); p=dict(hip=(x0+(SQB['low'][0]-x0)*np.sin(d*np.pi/2)**1.2,.9640+(SQB['low'][1]-.9640)*d),y=0.,pelvis=m('pelvis'),chest=m('chest'),head=m('head'),clav=(3,0),rollc=0,rollp=0,palm=(0,-1,0),turn=14,flat=0,rel=0,wrist=(.3,.3,.9),pole=(1,.4,-.2),L={},R={},**f); return _barbell(p,d)
def bar_squat(t): k=SQB['k']; return _barsquat(seg(t,k[0],k[1])-seg(t,k[2],k[3]))
def _underbar():
    """his hands come up beside his shoulders and close around the bar"""
    st=both(STAND0,hf=(0,0,-1),hn=(0,-1,0)); T=key(_tidy2(_barsquat(0))); mid=dict(hf=(-.35,.05,.94),hn=(-.94,-.10,-.33),hx=1.,fist=.12,grip=0,pole=(.2,.9,-1),rel=0)
    a=both(lerp(st,T,.3),**{**mid,'wrist':(AX-.215,.350,1.060),'hf':(-.80,.05,.60),'hn':(-.55,-.55,-.62),'hx':.8}); b=both(lerp(st,T,.65),**{**mid,'wrist':(AX-.150,.410,1.330)}); return Keys([0,.06,.38,.72,1.08,1.15],[st,st,a,b,T,T])
# ------- the boat with a dumbbell in front of his chest, held by its ends
BDB=(.335,.015)          # its middle, from the middle between his shoulders: ahead, and up
def _boatweight(b=0,w=0):
    p=_boat(b,w); H=solve2(p)[1]; m=(H['upperarm01.L']+H['upperarm01.R'])/2; c=m+np.array([-BDB[0],0,BDB[1]+.003*w]); A=np.array([0,-1.,0]); hf=np.array([-.80,0,.60]); p['_db']=(c,A); p['clav']=(6,1)
    for k in('hx','hf','hn','fist','grip','pole','wrist'): p.pop(k,None)
    for s,sd in(('L',-1),('R',1)): u=np.array([0,sd,0.]); q=c+u*END-hf*.072; p[s]={**p.get(s,{}),**dict(wrist=_world(q,s),hf=_world(hf,s),hn=_world(-u,s),hx=1,grip=0,fist=.17,flat=0,rel=0,pole=(.45,.75,-.8),clav=(6,1))}
    return p
def boat_weight(t,D=4.0): a=2*np.pi*t/D; return _boatweight(np.sin(a),np.sin(3*a)*.6+np.sin(2*a)*.4)
def _toboatweight():
    st=key(_sitting()); T=key(_tidy(_boatweight())); m=key(_seat(112,110,97,(1,3),_shins(56,74,28,.090),dict(wrist=(.690,.320,.330),flat=0,palm=(0,-1,0),turn=14,rel=0,pole=(.6,.7,-.6),hx=.8,hf=(-.8,-.2,-.1),hn=(0,-.7,-.5),fist=.10),_sz(56))); return Keys([0,.06,.52,1.14,1.25],[st,st,m,T,T])
MOVES.update({'to-box-tricep':(_once('totxb',lambda:_towardbox('box')),2.3),'to-tall-tricep':(_once('totxt',lambda:_towardbox('tall')),2.3),'incline-tricep-extension':(_txreps('tall',(.10,.92,1.04,1.80)),1.9),'incline-tricep-extensions-resistance-band':(_txreps('box',(.12,.98,1.10,1.88)),2.0),
       'to-low-pike':(_once('tolpk',_tolowpike),1.7),'low-pike-hold':(low_pike,4.0),'to-reverse-plank':(_once('torpl',_toreverse),1.6),'reverse-plank-leans':(reverse_leans,RPL['P']),'to-low-plank':(to_pumps,.75),'push-up-pumps':(pumps,PUMP['P']),
       'shoulder-to-shoulder':(_tentaps('ten'),5*TAPS['ten']['T']),'shoulder-to-shoulder-weighted-vest':(_tentaps('ten-vest'),5*TAPS['ten-vest']['T']),
       'to-bench-barbell':(_once('tobp',_liesback),2.1),'bench-press-barbell':(bench_press,BPR['P']),'to-sit-dumbbells':(_once('tomp',_sitwith),1.7),'military-press-sitting-dumbbell':(overhead,MP['P']),
       'to-stand-barbell':(_once('tosqb',_underbar),1.15),'squats-barbell':(bar_squat,SQB['P']),'to-boat-weight':(_once('tobdb',_toboatweight),1.25),'boat-hold-dumbbell':(boat_weight,4.0)})
