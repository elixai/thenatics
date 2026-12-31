# ================================================================= hand walks, side hops, corner raises from the bar, crab walks, L-sit walks and the back squeeze
def _round(q,P):
    """a smooth curve through (time, value) that starts over every P seconds"""
    t=np.array([a for a,_ in q],float); return PchipInterpolator(np.r_[t-P,t,t+P],np.tile([float(b) for _,b in q],3))
_table=lambda names,rows,P:{n:_round([(r[0],r[i+1]) for r in rows],P) for i,n in enumerate(names)}
_soft=lambda u:(lambda v:v*v*(3-2*v))(float(np.clip(u,0,1)))
def _turnhand(a,b,u):
    """how a hand is held on its way from one pair (fingers, palm) to another"""
    def m(h): f=nz(np.array(h[0],float)); n=np.array(h[1],float); n=nz(n-f*(n@f)); return np.stack([f,n,np.cross(f,n)],1)
    M=slerp(m(a),m(b),u); return tuple(M[:,0]),tuple(M[:,1])
# ------- hand walks: bent over with straight legs he walks his hands out until he is nearly in a plank, and back
# near, far: where his wrists are; s: seconds for one step of a hand; out, back: when the first hand leaves
HWK=dict(P=7.0,near=-.030,far=-.910,y=.220,s=.45,out=.42,back=3.98)
def _handsteps():
    """when each hand moves, and between which of the six spots"""
    H=HWK; a=[('R',0,1),('L',0,2),('R',1,3),('L',2,4),('R',3,5),('L',4,5)]; b=[('R',5,4),('L',5,3),('R',4,2),('L',3,1),('R',2,0),('L',1,0)]
    return [(H['out']+i*H['s'],*q) for i,q in enumerate(a)]+[(H['back']+i*H['s'],*q) for i,q in enumerate(b)]
def _handwalking(t):
    H=HWK; at={'L':0.,'R':0.}; up={'L':0.,'R':0.}; mid=[(0,0.)]; pos={'L':0.,'R':0.}
    for t0,s,a,b in _handsteps():
        mid.append((t0,(pos['L']+pos['R'])/2)); pos[s]=b; u=(t-t0)/(H['s']-.04)
        if u>0: at[s]=a+(b-a)*_soft(u); up[s]=float(np.sin(np.pi*u)**1.5) if u<1 else 0.
    if 'hwk' not in _L: _L['hwk']=_round(sorted(mid+[(H['out']+6*H['s'],5.),(H['back']+6*H['s'],0.)]),H['P'])
    c=float(_L['hwk'](t))/5; x=lambda k:H['near']+(H['far']-H['near'])*k/5; wx={s:x(at[s]) for s in 'LR'}; m=lambda a,b:a+(b-a)*c
    Sx=x(c*5)+m(.005,.050); d=sum((abs(wx[s]-Sx)*(1-up[s]))**6 for s in 'LR')**(1/6); f=90-34*seg(c,.30,1.); legs=ball(f,90,0,AX,m(AY,.125),YAW*(1-.6*c),knee=(-1,m(.34,.12),0))
    p=dict(S=(Sx,WH+np.sqrt(.5190**2-d*d-.02**2)),y=.018*(up['L']-up['R']),head=m(-34,4),clav=(m(8,11),m(6,0)),rollc=0,rollp=0,pole=(1,m(.30,.22),.05),turn=14,**{k:v for k,v in FL.items() if k not in('yaw','knee')},**legs)
    for s in 'LR': p[s]=dict(wrist=(wx[s],H['y'],WH+.070*up[s]),flat=1-.30*up[s])
    def body(g): p.update(pelvis=m(-22,-13)+g,chest=m(-62,-20)+g); h=solve2({**p})[1]; return h
    lo,hi=-45.,40.; R=LEG*m(.985,.993); an=np.array(legs['ankle'],float)
    for _ in range(16):
        g=(lo+hi)/2; h=body(g); r=np.linalg.norm(h['upperleg01.L']-[an[0],-an[1],an[2]]); lo,hi=(g,hi) if r>R else (lo,g)
    body((lo+hi)/2); return p
