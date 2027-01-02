# ================================================================= reverse planks: hands and heels stay, his hips go up and down between them
RVP=dict(floor=dict(hx=.965,leg=.8660),box=dict(hx=.965,leg=.8660,base=HB['h'],x=-.405))
def _heelplank(where,c,pel=0,head=-10,foot=150,b=0):
    """face up on straight arms and his heels. c: how his chest lies (180 level, less: head end up), pel: how much further his hips are turned; his shoulders go as far toward his feet as straight legs need"""
    G=RVP[where]; y=.285; base=G.get('base',0); X=G.get('x'); d=float(seg(c,112,162)); p=dict(chest=c,pelvis=c+pel,head=c+head+.8*b,clav=(-9+5*(1-d),2+3*(1-d)),pole=(1,.35,0),wrist=(G['hx'],y,WH),turn=20,palm=(0,-1,0),flat=1,rel=0,knee=(-.4,.05,1),yaw=6,ankle=(0,.1,.1),foot=foot,toe=foot); r=np.sqrt(.5215**2-(y-.209)**2)
    H=solve2({**p,'S':(0.,0.)})[1]; sh,hp=H['upperarm01.L'][[0,2]],H['upperleg01.L']          # both move along with his chest, so one look at them is enough
    at=lambda a:np.array([G['hx']-r*np.sin(a),WH+r*np.cos(a)])-sh
    if X is None:          # as far out as in the reverse plank he comes from
        if 'rplx' not in _L: _rleans(0)
        X=_L['rplx']
    hl=heel(float(foot),X,.105); an=np.array(hl['ankle'],float)*[1,-1,1]+[0,0,base]; lo,hi=np.radians(-14),np.radians(62)
    for _ in range(40):
        a=(lo+hi)/2; m=at(a); lo,hi=(lo,a) if np.linalg.norm(an-hp-[m[0],0,m[1]])<G['leg'] else (a,hi)
    p['S']=tuple(at((lo+hi)/2)); hl=heel(float(foot),X,.105,0,yaw=6,knee=(-.4,.05,1)); hl['ankle']=tuple(np.array(hl['ankle'],float)+[0,0,base]); p.update(hl); return p
def reverse_hold(t,D=4.0): a=2*np.pi*t/D; return _heelplank('floor',158.5+.35*np.sin(a),1.5,-7,151,np.sin(a))
RPP=dict(P=2.20,k=(.10,1.00,1.10,2.06)); RPR=dict(P=2.40,k=(.06,.96,1.10,1.90)); ERP=dict(P=3.05,k=(.20,1.42,1.66,2.92))
def _rpump(d): return _heelplank('floor',160-21*d,1.5+4*d,-9-11*d,150+6*d)
def reverse_pumps(t): return _rpump(_updown(RPP['k'])(t))
def _rraise(u): return _heelplank('floor',112+54*u,15-11*u-4*np.sin(np.pi*u),-14+6*u,166-17*u)
def reverse_raises(t): return _rraise(1-_updown(RPR['k'])(t%RPR['P']))          # t=0: up
def _eraise(u): return _heelplank('box',125.2+50.8*u,20-17*u,-24+10*u,164)
def elevated_raises(t): return _eraise(_updown(ERP['k'])(t))
# ------- on his side on one straight arm: the hip down to the floor and up, his other hand on his thigh
HSP=dict(P=1.85,k=(.08,.84,.94,1.72),low=.172)
_hsbend=PchipInterpolator([.160,.172,.200,.255,.295,.335,.362],[27.5,26,22.5,14,9,4,0])
def _thighhand(p,g=1.):
    """his right hand lies on the outside of his right thigh"""
    H=solve2({**p,'L':dict(p['L']),'R':dict(p['R'])})[1]; h,k,r=H['upperleg01.R'],H['lowerleg01.R'],H['upperarm01.R']; u=(k-h)/np.linalg.norm(k-h); up=np.array([0,-.10,1.]); up-=u*(up@u); up/=np.linalg.norm(up); w=h-.005*u+.103*up; w=r+(w-r)*min(1,.512/np.linalg.norm(w-r)); hf=u-.16*up
    q=dict(p['R']); q.update(wrist=_aw(w,'R'),hx=1,flat=0,rel=0,fist=.05,hf=_aw(hf,'R'),hn=_aw(-up,'R'),pole=_aw((.25,.75,.75),'R')); return {**p,'R':q}
