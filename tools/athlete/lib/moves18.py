# ================================================================= bar curls, push-ups off the hands, holds, squats, calf raises on one leg, hip raises on his side
# ------- curls at the low bar: palms from below, his body one straight line from the heels
# x: where his heels stay; lo is found; hi: how upright he comes; elbows: which way they go (along his body to his feet, behind his back); out: and to the side
BCURL=dict(far=dict(x=-1.040,hi=37.0,elbows=(1.,-.10),out=.16,head=(12,6),clav=((9,5),(1,1)),find=(12,34),soft=1.2),
          near=dict(x=HEEL,hi=53.5,elbows=(1.,.05),out=.20,head=(4,3),clav=((11,5),(5,-2)),find=(22,60)))
def _curl(kind,d,more=0):
    """d=0 hanging back on long arms, d=1 the bar in front of his face (far) or his chest (near)"""
    G=BCURL[kind]; H=CG['regular']
    if 'curl-'+kind not in TH: TH['curl-'+kind]=_reachable(H,*G['find'],x=G['x'],clav=G['clav'][0],head=G['head'][0])
    lo=TH['curl-'+kind]+G.get('soft',0); th=lo+(G['hi']+more-lo)*d; r=np.radians(th); m=lambda a,b:a+(b-a)*d; a,b=G['elbows']; pole=(-a*np.cos(r)+b*np.sin(r),G['out'],-a*np.sin(r)-b*np.cos(r))
    if kind=='near': k=seg(d,0,.22); pole=tuple(np.array(_cpull('regular',0)['pole'],float)*(1-k)+np.array(pole)*k)          # it starts as every chin up here does
    return _row(th,H,x=G['x'],d=d,clav=tuple(m(u,v) for u,v in zip(*G['clav'])),head=m(*G['head']),pole=pole)
def _curls(kind,ks,more=0): return lambda t:_curl(kind,seg(t,ks[0],ks[1])-seg(t,ks[2],ks[3]),more)
def _tocurl():
    """from hanging under the bar he walks his heels further out"""
    A=_k(_cpull('regular',0)); T=_k(_curl('far',0)); o,n=_own(A,'L'),_own(T,'L'); x1=BCURL['far']['x']; S=lambda q,l,r:_step(_step(q,'L',**l),'R',**r); w=lambda u,h=0:heel(float(o['foot']*(1-u)+n['foot']*u),HEEL+(x1-HEEL)*u,.105,h,yaw=6,knee=(-.6,.05,1)); q=lambda u:lerp(A,T,u)
    return Keys([0,.05,.22,.38,.55,.71,.88,1.02,1.1],[A,A,S(q(.12),o,w(.32,.06)),S(q(.30),o,w(.64)),S(q(.52),w(.5,.06),w(.64)),S(q(.70),n,w(.64)),S(q(.88),n,w(.84,.05)),T,T])
to_curl_far=_within(_tocurl,'cuf')
# ------- push-ups that end with both hands in the air
POP=dict(knees=dict(T=1.36,air=.36,down=.42,low=.07,h=.165),incline=dict(T=1.47,air=.42,down=.42,low=.08,h=.200))
SLOW=dict(T=2.34,air=.42,h=.200,k=(.21,1.42,1.52),d=(.45,1.,1.),v=(.46,0,0))          # lands, and lets himself down slowly
def _off(p,up,w,hx,hb,n,still):
    """his hands leave what they pushed off from: the arms stay long and reach a little further ahead of him. w: how much of the flight is over; still: the moment before, hands still down"""
    if up<=0: return p
    if n not in _L: q=still(); a=solve2(q)[1]['upperarm01.L']; _L[n]=float(np.linalg.norm(a-np.array(q['wrist'],float)*[1,-1,1]))
    b=np.sin(np.pi*w); p['clav']=(p['clav'][0]-3*b,p['clav'][1]); sh=solve2(p)[1]['upperarm01.L']; y=p['wrist'][1]-.020*b; x=hx-.045*b; r=_L[n]*(1-.012*b); z=sh[2]-np.sqrt(r*r-(sh[0]-x)**2-(abs(sh[1])-y)**2)
    p.update(wrist=(x,y,max(z,hb+WH)),flat=1-.45*b); return p
