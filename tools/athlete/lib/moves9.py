# ================================================================= side lunges: a step out to one side, down over that foot while the other leg stays straight, and back
# D: seconds for one; k: the foot leaves the floor, lands, he is at the bottom, starts up, pushes off, has his foot back
# out: where the foot lands, from the middle; low: his hips at the bottom, to the side and back (the straight leg sets their height); chest, pelvis, head: at the bottom; lean: how far his chest tilts toward the bent leg
SIDE_=dict(
    plain=dict(D=2.70,k=(.16,.66,1.46,1.58,2.10,2.54),out=.880,low=(.655,.200),chest=60,pelvis=58,head=80,lean=0),
    vest=dict(D=3.06,k=(.18,.68,1.52,1.72,2.34,2.80),out=.940,low=(.722,.235),chest=67,pelvis=50,head=82,lean=-5))
def _sidestep(kind):
    P=SIDE_[kind]; D=P['D']; a,b,c,d,e,f=P['k']; sy,sx=P['low']; m=(P['out']-AY)/2+.007; O=P['out']-AY; B=b-a; U=f-e; x0=AX+.006
    per=lambda t,v:PchipInterpolator(np.r_[np.array(t[:-1])-D,t[:-1],np.array(t[:-1])+D],np.r_[v[:-1],v[:-1],v[:-1]])
    ts=[0,a,a+.28*B,a+.48*B,a+.68*B,b,b+(c-b)*.42,c,d,d+(e-d)*.55,e,e+.22*U,e+.45*U,e+.72*U,f,D]
    y=per(ts,[0,-.020,.045,.140,.240,m,m+(sy-m)*.62,sy,sy,m+(sy-m)*.52,m,.265,.130,.030,-.010,0]); x=per(ts,[x0,x0,x0,x0+.004,x0+.012,x0+.034,x0+sx*.68,x0+sx,x0+sx,x0+sx*.55,x0+.034,x0+.014,x0+.004,x0,x0,x0])
    tf=[0,a,a+.28*B,a+.48*B,a+.68*B,b-.03,b+.08,e-.03,e+.22*U,e+.45*U,e+.72*U,f,D]
    foot=dict(o=per(tf,[0,0,O*.36,O*.58,O*.80,O,O,O,O*.86,O*.55,O*.20,0,0]),h=per(tf,[0,0,.035,.045,.030,.003,0,0,.026,.040,.030,0,0]),ft=per(tf,[90,84,90,96,100,100,90,87,88,92,92,90,90]),yaw=per(tf,[YAW,YAW,YAW+8,YAW+12,YAW+12,YAW+9,YAW+5,YAW+5,YAW+12,YAW+12,YAW+5,YAW,YAW]))
    S=dict(P=P,y=y,x=x,foot=foot); S['deep']=.9599-_upon(sy,x0+sx); return S
def _upon(y,x):
    """how high his hips are when the left leg, standing at its place, is straight"""
    return .0935+np.sqrt(.8683**2-(y-.109+AY)**2-(x-AX)**2)
def _sidelunge(kind,arms,t):
    """one side lunge to his right"""
    k='sidelunge-'+kind
    if k not in _L: _L[k]=_sidestep(kind)
    S=_L[k]; P=S['P']; y,x=float(S['y'](t)),float(S['x'](t)); z=float(_upon(y,x)); d=float(np.clip((.9599-z)/S['deep'],0,1)); q=lambda a,b:a+(b-a)*d**.9; F={n:float(g(t)) for n,g in S['foot'].items()}
    p=dict(hip=(x,z),y=y,pelvis=q(90,P['pelvis']),chest=q(90,P['chest']),head=q(88.5,P['head']),rollc=P['lean']*d,rollp=0,clav=(1,-1.2),palm=(0,-1,0),turn=14,flat=0,rel=0,wrist=(AX,.3,.9),pole=(1,.35,0),ankle=(0,0,0),foot=90,toe=90,yaw=0,knee=KN)
    o=np.tan(np.radians(F['yaw']+4)); p['L']=dict(ball(90,90,0,AX,AY,YAW)); p['R']=dict(ball(F['ft'],max(90,F['ft']),max(F['h'],0),AX,AY+F['o'],F['yaw'],knee=(-1,o*(1-.45*d),0))); return ARMS[arms](p,0)
def _sides(kind,arms,order):
    """one after the other, to the sides given"""
    D=SIDE_[kind]['D']; n=len(order)
    def f(t):
        i=int(t//D)%n; q=_sidelunge(kind,arms,t%D)
        return flip(q) if order[i]=='L' else q
    return f
MOVES.update({'alternating-side-lunges':(_sides('plain','plain','RL'),2*SIDE_['plain']['D']),'side-lunges':(_sides('plain','plain','RRLL'),4*SIDE_['plain']['D']),'side-lunge-weighted-vest':(_sides('vest','vest','RRLL'),4*SIDE_['vest']['D'])})
