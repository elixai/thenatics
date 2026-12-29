# ================================================================= the Whole Body workout
from scipy.interpolate import PchipInterpolator, CubicHermiteSpline
def _paths(q,pre=()):
    out=[]
    for k in sorted(q):
        if k.startswith('_'): continue
        out+=_paths(q[k],pre+(k,)) if isinstance(q[k],dict) else [(pre+(k,),np.shape(q[k]))]
    return out
def _get(q,p):
    for k in p: q=q[k]
    return np.ravel(np.asarray(q,float))
class Keys:
    """smooth motion through poses, with no overshoot, so whatever is planted stays planted"""
    def __init__(s,ts,ks,loop=None):
        ks=[key(k) for k in ks]; s.p=_paths(ks[0]); V=np.array([np.concatenate([_get(k,p) for p,_ in s.p]) for k in ks]); ts=np.array(ts,float)
        if loop: ts=np.r_[ts-loop,ts,ts+loop]; V=np.vstack([V,V,V])
        else: ts=np.r_[ts[0]-1,ts,ts[-1]+1]; V=np.vstack([V[:1],V,V[-1:]])
        s.f=PchipInterpolator(ts,V)
    def __call__(s,t):
        v=s.f(t); q={}; i=0
        for p,sh in s.p:
            n=int(np.prod(sh)) if sh else 1; x=v[i:i+n] if sh else float(v[i]); i+=n; d=q
            for k in p[:-1]: d=d.setdefault(k,{})
            d[p[-1]]=x
        return q
def flip(q):
    """the same pose on the other side"""
    q=dict(q); q['L'],q['R']=q['R'],q['L']
    for k in('rollc','rollp','y'): q[k]=-q.get(k,0)
    return q
def both(q,**k): return {**q,'L':{**q['L'],**k},'R':{**q['R'],**k}}
def one(q,s,**k): return {**q,s:{**q[s],**k}}
def ball(foot=90,toe=90,h=0,x=AX,y=AY,yaw=YAW,knee=None):
    """a standing foot that rolls over its toes: the toes stay where they are when the heel comes up; h lifts it off the floor"""
    c,s_=np.cos(np.radians(yaw)),np.sin(np.radians(yaw)); t0=tip(90,90,'L')*1; t1=tip(foot,toe,'L'); d=t0-t1; z=-shoe(foot,toe,'L')[1]-mo.SINK*(h<=0)+h
    return dict(ankle=(x+d*c,y-d*s_,z),foot=foot,toe=toe,yaw=yaw,knee=KN if knee is None else knee)
LEG=.8690
def stance(hip,x,y,toe=88,yaw=0,reach=.998,hy=.109,lo=28,hi=90):
    """a planted forefoot with the heel wherever a nearly straight leg puts it"""
    f=lambda a:np.linalg.norm(np.array(ball(a,toe,0,x,y,yaw)['ankle'])-[hip[0],hy,hip[1]])-LEG*reach
    if f(hi)<0: return ball(hi,toe,0,x,y,yaw)
    for _ in range(18):
        m=(lo+hi)/2; lo,hi=(lo,m) if f(m)<0 and f(lo)>0 else ((m,hi) if f(m)<0 else (lo,m))
    return ball((lo+hi)/2,toe,0,x,y,yaw)
def hang(sd,r=.505,back=.03): return (back,sd,-np.sqrt(r*r-sd*sd-back*back))
STAND0=key(stand(0))
base=lambda hip,pelvis,chest,head,clav=(2,-1),**k:{**dict(hip=hip,pelvis=pelvis,chest=chest,head=head,clav=clav,pole=(1,.35,0),palm=(-.2,-1,0),flat=0,turn=14,wrist=(0,.3,.9),wr=hang(.11),rel=1),**k}
# ---------------------------------------------------------------- jumping jacks
def jacks(t,D=1.2):
    T=D; tk=np.array([0,.10,.30,.50,.60,.70,.90,1.10]); per=lambda v:float(PchipInterpolator(np.r_[tk-T,tk,tk+T],np.r_[v,v,v])(t))
    z=per([.925,.982,1.020,.922,.868,.922,1.012,.982]); ft=per([83,66,56,70,87,68,56,68]); h=per([0,0,.050,0,0,0,.050,0]); sp=seg(t,.08,.52)-seg(t,.68,1.12)
    y=.105+(.405-.105)*sp; yaw=13+11*sp; a=.5-.5*np.cos(2*np.pi*t/T); a=a+.10*np.sin(2*np.pi*a)*-.5; th=np.radians(9+176*a)
    f=ball(ft,90,max(h,0),AX,y,yaw,knee=(-1,.24+.30*sp,0)); lift=np.clip((th-.6)/2.2,0,1)
    r=.500-.03*np.sin(np.pi*a)-.018*a**4; q=base((AX+.012,z),90,89,89-1*a,clav=(1,-1+27*lift**1.3)); u=np.array([-.05-.10*np.sin(th),np.sin(th),-np.cos(th)]); u/=np.linalg.norm(u)
    b=np.clip(a*1.6,0,1); q.update(wr=tuple(u*r),pole=tuple((1-b)*np.array([1,.35,0])+b*np.array([.30,-np.cos(th),-np.sin(th)])),palm=(-np.clip(np.sin(th),.25*a,1),-abs(np.cos(th))-.05,0),**f); return q