def _hsraise(d): hz=.362+(HSP['low']-.362)*d; return _thighhand(_sideup(hz=hz,bend=float(_hsbend(hz)),feet=_sidefeet()) if d>1e-4 else side_plank(0))
def high_side(t): return _hsraise(_updown(HSP['k'])(t))
# ================================================================= on his back: his hips roll up, knees bent; on the bench, legs long
HRS=dict(P=2.30,k=(.10,1.02,1.12,2.14),S=(1.236,.1005))
def _hiproll(u):
    """u: 0 his thighs upright, shins level; on the way his knees come closer; 1 his hips high off the floor, his feet up"""
    f=PchipInterpolator([0,.35,.70,1],np.array([[181,178,172,90,85],[190,179,168,117,92],[210,184,163,121,82],[227,191,160,104,63]],float))(u); pe,c,hd,a,kn=map(float,f)
    return _legsat(dict(S=(HRS['S'][0],HRS['S'][1]+.014*u),pelvis=pe,chest=c,head=hd,clav=(-2,6),wrist=(.800,.345,WH),flat=1,turn=10,palm=(0,-1,0),rel=0,pole=(.5,1,.1),ankle=(0,.1,.2),foot=170,toe=170,knee=(0,0,1)),both=(a,kn,4),y=.075)
hip_raises=lambda t:_hiproll(_updown(HRS['k'])(t))
DRF=dict(P=3.0,k=(.14,1.30,1.50,2.84),S=(1.165,.5555),hand=(1.500,.165,.492))
def _dragonhips(u):
    """u: 0 his back on the bench, legs upright; 1 only his shoulders on it, hips and legs in one line above them"""
    f=PchipInterpolator([0,.35,.70,1],np.array([[187,179,171,97],[214,190,170,93],[237,215,171,82],[248,236,173,71]],float))(u); pe,c,hd,a=map(float,f); x,y,z=DRF['hand']
    p=dict(S=(DRF['S'][0]+.016*u,DRF['S'][1]+.022*u),pelvis=pe,chest=c,head=hd,clav=(4,20),palm=(0,-1,0),turn=14,flat=0,rel=0,wrist=(x,y,z),hx=1,fist=.55,grip=0,hf=(.42,-.10,-.90),hn=(0,-1,.10),pole=(-.35,.75,1.),ankle=(0,.1,.2),foot=170,toe=170,knee=(0,0,1)); return _legsat(p,both=(a,2,26),y=.070)
dragon_hips=lambda t:_dragonhips(_updown(DRF['k'])(t))
# ================================================================= from the bar: long legs up to it and a pull up behind them
HLP=dict(P=3.35,rows=[(0,*LOOSE[1:]),(.30,.020,89,90,93,4,27,-3,22,0,0),(.66,.072,106,99,94,0,24,52,20,14,.03),(.96,.150,132,115,101,-2,18,128,8,20,.12),(1.24,.235,160,139,118,-4,10,168,3,22,.45),(1.56,.325,190,170,140,-5,2,180,2,24,1),(1.86,.325,190,170,140,-5,2,180,2,24,1),(2.18,.235,160,139,118,-4,10,168,3,22,.45),(2.46,.150,132,115,101,-2,18,130,6,20,.10),(2.74,.070,103,97,93,1,24,48,5,14,0),(2.98,.018,88,89,92,4,27,-12,14,2,0)])
def leg_pullup(t):
    if 'hlp' not in _L: _L['hlp']=_table(HANGS,HLP['rows'],HLP['P'])
    return _onbar({n:float(f(t%HLP['P'])) for n,f in _L['hlp'].items()},low=.05)