def _bendover():
    """from standing he bends at the hips and puts his hands on the floor in front of his feet"""
    st=key(STAND0); T=key(_handwalking(0)); hang_=dict(rel=1,flat=0,palm=(-.15,-1,0),fist=.08)
    a=key({**both(st,wr=(-.075,.075,-.500),pole=(1,.35,0),**{k:v for k,v in hang_.items()}),'hip':np.array([AX+.085,.948]),'pelvis':52.,'chest':34.,'head':34.,'clav':(4,0)})
    b=key({**both(st,wr=(-.045,.050,-.505),pole=(1,.35,0),**hang_),'hip':np.array([AX+.070,.940]),'pelvis':8.,'chest':-28.,'head':-14.,'clav':(7,3)}); b=both(b,flat=.45,turn=14)
    return Keys([0,.06,.50,.88,1.14,1.2],[st,st,a,b,T,T])
# ------- side hops: he lands wide, sits into it and touches the floor beside his outer foot, then hops over to the other side
# seconds from the top of a hop: a the inner foot is down, b the outer one, c-d his hand is on the floor, e the outer foot leaves, f he is off the floor
SHP=dict(P=1.26,a=.09,b=.28,c=.55,d=.68,e=.92,f=1.17,inner=.160,outer=1.000)
def _sidehops():
    H=SHP; P,a,b,c,d,e,f,I,O=(H[k] for k in('P','a','b','c','d','e','f','inner','outer')); g=9.81; T=2*P; z0=.962; v=g*a
    Zt=[(0,z0+g/2*a*a,0),(a,z0,-v),(b,.765,-1.0),(.42,.652,-.55),(c,.588,-.10),(d,.592,.12),(.81,.690,.95),(e,.795,.95),(1.06,.918,.70),(f,z0,v)]
    t,z,w=(np.array(x,float) for x in zip(*Zt)); Z=CubicHermiteSpline(np.r_[t-P,t,t+P],np.tile(z,3),np.tile(w,3))
    Y=[(0,0),(a,.125),(b,.410),(.42,.530),(c,.575),(d,.575),(.81,.505),(e,.405),(1.06,.215),(f,.115)]
    B=dict(pelvis=[(0,88),(a,87),(b,66),(.42,50),(c,44),(d,44),(.81,56),(e,70),(1.06,84)],chest=[(0,88),(a,86),(b,56),(.42,26),(c,10),(d,10),(.81,33),(e,58),(1.06,80)],head=[(0,82),(a,80),(b,62),(.42,46),(c,36),(d,36),(.81,52),(e,68),(1.06,80)],
           lean=[(0,0),(a,-1),(b,-3),(c,-14),(d,-14),(e,-4),(1.06,3),(f,1)],turn=[(0,0),(a,0),(b,15),(.42,27),(c,32),(d,32),(.81,25),(e,14),(1.06,0)],out=[(0,0),(.06,0),(b,.46),(.42,.86),(c,1),(d,1),(.81,.74),(e,.47),(1.14,0)])
    # his right foot: the outer one now, the inner one after the next hop. time, aside, height, foot, toes, yaw
    F=[(0,.080,.045,66,74,14),(a,.300,.070,74,80,18),(.19,.720,.060,88,88,24),(b-.01,O,.004,96,96,25),(b+.06,O,0,90,90,25),(e-.12,O,0,90,90,25),(e,O,0,72,88,25),(e+.06,.900,.030,66,78,22),(1.07,.560,.055,70,76,16),(f,.270,.055,68,74,13),
       (P,.080,.045,66,74,12),(P+a,-I,0,64,86,14),(P+a+.07,-I,0,86,90,16),(P+b,-I,0,90,90,18),(P+e,-I,0,90,90,18),(P+1.05,-I,0,85,90,17),(P+f,-I,0,60,86,15),(P+f+.045,-.060,.030,62,74,14)]
    return dict(Z=Z,Y=_round(Y+[(P+t,-y) for t,y in Y],T),B={n:_round(q,P) for n,q in B.items()},F=_table(('y','h','ft','to','yaw'),F,T))