# ---------------------------------------------------------------- jump squats
JS=dict(D=1.56,off=1.12,G=9.81)
def _js():
    A=lambda **k:k; up=dict(wr=(.10,.17,-.455),pole=(1,.35,0),palm=(-.2,-1,0),fist=.55); fr=dict(wr=(-.255,-.105,-.030),pole=(.25,.75,-1),palm=(.1,-1,0),fist=.85)
    mid=dict(wr=(-.12,.10,-.40),pole=(1,.5,-.3),palm=(0,-1,0),fist=.7)
    K=[(0,base((AX+.02,.999),88,87,88,**ball(62,90),**up)),(.17,base((AX+.075,.84),76,80,86,**ball(89,90),**{**up,'wr':(.02,.17,-.46)})),(.40,base((AX+.175,.585),54,64,80,clav=(6,1),**ball(90,90),**mid)),
       (.60,base((AX+.205,.478),48,57,77,clav=(10,2),**ball(90,90),**fr)),(.74,base((AX+.205,.480),48,57,77,clav=(10,2),**ball(90,90),**fr)),(.93,base((AX+.12,.72),64,70,84,clav=(3,0),**ball(90,90),**{**up,'wr':(.02,.15,-.45)})),
       (1.12,base((AX+.01,1.003),88,89,91,**ball(60,90),**{**up,'wr':(.16,.17,-.43)})),(1.34,base((AX+.005,1.2),89,90,89,**ball(52,84,.2),**{**up,'wr':(.06,.22,-.43)}))]
    return Keys([k[0] for k in K],[k[1] for k in K],JS['D'])
def jump_squats(t):
    if 'k' not in JS:
        JS['k']=_js(); fl=JS['D']-JS['off']; v=JS['G']*fl/2; JS['v']=v; z1=1.003; JS['z']=CubicHermiteSpline([0,.17,.40,.60,.74,.93,1.12],[z1,.80,.565,.478,.480,.72,z1],[-v*.92,-1.35,-.75,-.12,.10,1.75,v*.75])
    t=t%JS['D']; q=JS['k'](t); off=JS['off']
    if t<=off: z=float(JS['z'](t)); q['hip'][1]=z
    else:
        u=t-off; fl=JS['D']-off; z=1.003+JS['v']*u-JS['G']/2*u*u; q['hip'][1]=z; w=np.sin(np.pi*u/fl); f=ball(61-11*w,90-6*w,max(z-1.003,0)*(1-.02)+1e-6,AX,AY,YAW)
        for s in 'LR': q[s].update({k:np.array(v,float) for k,v in f.items()})
    return q
# ---------------------------------------------------------------- mountain climbers
def climb(t,D=1.36):
    p=pushup(0); h=D/2; t=t%D; pulse=lambda u:seg(u,.0,.31)-seg(u,.37,.68) if 0<=u<=.68 else 0
    d={'L':pulse(t),'R':pulse(t-h if t>=h else t+D-h if t+D-h<=.68 else -1)}; b=max(d.values()); p['S']=(p['S'][0]-.004*b,p['S'][1]-.002*b); p['pelvis']=p['pelvis']-1.5+3.0*b; p['chest']+=-.5
    base_=planted(XP,80)
    p['rollp']=3.0*(d['R']-d['L'])
    def f(hp,L,s):
        an,ft,tt=base_(hp,L,s); u=d[s]; B=np.array([hp[0]+.010,(-1 if s=='L' else 1)*.118,.248]); m=an*(1-u)+B*u; m=m+np.array([0,0,.040*np.sin(np.pi*u)]); return m,ft+(12-ft)*u-26*np.sin(np.pi*u)*(1-u*.5),tt+(20-tt)*min(1,u*1.6)
    p['ankle']=f; p['knee']=(-.05-.95*0,0.05,-1)
    p['L']=dict(knee=(-1.6*d['L'],.10*d['L'],-1)); p['R']=dict(knee=(-1.6*d['R'],.10*d['R'],-1)); return p
# ---------------------------------------------------------------- forearm plank
EX=-.105; EZ=.047; WF=.041; FIST=dict(flat=0,fist=1,hx=1,hf=(-1,-.03,-.02),hn=(0,-1,-.04))
def low(y0=.205,y1=.205,sz=.297,sx=None):
    p=dict(S=(EX+.004 if sx is None else sx,sz),chest=4.5,pelvis=4.0,head=17,clav=(7,-2),pole=(1,.0,-1.02),wrist=(EX-.264,y1,WF),turn=14,palm=(0,-1,0),knee=(0,0,-1),yaw=0,**FIST); p['hf']=(-1,(y1-y0)/.264-.03,-.02); p['hn']=(-(y1-y0)/.264*-1*-1,-1,-.04)
    p['ankle']=planted(XP,72); return p