# ================================================================= between the dip bars: knees to one side, hips up behind him, long legs up in front of him
CRD=dict(T=1.40,k=(.06,.58,.66,1.20),side=50,twist=36)
def _dipcorner(c,z):
    """c: how far his knees are up; z: -1 to his left, 1 to his right"""
    K=CRD; w=c**1.15; B=BARUP; m=lambda a,b:a+(b-a)*c; p=_sup(m(B['dx'],.030),None,m(B['pel'],120),m(B['ch'],90),m(B['hd'],72),(4,m(-13,-12)),(.075,.862),62); p.update(twp=-K['twist']*z*w,twc=-4*z*c,twh=-10*z*c,rollp=-9*z*w,rollc=2*z*c); H=solve2(p)[1]; a=np.radians(-K['side']*z*w); T=lambda d:np.array([d[0]*np.cos(a),d[0]*np.sin(a),d[2]])
    for s,sd in(('L',-1),('R',1)):
        lat=np.array([-np.sin(a),np.cos(a),0])*sd; th,kn=m(B['th'],127),m(B['kn'],118); an=H['upperleg01.'+s]+.4223*T(_point(th))+.4464*T(_point(th-kn))-(.011+.006*c)*lat; f=90+th-kn-7.6-m(B['pt'],16); p[s]={**p.get(s,{}),'ankle':_world(an,s),'knee':_world(T(_point(th+30))-.25*T(_point(th-kn))+.05*lat,s),'foot':f,'toe':f+6,'yaw':-sd*np.degrees(a)+3}
    return p
def dip_corners(t): T=CRD['T']; i=int(t/T)%2; return _dipcorner(_updown(CRD['k'])(t%T),(-1,1)[i])
HDB=dict(P=1.62,k=(.05,.66,.72,1.36))
def _diphips(c):
    B=BARUP; m=lambda n,b:B[n]+(b-B[n])*c; leg=(m('th',25),m('kn',5),m('pt',6)); return _armsup(m('dx',.030),m('pel',45),m('ch',20),m('hd',48),(m('cf',15),m('cu',-13)),{s:leg for s in 'LR'})
dip_hips=lambda t:_diphips(_updown(HDB['k'])(t))
LRD=dict(plain=dict(P=2.05,k=(.10,.84,.94,1.62),back=-17,up=110),vest=dict(P=1.87,k=(.08,.76,.84,1.48),back=-10,up=106))
def _diplegs(kind):
    """long legs up in front of him and back down, a little way past upright"""
    K=LRD[kind]; P=K['P']; B=BARUP; k=K['k']
    def f(t):
        t=t%P; c=float(seg(t,k[0],k[1])-seg(t,k[2],k[3])); e=float(seg(t,k[3]-.50,k[3]+.10)-seg(t,k[3]+.04,P))*(1-c); m=lambda n,b:B[n]+(b-B[n])*c; leg=(m('th',K['up'])+(K['back']-B['th'])*e,m('kn',2)+(5-B['kn'])*e,m('pt',12)); return _armsup(m('dx',.012)+.020*e,m('pel',101)-3*e,m('ch',88)-2*e,m('hd',86),(m('cf',3),m('cu',-12)),{s:leg for s in 'LR'})
    return f
MOVES.update({'reverse-plank':(reverse_hold,4.0),'reverse-plank-pumps':(reverse_pumps,RPP['P']),'reverse-plank-raises':(reverse_raises,RPR['P']),'elevated-reverse-plank-raises':(elevated_raises,ERP['P']),'high-side-plank-raises':(high_side,HSP['P']),
       'hip-raises':(hip_raises,HRS['P']),'dragon-flag-hip-raises':(dragon_hips,DRF['P']),'high-leg-raise-pull-up':(leg_pullup,HLP['P']),'corner-raises-dip-bar':(dip_corners,2*CRD['T']),'hip-raises-dip-bars':(dip_hips,HDB['P']),
       'leg-raises-on-dip-bars':(_diplegs('plain'),LRD['plain']['P']),'leg-raises-on-dip-bars-weighted-vest':(_diplegs('vest'),LRD['vest']['P'])})
