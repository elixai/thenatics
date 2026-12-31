# ================================================================= from standard form: hips side to side on his forearms, dips and skull crushers on the low bar, pull-ups along the bar, flys on the bench, squats on a band
# ------- the forearm plank, his hips rolling over to one side and the other until they are just off the floor
SWAY=dict(P=2.0,roll=45.,yaw=5.0,drop=14.6,knee=.60)
def _swayed(w):
    """w=-1 his left hip down, w=1 his right one, 0 the plank"""
    G=SWAY; p=low(.205,.075); a=abs(w)**1.6; p['rollp']=G['roll']*w; p['yawp']=G['yaw']*w; p['pelvis']+=G['drop']*a; p['chest']+=G['drop']*.45*a; p['head']+=2*a; p['knee']=(0,0,-1)
    for s,sd in(('L',-1),('R',1)): p[s]={**p.get(s,{}),'knee':(0,-sd*G['knee']*w,-1)}
    return p
def side_to_side(t):
    P=SWAY['P']; u=(t/P)%1; s=np.sin(2*np.pi*u); return _swayed(np.sign(s)*abs(s)**.85)
# ------- on straight arms on top of the low bar, his chest down to it and up again; his knees come forward under it as he goes down
BDP=dict(y=.265,P=2.1,k=(.14,1.02,1.12,1.86))
#           shoulders from the bar: back, up; pelvis, chest, head; collarbones; elbows; how the hand lies on the bar; thigh ahead of straight down, knee, sole
BDK=((-.034,None,68,72,86,(3,-12),(1,.22,0),-52,-7,8,52),(-.058,.440,62,64,80,(2,-8),(1,.24,.10),-40,6,30,58),(.002,.250,56,52,70,(-3,-2),(1,.20,.35),-22,28,66,70))
def _barsup(i):
    dx,dz,pe,ch,hd,cl,po,e,th,kn,ft=BDK[i]; g=_grip(BDP['y'],e); w=g['wrist']; dz=w[2]+np.sqrt(.5236**2-(w[1]-.207)**2-(LB[0]+dx-w[0])**2)-LB[1] if dz is None else dz
    p=dict(S=(LB[0]+dx,LB[1]+dz),pelvis=pe,chest=ch,head=hd,clav=cl,pole=po,palm=(0,-1,0),turn=14,flat=0,rel=0,yaw=5,foot=ft,toe=ft+8,knee=(-1,.08,0),ankle=(.3,.1,.3),**g); H=solve2(p)[1]; h=(H['upperleg01.L']+H['upperleg01.R'])/2; A,B=np.radians(th),np.radians(th-kn)
    p['ankle']=(h[0]-np.sin(A)*.4223-np.sin(B)*.4464,.098,h[2]-np.cos(A)*.4223-np.cos(B)*.4464); return p
def _bardips():
    a,b,c=[_barsup(i) for i in range(3)]; k=BDP['k']; m=lambda i,j,u:k[i]+(k[j]-k[i])*u; return Keys([0,k[0],m(0,1,.52),k[1],k[2],m(2,3,.48),k[3]],[a,a,b,c,c,b,a],BDP['P'])
def bar_dips(t):
    if 'bdp' not in _L: _L['bdp']=_bardips()
    return _L['bdp'](t)
def _ontobar():
    """his hands go onto the bar, he bends his knees, jumps and presses himself up"""
    st=STAND0; a=_barsup(0); F=ball(90,90); no=dict(flat=0,palm=(0,-1,0),turn=14,rel=0); g=_grip(BDP['y'],-8); g2=_grip(BDP['y'],-30); y=BDP['y']
    r1=dict(hip=(AX+.010,.958),pelvis=87,chest=84,head=80,clav=(3,2),wrist=(.080,y+.010,1.115),pole=(1,.40,-.3),hx=.6,hf=(-.95,0,.2),hn=(-.2,0,-.95),fist=.1,**no,**F)
    gr=dict(hip=(AX-.010,.950),pelvis=80,chest=74,head=78,clav=(6,1),pole=(1,.42,-.3),**{k:v for k,v in no.items() if k not in('flat','rel')},flat=0,rel=0,**g,**F)
    dn=dict(hip=(AX+.020,.830),pelvis=68,chest=66,head=78,clav=(8,4),pole=(1,.45,-.3),palm=(0,-1,0),turn=14,flat=0,rel=0,**g,**F)
    of=dict(hip=(AX-.075,1.010),pelvis=78,chest=70,head=80,clav=(2,2),pole=(1,.34,.1),palm=(0,-1,0),turn=14,flat=0,rel=0,**g2,**ball(56,86,.004,AX,AY-.02,12))
    up=_barsup(1); up['ankle']=(up['ankle'][0]+.13,.105,up['ankle'][2]-.02); return Keys([0,.08,.44,.68,.96,1.20,1.48,1.90,2.1],[st,st,r1,gr,dn,of,up,a,a])