HANDS=dict(wrist=(0,.275,WH),pole=(1,.12,.02),flat=1,fist=0,hx=0,turn=14,palm=(0,-1,0))
FORE=dict(wrist=(EX-.264,.205,WF),pole=(1,0,-1.02),turn=14,palm=(0,-1,0),**FIST)
def _half(s,hold=0):
    """weight on one forearm and one hand"""
    sg=1 if s=='L' else -1; o='R' if s=='L' else 'L'
    p=dict(S=(EX+.012,.381),chest=9.5,pelvis=8.5,head=20,clav=(9,0),rollc=21*sg,rollp=9*sg,palm=(0,-1,0),knee=(0,0,-1),yaw=0,flat=0,turn=14,pole=(1,0,0),wrist=(0,0,0)); p[s]=dict(FORE,clav=(7,2)); p[o]=dict(HANDS,pole=(1,.30,.10),clav=(8,-4)); p['ankle']=planted(XP,76); return p
_L={}
def _lift(q,s,a,b,t,x=0,z=.055):
    """the arm that is moving comes off the floor on its way"""
    u=(t-a)/(b-a)
    if 0<u<1: w=np.array(q[s]['wrist'],float); w[2]+=z*np.sin(np.pi*u)**1.2; w[0]+=x*np.sin(np.pi*u); q[s]['wrist']=w
    return q
def low_high(t,D=5.2):
    if 'k' not in _L:
        hi=pushup(0); lo=low(); a,b=_half('L'),_half('R'); _L['k']=Keys([0,.10,.62,.70,1.18,1.42,1.96,2.02,2.52],[hi,hi,a,a,lo,lo,b,b,hi],None)
    m=t>=D/2; u=t-D/2 if m else t; q=_L['k'](u)
    q=_lift(q,'L',.10,.62,u); q=_lift(q,'R',.70,1.18,u); q=_lift(q,'L',1.42,1.96,u); q=_lift(q,'R',2.02,2.52,u)
    return flip(q) if m else q
def low_in(t,D=1.3):
    """high plank down to the forearms"""
    q=low_high(min(t,1.30)); c=seg(t,.72,1.25); 
    for s in 'LR':
        w=np.array(q[s]['wrist'],float); w[1]+=(.075-.205)*c; q[s]['wrist']=w; q[s]['hf']=np.array(q[s]['hf'])+np.array([0,-.49*c,0])
    return q
def _k2e(s='L'):
    p=low(.205,.075,.297); sg=1 if s=='L' else -1; o='R' if s=='L' else 'L'; f=planted(XP,72); p['pelvis']=1.5; p['chest']=-10; p['head']=5; p['rollp']=-5*sg; p['rollc']=0
    p[s]=dict(knee=(-1,.50,-.55))
    def g(hp,L,q):
        if q==o: return f(hp,L,q)
        return np.array([hp[0]+.075,-sg*.300,.262]),-6,10
    p['ankle']=g; p=key(p); p[s]['yaw']=26; return p
def knees_elbow(t,D=3.2):
    if 'e' not in _L: lo=key(low(.205,.075)); a=_k2e('L'); m=lerp(lo,a,.45); m['L']['knee']=(-.45,1,-.28); m['pelvis']+=2.0; m['hip']=np.array(m['hip'])+[0,.003]; _L['e']=Keys([0,.12,.40,.72,.86,1.18,1.46],[lo,lo,m,a,a,m,lo])
    m=t>=D/2; u=t-D/2 if m else t; q=_L['e'](u); w=np.clip((u-.12)/.60,0,1) if u<.8 else np.clip((1.46-u)/.60,0,1); a=np.array(q['L']['ankle'],float); a[2]+=.045*np.sin(np.pi*w); q['L']['ankle']=a; q['L']['foot']-=22*np.sin(np.pi*w)
    return flip(q) if m else q
# ---------------------------------------------------------------- half burpees
def _hb():
    rd=base((AX+.150,.545),30,42,68,clav=(8,1),wr=(-.235,.02,-.235),pole=(1,.45,-.35),palm=(0,-1,0),fist=.8,**ball(90,90,yaw=YAW,knee=(-1,.40,0)))
    dip=base((AX+.150,.640),12,14,42,clav=(10,2),wr=(-.10,.03,-.43),pole=(1,.35,0),palm=(-.5,-.8,0),**ball(84,90,knee=(-1,.40,0)))
    cr=crouch(); cr.update(**ball(70,90,knee=(-1,.42,0))); hp=pushup(0); bt=pushup(1.42)
    air=dict(crouch(),hip=(.405,.690),pelvis=-10,chest=-22,head=0); air.update(ankle=(.70,.130,.315),foot=26,toe=26,yaw=6,knee=(-1,.2,-.6))
    ext=key(hp); ext['hip']=np.array(ext['hip'])+[.004,.040]; ext['pelvis']-=5; ext['chest']-=3; ext=both(ext,ankle=(1.150,.100,.300),foot=16,toe=50,knee=(-.2,0,-1),pole=(1,.3,.1))
    cat=key(hp); cat['hip']=np.array(cat['hip'])+[-.006,-.055]; cat['pelvis']-=1; cat['chest']-=4; b2=both(cat,pole=(1,.55,.2))
    pk=dict(S=(-.060,.500),chest=9,pelvis=5,head=17,clav=(9,0),pole=(1,.35,.10),wrist=(0,.275,WH),turn=14,**FL); pk['ankle']=planted(XP,80)
    pkk=dict(S=(-.040,.546),chest=-4,pelvis=-10,head=9,clav=(12,2),pole=(1,.12,.02),wrist=(0,.275,WH),turn=14,**FL); pkk['ankle']=planted(XP,86)
    a2=dict(air,hip=(.375,.745),pelvis=-20,chest=-26,head=-2); a2.update(ankle=(.72,.130,.270),foot=34,toe=34)
    return Keys([0,.12,.34,.50,.58,.78,.92,1.02,1.26,1.36,1.62,1.78,1.97,2.16,2.24,2.62],[rd,rd,dip,cr,cr,air,ext,b2,bt,bt,pk,pkk,a2,cr,cr,rd],2.70)