def _hoplunge(u):
    """toward his right: u seconds after the top of the hop"""
    if 'shp' not in _L: _L['shp']=_sidehops()
    S=_L['shp']; H=SHP; z=float(S['Z'](u)); B={n:float(g(u)) for n,g in S['B'].items()}; deep=float(np.clip((.965-z)/.365,0,1)); y=float(S['Y'](u))
    p=dict(hip=(AX+.006+.215*deep**1.15,z),y=y,pelvis=B['pelvis'],chest=B['chest'],head=B['head'],rollc=B['lean'],rollp=B['lean']*.4,yawc=-B['turn'],yawh=-B['turn']*1.3,yawp=-B['turn']*.35,clav=(3,0),palm=(0,-1,0),turn=14,flat=0,rel=0,wrist=(AX,.3,.9),pole=(1,.4,-.2),ankle=(0,0,0),foot=90,toe=90,yaw=0,knee=KN)
    for s,t,sd in(('R',u,1),('L',u+H['P'],-1)):
        q={n:float(g(t%(2*H['P']))) for n,g in S['F'].items()}; h=max(q['h'],0); k=ball(q['ft'],q['to'],h+1e-9,AX,q['y'],q['yaw']); an=np.array(k['ankle'],float); an[2]-=mo.SINK*max(0,1-h/.008); p[s]=dict(k,ankle=an,knee=(-1,np.tan(np.radians(q['yaw']+5)),-.04))
    g=B['out']; up=key(ARMS['vest']({**p,'L':dict(p['L']),'R':dict(p['R'])},0))
    if g<=0: return up
    # the outer hand goes to the floor beside his foot, the other fist stays in front of his belly
    H2=solve2(p)[1]; m=(H2['upperarm01.L']+H2['upperarm01.R'])/2; o=lambda v:rx(ZAX,p['yawc'])@turned(v,float(p['chest']),float(p['rollc'])); e=_soft(g)
    fl=dict(wrist=(AX-.120,H['outer']+.150,.1690),hand=((-.22,.16,-.95),(.25,-1.,-.12)),elbow=(.110,.120,-.225),fist=.10,clav=(7,6)); be=m+o((-.215,.045,-.215))
    be=dict(wrist=_world(be,'L'),hand=(_world(o((-.35,.88,-.20)),'L'),_world(o((.92,.35,.05)),'L')),elbow=(.120,.170,-.170),fist=.62,clav=(5,0))
    U=solve2(up)[1]
    for s,b in(('R',fl),('L',be)):          # around his shoulder, so the arm is never longer than it is
        q=dict(up[s]); hf,hn=_turnhand((q['hf'],q['hn']),b['hand'],_soft(g*1.15)); sh=np.array(_world(U['upperarm01.'+s],s)); arc=np.sin(np.pi*e); d0=np.array(q['wrist'],float)-sh; d1=np.array(b['wrist'],float)-sh; n0,n1=np.linalg.norm(d0),np.linalg.norm(d1)
        d=nz(d0/n0*(1-e)+d1/n1*e+(np.array([-.10,.16,0]) if s=='R' else np.array([-.05,.04,0]))*arc)*(n0+(min(n1,.5235)-n0)*e**1.3); e0=np.array(_world(U['lowerarm01.'+s],s))-sh; el=e0+(np.array(b['elbow'])-e0)*e+np.array([.03,.10,0])*arc
        q.update(wrist=sh+d,hf=hf,hn=hn,hx=1.,fist=q['fist']+(b['fist']-q['fist'])*e,grip=0.,pole=el-.5*d,clav=np.array(q['clav'],float)*(1-e)+np.array(b['clav'],float)*e,rel=0.); up[s]=q
    return up
def side_hops(t): P=SHP['P']; i=int(t/P)%2; q=_hoplunge(t-int(t/P)*P); return _mirrored(q) if i else q
def _mirrored(q):
    """as flip(), with the turn of his chest and head"""
    q=flip(q)
    for k in('twc','twh','twp','yawc','yawh','yawp'): q[k]=-q.get(k,0)
    return q