# ------- hands on the low bar, his body one line that tips over his toes: his forehead goes to the bar, elbows ahead
BSC=dict(y=.165,P=2.4,k=(.12,1.06,1.20,2.02),top=(.440,1.215),low=(.140,1.010),foot=43.)
def _crusher(d):
    """d=0 arms long, d=1 forehead at the bar"""
    G=BSC
    if 'bsc' not in _L:          # his toes stay on one spot: as far back as his straight body reaches in both positions
        S0=np.array(G['top']); z=.160; c0=np.arcsin((S0[1]-z)/REACH); A=np.array([S0[0]+REACH*np.cos(c0),z]); p=_leanon(S0,np.degrees(c0),0); H=solve2({**p,'ankle':(A[0],.095,z)})[1]; h=H['upperleg01.L']; f=G['foot']; za=-shoe(f,80,'L')[1]-mo.SINK; X=h[0]+np.sqrt((.8683*.9992)**2-(za-h[2])**2-(.095+h[1])**2)+tip(f,80,'L')
        _L['bsc']=(A,c0,np.arcsin((G['low'][1]-z)/REACH),X)
    A,c0,c1,X=_L['bsc']; c=c0+(c1-c0)*d; p=_leanon(A+REACH*np.array([-np.cos(c),np.sin(c)]),np.degrees(c),d); p['ankle']=planted(dict(L=X,R=X),80-5*d); return p
def _leanon(S,c,d):
    m=lambda a,b:a+(b-a)*d; p=dict(S=tuple(S),chest=c+m(1,2),pelvis=c+m(0,.5),head=c+m(9,3),clav=(m(12,7),m(-1,10)),pole=(.45,m(.06,.10),-1.),palm=(0,-1,0),turn=5,flat=0,rel=0,knee=(0,0,-1),yaw=0,foot=30,toe=80,ankle=(0,0,0)); el=m(-10,60)
    for _ in range(4): p.update(_grip(BSC['y'],el)); H=solve2({**p,'ankle':(1.,.1,.2)})[1]; v=H['wrist.L']-H['lowerarm01.L']; el=.4*el+.6*(np.degrees(np.arctan2(v[2],-v[0]))-m(-4,22))
    return p
def crushers(t): k=BSC['k']; return _crusher(seg(t,k[0],k[1])-seg(t,k[2],k[3]))
def _leanin():
    """his hands go onto the bar, then his feet walk back until he is one line"""
    T=key(_crusher(0)); on={k:_own(T,'L')[k] for k in('ankle','foot','toe','yaw','knee')}; f0=ball(90,90); f1=dict(ankle=(AX,AY-.02,ANK+.018),foot=78,toe=90,yaw=14,knee=(-1,.30,0)); x1=float(on['ankle'][0]); mx=(AX+x1)/2; half=ball(74,88,0,mx-.06,.115,6); half['knee']=(-1,.15,-.1); st=STAND0; y=BSC['y']
    up=lambda x:dict(ankle=(x,.115,.185),foot=60,toe=74,yaw=6,knee=(-1,.12,-.1)); S=lambda q,l,r:_step(_step(q,'L',**l),'R',**r); no=dict(palm=(0,-1,0),turn=5,flat=0,rel=0)
    r1=both(key(dict(hip=(AX+.008,.958),pelvis=88,chest=86,head=82,clav=(3,2),wrist=(.060,y+.030,1.120),pole=(1,.35,-.3),hx=.6,hf=(-.95,0,.2),hn=(-.2,0,-.95),fist=.1,**no,**f0))); body=lambda S_,c,pe,hd,e,f,cl=(8,0):key(dict(S=S_,chest=c,pelvis=pe,head=hd,clav=cl,pole=(.7,.20,-1),**no,**_grip(y,e),**f))
    a=body((.215,1.402),80,85,82,-14,f0); b=body((.235,1.395),76,78,80,-16,f1); c=body((.300,1.340),68,68,76,-16,f1); d=lerp(c,T,.62)
    return Keys([0,.05,.44,.70,.80,1.02,1.24,1.32,1.54,1.76,1.84,2.04,2.24,2.3],[st,st,r1,a,a,S(b,f1,up((AX+mx)/2)),S(c,f1,half),S(c,f1,half),S(d,up((AX+x1)/2+.02),half),S(T,on,half),S(T,on,half),S(T,on,up((mx+x1)/2)),T,T])