def _planted(q):
    """toes stay on one spot while they carry weight"""
    f=planted(XP,float(q['L']['toe'])); p={k:v for k,v in q.items() if k[0]!='_'}
    for s in 'LR': p[s]={**q[s]}; p[s].pop('ankle')
    p['ankle']=f; return key(p)
def half_burpees(t):
    if 'h' not in _L: _L['h']=_hb()
    q=_L['h'](t)
    return _planted(q) if 1.02<t<1.78 else q
# ---------------------------------------------------------------- pike push-ups
PKX=.905
def _pike(S,chest,head,pole,clav,pel=None):
    p=dict(S=S,chest=chest,pelvis=chest if pel is None else pel,head=head,clav=clav,pole=pole,wrist=(0,.275,WH),turn=14,palm=(0,-1,0),flat=1,knee=(-1,0,0),yaw=0,ankle=(PKX,.11,.15),foot=60,toe=88)
    H=solve2(p)[1]; h=(H['upperleg01.L']+H['upperleg01.R'])/2; f=stance((h[0],h[2]),PKX,.11); f['knee']=(-1,.05,0); p.update(f); return p
def pike(t,D=3.0):
    if 'p' not in _L:
        up=_pike((.125,.532),-52,-58,(1,.25,.1),(8,10),-50); bt=_pike((-.022,.318),-60,-46,(1,.62,.25),(2,8),-55); _L['p']=Keys([0,.22,1.40,1.56,2.70],[up,up,bt,bt,up],D); _L['pu'],_L['pb']=up,bt
    d=seg(t,.22,1.40)-seg(t,1.56,2.72); u,b=_L['pu'],_L['pb']; m=lambda k:tuple(np.array(u[k],float)*(1-d)+np.array(b[k],float)*d) if np.ndim(u[k]) else u[k]*(1-d)+b[k]*d
    return _pike(m('S'),m('chest'),m('head'),m('pole'),m('clav'),m('pelvis'))
def pike_in(t,D=1.0):
    """from the high plank the feet hop in and the hips go up"""
    if 'i' not in _L:
        pike(0); a=key(pushup(0)); b=key(_L['pu']); m=lerp(a,b,.52)
        for s in 'LR': m[s]['ankle']=np.array(m[s]['ankle'])+[0,0,.075]; m[s]['foot']=30; m[s]['toe']=34
        _L['i']=Keys([0,.10,.45,.82,1.0],[a,a,m,b,b])
    return _L['i'](t)
# ---------------------------------------------------------------- tuck L-sit on two low bars
PX,PY,PZ=.215,.270,.150
def _on(th=48,r=.019):
    """wrist and hand direction for a hand closed over a bar that runs front to back"""
    c,s_=np.cos(np.radians(th)),np.sin(np.radians(th)); hf=np.array([0,c,-s_]); hn=np.array([0,-s_,-c]); w=np.array([PX,PY,PZ])-hf*.072-hn*(.016+r); return dict(wrist=tuple(w),hf=tuple(hf),hn=tuple(hn),hx=1,grip=1,flat=0,rel=0)
def _tuck(br=0,sh=0):
    g=_on(); w=np.array(g['wrist']); sx=PX+.004+sh; z=w[2]+np.sqrt(.5185**2-(w[1]-.207)**2)-.002
    return dict(S=(sx,z+.0015*br),pelvis=94,chest=79+.6*br,head=86,clav=(5,-13),pole=(1,.25,0),palm=(0,-1,0),turn=14,ankle=(-.045+sh,.075,.180+.002*br),foot=84,toe=84,yaw=3,knee=(-1,.06,1.0),**g)
def tuck(t,D=4.0):
    br=np.sin(2*np.pi*t/D); return _tuck(br+.35*np.sin(2*np.pi*t*7/D),.0012*np.sin(2*np.pi*t*3/D))