# ================================================================= curtsy lunges: he stands on his left leg, the right foot goes behind it and across
# a row: hips behind his ankle, to his right, below where a long left leg would have them; pelvis, chest, head; chest tilted, pelvis and chest turned; the right foot: behind the left one's place, out from the middle, up, its angle, its toes', its turn; which way the right knee points
CUR=('hx','hy','dn','pel','ch','hd','rc','tp','tc','rx','ry','rh','rf','rt','ra','kx','ky','kz')
_cst=(.006,0,0,90,90,87,0,0,0,0,AY,0,90,90,YAW,-1,KN[1],0)
_cdown=lambda dn,pel,ch,x=.285:(x,-.104,dn,pel,ch,85,-1,-7,4,.630,-.385,0,25,86,27,-.55,.38,-.75)
def _ctrip(dn,pel,ch,k,quiet=.10):
    """from standing into the curtsy and back. k: the foot leaves, is behind the other leg, lands, he is at the bottom, starts up, the foot leaves, is beside the other one, is back"""
    a,b,c,d,e,f,g,h=k; D=_cdown(dn,pel,ch); L=tuple(_cdown(dn*.47,90-(90-pel)*.62,90-(90-ch)*.62,.185)); L=L[:12]+(33,88,25)+L[15:]; mid=(.070,-.109,.035,87,86,86,-1,-3,2,.330,-.150,.085,44,58,12,-.85,.25,-.35); up=(.018,-.098,.006,89,89,86.5,0,-1,0,.060,.075,.060,70,78,YAW,-1,.40,-.05); lift=(.008,-.055,0,90,90,87,0,0,0,0,AY,0,84,90,YAW,-1,KN[1],0)
    return [(0,*_cst),(a,*lift),(a+(b-a)*.45,*up),(b,*mid),(c,*L),(d,*D),(e,*D),(f,*L),(f+(g-f)*.45,*mid),(g,*up),(h,*lift)]
def _fistsat(p,at,up=.9,out=.75,down=-1.,fist=.55):
    """his fists together in front of him; at: from his chest (ahead, to the side, up); out, down: where the elbows point"""
    c,o,H=_chestpoint(p,np.array(at,float))
    for s,sd,k in(('L',-1,0),('R',1,1)):
        hf=np.array([-.50,-sd*.52,up]); hf/=np.linalg.norm(hf); hn=np.array([.10,-sd*1.,-.45]); hn-=hf*(hn@hf); hn/=np.linalg.norm(hn); w=np.array([0,sd*.046,-.006*k])-hf*.082
        p[s]={**p.get(s,{}),'wrist':_world(c+o(w),s),'hf':_world(o(hf),s),'hn':_world(o(hn),s),'hx':1,'grip':0,'fist':fist,'pole':_world(o((.10,sd*out,down)),s),'clav':(9,1+2*max(0,at[2]-.13)/.1)}
    return p
def _curtsied(v):
    """the body and both legs from a row"""
    p=dict(hip=(AX+v['hx'],.9),y=v['hy'],pelvis=v['pel'],chest=v['ch'],head=v['hd'],rollc=v['rc'],rollp=0,twp=v['tp'],twc=v['tc'],clav=(1,-1.2),palm=(0,-1,0),turn=14,flat=0,rel=0,wrist=(AX,.3,.9),pole=(1,.35,0),ankle=(0,0,0),foot=90,toe=90,yaw=0,knee=KN)
    p['L']=dict(ball(90,90,0,AX,AY,YAW,knee=(-1,KN[1]-.13*min(1,v['dn']/.3),0))); p['R']=dict(ball(v['rf'],v['rt'],max(0,v['rh']),AX+v['rx'],v['ry'],v['ra'],knee=(v['kx'],v['ky'],v['kz']))); H=solve2({**p,'L':dict(p['L']),'R':dict(p['R'])})[1]; h=H['upperleg01.L']; a=p['L']['ankle']
    p['hip']=(p['hip'][0],p['hip'][1]+a[2]+np.sqrt(.8683**2-(a[0]-h[0])**2-(a[1]+h[1])**2)-h[2]-v['dn']); return p