# ------- hanging from the bar with one hand behind the other, his body along it: his head goes up beside it
CMD=dict(gap=.058,P=2.3,k=(.10,.92,1.06,2.10),side=-.130,top=.135,more=.030,round=.112,pole=(-.9,-1.2,.35),aside=(.05,.75))
def _onalong(s,tilt=0,lean=0):
    """hand s closed over the bar that runs from in front of him to behind him, his left one ahead; tilt: his fingers point this many degrees toward the other side; lean: ahead"""
    x=BAR[0]+(-1 if s=='L' else 1)*CMD['gap']; a,b=np.radians(tilt),np.radians(lean); hf=np.array([-np.sin(b)*np.cos(a),-np.sin(a),np.cos(a)*np.cos(b)]); hn=np.array([0,-1.,0]); hn=hn-hf*(hn@hf); hn/=np.linalg.norm(hn); w=np.array([x,0,BAR[1]])-hf*.076-hn*.032; return dict(wrist=tuple(w),hf=tuple(hf),hn=tuple(hn),hx=1,grip=1,flat=0,rel=0)
def _alongbar(d,side=1):
    """d=0 on long arms, d=1 up beside the bar: side=1 with his head on the left of it, his right shoulder just under it, -1 the other way round; his left hand stays ahead"""
    m=lambda a,b:a+(b-a)*d; w=seg(d,*((0,.75) if side>0 else CMD['aside'])); y=CMD['side']*w*side; back=0 if side>0 else CMD['more']; x=BAR[0]+.010+(.140+back)*d+(0 if side>0 else CMD['round']*np.sin(np.pi*d**.7)); near,off=('R','L') if side>0 else ('L','R'); T={near:m(20,-6),off:m(20,24)}; ahead=lambda s:m(0,8) if s=='L' else m(0,-6)
    p=dict(S=(x,1.6),y=y,pelvis=m(91,102),chest=m(92,107),head=m(95,104),rollc=5.*w*side,rollp=2.*w*side,rollh=3.*w*side,clav=(3,18),palm=(-1,0,0),turn=14,foot=58,toe=66,yaw=6,knee=(-1,.10,0),ankle=(.3,.1,.3),pole=(-.6,.7,-1))
    p[off]=dict(_onalong(off,T[off],ahead(off)),pole=(m(-.55,-1.) if side>0 else m(*CMD['pole'][:2]),.55 if side>0 else CMD['pole'][2],m(-.4,-.8)),clav=(m(8,-2),m(22,0))); p[near]=dict(_onalong(near,T[near],ahead(near)),pole=(m(-.30,-.35),1,m(-.4,-.8)),clav=(m(0,-6),m(22,2)))
    if d<=0: p['L']['pole'],p['R']['pole']=(-.45,.75,-.4),(-.45,.75,-.4); p['L']['clav']=p['R']['clav']=(4,22)
    else:          # both ways start from the same hang
        h=1-min(d/.35,1); h=h*h*(3-2*h)
        for s in 'LR': p[s]['pole']=tuple(np.array(p[s]['pole'],float)*(1-h)+np.array([-.45,.75,-.4])*h); p[s]['clav']=tuple(np.array(p[s]['clav'],float)*(1-h)+np.array([4,22.])*h)
    H=solve2(p)[1]; far=lambda s:(lambda w,h:w[2]-np.sqrt(max((.5251*.9975)**2-(w[0]-h[0])**2-(w[1]-h[1])**2,.01)))(mir(p[s]['wrist'],1 if s=='L' else -1),H['upperarm01.'+s]); z=max(far(s) for s in 'LR')
    zt=BAR[1]-CMD['top']; p['S']=(x,z+(zt-z)*d); H=solve2(p)[1]; h=(H['upperleg01.L']+H['upperleg01.R'])/2; dy=h[1]
    for s,sd in(('L',-1),('R',1)): p[s]['ankle']=(h[0]+m(.150,.070),.080+sd*dy,h[2]-m(.830,.842))
    return p
