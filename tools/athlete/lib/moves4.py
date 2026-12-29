# ================================================================= turning at the waist: Russian twists
_world=lambda v,s:(v[0],(-1 if s=='L' else 1)*v[1],v[2])          # a point or direction with y as in the room (- is his left) for one arm or leg
def _zturn(v,deg): c,s_=np.cos(np.radians(deg)),np.sin(np.radians(deg)); return np.array([v[0]*c-v[1]*s_,v[0]*s_+v[1]*c,v[2]])
# pelvis, chest, head: how far each leans back; th, kn, pf, y: thigh height, knee bend, toes, half the gap between his ankles
# bow: how much further forward his hands pass on the way; rest, elbow: where both elbows point when his hands are in front, and
# the one of the arm that crosses him at the end; hang: how late his fingers turn down
# turn: his chest; sway: his legs, the other way; mid and out: where his hands are in front of him and beside him, from the hips: forward, aside, up
FLOOR=dict(pelvis=124,chest=117,head=97,th=9,kn=5,pf=8,y=.058,turn=50,sway=3,roll=5,seat=-.011,mid=(.235,.36),out=(-.100,.370,0),nod=11,bow=.07,elbow=(-1,.1,-.15),rest=(.4,.7,-.6),turn_in=1.5,hang=1.5,ahead=.78)
VESTED={**FLOOR,'pelvis':121,'chest':111,'head':94,'th':14,'pf':2,'turn':50,'sway':11,'roll':3,'mid':(.265,.37),'out':(-.095,.380,0),'gap':.085,'bow':.08,'elbow':(-1,0,0)}
BENT={**FLOOR,'pelvis':122,'chest':112,'head':95,'th':42,'kn':62,'pf':-10,'y':.074,'turn':46,'sway':1.5,'roll':4,'mid':(.160,.45),'out':(-.100,.380,0),'bow':.02,'over':4.,'elbow':(-1,-.2,.1),'rest':(.5,.7,-.5),'hang':2.5,'ahead':.30}
def _swing_to(a,b,u):
    """from one direction to another at an even rate"""
    a,b=(np.array(x,float)/np.linalg.norm(x) for x in(a,b)); w=np.arccos(np.clip(a@b,-1,1)); return a if w<1e-6 else (np.sin((1-u)*w)*a+np.sin(u*w)*b)/np.sin(w)
def _legs(P,z,w):
    q=_leg(P['th'],P['kn'],P['y'],(SX,z+.002),P['pf']); a=np.array(q['ankle'])-[SX,0,0]; o={}
    for s,sg in(('L',-1),('R',1)): v=_zturn((a[0],sg*a[1],a[2]),w); o[s]=dict(ankle=(SX+v[0],sg*v[1],v[2]),foot=q['foot'],toe=q['toe'],yaw=3-sg*w,knee=(1,.05,1))
    return o
def _turned(P,a):
    """his body without the arms; a from -1 to 1: turned all the way to his right or left"""
    z=_sz(P['th'])+P['seat']; w=-P['sway']*a; m=abs(a)
    p=dict(hip=(SX,z),y=0,pelvis=P['pelvis'],chest=P['chest']-2*m,head=P['head']-P['nod']*m*m,clav=(2,0),rollc=P['roll']*a,rollp=0,rollh=P['roll']*.4*a,twc=P['turn']*a,twh=P['turn']*.86*a,yawp=w,palm=(0,-1,0),turn=14,flat=0,rel=0,wrist=(0,.2,.5),pole=(0,1,-1),ankle=(0,0,0),foot=90,toe=90,yaw=0,knee=(1,.05,1))
    l=_legs(P,z,w)
    for s in 'LR': p[s]=l[s]
    return p
def _tap(P,a):
    """fingertips of both hands go from one side of his hips to the other"""
    p=_turned(P,a); m=abs(a); v=m**1.6; g=1 if a>=0 else -1; near='L' if g>0 else 'R'
    f,h=P['mid']; F,O,up=P['out']; c=np.array([SX-f-(F-f)*m**1.6-P['bow']*6.75*m*m*(1-m), -a*O*(1.12-.12*m), up+(h-up)*(1-m**P.get("over",2.7))])          # between his fingertips
    for s in 'LR':
        i=s==near; sd=-1 if s=='L' else 1; gap=_zturn((0,sd,0),g*62*m**1.3)*(.062+(P.get('gap',.067)-.062)*m)
        hf0=np.array([-P['ahead'],-sd*.52,-.10]); hn0=np.array([-.10,-sd*.35,-1.]); hf1=np.array([-.30 if i else .16,-g*(-.10 if i else .20),-1.]); hn1=np.array([-.35 if i else -.15,g*1.,-.12])
        u=m**P['hang']; hf=hf0*(1-u)+hf1*u; hn=hn0*(1-u)+hn1*u; hf/=np.linalg.norm(hf); hn-=hf*(hn@hf); hn/=np.linalg.norm(hn)
        w=c+gap-hf*.181+np.array([0,0,-(.0102 if i else .0011)*u]); b=P['rest']; pole=_swing_to((b[0],sd*b[1],b[2]),(1.,sd*.10,.55) if i else (P['elbow'][0],sd*P['elbow'][1],P['elbow'][2]),m**P['turn_in'])
        p[s].update(wrist=_world(w,s),hf=_world(hf,s),hn=_world(hn,s),hx=1,grip=0,fist=.10+.03*(1-u),pole=_world(pole,s),clav=(4-14*v,2-4*v) if i else (4+13*v,2))
    return p
