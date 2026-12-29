# ================================================================= Bulgarian split squats: one foot behind him on the bench or the box
def _shoe_all(foot,toe,s='R'):
    """every point of the shoe from the ankle, whatever way it points"""
    out=[]
    for k in('sole','upper'):
        V,F,W=M[k+s]; A=rx([0,1,0],foot)@BASE; B=rx([0,1,0],toe)@BASE; an=head['foot.'+s]; tp=head['toe2-1.'+s]; w=np.asarray(W)[:,ix['toe2-1.'+s]][:,None]; V=np.asarray(V); out.append((1-w)*((V-an)@A.T)+w*((V-tp)@B.T+(tp-an)@A.T))
    return np.vstack(out)
def _rolling():
    """the toe of the shoe rolls on the bench without sliding: ankle from the contact point, for a foot pointing from straight down (0) to back (-90)"""
    a=np.arange(10,-88.1,-1.); X=[];Z=[]; x=0; last=None
    for f in a:
        q=_shoe_all(f,f+5); i=q[:,2].argmin()
        if last is not None: j,pq=last; x+=pq[j,0]-q[j,0]
        X.append(x); Z.append(-q[i,2]); last=(i,q)
    k=int(np.argmin(abs(a+20))); q=_shoe_all(-20,-15); X=np.array(X)-X[k]-q[q[:,2].argmin(),0]; return PchipInterpolator(a[::-1],X[::-1]),PchipInterpolator(a[::-1],np.array(Z)[::-1])
def _rear(f,edge,h,y=.105,back=.135,sink=.002):
    """his back foot on its toes on a surface of height h that begins at x=edge, foot at angle f"""
    if 'roll' not in _L: _L['roll']=_rolling()
    X,Z=_L['roll']; return dict(ankle=(edge+back+float(X(f)),y,h+float(Z(f))-sink),foot=f,toe=f+5,yaw=2,knee=(-.55,.06,-1))
ON=dict(bench=(BX,BH,.135,.560),box=(BOX['x'],BOX['h'],.168,.530))          # what his foot is on: its edge, its height; how far past the edge his toes rest, and how far before it his front ankle stands
def _front(on): return {**ball(90,90,0,ON[on][0]-ON[on][3],.105,7),'knee':(-1,.14,0)}
# lean: chest, pelvis and head at the top and at the bottom; foot: the angle of the back foot; hip: how far behind the front ankle, and its height
SPLIT=dict(
    plain=dict(on='bench',chest=(63,47),pelvis=(70,55),head=(64,56),foot=(-20,-48),hip=((.050,.935),(.215,.500))),
    goblet=dict(on='box',chest=(87,75),pelvis=(85,74),head=(90,86),foot=(-50,-63),hip=((.035,.950),(.205,.505))),
    barbell=dict(on='bench',chest=(80,68),pelvis=(80,70),head=(86,82),foot=(-22,-58),hip=((.040,.945),(.205,.495))),
    vest=dict(on='box',chest=(86,77),pelvis=(84,74),head=(84,84),foot=(-48,-62),hip=((.035,.950),(.205,.510))),
    dumbbells=dict(on='bench',chest=(77,66),pelvis=(78,68),head=(66,58),foot=(-24,-56),hip=((.040,.945),(.210,.500))))
def _split(kind,d):
    """d=0 up, d=1 down with the front thigh level"""
    P=SPLIT[kind]; m=lambda k:P[k][0]+(P[k][1]-P[k][0])*d; e,h,k_,st=ON[P['on']]; f=e-st; (a,b),(c,g)=P['hip']; th=np.arccos(1-d)*2/np.pi          # the hips swing down and back on the front leg
    p=dict(hip=(f+a+(c-a)*(1-np.cos(th*np.pi/2))**.75,b+(g-b)*d),y=-.030*(1-.6*d),pelvis=m('pelvis'),chest=m('chest'),head=m('head'),clav=(3,0),rollc=0,rollp=0,palm=(0,-1,0),turn=14,flat=0,rel=0,wrist=(f,.3,.9),pole=(1,.4,-.2),ankle=(0,0,0),foot=90,toe=90,yaw=0,knee=(-1,0,0))
    p['L']=_front(P['on']); p['R']=_rear(m('foot'),e,h,back=k_); return HOLD[kind](p,d)
def _chestpoint(p,v):
    """a point given from the middle between his shoulders for a man standing up, and how directions turn with his chest"""
    H=solve2(p)[1]; o=lambda u:turned(u,float(p['chest']),0); return (H['upperarm01.L']+H['upperarm01.R'])/2+o(v),o,H