def _mount():
    st=STAND0; g=_on(); f=ball(90,90,knee=(-1,.30,0))
    be=base((AX+.165,.60),38,34,60,clav=(8,1),pole=(1,.35,.0),**{**f,'wr':(0,0,0)}); be.update(g); be['wrist']=tuple(np.array(g['wrist'])+[0,-.005,.17]); be['grip']=.25; be['hx']=.8
    cr=dict(hip=(AX+.165,.400),pelvis=36,chest=41,head=66,clav=(8,2),pole=(1,.30,0),palm=(0,-1,0),turn=14,**g,**ball(76,90,knee=(-1,.24,0)))
    su=dict(S=(PX-.02,g['wrist'][2]+.506),pelvis=66,chest=66,head=80,clav=(5,-9),pole=(1,.25,0),palm=(0,-1,0),turn=14,**g,**ball(58,90,knee=(-1,.16,.1)))
    li=dict(_tuck(),S=(PX-.012,g['wrist'][2]+.512),pelvis=82,chest=73,head=82,ankle=(.13,.105,.165),foot=62,toe=66,yaw=8,knee=(-1,.10,.5))
    return Keys([0,.62,.92,1.10,1.62,2.02,2.45,2.6],[st,be,cr,cr,su,li,_tuck(),_tuck()])
def mount(t,D=2.6):
    if 'm' not in _L: _L['m']=_mount()
    return _L['m'](t)
# ---------------------------------------------------------------- jump pull-ups
BAR=(.245,2.215); BY=.300
def _bar(tilt=0):
    a=np.radians(tilt); hf=np.array([np.sin(a),0,np.cos(a)]); hn=np.array([-np.cos(a),0,np.sin(a)]); w=np.array([BAR[0],BY,BAR[1]])-hf*.076-hn*.032; return dict(wrist=tuple(w),hf=tuple(hf),hn=tuple(hn),hx=1,grip=1,flat=0,rel=0)
def _jp():
    st=STAND0; air=lambda x,y,z,f=56:dict(ankle=(x,y,z),foot=f,toe=f+14,yaw=10,knee=(-1,.2,0)); g=_bar(); wz=g['wrist'][2]
    dp=base((AX+.105,.80),66,68,96,clav=(1,-2),**ball(90,90),**{'wr':(.20,.20,-.40),'pole':(1,.35,0),'palm':(-.3,-1,0)})
    sw=base((AX+.050,.915),80,82,101,clav=(2,8),**ball(84,90),**{'wr':(-.10,.40,-.20),'pole':(.7,.2,-1),'palm':(-1,-.3,-.3)})
    to=base((AX-.005,1.003),88,91,104,clav=(4,18),**ball(60,90),**{'wr':(-.26,.13,.27),'pole':(-.3,.9,-.6),'palm':(-1,-.3,0)}); to.update(hf=g['hf'],hn=g['hn'],hx=.5)
    up=lambda S,pel,ch,hd,cl,pole,an,til=0:dict(S=S,pelvis=pel,chest=ch,head=hd,clav=cl,pole=pole,palm=(-1,0,0),turn=14,**_bar(til),**an)
    gr=up((BAR[0]+.060,wz-.470),92,93,110,(3,20),(-.35,.75,-.5),air(AX+.03,.125,.33)); 
    tp=up((BAR[0]+.150,wz-.115),98,101,112,(-7,-7),(-.25,.62,-1),air(AX+.055,.115,.74,50),4)
    hg=up((BAR[0]+.040,wz-.516),91,92,96,(3,25),(-.2,.9,-.4),air(AX+.02,.120,.262))
    rl=base((AX-.005,1.045),90,91,95,clav=(3,18),**ball(58,86,.042),**{'wr':(-.20,.27,.34),'pole':(-.2,.9,-.7),'palm':(-1,-.3,0)}); rl.update(hf=g['hf'],hn=g['hn'],hx=.5,grip=.25)
    ld=base((AX+.01,1.000),88,90,92,clav=(2,6),**ball(62,90),**{'wr':(-.17,.43,.05),'pole':(.4,.3,-1),'palm':(-.6,-.3,-.8)})
    ab=base((AX+.090,.830),72,76,90,clav=(2,0),**ball(90,90),**{'wr':(-.08,.32,-.36),'pole':(1,.4,-.2),'palm':(-.4,-1,0)})
    return Keys([0,.12,.44,.61,.75,.92,1.36,1.52,2.30,2.36,2.47,2.56,2.74,3.14],[st,st,dp,sw,to,gr,tp,tp,hg,hg,rl,ld,ab,st],3.20)
def jump_pullups(t):
    if 'j' not in _L: _L['j']=_jp()
    return _L['j'](t)