def pop_knees(t): d,up,w=_bounce(POP['knees'],t); return _off(_kneel(d,h=OPEN,low=.216,up=up),up,w,0,0,'popk',lambda:_kneel(0,h=OPEN))
def _popped(d,up,w): hx,hb=SPOT['incline']['hand']; return _off(_press('incline',d,OPEN,up=up),up,w,hx,hb,'popi',lambda:_press('incline',0,OPEN))
def pop_incline(t): return _popped(*_bounce(POP['incline'],t))
def pop_slow(t):
    G=SLOW; c=G['T']-G['air']; v=4*G['h']/G['air']/.29
    if 'slow' not in _L: _L['slow']=CubicHermiteSpline([0,*G['k'],c],[0,*G['d'],0],[v,*G['v'],-v])
    if t>=c: w=(t-c)/G['air']; return _popped(0.,4*G['h']*w*(1-w),w)
    return _popped(float(np.clip(_L['slow'](t),0,1)),0.,0.)
to_knees=_toknees('kn-open',OPEN)
# ------- held: chin over the bar with his palms away from him; on his forearms
def pull_hold(t,D=4.0):
    a=2*np.pi*t/D; b=np.sin(a); s_=(1-np.cos(a))/2; p=_chin(1-.024*s_-.004*np.sin(3*a)**2,'over'); p['chest']+=.9*b; p['head']-=.5*b; p['ankle']=np.array(p['ankle'],float)+[.016*np.sin(a)-.006*s_,0,0]; return p
def to_pull_top(t):
    if 'pt' not in _L: _L['pt']=key(_dead(0))
    u=seg(t,.02,.40); q=key(_chin(seg(t,.04,.92),'over')); return q if u>=1 else lerp(_L['pt'],q,u)
def plank_hold(t,D=4.0):
    if 'plh' not in _L: _L['plh']=key(low_in(1.3))
    a=2*np.pi*t/D; b=np.sin(a); q={**_L['plh']}; q['hip']=np.array(q['hip'],float)+[0,-.0022*(1-np.cos(a))+.0005*np.sin(7*a)]; q['chest']=q['chest']+.30*b; q['pelvis']=q['pelvis']+.25*b; q['head']=q['head']+.8*b; return q
# ------- squats with his feet together, and with a dumbbell in front of his chest
NAR=dict(y=.066,yaw=5)
def _narrowsq(d=0,t=0):
    f=ball(90,90,0,AX,NAR['y'],NAR['yaw'],knee=(-1,np.tan(np.radians(NAR['yaw']+2)),0)); st=stand(0); a=e5(d)*.35+d*.65; x=AX+.006+.214*np.sin(d*np.pi/2)**1.15
    s={**st,**f,'hip':(x,.9655-(.9655-.470)*d),'pelvis':90-43*d,'chest':90-37*d,'head':88.5-14*d,'clav':(1+12*a,-1.2+3*a)}
    sh=solve2(s)[1]['upperarm01.L']; th=a*np.radians(90); w0=np.array(st['wrist']); r=.508; out=-sh[1]*(1-a)+.130*a; w=np.array([sh[0]-np.sin(th)*r,out,sh[2]-np.cos(th)*r]); k=min(a/.25,1); w=w0*(1-k)+w*k
    s.update(wrist=w,pole=(1-.75*a,.35+.25*a,-.9*a),palm=(-.35*(1-a),-1,-.45*a)); return s
def narrow_squat(t,k=(.12,1.02,1.16,2.02)): return _narrowsq(seg(t,k[0],k[1])-seg(t,k[2],k[3]))
def _tonarrow():
    """his feet step in, one after the other"""
    st=both(STAND0); T=key(_narrowsq(0)); f0={k:st['L'][k] for k in('ankle','foot','toe','yaw','knee')}; f1={k:T['L'][k] for k in f0}; mid={**{k:(np.array(f0[k],float)+np.array(f1[k],float))/2 for k in f0},'foot':74.,'toe':86.}; mid['ankle']=mid['ankle']+np.array([.012,0,.045]); S=lambda q,l,r,y:{**_step(_step(q,'L',**l),'R',**r),'y':y}
    return Keys([0,.05,.24,.42,.50,.68,.86,.95],[st,st,S(lerp(st,T,.2),f0,mid,-.045),S(lerp(st,T,.45),f0,f1,-.030),S(lerp(st,T,.55),f0,f1,.012),S(lerp(st,T,.8),mid,f1,.030),T,T])
def goblet_squat(t,k=(.14,1.14,1.30,2.30)):
    d=seg(t,k[0],k[1])-seg(t,k[2],k[3]); x=AX+.006+.196*np.sin(d*np.pi/2)**1.2; return _upright(both(key({**{k_:v for k_,v in stand(0).items()},'hip':(x,.9655-(.9655-.455)*d),'pelvis':90-37*d,'chest':90-22*d,'head':88.5-6*d})))