# ------- hanging from the bar: both knees up and over to one side, his hips turned under him
# tw, tilt, hips: how far his hips turn, roll up and tip over; th, kn: his thighs and knees, counted from his hips; roll: his body gives way to the other side
CNR=dict(plain=dict(P=1.50,k=(.03,.59,.67,1.25)),vest=dict(P=1.37,k=(.02,.53,.65,1.17)),tw=48.,tilt=43.,hips=38.,th=113.,kn=124.,roll=6.)
def _corner(c,side):
    """c: 0 hanging, 1 with his knees at the corner; side: 1 his right, -1 his left. The knees lead, the hips tip over after them"""
    K=CNR; w_=c**2.2; p=_dead(.40*c); th0,kn0=KR['rest']; x,z=p['S']; p.update(chest=p['chest']+2*c,pelvis=p['pelvis']+K['tilt']*c,head=p['head']-16*c,rollc=K['roll']*side*c,rollp=-K['hips']*side*w_,twp=-K['tw']*side*w_,twc=-9.*side*c,twh=-6.*side*c)
    H=solve2(p)[1]; w={s:H['wrist.'+s] for s in 'LR'}; hi=min(w[s][2]-np.sqrt((.5251*.9975)**2-(w[s][0]-H['upperarm01.'+s][0])**2-(w[s][1]-H['upperarm01.'+s][1])**2)-H['upperarm01.'+s][2] for s in 'LR'); p['S']=(x+.015*c,p['S'][1]+hi)
    H=solve2(p)[1]; M=rx([1,0,0],p['rollp'])@rx(YAX,p['pelvis'])@rx([-1,0,0],p['twp'])@rx(YAX,-90); M0=rx(YAX,-(p['pelvis']-K['tilt']*c-90)*(1-c)); M=M@M0          # hanging loose, his legs hang straight down whatever his hips do
    ph,kp=th0+(K['th']-th0)*c**.85,kn0+(K['kn']-kn0)*c; dr=lambda a:np.array([-np.sin(np.radians(a)),0,-np.cos(np.radians(a))])
    for s,sd in(('L',-1),('R',1)):
        h=H['upperleg01.'+s]; th=ph-(5 if sd==side else -5)*c; t_=M@dr(th); k=h+.4223*t_; an=k+.4464*(M@dr(th-kp)); lat=M@np.array([0,sd,0]); an=an+lat*(-.011*(1-c)-.020*c)
        F=M@rx(YAX,90+th-kp-7.6-22*c); y,f,tw=Ro.from_matrix(F).as_euler('ZYX',degrees=True)
        p[s]={**p.get(s,{}),'ankle':_world(an,s),'knee':_world(t_+.10*lat*(1-c),s),'foot':f,'toe':f+10*(1-c)+4*c,'yaw':y*sd*-1,'twf':-tw}
    return p
def _corners(kind,order):
    def f(t):
        P=CNR[kind]['P']; k=CNR[kind]['k']; i=int(t/P)%len(order); u=t-int(t/P)*P; return _corner(float(seg(u,k[0],k[1])-seg(u,k[2],k[3])),1 if order[i]=='R' else -1)
    return f
# ------- crab walks: sideways in a low squat, two steps to one side and two back
# T: seconds for one step; k: the leading foot leaves, lands, he is low, the other one leaves, lands; near, wide: how far each foot is from the middle; low: his hips with his feet close, wide, and on the way
CRB=dict(
    plain=dict(T=1.70,k=(.08,.46,.74,1.02,1.42),near=(.160,18),wide=(.475,33),low=(.650,.545,.680),lean=(38,27,9)),
    vest=dict(T=1.90,k=(.18,.54,.84,1.12,1.52),near=(.150,18),wide=(.475,33),low=(.600,.530,.670),lean=(38,29,9)),
    goblet=dict(T=1.80,k=(.22,.58,.96,1.24,1.60),near=(.190,20),wide=(.430,30),low=(.575,.530,.735),lean=(36,21,6)))