def _clasp(at,low,up=.8):
    """both hands folded into each other in front of his chest; where, when he is up and when he is down"""
    def f(p,d):
        c,o,H=_chestpoint(p,np.array(at)*(1-d)+np.array(low)*d)
        for s,sd,k in(('L',-1,0),('R',1,1)):
            hf=np.array([-.62,-sd*.34,up]); hf/=np.linalg.norm(hf); hn=np.array([-.10,-sd*1.,-.18]); hn-=hf*(hn@hf); hn/=np.linalg.norm(hn); w=np.array([0,sd*.024,-.012*k])-hn*.012-hf*.082
            p[s].update(wrist=_world(c+o(w),s),hf=_world(o(hf),s),hn=_world(o(hn),s),hx=1,grip=0,fist=.42-.10*k,pole=_world(o((.10,sd*.75,-1)),s),clav=(11,0))
        return p
    return f
def _goblet(p,d):
    """the dumbbell crosswise under his chin, a palm on each end"""
    c,o,H=_chestpoint(p,(-.225,0,.115)); A=np.array([0,-1.,0]); hf=np.array([-.10,0,1.]); hf/=np.linalg.norm(hf); p['_db']=(c,A)
    for s,sd in(('L',-1),('R',1)):
        u=np.array([0,sd,0.]); w=c+u*END-hf*.072; p[s].update(wrist=_world(w,s),hf=_world(hf,s),hn=_world(-u,s),hx=1,grip=0,fist=.17,pole=_world(o((-.25,sd*.55,-1)),s),clav=(10,3))
    return p
BARB=(.105,.058); GY=.355          # the bar across the top of his back: behind and above the middle between his shoulders; how far out he holds it
def _barbell(p,d):
    c,o,H=_chestpoint(p,(BARB[0],0,BARB[1])); p['_bar']=c; lean=90-float(p['chest'])
    return dict(p,**{s:{**p[s],**_grip(GY+sd*p['y'],97,at=(c[0],c[2])),'pole':(.55,.45,-1),'clav':(-9,5)} for s,sd in(('L',-1),('R',1))})
def _hanging(p,d):
    """a dumbbell in each hand, arms long"""
    H=solve2(p)[1]
    for s,sd in(('L',-1),('R',1)):
        sh=H['upperarm01.'+s]; hf=np.array([-.03,sd*.05,-1.]); hf/=np.linalg.norm(hf); hn=np.array([0,-sd,-.05]); hn-=hf*(hn@hf); hn/=np.linalg.norm(hn); y=.318+sd*p['y']; dy=y-abs(sh[1]); w=np.array([sh[0]-.012,sd*y,sh[2]-np.sqrt(.514**2-dy**2)]); p[s].update(wrist=_world(w,s),hf=_world(hf,s),hn=_world(hn,s),hx=1,grip=1.,fist=0,pole=(1,.35,0),clav=(2,-4))
    return p
HOLD=dict(plain=_clasp((-.285,0,-.150),(-.315,0,.030),.55),vest=_clasp((-.325,0,-.030),(-.325,0,-.030),.8),goblet=_goblet,barbell=_barbell,dumbbells=_hanging)
def _squatting(kind,D,ks):
    """up at t=0; down between ks[0] and ks[1], up again between ks[2] and ks[3]"""
    return lambda t:_split(kind,seg(t,ks[0],ks[1])-seg(t,ks[2],ks[3]))
