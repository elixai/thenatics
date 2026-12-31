# ================================================================= from standard form: hips side to side on his forearms, dips and skull crushers on the low bar, pull-ups along the bar, flys on the bench, squats on a band
# ------- on his forearms, his hips swinging up and over from one side to the other: higher than in a plank in the middle, a hip just off the floor at each end, his legs and feet rolling along
#         roll: hips; feet: his legs and feet; chest; aside: his hips go this far to the side they drop to; high, low: how high they are
SWAY=dict(plain=dict(P=2.0,roll=56.,feet=46.,chest=9.,aside=.085,high=.365,low=.190),vest=dict(P=1.42,roll=46.,feet=36.,chest=8.,aside=.070,high=.360,low=.232))
_ts={}
def _shoeroll(foot,toe,tw,s):
    """as shoe(), for a foot that is turned about the length of his body: how far its lowest point is from the ankle"""
    k=(round(float(foot),2),round(float(toe),2),round(float(tw),1),s)
    if k not in _ts:
        V,F,W=M['sole'+s]; T=rx([-1,0,0],k[2])@BASE; A=rx(YAX,k[0])@T; B=rx(YAX,k[1])@T; an=head['foot.'+s]; tp=head['toe2-1.'+s]; w=W[:,ix['toe2-1.'+s]][:,None]; _ts[k]=float(((1-w)*((V-an)@A.T)+w*((V-tp)@B.T+(tp-an)@A.T))[:,2].min())
    return _ts[k]
def _rollfeet(X,toe,tw):
    """straight legs, his toes on one spot, both feet turned by tw with his body, + to his left"""
    def f(hp,L,s):
        sd=-1 if s=='L' else 1; y=sd*(.095-.022*abs(np.sin(np.radians(tw))))+.085*np.sin(np.radians(tw))
        def at(ft): z=-_shoeroll(ft,toe,tw,s)-mo.SINK; return np.array([hp[0]+np.sqrt(max((L*.9992)**2-(z-hp[2])**2-(y-hp[1])**2,0)),y,z])
        lo,hi=4.,58.
        for _ in range(22):
            m=(lo+hi)/2; lo,hi=(m,hi) if at(m)[0]+tip(m,toe,s)>X[s] else (lo,m)
        return at(m),m,toe
    return f
def _swayed(w,kind='plain'):
    """w=1 his left hip down, w=-1 his right one, 0 hips high"""
    G=SWAY[kind]; p=low(.205,.075); a=abs(w); hz=G['high']+(G['low']-G['high'])*a**1.7; tw=-G['feet']*w; p['rollp']=G['roll']*w; p['rollc']=G['chest']*w; p['rollh']=0; p['twf']=tw; p['ankle']=_rollfeet(XP,72,tw); q=4.
    for s,sd in(('L',-1),('R',1)): c=-G['chest']*w*sd; p[s]={**p.get(s,{}),'knee':(0,-sd*np.sin(np.radians(tw)),-np.cos(np.radians(tw))),'clav':(7-c,-2)}
    y=0.
    for _ in range(7):
        p['pelvis']=q; p['chest']=4.5+.42*(q-4); p['yawp']=y; H=solve2(p)[1]; h=(H['upperleg01.L']+H['upperleg01.R'])/2; q+=np.degrees((h[2]-hz)/.36); y+=np.degrees((-G['aside']*w-h[1])/.40)
    p['pelvis']=q; p['chest']=4.5+.42*(q-4); p['yawp']=y; p['head']=17+3*a; return p
def _swaying(kind):
    P=SWAY[kind]['P']; return lambda t:(lambda s:_swayed(np.sign(s)*abs(s)**.92,kind))(np.sin(2*np.pi*((t/P)%1)))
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
# ------- hanging along the bar, one hand behind the other. He leans back, his hips ahead of his shoulders, and looks at his hands: his head goes up on one side of the bar and then on the other
#         gap: half the way between his hands; k: when he starts up, is up, starts down, is down; side: his head, from the bar; top, far: how far under it his shoulders end on the side of his front hand and on the other
CMD=dict(gap=.058,P=1.8,k=(.08,.72,.86,1.56),side=.128,top=.165,far=.185,back=(.100,.190),pelvis=(102.,109.),chest=(108.,118.),head=(106.,99.),legs=(3.,10.))
def _onalong(s,x,tilt=0,lean=0):
    """hand s closed over the bar that runs from in front of him to behind him, at x; tilt: his fingers point this many degrees toward the other side; lean: ahead"""
    a,b=np.radians(tilt),np.radians(lean); hf=np.array([-np.sin(b)*np.cos(a),-np.sin(a),np.cos(a)*np.cos(b)]); hn=np.array([0,-1.,0]); hn=hn-hf*(hn@hf); hn/=np.linalg.norm(hn); w=np.array([x,0,BAR[1]])-hf*.076-hn*.032; return dict(wrist=tuple(w),hf=tuple(hf),hn=tuple(hn),hx=1,grip=1,flat=0,rel=0)