# ---------------------------------------------------------------- burpees: chest to the floor, then a tuck jump
BP=dict(D=3.40,off=2.90,z=1.0,G=9.81)
def _bp():
    fr=dict(wr=(-.250,-.055,.030),pole=(.35,.75,-.8),palm=(.1,-1,0),fist=.8)
    ld=base((AX+.015,BP['z']),86,80,82,clav=(5,2),**ball(62,90),**fr); ab=base((AX+.095,.800),66,60,74,clav=(6,1),**ball(88,90),**{**fr,'wr':(-.250,-.030,-.080)})
    rd=base((AX+.150,.560),32,42,66,clav=(8,1),wr=(-.235,.02,-.235),pole=(1,.45,-.35),palm=(0,-1,0),fist=.8,**ball(90,90,knee=(-1,.40,0)))
    up=base((AX+.140,.600),44,50,78,clav=(4,1),wr=(-.200,.02,-.300),pole=(1,.45,-.35),palm=(0,-1,0),fist=.7,**ball(90,90,knee=(-1,.40,0)))
    to=base((AX+.010,BP['z']),86,84,88,clav=(6,14),wr=(-.330,-.020,.170),pole=(.1,.8,-.8),palm=(.1,-1,0),fist=.6,**ball(60,90))
    tk=base((AX+.050,1.30),66,58,76,clav=(8,4),wr=(-.270,-.050,-.010),pole=(.3,.75,-.8),palm=(.1,-1,0),fist=.8,ankle=(AX-.140,.135,1.000),foot=64,toe=68,yaw=8,knee=(-1,.16,.6))
    dn=base((AX+.030,1.16),80,74,80,clav=(6,3),wr=(-.260,-.050,.015),pole=(.35,.75,-.8),palm=(.1,-1,0),fist=.8,ankle=(AX+.010,.155,.350),foot=60,toe=74,yaw=16,knee=(-1,.35,.1))
    h=_hb(); at=lambda t:h(t)                       # everything on the floor is the half burpee
    ts=[.60,.74,.82,1.02,1.16,1.26,1.50,1.60,1.86,2.02,2.21,2.40,2.47]; hs=[.34,.50,.58,.78,.92,1.02,1.26,1.36,1.62,1.78,1.97,2.16,2.24]
    return Keys([0,.16,.42]+ts+[2.69,2.90,3.15,3.31],[ld,ab,rd]+[at(x) for x in hs]+[up,to,tk,dn],BP['D'])
def burpees(t):
    if 'b' not in _L: _L['b']=_bp()
    t=t%BP['D']; q=_L['b'](t)
    if 1.26<t<2.02: return _planted(q)
    if t>BP['off']:                                 # in the air: gravity decides, and the hips drop a little as the knees come up
        u=t-BP['off']; T=BP['D']-BP['off']; q['hip'][1]=BP['z']+BP['G']*T/2*u-BP['G']/2*u*u-.05*np.sin(np.pi*u/T)**2
    return q
# ---------------------------------------------------------------- running in place
def _run(t,D,swing,pitch,poleup,arms,body):
    """Two light steps from ball of foot to ball of foot. swing: where the ankle goes, from the hip, while that leg is in the air."""
    ON=.46; h=D/2; o=2*np.pi*(t/D); z=.950+.022*np.cos(2*o-4*np.pi*.48); hip=(AX+.006,z); q=base(hip,*body,clav=(2,-1)); q.update(rollp=2.2*np.sin(o+.35),rollc=-1.2*np.sin(o+.35))
    for s,ph in(('L',(t/D)%1),('R',(t/D+.5)%1)):
        F=lambda a:ball(a,90,0,AX,.105,8,knee=(-1,.12,0)); a0,a1=F(58),F(70)
        if ph<=ON: d=F(float(PchipInterpolator([0,.12,.24,.36,ON],[70,84,86,76,58])(ph)))
        else:
            k=[ON]+[x for x,_ in swing]+[1.0]; P=[np.array(a0['ankle'])]+[np.array([hip[0]+v[0],v[1],hip[1]+v[2]]) for _,v in swing]+[np.array(a1['ankle'])]
            an=PchipInterpolator(k,np.array(P))(ph); ft=float(PchipInterpolator(k,[58]+pitch+[70])(ph)); w=np.sin(np.pi*(ph-ON)/(1-ON))**1.0
            d=dict(ankle=tuple(an),foot=ft,toe=ft+(90-58)*max(0,1-(ph-ON)/.10)+(90-70)*max(0,1-(1-ph)/.10),yaw=8*(1-w)+3*w,knee=tuple(np.array([-1,.12,0])*(1-w)+np.array(poleup)*w))
        q[s]={**d,**arms(s,ph,o)}
    return q
def butt_kicks(t,D=.92):
    """arms loose at his sides, heels up to the glutes, thighs pointing down"""
    swing=[(.57,(.215,.100,-.590)),(.73,(.178,.098,-.060)),(.88,(.150,.102,-.560))]
    def arms(s,ph,o):
        a=np.sin(o+(0 if s=='L' else np.pi)); return dict(wr=(-.020-.075*a,.120,-.478),pole=(1,.40,0),palm=(-.15,-1,0),fist=.35)
    return _run(t,D,swing,[-2,-72,8],(-.30,.05,-1),arms,(88,86,84))
def high_knees(t,D=.94):
    """palms held at waist height, each knee comes up to tap one"""
    swing=[(.57,(-.040,.104,-.560)),(.73,(-.345,.112,-.402)),(.87,(-.170,.106,-.600))]
    def arms(s,ph,o):
        hit=np.exp(-((ph-.725)/.075)**2); return dict(wr=(-.262,-.085,-.280-.005*hit),pole=(1,.42,-.9),hx=1,hf=(-1,-.12,-.02),hn=(-.02,0,-1),palm=(0,-.3,-1))
    return _run(t,D,swing,[58,76,84],(-1,.10,.35),arms,(91,89,86))