# ------- from standing: a small step forward with one foot, then the other goes up behind him
def _tidy2(p): return {k:v for k,v in p.items() if k not in('_db','_bar')}
def _stepup(kind,D=2.0):
    T=key(_tidy2(_split(kind,0))); on=SPLIT[kind]['on']; e,h,_,_2=ON[on]; st=both(STAND0,hf=(0,0,-1),hn=(0,-1,0)); fx=float(T['L']['ankle'][0]); S=lambda q,l,r:_step(_step(q,'L',**l),'R',**r); f0=_own(st,'L'); L=_own(T,'L'); R=_own(T,'R')
    up=dict(ankle=((AX+fx)/2,.135,.150),foot=88,toe=90,yaw=13,knee=(-1,.25,0)); push=ball(66,88,0,AX,AY,YAW); push['knee']=(-1,.30,0); air=dict(ankle=(e-.165,.150,.400),foot=14,toe=18,yaw=10,knee=(-1,.14,-.6)); over=dict(ankle=(float(R['ankle'][0])-.045,.115,h+.300),foot=float(R['foot'])-6,toe=float(R['foot']),yaw=4,knee=(-.7,.08,-1))
    def body(u,x,z,**k): q=lerp(st,T,u); q['hip']=np.array([x,z]); q.update({a:np.array(b,float) if np.ndim(b) else b for a,b in k.items()}); return q
    q=[st,st,body(.10,AX-.010,.950,y=.030),body(.22,(AX+fx)/2+.035,.940,y=.004),body(.45,fx+.050,.945,y=-.022),body(.72,fx+.030,.945,y=-.040),body(.90,fx+.028,float(T['hip'][1])-.004,y=-.038),T,T]
    legs=[(f0,f0),(f0,f0),(up,f0),(L,f0),(L,push),(L,air),(L,over),(L,R),(L,R)]; ts=[0,.06,.28,.48,.78,1.08,1.38,D-.24,D]; q=[S(a,*b) for a,b in zip(q,legs)]
    if kind=='barbell':          # the hands come up beside his shoulders and close around the bar
        mid=dict(wrist=(AX-.250,.375,1.220),hf=(-.35,.05,.94),hn=(-.94,-.10,-.33),hx=1.,fist=.12,grip=0,pole=(.2,.9,-1)); arms=lambda s_:{k:T[s_][k] for k in('wrist','hf','hn','hx','grip','fist','pole','clav')}
        q[2]=both(q[2],**{**mid,'wrist':(AX-.215,.350,1.060),'hf':(-.80,.05,.60),'hn':(-.55,-.55,-.62),'hx':.8}); q[3]=both(q[3],**{**mid,'wrist':(AX-.150,.410,1.330)})
        for i in range(4,7):
            for s_ in 'LR': q[i]=one(q[i],s_,**arms(s_))
            q[i]=key(_tidy2(_barbell(both(key(q[i]),clav=np.array([3.,0.])),0)))          # the hands stay on the bar, which moves with his back
    elif kind=='dumbbells':
        for i in range(2,7):
            H=solve2(q[i])[1]; a={k:T['L'][k] for k in('hf','hn','hx','grip','fist','pole','clav')}
            for s_,sd in(('L',-1),('R',1)): sh=H['upperarm01.'+s_]; o_=.318+sd*float(q[i]['y']); q[i][s_]={**q[i][s_],**{k:np.array(v,float) if np.ndim(v) else v for k,v in a.items()},'wrist':np.array([sh[0]-.012,o_,sh[2]-np.sqrt(.514**2-(o_-abs(sh[1]))**2)])}
        q[1]=both(st,**{k:T['L'][k] for k in('hf','hn')}); q[0]=q[1]
    else:          # up in front of him
        for i,u in((2,.35),(3,.85),(4,1),(5,1),(6,1)):
            H=solve2(q[i])[1]; m=(H['upperarm01.L']+H['upperarm01.R'])/2; HT=solve2(T)[1]; mT=(HT['upperarm01.L']+HT['upperarm01.R'])/2; w=lambda s_:np.array(T[s_]['wrist'],float)+(m-mT)*[1,0,1]
            for s_ in 'LR':
                a={k:T[s_][k] for k in('hf','hn','hx','grip','fist','pole','clav')}; b=_step(q[i],s_,**a)[s_] if u==1 else q[i][s_]; g=w(s_) if u==1 else np.array([m[0]-.30,.20 if u>.5 else .27,m[2]-(.13 if u>.5 else .33)])
                q[i][s_]={**b,'wrist':g} if u==1 else {**b,'wrist':g,'hx':.8,'hf':np.array([-.85,-.15,.35 if u>.5 else -.2]),'hn':np.array([0.,-1,-.2]),'pole':np.array([.4,.8,-1.])}
    return Keys(ts,q)
def _upto(kind):
    def f(t):
        k='split-'+kind
        if k not in _L: _L[k]=_stepup(kind)
        return _L[k](t)
    return _within2(f)
def _within2(f):
    """his hips stay where straight legs still reach both feet"""
    def g(t):
        q=f(t); h=np.array([q['hip'][0],q.get('y',0),q['hip'][1]],float)
        for _ in range(12):
            for s,sg in(('L',-1),('R',1)):
                a=np.array(q[s]['ankle'],float)*[1,sg,1]; v=a-h-[0,sg*.109,0]; d=np.linalg.norm(v)
                if d>.8660: h=h+v/d*(d-.8660)*np.array([1,0,1])
        q['hip']=np.array([h[0],h[2]]); return q
    return g
MOVES.update({'to-split':(_upto('plain'),2.0),'to-split-box':(_upto('vest'),2.0),'to-split-goblet':(_upto('goblet'),2.0),'to-split-barbell':(_upto('barbell'),2.0),'to-split-dumbbells':(_upto('dumbbells'),2.0),
       'bulgarian-split-squat':(_squatting('plain',2.6,(.10,1.20,1.36,2.50)),2.6),'bulgarian-goblet-split-squats-dumbbell':(_squatting('goblet',2.3,(.08,1.05,1.18,2.20)),2.3),'bulgarian-split-squats-barbell':(_squatting('barbell',2.4,(.10,1.10,1.24,2.30)),2.4),
       'bulgarian-split-squats-weighted-vest':(_squatting('vest',2.0,(.07,.92,1.02,1.92)),2.0),'bulgarian-split-squats-dumbbell':(_squatting('dumbbells',2.5,(.10,1.16,1.32,2.40)),2.5)})
