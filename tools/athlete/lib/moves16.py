# ================================================================= a lunge, push-ups from the bench, long legs from the bar, a slow way down from it, and long jumps
# ------- one step forward into a lunge and back: the second half of the squat and lunge, without the dumbbells
LU=dict(a=1.42,b=3.97,P=2.20)
def lunge(t):
    if 'steps' not in _L: _L['steps']=_stepping()
    V=_L['steps']; u=LU['a']+(t%LU['P'])/LU['P']*(LU['b']-LU['a']); v={k:float(g(u)) for k,g in V.items()}; w=float(np.clip((.96-v['hz'])/.10,0,1)); st=max(0,1-(u-LU['a'])/.30)          # w: 0 when he stands; st: from the squat before it he comes a little less upright
    p=dict(hip=(AX+v['hx'],v['hz']),y=v['hy'],pelvis=v['pelvis'],chest=v['chest']+3*w+st,head=v['head']+2*w+.5*st,rollc=0,rollp=0,flat=0,rel=0,turn=14,palm=(0,-1,0),clav=(2,-1),wrist=(AX,.3,.9),pole=(1,.35,0),ankle=(0,0,0),foot=90,toe=90,yaw=0,knee=KN)
    p['L']=dict(ball(v['ft'],max(90,v['ft']),max(v['h'],0),AX+v['x'],v['y'],v['yaw'],knee=(-1,np.tan(np.radians(v['yaw']+4)),0))); p['R']=dict(ball(v['bf'],90,0,AX,AY,YAW,knee=(-1,np.tan(np.radians(YAW+4))*(1-.75*(90-v['bf'])/64),-.05*(90-v['bf'])/64)))
    c=float(np.clip((.945-v['hz'])/(.945-.600),0,1)); return _swung(p,c*c*(3-2*c),.10)
# ------- push-ups with his toes on the bench
decline=lambda t:_press('bench',seg(t,.12,.98)-seg(t,1.10,1.88),OPEN)
to_decline=_once('decline',lambda:_climbup(_press('bench',0,OPEN),DB_['x'],DB_['h'],DB_['toe'],[((.400,.640),-8,-18,2),((.440,.640),-8,-14,4),((.430,.610),-6,-6,8)]))
# ------- hanging from the bar, straight legs come up in front of him
KL=dict(P=2.45,k=(.08,.90,1.04,2.22),th=101,kn=7,long=30)
def leg_raise_bar(t): k=KL['k']; return _kneesup(seg(t,k[0],k[1])-seg(t,k[2],k[3]),KL)
# ------- he jumps up to the bar and takes his time on the way down
def _jumpnegative():
    st,dp,sw,to,gr,_,_,rl,ld,ab=_jposes(); hg,en,md,tp=_pullposes()
    return Keys([0,.10,.42,.59,.73,.90,1.32,1.46,2.18,2.88,3.36,3.42,3.55,3.64,3.82,4.22],[st,st,dp,sw,to,gr,tp,tp,md,en,hg,hg,rl,ld,ab,st],4.30)