# ---------------------------------------------------------------- switching mountain climbers: both feet swap places in one hop
def _swp(front='L',dz=0,air=False):
    """hands planted, one foot under him and the other far back"""
    x=-.050; z=WH+np.sqrt(.525**2-x*x-.07**2)*.997; p=dict(S=(x,z),chest=4.5-3*dz/.03,pelvis=-3.5-4*dz/.03,head=16,clav=(12,0),pole=(1,.12,.02),wrist=(0,.275,WH),turn=14,**FL); o='R' if front=='L' else 'L'
    if air: p.update(ankle=(0,0,0),foot=40,toe=48); p[front]=dict(ankle=(.735,.098,.330),foot=34,toe=42,knee=(-1,.10,-.5)); p[o]=dict(ankle=(.805,.098,.300),foot=30,toe=38,knee=(-1,.10,-.6)); return p
    fr=ball(56,88,0,.500,.100,0); b=planted(XP,78); sg=1 if front=='L' else -1; a=np.array(fr['ankle'])*[1,-sg,1]
    p['ankle']=lambda hp,L,q:(a,fr['foot'],fr['toe']) if q==front else b(hp,L,q)
    p[front]=dict(knee=(-1,.12,-.35)); p[o]=dict(knee=(0,.04,-1)); return p
def switch_climb(t,D=1.04):
    h=D/2
    if 'w' not in _L:
        A,B,M=key(_swp()),key(_swp(dz=-.03)),key(_swp(dz=.05,air=True)); _L['w']=Keys([0,.11,.27,.395,h],[A,B,A,M,flip(A)])
    t=t%D; m=t>=h; u=t-h if m else t; q=_L['w'](u)
    if u<=.27:                                      # while they carry weight the toes stay where they landed
        p={k:v for k,v in q.items() if k[0]!='_'}; a=_swp(); p['ankle']=a['ankle']
        for s in 'LR': p[s]={**q[s]}; p[s].pop('ankle')
        q=key(p)
    return flip(q) if m else q
# ---------------------------------------------------------------- on his back
LX=.740; HIPZ=.082
turned=lambda v,pitch,roll:rx([1,0,0],roll)@rx([0,1,0],pitch-90)@np.array(v,float)      # a direction or offset given for him standing up, carried along with his chest or head
def behind_head(p):
    """both hands at the back of his head, elbows wide, whatever way the head and chest are turned"""
    q={**p,'wrist':(p['hip'][0]+.7,.3,.2),'rel':0}; R,H=solve2(q); hd=H['head']; rc=p.get('rollc',0); rh=p.get('rollh',rc*.5); out=lambda v,sg:(v[0],-sg*v[1],v[2])
    for s,sg in (('L',1),('R',-1)):
        m=lambda x,y,z,a,b:out(turned((x,-sg*y,z),a,b),sg)
        w=hd+turned((.070,-sg*.150,.018),p['head'],rh)
        p[s]={**p.get(s,{}),'wrist':out(w,sg),'rel':0,'hx':1,'flat':0,'fist':.12,'hf':m(.30,-.95,.22,p['head'],rh),'hn':m(-1,-.30,0,p['head'],rh),'pole':m(-.10,1,.10,p['chest'],rc),'palm':(0,-1,0)}
    return p
def _leg(th,kn,y,hip,pf=26):
    """a leg in the air: th = how far the thigh is raised from flat on the floor, kn = how far the knee is bent"""
    a,b=np.radians(th),np.radians(th-kn); c=lambda x:np.array([-np.cos(x),0,np.sin(x)]); an=np.array([hip[0],0,hip[1]])+.4223*c(a)+.4469*.999*c(b); f=180+th-kn-pf
    return dict(ankle=(an[0],y,an[2]),foot=f,toe=f+4,yaw=2,knee=(1,.05,1))
def _lie():
    """on his back, knees up, feet flat, hands behind his head"""
    f=ball(90,90); f['knee']=(-1,.22,1); return behind_head(dict(hip=(LX,HIPZ),pelvis=183,chest=163,head=147,clav=(-3,14),pole=(0,1,0),wrist=(0,0,0),palm=(0,-1,0),turn=14,flat=0,**f))
def bicycles(t,D=2.0):
    """one knee comes to the opposite elbow while the other leg reaches out"""
    w=lambda x:(lambda v:v*(1.5-.5*v*v))(np.sin(2*np.pi*x/D)); s,k=w(t),w(t-.05); hip=(LX,HIPZ)
    p=dict(hip=hip,pelvis=184,chest=155+2.5*(1-s*s),head=141,rollc=25*s,rollh=19*s,rollp=4*s,clav=(-1,13),pole=(0,1,0),wrist=(0,0,0),palm=(0,-1,0),turn=14,flat=0,ankle=(0,0,0),foot=170,toe=170,knee=(1,0,1))
    for q,sg in (('L',1),('R',-1)):
        a,b=(1+sg*s)/2,(1+sg*k)/2; p[q]=_leg(12+103*a,4+106*b,.100+.012*a,hip)
    return behind_head(p)