# ------- up on the toes of one foot, the other one behind him
ONEL=dict(y=-.128,P=1.80,k=(.08,.66,.84,1.68))
def _onone(u=0,w=1.):
    """on his left foot. u: how far his heel is up; w: how far his weight is over it and his right foot off the floor"""
    f=ball(90-41*u,90); a=np.array(f['ankle'],float); x=AX+.006-.088*u; hy=ONEL['y']*w; p=dict(hip=(x,.9),y=hy,pelvis=90-1.5*u,chest=90-2*u-.5*w,head=88.5+1*u,rollp=-1.5*w,rollc=1.0*w,clav=(1,-1.2),palm=(-.35,-1,0),turn=14,flat=0,rel=1,wr=tuple(STAND0['L']['wr']),wrist=(0,0,0),pole=(1,.35,0),ankle=a,foot=90,toe=90,yaw=YAW,knee=KN)
    p['L']=dict(f); s=seg(w,0,1); g=ball(90,90); p['R']=dict(ankle=np.array(g['ankle'],float)*(1-s)+np.array([AX+.235-.088*u,.012,.330+.075*u])*s,foot=90-58*s,toe=90-46*s,yaw=YAW*(1-s)+4*s,knee=(-1,.445*(1-s)+.05*s,-.15*s))
    H=solve2({**p,'hip':(x,1.0)})[1]; h=H['upperleg01.L']; dz=h[2]-1.0; L=.8690*.9995; an=a*[1,-1,1]; p['hip']=(x,an[2]+np.sqrt(L*L-(h[0]-an[0])**2-(h[1]-an[1])**2)-dz)
    b=np.array(STAND0['L']['wr'],float)
    for q,o in(('L',.030),('R',.060)): v=b+[-.010*s,o*s,.006*s]; p[q].update(wr=tuple(v*np.linalg.norm(b)/np.linalg.norm(v)))
    return p
def one_calf(t): k=ONEL['k']; return _onone(seg(t,k[0],k[1])-seg(t,k[2],k[3]))
def to_one_leg(t):
    if 'oneleg' not in _L: _L['oneleg']=Keys([0,.05,.30,.55,.80,.9],[both(STAND0,rel=1.),both(STAND0,rel=1.),*[key(_onone(0,w)) for w in(.35,.75)],key(_onone(0)),key(_onone(0))])
    return _L['oneleg'](t)
# ------- on his side: down until his hip is just off the floor, and up past the straight line
HIPR=dict(top=.362,low=.218,k=(.10,.90,1.00,1.80))
_hipbend=PchipInterpolator([.200,.212,.255,.295,.335,.362],[22.5,21,14,9,4,0])
def _hipraise(d): hz=HIPR['top']+(HIPR['low']-HIPR['top'])*d; return _sideup(hz=hz,bend=float(_hipbend(hz)),feet=_sidefeet()) if d>1e-4 else side_plank(0)
def hip_raise(t): k=HIPR['k']; return _hipraise(seg(t,k[0],k[1])-seg(t,k[2],k[3]))
MOVES.update({'to-low-bar-curl':(to_curl_far,1.1),'bar-curls':(_curls('far',(.14,1.24,1.36,2.50)),2.65),'bar-curls-weighted-vest':(_curls('far',(.14,1.06,1.18,2.20),-1.0),2.35),'bar-curls-beginner':(_curls('near',(.08,.72,.82,1.68)),1.80),
       'to-incline-bench':(_toincline('incline',OPEN,.255),2.3),'to-knee-plank':(to_knees,1.1),'explosive-knee-push-ups':(pop_knees,POP['knees']['T']),'incline-explosive-push-ups':(pop_incline,POP['incline']['T']),'incline-explosive-negative-push-ups':(pop_slow,SLOW['T']),
       'to-pull-top':(to_pull_top,.95),'pull-up-hold':(pull_hold,4.0),'plank-hold':(plank_hold,4.0),'to-stand-narrow':(_once('tonarrow',_tonarrow),.95),'narrow-squats':(narrow_squat,2.15),'goblet-squat-dumbbell':(goblet_squat,2.45),
       'to-one-leg':(to_one_leg,.9),'single-leg-calf-raises':(one_calf,ONEL['P']),'side-plank-hip-raises':(hip_raise,1.95)})