def commando_up(t): k=CMD['k']; i=int(t/CMD['P'])%2; u=t-int(t/CMD['P'])*CMD['P']; return _alongbar(seg(u,k[0],k[1])-seg(u,k[2],k[3]),-1 if i else 1)
def _tocommando():
    k=_jp(); T=key(_alongbar(0)); so=key(_alongbar(.10)); gr=key(k(.92)); g=dict(gr); 
    for s in 'LR': g[s]={**gr[s],**{a:np.array(b,float) if np.ndim(b) else float(b) for a,b in _onalong(s,20).items()},'pole':np.array([-.45,.8,-.5])}
    to=key(k(.75)); q=dict(to)
    for s in 'LR': q[s]={**to[s],'wrist':np.array([BAR[0]-.020,.110,1.900]),'rel':0.,'hf':np.array([0,-.2,1.]),'hn':np.array([-.3,-.95,0]),'hx':.8,'grip':0.}
    return Keys([0,.10,.42,.59,.73,.92,1.12,1.6,1.7],[k(0),k(0),k(.44),k(.61),q,g,so,T,T])
# ------- on his back on the bench: his arms open wide, a little bent, and close over his chest
FLY=dict(P=3.0,k=(.18,1.40,1.54,2.74),r=.500,top=(-7.5,.010),low=(85.,-.050))          # how far each arm leans out from straight up, and how far his hands are toward his head
def _flying(d):
    G=FLY; p=_bpbody(); p['clav']=(8-14*d,-1); H=solve2(p)[1]; sh=H['upperarm01.L']; m=lambda i:G['top'][i]+(G['low'][i]-G['top'][i])*d; a=np.radians(m(0)); x=m(1); r=np.sqrt(G['r']**2-x*x); w=np.array([sh[0]+x,-sh[1]+r*np.sin(a),sh[2]+r*np.cos(a)]); b=a-np.radians(12-4*d)
    hf=np.array([0,np.sin(b),np.cos(b)]); hn=np.array([0,-np.cos(b),np.sin(b)]); p.update(wrist=tuple(w),hx=1,hf=tuple(hf),hn=tuple(hn),grip=1.,fist=0,pole=(-.25,np.cos(a),-np.sin(a)-.10)); return p