def _recline():
    st=STAND0; sq=both(key(squat(1.70)),wrist=(.170,.400,.640),pole=(1,.6,-.2)); f=ball(90,90); f['knee']=(-1,.36,.3)
    fl=lambda x,z,y=.285,u=1:dict(wrist=(x,y,z),flat=u,palm=(0,-1,0),pole=(1,.35,.0),rel=0,turn=20)
    r0=dict(hip=(.585,.375),pelvis=54,chest=62,head=82,clav=(0,2),wrist=(.560,.500,.400),flat=0,palm=(0,-.2,-1),pole=(1,.5,.3),rel=0,turn=14,**f)
    r1=dict(hip=(.655,.262),pelvis=60,chest=66,head=84,clav=(-6,2),**fl(.930,.120,.30,.6),**f)
    r2=dict(hip=(LX-.004,.090),pelvis=92,chest=92,head=86,clav=(-8,4),**fl(.965,WH),**{**f,'knee':(-1,.30,.6)})
    r3=dict(hip=(LX,.086),pelvis=122,chest=116,head=104,clav=(-10,8),**fl(.965,WH),**{**f,'knee':(-1,.26,.8)})
    r4=dict(hip=(LX,HIPZ),pelvis=160,chest=146,head=126,clav=(-6,8),wrist=(1.03,.53,.24),flat=0,palm=(.2,-.5,.8),pole=(1,.25,-.55),rel=0,turn=14,hf=(.45,-.45,.75),hn=(-.6,-.6,.3),**{**f,'knee':(-1,.24,1)})
    r5=dict(hip=(LX,HIPZ),pelvis=175,chest=157,head=139,clav=(-4,11),wrist=(1.27,.49,.42),flat=0,palm=(-.3,-.8,.4),pole=(.55,.75,-.75),rel=0,turn=14,hx=.7,hf=(.45,-.45,.75),hn=(-.6,-.6,.3),fist=.1,**{**f,'knee':(-1,.23,1)})
    return Keys([0,.08,.66,.94,1.14,1.33,1.52,1.90,2.17,2.50,2.6],[st,st,sq,r0,r1,r2,r3,r4,r5,_lie(),_lie()])
def recline(t,D=2.6):
    """from standing he squats, sits down behind his feet and rolls onto his back"""
    if 'r' not in _L: _L['r']=_recline()
    return _L['r'](t)
# ---------------------------------------------------------------- hanging from the bar
def _dead(d,tuck=0):
    """a hang with straight arms: d=0 loose, shoulders by his ears; d=1 shoulder blades pulled down and together, chest up"""
    m=lambda a,b:a+(b-a)*d; g=_bar(); w=np.array(g['wrist']); x=BAR[0]+m(.030,.062)
    p=dict(S=(x,1.6),pelvis=m(90.5,95),chest=m(91,101),head=m(94,103),clav=(m(4,-9),m(27,0)),pole=(-.25,.9,-.35),palm=(-1,0,0),turn=14,**g,ankle=(.25,.1,.25),foot=m(60,64),toe=m(70,74),yaw=6,knee=(-1,.10,0))
    y=-solve2(p)[1]['upperarm01.L'][1]; p['S']=(x,w[2]-np.sqrt((.5251*.9975)**2-(w[1]-y)**2-(w[0]-x)**2)); H=solve2(p)[1]; h=(H['upperleg01.L']+H['upperleg01.R'])/2
    p['ankle']=(h[0]+m(.120,.085),.098,h[2]-m(.832,.836)); return p
def scapula(t,D=2.8):
    return _dead(seg(t,.25,1.0)-seg(t,1.35,2.45))
def to_hang(t,D=1.7):
    """a small jump to the bar, then he lets himself down into a loose hang"""
    if 'g' not in _L:
        k=_jp(); at=lambda x:k(x); hg=key(_dead(0)); so=key(_dead(.35)); _L['g']=Keys([0,.10,.42,.59,.73,.92,1.12,1.6,1.7],[at(0),at(0),at(.44),at(.61),at(.75),at(.92),so,hg,hg])
    return _L['g'](t)
MOVES={'switching-mountain-climbers':(switch_climb,1.04),'bicycles':(bicycles,2.0),'hanging-scapula-retractions':(scapula,2.8),'to-lying':(recline,2.6),'to-hang':(to_hang,1.7),'burpees':(burpees,3.40),'butt-kicks':(butt_kicks,.92),'high-knee-taps':(high_knees,.94),'jumping-jacks':(jacks,1.2),'mountain-climbers':(climb,1.36),'plank-knees-to-elbow':(knees_elbow,3.2),'half-burpees':(half_burpees,2.70),'low-plank-to-high-plank':(low_high,5.2),'jump-squats':(jump_squats,1.56),
       'jump-pull-ups':(jump_pullups,3.20),'pike-push-up':(pike,3.0),'tuck-l-sit-hold':(tuck,4.0),'to-forearm-plank':(low_in,1.3),'to-pike':(pike_in,1.0),'to-tuck-hold':(mount,2.6)}