WAY=(-1,1,1,-1)
def _crabbing(kind):
    K=CRB[kind]; T=K['T']; a,b,c,d,e=K['k']; (N,Ny),(W,Wy)=K['near'],K['wide']; D=W-N; cen=0.; Y=[];Z=[];F={'L':[],'R':[]}; n0,w0,m0=K['low']
    for i,g in enumerate(WAY):
        t=i*T; lead,trail=('R','L') if g>0 else ('L','R'); sg={'R':1,'L':-1}; y=lambda s,q:sg[s]*q; at=lambda s,off:cen*sg[s]+off          # y counted outward
        Y+=[(t+a,cen-g*.050),(t+(a+b)/2,cen+g*.055),(t+b,cen+g*D*.62),(t+c,cen+g*D),(t+(c+d)/2,cen+g*D*1.03),(t+d,cen+g*(D*1.42)),(t+(d+e)/2,cen+g*(D*1.78)),(t+e,cen+g*D*2)]
        Z+=[(t,n0),(t+a,n0+.012),(t+(a+b)/2,m0),(t+b,(m0+w0)/2),(t+c,w0),(t+(c+d)/2,w0+.004),(t+d,(m0+w0)/2),(t+(d+e)/2,m0),(t+e,n0+.012)]
        far=cen+g*D*2; l0,l1=at(lead,N),far*sg[lead]+N; r0,r1=at(trail,N),far*sg[trail]+N; swing=lambda s,t0,t1,q0,q1,y0,y1:[(t0,q0,0,90,90,y0),(t0+.05,q0+(q1-q0)*.02,.004,83,88,y0),(t0+(t1-t0)*.34,q0+(q1-q0)*.32,.045,88,90,(y0+y1)/2),(t0+(t1-t0)*.68,q0+(q1-q0)*.80,.040,96,97,y1),(t1-.015,q1,.004,95,95,y1),(t1+.05,q1,0,90,90,y1)]
        F[lead]+=swing(lead,t+a,t+b,l0,l1,Ny,Wy)+[(t+d,l1,0,90,90,Wy),(t+e,l1,0,90,90,Ny+3)]; F[trail]+=[(t+a,r0,0,90,90,Ny),(t+b,r0,0,90,90,Wy-4),(t+c,r0,0,90,90,Wy)]+swing(trail,t+d,t+e,r0,r1,Wy,Ny); cen=far
    P=len(WAY)*T; col=lambda s:_table(('y','h','ft','to','yaw'),sorted({round(r[0]%P,5):r for r in [(q[0]%P,*q[1:]) for q in F[s]]}.values()),P)
    return dict(P=P,Y=_round(Y,P),Z=_round(Z,P),F={s:col(s) for s in 'LR'},K=K)
def _crab(kind):
    def f(t):
        k='crb-'+kind
        if k not in _L: _L[k]=_crabbing(kind)
        S=_L[k]; t=t%S['P']; z=float(S['Z'](t)); d=(.9655-z)/.51; lp,lc,lh=S['K']['lean']; y=float(S['Y'](t)); g=(float(S['Y']((t+.03)%S['P']))-float(S['Y']((t-.03)%S['P'])))/.06
        p=dict(hip=(AX+.006+.196*np.sin(d*np.pi/2)**1.2,z),y=y,pelvis=90-lp*d/.82,chest=90-lc*d/.82,head=88.5-lh*d/.82,rollc=-2.2*g,rollp=0,clav=(2,-1),palm=(0,-1,0),turn=14,flat=0,rel=0,wrist=(AX,.3,.9),pole=(1,.35,0),ankle=(0,0,0),foot=90,toe=90,yaw=0,knee=KN)
        for s in 'LR': q={n:float(c(t)) for n,c in S['F'][s].items()}; h=max(q['h'],0); b=ball(q['ft'],q['to'],h+1e-9,AX,q['y'],q['yaw']); an=np.array(b['ankle'],float); an[2]-=mo.SINK*max(0,1-h/.008); p[s]=dict(b,ankle=an,knee=(-1,np.tan(np.radians(q['yaw']+6)),-.04))
        return _upright(p) if kind=='goblet' else _arms_up(p,0)
    return f