def _curtsies(name,rows,T,arms,order='R'):
    """the same again, or one side after the other"""
    def f(t):
        if name not in _L: _L[name]=_table(CUR,rows,T)
        i=int(t/T)%len(order); q=_curtsied({n:float(g(t%T)) for n,g in _L[name].items()}); q=arms(q); return flip(q) if order[i]=='L' else q
    return f
_atchin=lambda p:_fistsat(p,(-.240,0,.158),.95,1.0,-.70); _atchest=lambda p:_fistsat(p,(-.265,0,.075),.75,.60,-1.)
def _bells(p):
    """a dumbbell in each hand; low down they hang a little further out, clear of his thighs"""
    q=_hanging(p,0); H=solve2({**q,'L':dict(q['L']),'R':dict(q['R'])})[1]; d=.045*float(np.clip((.93-p['hip'][1])/.35,0,1))
    for s,sd in(('L',-1),('R',1)): w=np.array(q[s]['wrist'],float); h=H['upperarm01.'+s]*[1,sd,1]; y=w[1]+d; q[s]['wrist']=(w[0],y,h[2]-np.sqrt(.514**2-(y-h[1])**2-(w[0]-h[0])**2))
    return q
ALT=dict(T=2.65,rows=_ctrip(.425,76,71,(.14,.60,.98,1.34,1.46,1.84,2.26,2.50)))
CDB=dict(T=3.00,rows=_ctrip(.428,73,66,(.18,.72,1.14,1.60,1.76,2.16,2.58,2.84)))
_chov=(.035,-.109,.030,84,80,84,-1,-3,2,.415,-.060,.300,18,30,8,-.80,.10,-.60)          # at the top the foot stays behind him in the air
CUL=dict(P=1.73,rows=[(0,*_chov),(.10,*_chov[:11],.290,*_chov[12:]),(.34,.105,-.107,.110,81,77,84,-1,-5,3,.560,-.260,.130,24,48,18,-.70,.25,-.68),(.54,.195,-.105,.215,78,74,84,-1,-6,4,.625,-.375,0,32,87,25,-.58,.36,-.74),(.84,*_cdown(.365,75,71,.265)),(.92,*_cdown(.365,75,71,.265)),(1.20,.190,-.105,.205,78,74,84,-1,-6,4,.625,-.375,0,32,87,25,-.58,.36,-.74),(1.40,.100,-.107,.100,81,77,84,-1,-5,3,.550,-.240,.140,24,46,18,-.70,.25,-.68),(1.62,*_chov[:11],.292,*_chov[12:])])
_wide=lambda hy,hx,pel,ch,hd=82:(hx,hy,0,pel,ch,hd,0,0,0,.0,.880,0,90,90,YAW+5,-1,.34,0)
LAT=dict(P=3.73,rows=[(0,*_cst),(.10,.008,-.022,0,90,90,87,0,0,0,0,AY,0,84,90,YAW,-1,KN[1],0),(.22,.010,.085,0,88,88,86,0,0,0,.004,.395,.075,93,93,YAW+9,-1,.53,0),(.33,.024,.235,.002,86,86,85.5,0,0,0,.002,.690,.068,97,97,YAW+10,-1,.56,0),(.42,.040,.385,0,83,83,85,0,0,0,0,.875,.003,99,99,YAW+9,-1,.56,0),(.50,.060,.450,0,80,80,85,0,0,0,0,.880,0,92,92,YAW+6,-1,.50,0),(.96,*_wide(.655,.200,58,58)),(1.06,*_wide(.655,.200,58,58)),(1.44,*_wide(.480,.105,75,76,84)),(1.60,.060,.385,0,83,83,85,0,0,0,0,.880,0,86,90,YAW+6,-1,.50,0),(1.80,.020,.100,0,88,88,86,0,0,0,.010,.480,.050,80,84,YAW+4,-1,.46,0),(1.98,.022,-.070,.008,89,88,86,0,-1,1,.090,.130,.060,66,74,YAW,-1,.36,-.06),
    (2.20,.085,-.109,.060,85,84,85,-1,-4,2,.370,-.170,.075,42,58,14,-.80,.27,-.42),(2.48,.190,-.104,.195,80,79,84,-1,-6,4,.630,-.385,0,33,88,25,-.60,.36,-.72),(2.90,*_cdown(.405,76,72)),(3.02,*_cdown(.405,76,72)),(3.32,.170,-.104,.165,81,80,84,-1,-6,4,.630,-.385,0,35,88,24,-.62,.34,-.70),(3.46,.075,-.109,.050,86,86,85,-1,-3,2,.360,-.160,.080,44,58,12,-.82,.25,-.38),(3.60,.020,-.080,.008,89,89,86.5,0,-1,0,.070,.070,.050,70,78,YAW,-1,.40,-.05),(3.69,.008,-.026,0,90,90,87,0,0,0,.002,AY,.002,86,90,YAW,-1,KN[1],0)])
