# ================================================================= switching lunges: a small jump, and his legs change places in the air
CX=AX-.235          # where his front ankle stands; at the top of the jump his hips are above the spot where he stood
# H: seconds for one lunge; keys, in seconds from the top of the jump: front foot down, back toes down, at the bottom, up again, back toes off, front foot off
# chest, pelvis, head: at the top and at the bottom; low: height of his hips at the bottom
SWITCH=dict(
    plain=dict(H=1.00,k=(.125,.215,.50,.60,.830,.880),chest=(83,72),pelvis=(84,76),head=(76,66),low=.503),
    dumbbells=dict(H=1.20,k=(.115,.220,.58,.72,1.040,1.090),chest=(80,65),pelvis=(82,72),head=(68,56),low=.503),
    vest=dict(H=1.12,k=(.125,.235,.54,.66,.950,1.005),chest=(80,86),pelvis=(83,85),head=(86,87),low=.503))
BACK=.920          # from his front ankle to where the ankle of the back foot would be if it stood flat
def _switching(kind):
    """how his hips, the front and the back leg move during one lunge, and a round of two for each leg"""
    P=SWITCH[kind]; H=P['H']; a,b,c,d,e,f=P['k']; T=2*H; g=9.81; top=.988
    z0=top-g/2*a*a; z1=top-g/2*(H-f)**2; lo=P['low']; mid=lo+.012
    Z=CubicHermiteSpline([0,a,b,c,d,f,H],[top,z0,z0-(z0-lo)*.30,lo+.004,lo,z1,top],[0,-g*a,-1.25*(z0-lo)/(c-a)*1.05,-.05,.10,g*(H-f),0])
    per=lambda t,v,L:PchipInterpolator(np.r_[np.array(t)-L,t,np.array(t)+L],np.r_[v,v,v])
    X=per([0,a,b,c,d,e,f],[CX+.235,CX+.250,CX+.290,CX+.425,CX+.430,CX+.320,CX+.285],H)
    # one leg for a round: forward through the air, in front, back through the air, behind
    ts=[0,a*.62,a,a+.05,(c+d)/2,e-.07,f,f+.030, H,H+b*.55,H+b,H+c,H+d,H+(d+e)/2,H+e,H+e+.030,H+e+(H-e)*.55]
    tx=[0,a*.62,a-.012,f,f+.030, H,H+b*.55,H+b-.018,H+e,H+e+.030,H+e+(H-e)*.55]
    x =[CX+.205,CX+.045,CX,CX,CX+.022, CX+.275,CX+BACK-.150,CX+BACK,CX+BACK,CX+BACK-.022,CX+BACK-.300]
    ft=[76,86,86,90,90,88,62,58, 62,44,46,25,25,31,41,43,52]
    to=[82,87,90,90,90,90,86,72, 70,58,86,90,90,90,84,66,62]
    h =[.018,.024,0,0,0,0,0,.012, .018,.022,0,0,0,0,0,.014,.032]
    V=dict(x=per(tx,x,T),ft=per(ts,ft,T),to=per(ts,to,T),h=per(ts,h,T))
    return dict(H=H,T=T,Z=Z,X=X,V=V,P=P,k=P['k'])
def _switch_leg(S,t):
    t=t%S['T']; V=S['V']; x,ft,to,h=(float(V[n](t)) for n in('x','ft','to','h')); h=max(h,0)
    f=ball(ft,to,h+1e-9,x,.112,5); an=np.array(f['ankle'],float); an[2]-=mo.SINK*max(0,1-h/.008); return dict(f,ankle=an,knee=(-1,.10,-.05))
def _arms_up(p,d):
    return behind_head(dict(p,clav=(2,14)))
def _switch(kind):
    """one lunge with each leg in front"""
    def f(t):
        if 'switch-'+kind not in _L: _L['switch-'+kind]=_switching(kind)
        S=_L['switch-'+kind]; P=S['P']; H=S['H']; t=t%S['T']; m=t>=H; u=t-H if m else t; z=float(S['Z'](u)); d=np.clip((.988-z)/(.988-P['low']),0,1); d=d*d*(3-2*d); q=lambda k:P[k][0]+(P[k][1]-P[k][0])*d
        p=dict(hip=(float(S['X'](u)),z),y=0,pelvis=q('pelvis'),chest=q('chest'),head=q('head'),clav=(3,0),rollc=0,rollp=0,palm=(0,-1,0),turn=14,flat=0,rel=0,wrist=(CX,.3,.9),pole=(1,.4,-.2),ankle=(0,0,0),foot=90,toe=90,yaw=0,knee=(-1,0,0))
        p['L']=_switch_leg(S,t); p['R']=_switch_leg(S,t+H); return ARMS[kind](p,d)
    return f
ARMS=dict(plain=_arms_up,dumbbells=_hanging,vest=_clasp((-.262,0,.135),(-.262,0,.135),1.15))
MOVES.update({'switching-lunges':(_switch('plain'),2*SWITCH['plain']['H']),'switching-lunges-dumbbells':(_switch('dumbbells'),2*SWITCH['dumbbells']['H']),'switching-lunges-weighted-vest':(_switch('vest'),2*SWITCH['vest']['H'])})
# ------- the positions they start from: standing, with the hands behind his head, up in front of him, or with a dumbbell in each
def _ready(kind):
    st=both(STAND0,hf=(0,0,-1),hn=(0,-1,0)); b=both(STAND0); D=READY[kind]
    if kind=='dumbbells': g=key(_hanging(b,0)); return Keys([0,.06,D-.10,D],[both(st,**{k:g['L'][k] for k in('hf','hn')})]*2+[g,g])
    g=key(_arms_up(b,0) if kind=='plain' else ARMS['vest'](b,0)); H=solve2(st)[1]; m=(H['upperarm01.L']+H['upperarm01.R'])/2; at=lambda x,y,z:(m[0]+x,y,m[2]+z)
    if kind=='plain':          # past his ears, elbows leading
        a=both(st,wrist=at(-.27,.330,-.300),hx=.8,hf=(-.80,.10,.55),hn=(-.30,-.95,.0),pole=(.35,.75,-1),fist=.12,clav=(3,1)); c=both(st,wrist=at(-.175,.285,.130),hx=1,hf=(-.10,-.20,1.),hn=(-.35,-.95,-.1),pole=(-.25,1,-.55),fist=.12,clav=(4,8)); return Keys([0,.06,.36,.68,D-.06,D],[st,st,a,c,g,g])
    a=both(st,wrist=at(-.30,.235,-.300),hx=.8,hf=(-.85,-.10,.45),hn=(-.10,-1.,-.1),pole=(.4,.75,-1),fist=.2,clav=(6,0)); return Keys([0,.06,.42,D-.06,D],[st,st,a,g,g])
READY=dict(plain=1.10,vest=.85,dumbbells=.60)
def _stand_with(kind):
    def f(t):
        if 'ready-'+kind not in _L: _L['ready-'+kind]=_ready(kind)
        return _L['ready-'+kind](t)
    return f
MOVES.update({'to-stand-head':(_stand_with('plain'),READY['plain']),'to-stand-guard':(_stand_with('vest'),READY['vest']),'to-stand-dumbbells':(_stand_with('dumbbells'),READY['dumbbells'])})