jump_negative=_once('jnp',_jumpnegative)
# ------- a long jump forward, then four small steps back
BJ=dict(D=3.50,F=-1.25,off=.78,land=1.20)
def _broad():
    F,off,land,D=BJ['F'],BJ['off'],BJ['land'],BJ['D']; T=land-off; per=lambda q:PchipInterpolator(np.r_[np.array([x for x,_ in q])-D,[x for x,_ in q],np.array([x for x,_ in q])+D],np.tile([y for _,y in q],3)); x0=.006; H=.9655; z0,z1=.925,.755; vz=(z1-z0)/T+9.81*T/2; xa,xb=-.300,F+.260; vx=(xb-xa)/T
    herm=lambda q:CubicHermiteSpline(*[np.array(c,float) for c in zip(*q)])
    X=herm([(0,x0,0),(.10,x0,0),(.46,.165,0),(off,xa,vx),(land,xb,vx),(1.46,F+.185,-.10),(1.92,F+x0,0),(2.02,F+x0,0),(2.34,F+.235,1.05),(2.64,F+.650,1.20),(2.94,F+1.030,1.0),(3.26,x0,0),(D,x0,0)])
    Z=herm([(0,H,0),(.10,H,0),(.46,.660,0),(off,z0,vz),(land,z1,vz-9.81*T),(1.46,.545,0),(1.92,H-.002,0),(2.02,H-.002,0),(2.34,.930,0),(2.50,.944,0),(2.64,.930,0),(2.80,.944,0),(2.94,.934,0),(3.26,H,0),(D,H,0)])
    B=dict(pelvis=per([(0,90),(.10,90),(.46,44),(off,74),(1.0,70),(land,56),(1.46,46),(1.92,89),(2.1,86),(3.0,86),(3.26,90)]),chest=per([(0,90),(.10,90),(.46,46),(off,70),(1.0,62),(land,52),(1.46,50),(1.92,88),(2.1,85),(3.0,85),(3.26,90)]),head=per([(0,88.5),(.10,88.5),(.46,74),(off,92),(1.0,82),(land,74),(1.46,76),(1.92,88),(3.26,88.5)]))
    # each foot: time, forward from where he stands, height, foot, toes
    up=[(0,0,0,90,90),(.10,0,0,90,90),(.46,0,0,88,90),(.62,0,0,74,90),(off,0,0,44,82),(off+.045,-.030,.045,42,60),(off+.20,-.560,.300,58,66),(land-.05,F+.010,.050,102,102),(land,F,0,101,101),(land+.055,F,0,90,90),(1.92,F,0,90,90)]
    L=up+[(2.02,F,0,90,90),(2.18,F+.200,.045,84,86),(2.33,F+.440,.004,74,86),(2.36,F+.440,0,76,90),(2.46,F+.440,0,90,90),(2.60,F+.440,0,90,90),(2.78,F+.900,.045,84,86),(2.93,0,.004,76,86),(2.96,0,0,78,90),(3.08,0,0,90,90)]
    R=up+[(2.20,F,0,90,90),(2.32,F,0,88,90),(2.48,F+.460,.045,84,86),(2.63,F+.880,.004,74,86),(2.66,F+.880,0,76,90),(2.76,F+.880,0,90,90),(2.92,F+.880,0,90,90),(3.05,F+1.10,.040,85,87),(3.18,0,.004,80,88),(3.21,0,0,82,90),(3.32,0,0,90,90)]
    legs={s:{n:per([(q[0],q[i+1]) for q in V]) for i,n in enumerate(('x','h','ft','to'))} for s,V in(('L',L),('R',R))}
    w=STAND0['L']['wr']; A=[(0,*w,.04),(.10,*w,.04),(.24,.200,.130,-.440,.2),(.40,.400,.120,-.290,.2),(.565,.040,.115,-.500,.2),(.69,-.400,.070,-.260,.16),(.83,-.450,.050,.170,.12),(1.02,-.480,.060,.020,.12),(land,-.470,.050,-.120,.15),(1.46,-.400,.040,-.260,.2),(1.92,w[0]-.03,w[1],w[2]+.004,.08),(2.5,w[0]-.06,w[1],w[2]+.012,.08),(3.26,*w,.04)]
    arms=[per([(q[0],q[i+1]) for q in A]) for i in range(4)]; return dict(X=X,Z=Z,B=B,legs=legs,arms=arms)
def broad_jump(t):
    if 'broad' not in _L: _L['broad']=_broad()
    S=_L['broad']; t=t%BJ['D']; wx,wy,wz,fi=(float(a(t)) for a in S['arms']); f=float(np.clip(-wx/.4,0,1)); p=dict(hip=(AX+float(S['X'](t)),float(S['Z'](t))),y=0,clav=(2+5*f,-1+4*f),rollc=0,rollp=0,palm=(-.35+.35*f,-1,0),turn=14,flat=0,rel=1,wr=(wx,wy,wz),wrist=(0,0,0),pole=(1,.35+.2*f,-.6*f),fist=fi,ankle=(0,0,0),foot=90,toe=90,yaw=0,knee=KN,**{n:float(g(t)) for n,g in S['B'].items()})
    for s in 'LR':
        x,h,ft,to=(float(S['legs'][s][n](t)) for n in('x','h','ft','to')); h=max(h,0); q=ball(ft,max(to,ft) if ft>90 else to,h+1e-9,AX+x); a=np.array(q['ankle'],float); a[2]-=mo.SINK*max(0,1-h/.008); p[s]=dict(q,ankle=a)
    return p
MOVES.update({'lunges':(lunge,LU['P']),'decline-push-up':(decline,2.0),'to-decline-plank':(to_decline,2.7),'hanging-leg-raises':(leg_raise_bar,KL['P']),'jump-negative-pull-ups':(jump_negative,4.30),'broad-jumps':(broad_jump,BJ['D'])})