MOVES.update({'alternating-curtsy-lunge':(_curtsies('curalt',ALT['rows'],ALT['T'],_atchin,'LR'),2*ALT['T']),'curtsy-lunges-dumbbell':(_curtsies('curdb',CDB['rows'],CDB['T'],_bells,'LR'),2*CDB['T']),
       'curtsy-lunges':(_curtsies('curhov',CUL['rows'],CUL['P'],_atchest),CUL['P']),'lateral-lunge-and-curtsy-lunge':(_curtsies('curlat',LAT['rows'],LAT['P'],_atchin),LAT['P'])})
# ------- the same with a jump: off the front leg, the other knee comes up in front of him
EXC=dict(P=1.75,reach=.838,off=1.08,on=1.46,z=1.008,land=.975,body=('hx','hy','pel','ch','hd','tp','tc','a'),foot=('lf','lt'),leg=('rx','ry','rh','rf','rt','ra','kx','ky','kz'))
def _explodes():
    """from landing on one leg down into the curtsy, and up off that leg. a: how far his arms are down beside him"""
    K=EXC; P=K['P']; g=9.81; T=K['on']-K['off']; v0=(K['land']-K['z'])/T+g/2*T; per=lambda n,r:_table(n,r,P)
    Z=CubicHermiteSpline([K['on']-P,1.60-P,0,.32,.58,.66,K['off']],[K['land'],.905,.880,.745,.530,.528,K['z']],[v0-g*T,-.20,-.24,-.80,-.10,.06,v0])
    z=lambda t:float(Z(t)) if t<=K['off'] else K['z']+v0*(t-K['off'])-g/2*(t-K['off'])**2 if t<K['on'] else float(Z(t-P))
    body=per(K['body'],[(0,.060,-.109,86,82,85,-3,2,.45),(.32,.170,-.106,79,75,84,-6,4,.04),(.58,.262,-.104,74,69,84,-7,5,0),(.68,.258,-.104,74,69,84,-7,5,.02),(.92,.100,-.107,82,82,86,-3,1,.62),(1.08,.030,-.109,89,91,88,0,-2,1),(1.27,.020,-.109,95,93,88,3,-4,1.06),(1.46,.022,-.109,90,89,87,0,-1,.98),(1.60,.045,-.109,86,84,85,-2,1,.72)])
    foot=per(K['foot'],[(0,90,90),(.86,90,90),(.98,76,90),(1.08,50,90),(1.16,40,58),(1.30,46,60),(1.42,62,78),(1.46,68,88),(1.54,90,90)])
    d_=_cdown(0,0,0); dn=d_[9:]; leg=per(K['leg'],[(0,.330,-.060,.235,24,40,14,-.80,.15,-.55),(.18,.480,-.200,.130,26,52,18,-.72,.24,-.66),(.33,.620,-.370,0,33,88,24,-.60,.36,-.74),(.60,*dn),(.70,*dn),(.84,.590,-.330,.010,32,80,22,-.66,.30,-.70),(.96,.300,-.010,.170,40,54,12,-.86,.20,-.35),(1.10,-.120,.120,.400,68,76,6,-1,.12,.10),(1.25,-.235,.125,.545,78,86,4,-1,.10,.30),(1.36,-.180,.120,.455,74,82,5,-1,.10,.16),(1.50,.070,.060,.235,50,60,8,-.94,.12,-.25),(1.62,.240,.000,.225,30,44,11,-.86,.13,-.48)])
    return z,body,foot,leg