def _alongbar(d,side=1,front='L',cx=None,over=None,legs=None,holds=None,one=0,at=None):
    """d=0 on long arms, d=1 up beside the bar; side=1: his head on the left of it; front: which hand is ahead; cx: between his hands; over: how far he has moved to that side, 0-1; legs: degrees they reach ahead; holds, one: how far, 0-1, he hangs from this hand alone; at: where along the bar a hand is instead"""
    G=CMD; cx=BAR[0] if cx is None else cx; m=lambda k:G[k][0]+(G[k][1]-G[k][0])*d; w=float(seg(d,0,.75)) if over is None else over; own=(side>0)==(front=='L'); rear='R' if front=='L' else 'L'; near,off=('R','L') if side>0 else ('L','R'); X={front:cx-G['gap'],rear:cx+G['gap'],**(at or {})}
    x=cx+m('back')+(0 if own else .035*np.sin(np.pi*d**.8)); mm=lambda a,b:a+(b-a)*d; h=1-min(d/.35,1); h=h*h*(3-2*h); mix=lambda v,u:tuple(np.array(v,float)*(1-h)+np.array(u,float)*h)
    p=dict(S=(x,1.6),y=-side*G['side']*w,pelvis=m('pelvis'),chest=m('chest'),head=m('head'),rollc=5.*w*side+(8.*one*(1 if holds=='R' else -1) if holds else 0),rollp=2.*w*side,rollh=3.*w*side,clav=(3,18),palm=(-1,0,0),turn=14,foot=62,toe=70,yaw=6,knee=(-1,.10,0),ankle=(.3,.1,.3),pole=(-.6,.7,-1))
    lean=lambda s:mm(0,10) if s==front else mm(0,2)
    p[off]=dict(_onalong(off,X[off],mm(20,26),lean(off)),pole=mix((mm(-.55,-.9),.45,-.8),(-.45,.75,-.4)),clav=mix((mm(8,0),mm(22,2)),(4,22))); p[near]=dict(_onalong(near,X[near],mm(20,-4),lean(near)),pole=mix((-.45,.75,-.8),(-.45,.75,-.4)),clav=mix((mm(0,-5),mm(22,3)),(4,22)))
    H=solve2(p)[1]; far=lambda s:(lambda w_,h_:w_[2]-np.sqrt(max((.5251*.9975)**2-(w_[0]-h_[0])**2-(w_[1]-h_[1])**2,.01)))(mir(p[s]['wrist'],1 if s=='L' else -1),H['upperarm01.'+s]); z=max(far(s) for s in 'LR'); z=z+(far(holds)-(H['upperarm01.'+holds][2]-1.6)-z)*one if holds else z
    p['S']=(x,z+(BAR[1]-(G['top'] if own else G['far'])-z)*d); H=solve2(p)[1]; h_=(H['upperleg01.L']+H['upperleg01.R'])/2; f=np.radians(m('legs') if legs is None else legs)
    for s,sd in(('L',-1),('R',1)): p[s]['ankle']=(h_[0]-np.sin(f)*.858,.078+sd*h_[1],h_[2]-np.cos(f)*.858)
    p['foot']=62-np.degrees(f)*.8; p['toe']=p['foot']+8; return p
def commando_up(t): k=CMD['k']; i=int(t/CMD['P'])%2; u=t-int(t/CMD['P'])*CMD['P']; return _alongbar(float(seg(u,k[0],k[1])-seg(u,k[2],k[3])),-1 if i else 1)
def _tocommando():
    k=_jp(); T=key(_alongbar(0)); so=key(_alongbar(.12)); gr=key(k(.92)); g=dict(gr)
    for s in 'LR': g[s]={**gr[s],**{a:np.array(b,float) if np.ndim(b) else float(b) for a,b in _onalong(s,BAR[0]+(-1 if s=='L' else 1)*CMD['gap'],20).items()},'pole':np.array([-.45,.8,-.5])}
    q=_reachalong(k); return Keys([0,.10,.42,.59,.73,.92,1.12,1.6,1.7],[k(0),k(0),k(.44),_swingup(k(.61)),q,g,so,T,T])
