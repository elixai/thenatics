# ================================================================= shoulder taps: one hand at a time leaves the floor and touches the other shoulder
def _carried(R): return R[SP[4]]@(rx(YAX,90)@BASE).T          # how directions given for a man standing up turn with his chest
# T: seconds for a tap with each hand; k: seconds to go up, stay there and come down, the rest of the time both hands are on the floor
# lean: how far his shoulders go over the hand that stays, and how far his chest and hips tilt
# at: where the wrist is at the tap, from the joint of the other shoulder: in front of it, toward the middle, up; hf, hn: where fingers and palm point; pole: where the elbow points (all for a man standing up; the second number is toward the other side)
TAPS=dict(
    plank=dict(T=2.12,k=(.34,.05,.32),y=.050,roll=(-3.5,-1.5),at=(0.059,0.098,0.032),hf=(-.12,.96,.25),hn=(.70,.26,-.66),thumb=48,pole=(-.75,-.25,-.45)),
    boxplank=dict(T=2.77,k=(.36,.08,.36),y=.050,roll=(-3.5,-1.5),at=(0.047,0.097,0.021),hf=(-.21,.88,.43),hn=(.37,.48,-.80),thumb=60,pole=(-.75,-.25,-.45)),
    pike=dict(T=2.73,k=(.36,.10,.40),y=.050,roll=(-1.5,-1.0),at=(0.109,0.081,0.024),hf=(-.10,.98,.15),hn=(.81,-.01,.59),thumb=65,pole=(-.9,-.15,.45)),
    boxpike=dict(T=2.83,k=(.30,.13,.40),y=.055,roll=(-1.5,-1.0),at=(0.090,0.081,0.030),hf=(-.07,.99,.15),hn=(.84,-.02,.53),thumb=65,pole=(-.8,-.10,.60)),
    handstand=dict(T=2.13,k=(.29,.07,.31),y=.060,roll=(2.5,2.5),at=(0.084,0.084,0.028),hf=(.08,.97,.22),hn=(.88,-.17,.43),thumb=65,pole=(-.7,-.05,.70)))
TAPS['boxpike-vest']=dict(TAPS['boxpike'],T=2.15,k=(.27,.05,.32)); TAPS['handstand-vest']=dict(TAPS['handstand'],T=2.00,k=(.28,.06,.31))
XW=-.440          # how far he walks his hands forward from the pike on the box until he is straight
def _boxplank(u=0):
    """a high plank with his toes on the box"""
    p=dict(S=(XW-.030,.546),chest=-2.,pelvis=-5.,head=14,clav=(13,0),pole=(1,.12,.02),wrist=(XW,.262,WH),turn=14,palm=(0,-1,0),flat=1,knee=(0,0,-1),yaw=0); p['ankle']=planted(TOE,86,base=BOX['h'],wide=.100); return p
def _pike_top(): pike(0); return dict(_pike((.125,.532),-52,-58,(1,.25,.1),(8,10),-50))
BASES=dict(plank=lambda:pushup(0),pike=_pike_top,boxpike=lambda:_ep(0,PIKES['regular']),boxplank=_boxplank,handstand=lambda:_ww(WW['top'][0]))
BASES['boxpike-vest']=BASES['boxpike']; BASES['handstand-vest']=BASES['handstand']
def _leaning(kind,w):
    """both hands on the floor, his weight over the right one (w=1), the left one (w=-1) or both (0)"""
    G=TAPS[kind]; k='tp-'+kind
    if kind.startswith('handstand') and 'wf' not in _L: wall_walks(0)
    if k not in _L: b=BASES[kind](); q=dict(b); H=solve2(q)[1]; _L[k]=(b,{s:np.linalg.norm(H['upperarm01.'+s]-H['wrist.'+s]) for s in 'LR'},np.array(q['S'],float),H['upperleg01.L'][2]+H['upperleg01.R'][2])
    b,e,S,hz=_L[k]; p={**b,'L':dict(b.get('L',{})),'R':dict(b.get('R',{}))}; p.update(y=G['y']*w,rollc=G['roll'][0]*w,rollp=G['roll'][1]*w,S=S.copy()); s='R' if w>=0 else 'L'
    if w:
        for _ in range(4):          # the arm he stands on stays as straight as it was
            H=solve2(p)[1]; v=H['upperarm01.'+s]-H['wrist.'+s]; d=np.linalg.norm(v); p['S'][1]+=(e[s]-d)/max(v[2]/d,.5)
            if kind=='pike': h=H['upperleg01.L'][2]+H['upperleg01.R'][2]; g=np.degrees((h-hz)/2/.31); p['chest']+=g; p['pelvis']+=g          # and his straight legs still reach the floor
    return key(p)