def _swungarms(p,a):
    """from the fists in front of his chest (0) down and out beside him (1)"""
    g=_fistsat(p,(-.250,0,.120),.85,.95,-.75); H=solve2({**g,'L':dict(g['L']),'R':dict(g['R'])})[1]; a=max(a,0)
    for s,sd in(('L',-1),('R',1)):
        q=g[s]; sh=H['upperarm01.'+s]*[1,sd,1]; w0=np.array(q['wrist'],float)-sh; w1=np.array([.045,.215,-.455]); w=w0+(w1-w0)*a+np.sin(np.pi*min(a,1))*np.array([-.145,.110,.010]); n=np.linalg.norm(w); w*=min(1,.512/n); u=min(1,a)
        hf=np.array(q['hf'],float)*(1-u)+np.array([-.10,.35,-1.])*u+np.sin(np.pi*u)*np.array([-.5,.1,0]); hn=np.array(q['hn'],float)*(1-u)+np.array([.15,-.85,-.30])*u; q.update(wrist=tuple(sh+w),hf=tuple(hf),hn=tuple(hn),fist=.55-.40*u,pole=tuple(np.array(q['pole'],float)*(1-u)+np.array([.9,.5,-.1])*u),clav=(9-6*u,1-2*u))
    return g
def explosive_curtsy(t):
    if 'curexp' not in _L: _L['curexp']=_explodes()
    K=EXC; t=t%K['P']; z,body,foot,leg=_L['curexp']; b,f,l=({n:float(g(t)) for n,g in d.items()} for d in(body,foot,leg)); hz=z(t)
    p=dict(hip=(AX+b['hx'],hz),y=b['hy'],pelvis=b['pel'],chest=b['ch'],head=b['hd'],rollc=0,rollp=0,twp=b['tp'],twc=b['tc'],clav=(1,-1.2),palm=(0,-1,0),turn=14,flat=0,rel=0,wrist=(AX,.3,.9),pole=(1,.35,0),ankle=(0,0,0),foot=90,toe=90,yaw=0,knee=KN)
    p['L']=dict(ball(f['lf'],f['lt'],0,AX,AY,YAW,knee=(-1,KN[1]-.10,0))); p['R']=dict(ball(l['rf'],l['rt'],max(0,l['rh']),AX+l['rx'],l['ry'],l['ra'],knee=(l['kx'],l['ky'],l['kz']))); h=solve2({**p,'L':dict(p['L']),'R':dict(p['R'])})[1]['upperleg01.L']; u=(t-K['off'])/(K['on']-K['off'])
    if 0<u<1:          # in the air his foot hangs under him, as far down as his leg is long
        an=np.array(p['L']['ankle'],float); r=K['reach']+(.862-K['reach'])*np.sin(np.pi*u)**.8; p['L']['ankle']=(an[0],an[1],h[2]-np.sqrt(r*r-(an[0]-h[0])**2-(an[1]+h[1])**2))
    return _swungarms(p,b['a'])
MOVES.update({'explosive-curtsy-lunges':(explosive_curtsy,EXC['P'])})
# ------- the positions they start from: heels on the box, hips just off the floor; on the bench, holding on to it behind his head, legs up
def _toboxreverse():
    """from sitting his feet step out, his hips come forward, and one heel after the other goes up onto the box"""
    a=key(_sitting()); T=key(_eraise(0)); m=key(_eraise(.16)); own,on=_own(a,'L'),_own(T,'L'); S=lambda q,l,r:_step(_step(q,'L',**l),'R',**r); fl=lambda x,h=0,f=90:ball(f,f,h,x,.135,10,knee=(-1,.25,.8)); near=fl(.060)
    up=dict(ankle=(-.085,.115,.420),foot=132,toe=134,yaw=7,knee=(-1,.10,1)); ov=dict(ankle=(-.265,.105,.680),foot=160,toe=162,yaw=6,knee=(-.8,.08,1)); h=lambda u:lerp(a,m,u)
    return [0,.05,.24,.42,.60,.78,1.02,1.20,1.38,1.54,1.74,1.92,2.08,2.38,2.45],[a,a,S(a,fl(.17,.055,96),own),S(h(.12),near,own),S(h(.35),near,fl(.17,.055,96)),S(h(.60),near,near),S(m,near,near),S(m,up,near),S(m,ov,near),S(m,on,near),S(m,on,up),S(m,on,ov),S(m,on,on),T,T]