def _swingup(q):
    """his arms are up in front of him before his feet leave the floor"""
    q=key(q); H=solve2(q)[1]; to=dict(q)
    for s,sd in(('L',-1),('R',1)): h=H['upperarm01.'+s]; to[s]={**q[s],'wrist':np.array([h[0]-.330,sd*h[1]-.030,h[2]+.090]),'rel':0.,'pole':np.array([.15,.9,-1.]),'palm':np.array([-.3,-1.,0]),'hx':.4,'hf':np.array([-.45,-.1,.9]),'hn':np.array([-.3,-.95,0])}
    return to
def _reachalong(k):
    """off the floor, his open hands on their way to the bar"""
    q=key(k(.75)); to=dict(q)
    for s in 'LR': to[s]={**q[s],'wrist':np.array([BAR[0]-.020,.150,1.900]),'rel':0.,'hf':np.array([0,-.2,1.]),'hn':np.array([-.3,-.95,0]),'hx':.8,'grip':0.,'pole':np.array([.10,.95,-.6])}
    return to
# ------- up on both arms, down on one: the hand on the side of his head lets go and hangs down while the other lowers him, then it goes back to the bar
#         up: when he starts, is up; off: that hand leaves the bar, is down; dn: he starts down, is down; on: it starts back, has the bar; P: seconds a side; legs: degrees ahead, hanging, up, on one arm
ONEN=dict(P=3.4,up=(.10,.80),off=(1.16,1.75),dn=(1.22,2.62),on=(2.66,3.06),legs={-1:(5.,20.,36.),1:(5.,12.,20.)})
def _onearmdown(u,side):
    G=ONEN; hold,free=('R','L') if side>0 else ('L','R'); sm=lambda a,b:float(seg(u,a,b)); d=sm(*G['up'])-sm(*G['dn']); one=sm(*G['off'])-sm(*G['on']); l0,l1,l2=G['legs'][side]; end=G['P']-.04
    p=_alongbar(d,side,over=sm(G['up'][0],G['up'][0]+.62)-sm(G['on'][0]-.1,end),legs=l0+(l1-l0)*(sm(*G['up'])-sm(G['on'][0]-.4,end))+(l2-l1)*(sm(G['off'][0]-.1,G['off'][1]+.35)-sm(G['dn'][1]-.6,end)),holds=hold,one=one)
    return _handoff(p,free,one,_freehand(u,G['off'],G['on']))
#         the free hand from the joint of its shoulder: ahead (-), outward, up; and where its elbow points
AWAY=((-.250,-.090,.060),(-.250,.020,-.300),(-.070,.075,-.500),(-.070,.075,-.500),(-.330,.050,-.230),(-.230,-.050,.230)); ELB=((.1,.9,-1),(.3,.9,-.7),(1,.5,-.1),(1,.5,-.1),(.5,.8,-.8),(-.2,.9,-.8))
def _freehand(u,off,on):
    m=lambda a,b,k:a+(b-a)*k; T=(off[0],m(*off,.55),off[1]+.12,on[0]-.05,m(*on,.35),on[1]); k=max(1,min(5,int(np.searchsorted(T,u)))); v=float(np.clip((u-T[k-1])/(T[k]-T[k-1]),0,1)); v=v*v*(3-2*v); mix=lambda A:np.array(A[k-1],float)*(1-v)+np.array(A[k],float)*v
    from scipy.interpolate import PchipInterpolator as Pc; w=Pc(T,np.array(AWAY,float))(np.clip(u,T[0],T[-1])); return w,mix(ELB)