def _sitlow(kind):
    """from standing, hands ready, down into the squat he walks in"""
    a={'plain':lambda:_arms_up(key(STAND0),0),'goblet':lambda:{k:v for k,v in _upright(both(STAND0)).items() if k!='_db'}}[kind]; b=_crab(kind)(0); b={k:v for k,v in b.items() if k!='_db'}; hands=(lambda p:_upright(p)) if kind=='goblet' else (lambda p:_arms_up(p,0))
    A,B=key(a()),key(b); K=Keys([0,.05,.72,.80],[A,A,B,B])
    return lambda t:hands(K(t))
# ------- L-sit walks: on his seat he plants his hands beside his thighs, presses himself up, swings through and sits down further forward. The picture moves along with him
# rows: seconds from the push-off, his hip joints behind his wrists, how high he is lifted, pelvis, chest, head, thighs, knees, shoulder blades
LWK=dict(
    long=dict(P=2.0,go=.320,turn=.12,off=.90,on=1.36,rows=((0,.130,-.004,98,83,85,17,8,-13),(.13,.070,.026,101,83,86,24,7,-15),(.28,-.040,.048,109,85,88,38,6,-16),(.43,-.125,.046,117,89,92,47,5,-15),(.58,-.178,.010,121,94,95,46,6,-9),(.66,-.190,0,121,97,96,42,7,-5),(.90,-.190,-.003,117,100,96,33,8,1),(1.12,-.190,-.006,113,98,95,27,9,-1),(1.36,-.190,-.010,108,93,91,21,9,-6),(1.62,-.190,-.012,102,89,87,17,9,-8),(1.84,-.190,-.013,98,85,85,15.5,9,-11))),
    tuck=dict(P=1.92,go=.290,turn=.10,off=.86,on=1.30,rows=((0,.120,.004,100,85,84,62,91,-13),(.13,.065,.034,103,85,84,65,86,-15),(.28,-.035,.070,110,87,86,70,78,-16),(.42,-.110,.064,115,90,88,73,70,-15),(.56,-.158,.016,117,94,90,71,76,-9),(.64,-.170,0,117,97,91,68,84,-5),(.86,-.170,0,114,100,91,62,91,2),(1.08,-.170,0,111,98,90,60,93,2),(1.30,-.170,0,108,93,88,59,94,-3),(1.56,-.170,0,103,90,86,59,94,-5),(1.78,-.170,0,100,86,84,60,93,-10))))
def _lwalking(kind):
    W=LWK[kind]; P,go=W['P'],W['go']; r=W['rows']; q=[(t,x+(0 if t<=W['off'] else 0),*o) for t,x,*o in r]
    hip=PchipInterpolator(np.array([a[0]+k*P for k in(-1,0,1) for a in q]),np.array([a[1]-k*go for k in(-1,0,1) for a in q]))          # over the floor, forward is minus
    return dict(W=W,hip=hip,B=_table(('lift','pelvis','chest','head','th','kn','up'),[(a[0],*a[2:]) for a in q],P))
def _lwalk(kind,t):
    k='lwk-'+kind
    if k not in _L: _L[k]=_lwalking(kind)
    S=_L[k]; W=S['W']; P,go=W['P'],W['go']; u=(t+W['turn'])%P; B={n:float(g(u)) for n,g in S['B'].items()}; v=go/P*(u-W['turn']); on=u<=W['off'] or u>=W['on']; e=0. if u<=W['off'] else 1. if u>=W['on'] else _soft((u-W['off'])/(W['on']-W['off'])); air=np.sin(np.pi*np.clip((u-W['off'])/(W['on']-W['off']),0,1))
    hx=LS['x']+v; x=hx+float(S['hip'](u)); y=.066 if kind=='long' else .085; z=float(_sz(B['th']))+B['lift']
    p=dict(hip=(x,z),y=0,pelvis=B['pelvis'],chest=B['chest'],head=B['head'],clav=(4+9*np.exp(-((u-W['on']-.06)/.24)**2),B['up']),rollc=0,rollp=0,pole=(1,.38+.30*air,-.05*air),palm=(0,-1,0),turn=8,flat=1-.25*air,rel=0,wrist=(hx-go*e,LS['y']+.075*air,WH+.060*air),**_leg(B['th'],B['kn'],y,(x,z+.002),18 if kind=='long' else 14)); p['yaw']=3
    return p
