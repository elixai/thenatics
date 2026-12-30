# ================================================================= pistol squats: down and up on one leg, the other one straight out in front of him
# _pistol builds them on his right leg; what comes out is mirrored, so his left leg goes first as in the split squats
SAT=dict(x=.500,bench=.450,box=.500)          # what he sits down on: its front edge, and its height
PO=dict(x=-.140,y=.250,r=.034,h=1.120)          # the post in front of him to his right: where it stands, how thick it is, and where he holds it
# hip: how far behind where he stands and how high, at the bottom; foot: how high the ankle of the raised leg is, at the top and at the bottom
# pelvis, chest, head: at the top and at the bottom; dip: how much further he leans forward on the way to a seat
PISTOL=dict(
    free=dict(hip=(.440,.345),foot=(.255,.172),pelvis=(88,63),chest=(88,49),head=(88,77),arms='reach'),
    vest=dict(hip=(.440,.350),foot=(.330,.176),pelvis=(88,62),chest=(86,47),head=(84,66),arms='guard'),
    post=dict(hip=(.430,.335),foot=(.345,.168),pelvis=(88,68),chest=(88,58),head=(84,72),arms='post'),
    postvest=dict(hip=(.425,.325),foot=(.330,.164),pelvis=(88,69),chest=(88,60),head=(84,72),arms='post'),
    box=dict(hip=(.624,.611),foot=(.255,.480),pelvis=(88,82),chest=(87,80),head=(87,84),arms='level',dip=17),
    bench=dict(hip=(.628,.564),foot=(None,.270),pelvis=(88,80),chest=(88,79),head=(84,78),arms='guard',dip=13))
UPY=.120          # how far over his standing foot his hips are
def _out(za,u,st=0.,lift=.03,yf=0.):
    """the raised leg: straight, its ankle za above the floor; u: 0 while the foot stands on the floor, 1 when the leg is out; st: 1 while he stands on both feet"""
    def f(hp,L,s):
        r=L*.9990; sg=-1 if s=='L' else 1; dz=min(hp[2]-za,r*.995); dy=sg*yf-hp[1]; a=np.degrees(np.arccos(np.clip(dz/r,-1,1))); A=np.array([hp[0]-np.sqrt(max(r*r-dz*dz-dy*dy,0)),sg*yf,hp[2]-dz]); 
        def on(q): v=ball(q,90-(90-q)*.05)['ankle']; return np.array([v[0],sg*v[1],v[2]])          # standing, on the ball of the foot as soon as his hips are too far away
        lo,hi=45.,90.; near=lambda q:np.linalg.norm(on(q)-hp)<=L*.99965
        if near(90.): lo=90.
        else:
            for _ in range(14): lo,hi=((lo+hi)/2,hi) if near((lo+hi)/2) else (lo,(lo+hi)/2)
        q=on(lo)*(1-u)+A*u; q[2]+=lift*np.sin(np.pi*u); a0=STAND0['L']['ankle']; q=q*(1-st)+np.array([a0[0],sg*a0[1],a0[2]])*st; ft=(lo+(90-lo)*st)*(1-u)+(81+a)*u; return q,ft,(90-(90-lo)*.05*(1-st))*(1-u)+(85+a)*u
    return f
def _armsout(p,d,k):
    """arms straight out in front of him: palms facing each other, or down"""
    dn=k=='level'
    for s in 'LR': p[s].update(rel=1,wr=(-.512,-.055,-.020) if not dn else (-.509,-.060,-.045),hx=1,hf=(-1,-.06,.05) if not dn else (-.95,.02,-.30),hn=(-.02,-1,-.12) if not dn else (-.28,-.12,-1),fist=.10 if not dn else .16,grip=0,flat=0,pole=(.1,.55,-1),clav=(9,1),thumb=0)
    return p
_fold=_clasp((-.262,0,.135),(-.300,0,.215),1.15)
def _hold_post(p,d,free=None):
    """one hand around the post, the other arm out in front of him"""
    H=solve2({**p,'L':{**p['L'],'clav':(10,2+9*d)}})[1]; sh=H['upperarm01.L']; c=np.array([PO['x'],-PO['y'],PO['h']]); v=c-sh; az=np.arctan2(v[1],-v[0]); el=np.arctan2(v[2],np.hypot(v[0],v[1]))*.48
    hf=np.array([-np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)]); hn=np.array([np.sin(az),np.cos(az),0]); w=c-hf*.074-hn*(.026+PO['r'])
    p['L'].update(wrist=_world(w,'L'),hf=_world(hf,'L'),hn=_world(hn,'L'),hx=1,grip=.60,fist=0,flat=0,rel=0,pole=(.35,.55,-1),clav=(10,2+9*d),thumb=35)
    p['R'].update(free or dict(rel=1,wr=(-.440-.055*d,-.075,-.225+.200*d),hx=1,hf=(-.95,-.10,-.28+.2*d),hn=(-.15,-.75,-.55),fist=.22,grip=0,flat=0,pole=(.1,.55,-1),clav=(8,0),thumb=0)); return p