def flys(t): k=FLY['k']; return _flying(seg(t,k[0],k[1])-seg(t,k[2],k[3]))
def _liesflys():
    """he sits down on the end of the bench with the dumbbells, puts them on his thighs, lies back and brings them up"""
    st=both(STAND0,hf=(0,0,-1),hn=(0,-1,0)); T=key(_flying(0)); f=dict(ball(90,90)); fk=lambda u:{**f,'knee':tuple(np.array(KN,float)*(1-u)+np.array([-1,.36,.9])*u)}
    side=dict(turn=0,flat=0,rel=0,palm=(0,-1,0),hx=1,hf=(-.05,0,-1),hn=(0,-1,0),grip=.9,pole=(1,.35,0)); sq=key(dict(hip=(.520,.745),pelvis=68,chest=62,head=74,clav=(3,-2),wrist=(.215,.330,.690),**side,**fk(.2))); on=key(dict(hip=(.655,.548),pelvis=86,chest=84,head=86,clav=(1,-2),wrist=(.500,.330,.600),**side,**fk(.6)))
    th=key(dict(hip=(.658,.547),pelvis=88,chest=86,head=84,clav=(2,0),wrist=(.330,.200,.720),turn=0,flat=0,rel=0,palm=(0,-1,0),hx=1,hf=(-.88,0,.2),hn=(0,-1,0),grip=1.,pole=(1,.5,-.4),**fk(.9)))
    b1=key({**{k:v for k,v in _bpbody().items() if k not in('ankle','foot','toe','yaw','knee')},'hip':(.662,.547),'pelvis':134,'chest':128,'head':116,'clav':(0,0),'wrist':(.740,.215,.905),'hx':1,'hf':(-.62,0,.78),'hn':(0,-1,0),'grip':1.,'pole':(.4,.8,-.8),**fk(1.)})
    b2=key({**{k:v for k,v in _bpbody().items() if k not in('ankle','foot','toe','yaw','knee')},'clav':(2,0),'wrist':(1.020,.200,.900),'hx':1,'hf':(-.10,0,1.),'hn':(0,-1,0),'grip':1.,'pole':(-.3,.9,-.9),**fk(1.)})
    return Keys([0,.06,.46,.84,.90,1.18,1.52,1.86,2.24,2.3],[st,st,sq,on,on,th,b1,b2,T,T])
# ------- standing on a band, its ends in his hands at his shoulders
SQR=dict(P=2.4,k=(.12,1.08,1.20,2.16),hand=(-.115,.285,-.010))          # hand: his wrists, from the joint of his shoulder: ahead, how far out from the middle, up
def _bandsquat(d):
    m=lambda k:SQB[k][0]+(SQB[k][1]-SQB[k][0])*d; x0=AX+.012; f=ball(90,90); p=dict(hip=(x0+(SQB['low'][0]-x0)*np.sin(d*np.pi/2)**1.2,.9640+(SQB['low'][1]-.9640)*d),pelvis=m('pelvis'),chest=m('chest')+1.5*d,head=m('head'),clav=(4,2),rollc=0,rollp=0,palm=(0,-1,0),turn=14,flat=0,rel=0,wrist=(.2,.3,1.4),pole=(-.10,.45,-1),**f)
    H=solve2(p)[1]; sh=H['upperarm01.L']; x,y,z=SQR['hand']; hf=np.array([-.16,0,1.]); hf/=np.linalg.norm(hf); hn=np.array([-1,-.35,0.]); hn-=hf*(hn@hf); hn/=np.linalg.norm(hn); p.update(wrist=(sh[0]+x+.020*d,y,sh[2]+z),hx=1,hf=tuple(hf),hn=tuple(hn),grip=0,fist=.95); return p
def band_squat(t): k=SQR['k']; return _bandsquat(seg(t,k[0],k[1])-seg(t,k[2],k[3]))
def _takeband():
    st=both(STAND0,hf=(0,0,-1),hn=(0,-1,0)); T=key(_bandsquat(0)); mid=dict(hx=1.,fist=.95,grip=0,rel=0)
    a=both(lerp(st,T,.3),**{**mid,'wrist':(AX-.235,.330,1.050),'hf':(-.92,.05,.25),'hn':(-.1,-1,-.1),'pole':(.9,.6,-.6)}); b=both(lerp(st,T,.7),**{**mid,'wrist':(AX-.215,.300,1.300),'hf':(-.60,0,.80),'hn':(-.65,-.70,-.3),'pole':(.3,.6,-1)}); return Keys([0,.06,.40,.68,.95,1.0],[st,st,a,b,T,T])
MOVES.update({'plank-side-to-side':(side_to_side,SWAY['P']),'to-bar-support':(_once('tobds',_ontobar),2.1),'straight-bar-dips':(bar_dips,BDP['P']),'to-bar-lean':(_once('tobsc',_leanin),2.3),'skull-crushers':(crushers,BSC['P']),
       'to-commando-hang':(_once('tocmd',_tocommando),1.7),'commando-pull-up':(commando_up,2*CMD['P']),'to-bench-dumbbells':(_once('tofly',_liesflys),2.3),'dumbbell-flys':(flys,FLY['P']),
       'to-stand-band':(_once('tosqr',_takeband),1.0),'squats-resistance-band':(band_squat,SQR['P'])})