to_box_reverse=_bound(_toboxreverse,'tobxr')
def _tobenchhold():
    """he sits down on the end of the bench, lies back, takes hold of it behind his head and brings his legs up"""
    st=both(STAND0); T=key(_dragonhips(0)); f=dict(ball(90,90)); fk=lambda u:{**f,'knee':tuple(np.array(KN,float)*(1-u)+np.array([-1,.36,.9])*u)}
    sq=key(dict(hip=(.520,.745),pelvis=66,chest=60,head=72,clav=(3,0),wrist=(.300,.255,.700),turn=0,flat=.2,rel=0,palm=(0,-1,0),pole=(1,.5,-.1),**fk(.2))); on=key(dict(hip=(.655,.546),pelvis=84,chest=82,head=84,clav=(2,0),wrist=(.420,.240,.640),turn=0,flat=.3,rel=0,palm=(0,-.6,-.8),pole=(.8,.7,-.2),**fk(.6)))
    b1=key(dict(hip=(.662,.547),pelvis=132,chest=126,head=112,clav=(0,0),wrist=(.560,.300,.840),flat=0,rel=0,turn=0,palm=(0,-1,0),hx=.7,hf=(-.75,0,.65),hn=(-.5,-.5,-.6),fist=.15,pole=(.2,.9,-.7),**fk(1.)))
    lie=dict(hip=(float(T['hip'][0]),.546),pelvis=182,chest=177,head=171,flat=0,rel=0,turn=14,palm=(0,-1,0),**fk(1.)); b2=key({**lie,'clav':(0,4),'wrist':(1.060,.310,.960),'hx':1,'hf':(.10,0,1.),'hn':(-.6,-.8,0),'fist':.2,'pole':(-.3,1,-.5)}); b3=key({**lie,'clav':(3,16),'wrist':(1.440,.265,.800),'hx':1,'hf':(.85,-.15,.10),'hn':(-.1,-1.,-.2),'fist':.2,'pole':(-.4,.9,.5)})
    b4=both(b3); w=key(_dragonhips(0))
    for s in 'LR': b4[s]={**w[s],**{k:b3[s][k] for k in('ankle','foot','toe','yaw','knee')}}
    b4['head']=173.; tuck=key(_legsat({k:v for k,v in {**_dragonhips(0)}.items() if k not in('L','R')},both=(99,112,14),y=.078))
    return [0,.06,.46,.86,.94,1.30,1.64,1.98,2.26,2.36,2.66,2.98,3.05],[st,st,sq,on,on,b1,b2,b3,b4,b4,tuck,T,T]
to_bench_hold=_bound(_tobenchhold,'tobho')
MOVES.update({'to-box-reverse':(to_box_reverse,2.45),'to-bench-hold':(to_bench_hold,3.05)})
def _tobent():
    """from flat one knee after the other comes up until his thighs are upright and his shins level"""
    a,b=key(_onback()),key(_hiproll(0)); m=lerp(a,b,.5)
    for s,u in(('L',.66),('R',.36)): c=key(_legsat({k:v for k,v in _hiproll(0).items() if k not in('L','R')},both=(4+86*u,2+83*u+30*u*(1-u),22-18*u),y=.080)); m[s].update(_own(c,s))
    return Keys([0,.04,.40,.76,.80],[a,a,m,b,b])
MOVES.update({'to-legs-bent':(_once('tobent',_tobent),.80)})