def _pistol(kind,d,u=1,w=None,g=1):
    """d: 0 standing, 1 down; u: how far the left leg is out; w: how far he leans over his right foot"""
    K=PISTOL[kind]; w=(u if w is None else w); v=np.clip(w,0,1); m=lambda k:(K[k][0]*v+STAND0[k]*(1-v))*(1-d)+K[k][1]*d; dip=K.get('dip',0)*np.sin(np.pi*np.clip(d,0,1)); hx,hz=K['hip']; top=.9655-.0090*w; x0=STAND0['hip'][0]; z=top+(hz-top)*d
    a=np.arccos(np.clip(1-d,-1,1))*2/np.pi; x=x0+(hx-x0)*(1-np.cos(a*np.pi/2))**(.72 if 'dip' not in K else .80); za=(K['foot'][0] if K['foot'][0] is not None else ANK+.02)*(1-d)+K['foot'][1]*d
    p=dict(hip=(x,z),y=w*(UPY+.018*d),pelvis=m('pelvis')-dip*.75,chest=m('chest')-dip,head=m('head')-dip*.45,clav=(1,-1),rollc=1.2*w,rollp=-2.2*w*(1-.4*d),palm=(0,-1,0),turn=14,flat=0,rel=0,wrist=(.2,.3,.9),pole=(1,.35,0),ankle=(0,0,0),foot=90,toe=90,yaw=0,knee=KN)
    p['R']={**ball(90,90),'knee':(-1,np.tan(np.radians(YAW+4-7*d)),0)}; p['L']=dict(ankle=_out(za,u,(1-np.clip(w,0,1))**3),yaw=YAW*(1-u)+4*u,knee=(-1,.445-.325*u,.4*u))
    k=K['arms'] if g else ''; return p if not g else _hold_post(p,d) if k=='post' else _fold(p,d) if k=='guard' else _armsout(p,d,k)
def _downup(kind,ks):
    f=lambda t:_pistol(kind,seg(t,ks[0],ks[1])-seg(t,ks[2],ks[3])); return lambda t:flip(f(t))
def _sit_bench(t,ks=(.24,1.12,1.74,2.56),P=2.77):
    """he stands on both feet in between; the foot goes out as he sits down"""
    d=seg(t,ks[0],ks[1])-seg(t,ks[2],ks[3]); return _fold(flip(_pistol('bench',d,seg(t,.20,.98)-seg(t,1.88,2.62),w=seg(t,.0,.42)-seg(t,2.32,P),g=0)),d)
PV=dict(P=3.77,lean=(.0,.46),up=(.10,.66),down=(.90,1.92),rise=(2.02,2.90),low=(3.12,3.66),back=(3.28,3.77))
def _alternating(t):
    """down on one leg, then on the other"""
    P=PV['P']; t=t%(2*P); m=t>=P; t=t-P if m else t; s=lambda k:seg(t,*PV[k]); p=_pistol('vest',s('down')-s('rise'),s('up')-s('low'),w=s('lean')-s('back'),g=0); return _fold(p if m else flip(p),s('down')-s('rise'))
# ------- into position: his weight goes over one foot, the other leg and his arms come up
def _onto_one(kind,D):
    def f(t):
        n='one-'+kind
        if n not in _L:
            T=key(_pistol(kind,0)); st=both(STAND0,hf=(0,0,-1),hn=(0,-1,0)); q=[]
            for u,w in((0,.55),(.0,.95),(.45,1),(1,1)): q.append(key(_pistol(kind,0,u,w=w)))
            for i,c in((0,.25),(1,.62),(2,1),(3,1)):          # the hands on their way from his sides
                for s in 'LR':
                    a=T[s]; b=st[s]; H0=solve2(st)[1]['upperarm01.'+s]; H1=solve2(q[i])[1]['upperarm01.'+s]; o=lambda v,s=s:_world(np.array(v),s)
                    if c<1:
                        r0=np.array(b['wrist'],float)-o(H0); r1=np.array(a['wrist'],float)-o(solve2(T)[1]['upperarm01.'+s]); r=r0*(1-c)+r1*c; r=r/np.linalg.norm(r)*(np.linalg.norm(r0)*(1-c)+np.linalg.norm(r1)*c-.030*np.sin(np.pi*c)); x={k:np.array(b[k],float)*(1-c)+np.array(a[k],float)*c for k in('hf','hn','hx','grip','fist','pole','clav')}; x['hx']=min(1.,c*1.6)
                        q[i][s]={**q[i][s],**{k:(float(v) if np.ndim(v)==0 else v) for k,v in x.items()},'wrist':o(H1)+r,'rel':0}
                    else: q[i][s]={**q[i][s],**{k:a[k] for k in('hf','hn','hx','grip','fist','pole','clav')}}
            own=_own(st,'L'); q[0]=_step(q[0],'L',**own); hu=ball(72,88,0); q[1]=_step(q[1],'L',**{k:hu[k] for k in('ankle','foot','toe','yaw','knee')})
            _L[n]=Keys([0,.05,D*.30,D*.50,D*.74,D-.04,D],[st,st,*q[:4],T])
        return flip(_L[n](t))
    return f
MOVES.update({'to-pistol':(_onto_one('free',1.15),1.15),'to-pistol-post':(_onto_one('post',1.25),1.25),
       'pistol-squats':(_downup('free',(.18,1.22,1.42,2.50)),2.75),'pistol-squats-weighted-vest':(_alternating,2*PV['P']),
       'assisted-pistol-squat':(_downup('post',(.20,1.30,1.74,2.76)),2.97),'assisted-pistol-squats-weighted-vest':(_downup('postvest',(.10,1.02,1.22,2.20)),2.40),
       'box-pistol-squat-weighted-vest':(_downup('box',(.22,1.18,1.80,2.72)),2.90),'assisted-pistol-squats-elevated':(_sit_bench,2.77),
       'elevated-diamond-push-up':(_dreps('box',2.40,(.30,1.10,1.32,2.06)),2.40)})