def _turning(G,a):
    """turns=(from, to, from, to): when his hand leaves the floor's plane and when it takes the direction of the tap, as parts of the way"""
    if 'turns' not in G: return {}
    b,c,d,e=G['turns']; r=lambda x,y:float(np.clip((a-x)/(y-x),0,1)); return dict(flat=1-r(b,c),hx=r(d,e))
def _reach(q,G,s,a):
    """hand s on its way to the other shoulder: a=0 on the floor, a=1 there"""
    if a<=0: return q
    R,H=solve2(q); C=_carried(R); sd=-1 if s=='L' else 1; o='R' if s=='L' else 'L'; m={**q,**q.get(s,{})}; to=lambda v:C@np.array([v[0],-sd*v[1],v[2]],float); f,i,u=G['at']
    T=H['upperarm01.'+o]+C@np.array([-f,sd*i,u]); F=H['wrist.'+s]; g=np.array([a**1.25,a**1.25,a**G.get('rise',.90)])
    e=seg(a,0,.75); pole=np.array([m['pole'][0],sd*m['pole'][1],m['pole'][2]],float); cl=np.array(m['clav'],float); hf=to(G['hf']); hn=to(G['hn']); hf/=np.linalg.norm(hf); hn=hn-hf*(hn@hf); hn/=np.linalg.norm(hn)
    w=F+(T-F)*g+C@np.array([-.020,0,0])*np.sin(np.pi*a)-hn*.10*np.sin(np.pi*a**1.7)          # around the other arm, then onto it with the palm
    q[s]={**q.get(s,{}),'wrist':_world(w,s),'rel':0,'flat':1-seg(a,.04,.42),'hx':seg(a,.15,.80),**_turning(G,a),'hf':_world(hf,s),'hn':_world(hn,s),'fist':.10*seg(a,.1,.6),'thumb':G['thumb']*seg(a,.4,.9),'grip':0,'pole':_world(pole*(1-e)+to(G['pole'])*e,s),'palm':(0,-1,0),'clav':tuple(cl+(np.array([14,2])-cl)*e)}
    return q
def _tapping(kind):
    def f(t):
        G=TAPS[kind]; T=G['T']; H=T/2; up,on,dn=G['k']; r=(H-up-on-dn)/2; a,b,c,d=r,r+up,r+up+on,r+up+on+dn; t=t%T; k='tw-'+kind
        if k not in _L: ts=np.array([0,a,b,c,d,H]); v=[0,.80,1,1,.80,0]; tt=np.r_[ts[:-1],ts[:-1]+H]; vv=np.r_[v[:-1],-np.array(v[:-1])]; _L[k]=PchipInterpolator(np.r_[tt-T,tt,tt+T],np.r_[vv,vv,vv])
        s='L' if t<H else 'R'; u=t%H; w=float(_L[k](t)); q=_leaning(kind,w); return _reach(q,G,s,seg(u,a,b)-seg(u,c,d))
    return f
# ------- from the pike on the box he walks his hands forward
def to_boxplank(t,D=1.5):
    if 'bxp' not in _L:
        A=key(_ep(0,PIKES['regular'])); B=key(_boxplank()); _L['bxp']=(A,B)
    A,B=_L['bxp']; q=lerp(A,B,seg(t,.06,1.42)); x=dict(L=[(.06,.34,.5),(.70,.98,1.)],R=[(.38,.66,.5),(1.02,1.30,1.)])
    for s in 'LR':
        z=0.; u=0.
        for a,b,v in x[s]:
            z=z+(v-z)*seg(t,a,b)
            if a<t<b: u=np.sin(np.pi*(t-a)/(b-a))
        w=np.array(A[s]['wrist'],float)*(1-z)+np.array(B[s]['wrist'],float)*z; w[2]+=.050*u; q[s]['wrist']=w; q[s]['flat']=1-.2*u; q[s]['rel']=0
    return _toes(q,.100,BOX['h'],TOE)
def to_handstand(t,D=3.8):
    if 'wf' not in _L: wall_walks(0)
    return _ww(min(t/D,1)*WW['top'][0])
MOVES.update({'to-box-plank':(to_boxplank,1.5),'to-handstand':(to_handstand,3.8),'shoulder-taps':(_tapping('plank'),TAPS['plank']['T']),'pike-shoulder-taps':(_tapping('pike'),TAPS['pike']['T']),'elevated-pike-shoulder-taps':(_tapping('boxpike'),TAPS['boxpike']['T']),
       'elevated-pike-shoulder-taps-weighted-vest':(_tapping('boxpike-vest'),TAPS['boxpike-vest']['T']),'elevated-shoulder-taps':(_tapping('boxplank'),TAPS['boxplank']['T']),'handstand-shoulder-tap':(_tapping('handstand'),TAPS['handstand']['T']),'handstand-shoulder-taps-weighted-vest':(_tapping('handstand-vest'),TAPS['handstand-vest']['T'])})