def _sway(t,D,s=.5): v=np.sin(2*np.pi*t/D); return v*(1+s/2-s/2*v*v)
# ------- the dumbbell held by its ends, crosswise in front of him: the hand at his side goes down, the other stays up
LOW=dict(pelvis=128,chest=121,head=101,th=9,kn=5,pf=8,y=.058,turn=40,sway=2,roll=4,seat=-.011,nod=8,mid=(.255,.345),out=(.105,.290,.170),bow=.02,elbow=(-1,.35,.25),slant=34,swing=58)
HIGH={**LOW,'pelvis':117,'chest':108,'head':92,'th':8,'seat':-.0130,'turn':36,'roll':2,'nod':9,'mid':(.250,.350),'out':(.125,.240,.255),'slant':22,'swing':48}
END=.115+.015          # from the middle of the dumbbell to the palm on its end
def _ends(P,a):
    p=_turned(P,a); m=abs(a); v=m**1.6; g=1 if a>=0 else -1; f,h=P['mid']; F,O,up=P['out']; c=np.array([SX-f-(F-f)*m**1.6-P['bow']*6.75*m*m*(1-m), -a*O, up+(h-up)*(1-m**2.0)])
    w,l=np.radians(P['swing']*a),np.radians(P['slant']*m**1.4); A=np.array([np.sin(w)*np.cos(l),-np.cos(w)*np.cos(l),-g*np.sin(l)]); p['_db']=(c,A)          # its middle, and the way to the end in his left hand
    up_=np.array([-.72,0,.70]); up_=_zturn(up_,P['swing']*a*.6); hf=up_-A*(up_@A); hf/=np.linalg.norm(hf)
    for s in 'LR':
        i=(s=='L')==(g>0); sd=-1 if s=='L' else 1; u=A*(1 if s=='L' else -1); q=c+u*END-hf*.072; k=m**1.3
        pole=_swing_to((.65,sd*.75,-.55),(1.,sd*.55,.05) if i else (P['elbow'][0],sd*P['elbow'][1],P['elbow'][2]),k)
        p[s].update(wrist=_world(q,s),hf=_world(hf,s),hn=_world(-u,s),hx=1,grip=0,fist=.17,pole=_world(pole,s),clav=(6-12*v,2-2*v) if i else (6+6*v,2))
    return p
def dumbbell_ends(p,cyl):
    """for the quick preview"""
    m,ax=p['_db']; return [cyl(m-ax*.075,m+ax*.075,.016),cyl(m-ax*.115,m-ax*.055,.046,6),cyl(m+ax*.055,m+ax*.115,.046,6)]
russian=lambda t:_tap(FLOOR,_sway(t,1.0)); russian_vest=lambda t:_tap(VESTED,_sway(t,1.07)); russian_band=lambda t:_tap(BENT,_sway(t,1.33))
russian_low=lambda t:_ends(LOW,_sway(t,1.2)); russian_high=lambda t:_ends(HIGH,_sway(t,1.45))
# ------- from sitting: lean back, hands in front, feet off the floor
def _tidy(p): return {k:v for k,v in p.items() if k!='_db'}
def _up(name,end,D,mids):
    def f(t):
        if name not in _L:
            a=key(_sitting()); b=key(_tidy(end())); ks=[a,a]
            for u,legs,arms in mids:
                q=lerp(a,b,u); q['hip']=np.array([SX,_sz(legs[0])-.011*u])
                for s in 'LR': g=_leg(legs[0],legs[1],legs[3],(SX,_sz(legs[0])+.002),legs[2]); q[s]={**q[s],**{k:np.array(v,float) if np.ndim(v) else v for k,v in g.items()}}
                if arms: q=both(q,**{k:np.array(v,float) if np.ndim(v) else v for k,v in arms.items()})
                ks.append(q)
            n=len(mids); _L[name]=Keys([0,.06]+[.06+(D-.12)*(i+1)/(n+1) for i in range(n)]+[D-.06,D],ks+[b,b])
        return _L[name](t)
    return f
_sweep=lambda x,y,z,hx=.6:dict(wrist=(x,y,z),flat=0,hx=hx,hf=(-.8,-.2,-.2),hn=(0,-.6,-.6),pole=(1,.7,-.3),rel=0,fist=.1)
to_twist=_up('twist',lambda:_tap(FLOOR,0),1.15,[(.30,(58,98,0,.090),_sweep(.780,.400,.240)),(.68,(38,56,2,.070),_sweep(.560,.270,.390,.9))])
to_bent=_up('twist-bent',lambda:_tap(BENT,0),1.0,[(.32,(60,108,-2,.085),_sweep(.780,.400,.240)),(.72,(50,82,-6,.078),_sweep(.545,.270,.475,.9))])
to_ends=_up('twist-hold',lambda:_ends(LOW,0),1.25,[(.30,(58,98,0,.090),_sweep(.780,.400,.240)),(.68,(38,56,2,.070),_sweep(.545,.255,.400,.9))])
MOVES.update({'to-twist':(to_twist,1.15),'to-twist-bent':(to_bent,1.0),'to-twist-hold':(to_ends,1.25),
       'russian-twist':(russian,1.0),'russian-twists-weighted-vest':(russian_vest,1.07),'russian-twists-resistance-band':(russian_band,1.33),'russian-twist-dumbbell':(russian_low,1.2),'russian-twist-dumbbell-upright':(russian_high,1.45)})