def _handoff(p,s,off,way):
    """hand s is off the bar by off, 0-1, on its way at way: (from its shoulder, elbow)"""
    if off<=0: return p
    q=key(p); sd=-1 if s=='L' else 1; q[s]['clav']=np.array(q[s]['clav'],float)*(1-off)+np.array([2,1.])*off; H=solve2(q)[1]; sh=H['upperarm01.'+s]; out=np.array([sh[0],sd*sh[1],sh[2]]); w,el=way; m=dict(q[s]); bar=np.array(m['wrist'],float); on=1-off
    q[s]={**m,'wrist':bar*on+(out+w)*off,'rel':0,'hx':float(np.clip(on*1.25-.25,0,1)),'grip':float(np.clip(on*3-2,0,1)),'fist':.14*off,'thumb':12*off,'palm':(-.25*off,-1,0),'pole':tuple(np.array(m['pole'],float)*on+el*off),'clav':m['clav']}; return q
def one_arm_negative(t): P=ONEN['P']; i=int(t/P)%2; return _onearmdown(t-int(t/P)*P,1 if i else -1)
# ------- two on one side, then the hand in front goes behind the other one and he does two on the other side
SWAP=dict(rep=1.46,change=.88)
def _changing(u,back):
    """hanging, his left hand goes from ahead of his right one to behind it, or back"""
    c=SWAP['change']; v=float(seg(u,.10,c-.10)); v=1-v if back else v; g=CMD['gap']; off=float(seg(u,.04,.26)*(1-seg(u,c-.28,c-.06))); p=_alongbar(0,1,'L',cx=BAR[0]+2*g*v,over=-.42*off,holds='R',one=off,at=dict(L=BAR[0]-g+4*g*v,R=BAR[0]+g)); q=key(p) if off<=0 else None
    if off<=0: return p
    q=key(p); m=q['L']; q['L']={**m,'wrist':np.array(m['wrist'],float)+np.array([0,.150,-.075])*off,'grip':1-off,'thumb':15*off,'hx':1-.25*off}; return q
def two_and_two(t):
    r,c=SWAP['rep'],SWAP['change']; h=2*r+c; i=int(t/h)%2; u=t-int(t/h)*h; g=CMD['gap']; o=dict(side=1,front='L',cx=BAR[0]) if i==0 else dict(side=-1,front='R',cx=BAR[0]+2*g)
    if u>=2*r: return _changing(u-2*r,i==1)
    k=[x*r/CMD['P'] for x in CMD['k']]; u=u%r; return _alongbar(float(seg(u,k[0],k[1])-seg(u,k[2],k[3])),**o)
# ------- from the floor: a jump helps him up, he lets himself down slowly, drops and stands
def _jumpalong():
    st,dp,sw,to,gr,tp,hg,rl,ld,ab=_jposes(); k=_jp(); a=lambda d:key(_alongbar(d)); r=key(rl); off=dict(r)
    for s in 'LR': off[s]={**r[s],'wrist':np.array([BAR[0]-.030,.150,2.010]),'rel':0.,'hf':np.array([-.2,-.1,1.]),'hn':np.array([-.3,-.95,0]),'hx':.7,'grip':0.}
    return Keys([0,.10,.44,.60,.74,.92,1.12,1.34,1.50,1.80,2.12,2.24,2.36,2.48,2.66,3.0],[st,st,dp,_swingup(sw),_reachalong(k),a(.16),a(.58),a(.88),a(.88),a(.50),a(.06),a(0),off,ld,ab,st])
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
MOVES.update({'plank-side-to-side':(_swaying('plain'),SWAY['plain']['P']),'plank-side-to-side-weighted-vest':(_swaying('vest'),SWAY['vest']['P']),'to-bar-support':(_once('tobds',_ontobar),2.1),'straight-bar-dips':(bar_dips,BDP['P']),'to-bar-lean':(_once('tobsc',_leanin),2.3),'skull-crushers':(crushers,BSC['P']),
       'to-commando-hang':(_once('tocmd',_tocommando),1.7),'commando-pull-up':(commando_up,2*CMD['P']),'commando-pull-up-one-arm-negative':(one_arm_negative,2*ONEN['P']),'commando-pull-ups-weighted-vest':(two_and_two,2*(2*SWAP['rep']+SWAP['change'])),'jumping-commando-pull-ups':(_once('jalong',_jumpalong),3.0),'to-hips-high':(_once('tohip',lambda:(lambda a,b:Keys([0,.42,.5],[a,b,b]))(key(low(.205,.075)),key(_swayed(0)))),.5),'to-bench-dumbbells':(_once('tofly',_liesflys),2.3),'dumbbell-flys':(flys,FLY['P']),
       'to-stand-band':(_once('tosqr',_takeband),1.0),'squats-resistance-band':(band_squat,SQR['P'])})