lsit_walk=lambda t:_lwalk('long',t); tuck_walk=lambda t:_lwalk('tuck',t)
def _totuckwalk():
    """from sitting his feet come off the floor and his hands forward beside his hips"""
    st=key(_sitting()); T=key(_lwalk('tuck',0)); a=key(_seat(92,102,87,(0,3),_shins(60,92,14,.092),dict(wrist=(.800,.335,.150),flat=.75,palm=(0,-1,0),turn=8,rel=0,pole=(1,.6,-.1)),_sz(60))); b=key({**_lwalk('tuck',1.36)}); b=lerp(b,T,.7); b['hip']=np.array([float(T['hip'][0]),float(_sz(62))+.002])
    for s in 'LR': b[s]['wrist']=np.array(T[s]['wrist'],float); b[s]['flat']=1.
    return Keys([0,.06,.42,.80,1.04,1.1],[st,st,a,b,T,T])
# ------- back squeeze: face down, chest up, he pulls his elbows to his ribs and reaches out again; his hands never touch the floor
BSQ=dict(P=2.70,k=(.20,.78,1.46,2.26),x=.415,z=(.150,.150),pelvis=(3.,5.),chest=(13.,27.),head=(20.,37.),toe=72.)
def _prone(d,b=0):
    """d: 0 arms long in front of him, 1 elbows at his ribs"""
    K=BSQ; m=lambda a:a[0]+(a[1]-a[0])*d; p=dict(hip=(K['x'],m(K['z'])),y=0,pelvis=m(K['pelvis']),chest=m(K['chest'])+.5*b,head=m(K['head']),rollc=0,rollp=0,clav=(8-20*d,16-24*d),palm=(0,-1,0),turn=6,flat=0,rel=1,wrist=(0,0,0),hx=1,fist=.03,grip=0,hf=(-1,.03,-.04-.06*d),hn=(0,0,-1),knee=(0,0,-1),yaw=0)
    p['ankle']=planted(XP,K['toe'],wide=.085); w=(-.512+.375*d,.010+.118*d+.05*np.sin(np.pi*d),-.028-.150*d); p['wr']=w; p['pole']=(.25+.75*d,1.-.35*d,-.10+.25*d); return p
def back_squeeze(t): k=BSQ['k']; return _prone(float(seg(t,k[0],k[1])-seg(t,k[2],k[3])),float(np.sin(2*np.pi*t/BSQ['P'])))
def _toprone():
    """from the high plank he lets himself down to the floor and reaches out in front of him"""
    a=key(pushup(0)); lo=pushup(1.42); lo['S']=(lo['S'][0],lo['S'][1]+.030); lo=key(lo); T=key(_prone(0)); g=key(_prone(1)); g=both(g,wrist=(-.045,.300,WH),flat=1.,rel=0.,hx=0.,pole=(1,.75,.35)); g['chest']=13.; g['head']=18.; c=key(_prone(.45))
    return Keys([0,.06,.72,.98,1.26,1.62,1.7],[a,a,lo,g,c,T,T])
MOVES.update({'to-fold':(_once('tofold',_bendover),1.2),'hand-walks':(_handwalking,HWK['P']),'side-hops':(side_hops,2*SHP['P']),'hanging-corner-raises':(_corners('plain','LR'),2*CNR['plain']['P']),'hanging-corner-raises-weighted-vest':(_corners('vest','LLLRRR'),6*CNR['vest']['P']),
       'to-crab':(_once('tocrab',lambda:_sitlow('plain')),.8),'to-crab-goblet':(_once('tocrabg',lambda:_sitlow('goblet')),.8),'crab-walks':(_crab('plain'),4*CRB['plain']['T']),'crab-walks-weighted-vest':(_crab('vest'),4*CRB['vest']['T']),'crab-walks-dumbbell':(_crab('goblet'),4*CRB['goblet']['T']),
       'l-sit-walks':(lsit_walk,LWK['long']['P']),'to-tuck-sit':(_once('totucksit',_totuckwalk),1.1),'tucked-l-sit-walks':(tuck_walk,LWK['tuck']['P']),'to-prone':(_once('toprone',_toprone),1.7),'back-squeeze':(back_squeeze,BSQ['P'])})
