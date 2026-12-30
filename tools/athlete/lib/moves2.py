# ================================================================= hops in the plank, sitting on the floor, benches and boxes
def _toes(q,wide=.095,base=0,X=None):
    """toes stay on one spot while they carry weight"""
    f=planted(XP if X is None else X,float(q['L']['toe']),base=base,wide=wide); p={k:v for k,v in q.items() if k[0]!='_'}
    for s in 'LR': p[s]={**q[s]}; p[s].pop('ankle')
    p['ankle']=f; return key(p)
# ---------------------------------------------------------------- plank in and outs: both feet hop from the plank to a tuck and back, or apart and together
def _plk(dc=0,dp=0,wide=.095,toe=80,dx=0):
    p=pushup(0); p['chest']+=dc; p['pelvis']+=dp; p['S']=(p['S'][0]+dx,p['S'][1]-.001*abs(dc)); p['ankle']=planted(XP,toe,wide=wide); return p
def _tk(chest=-1,pelvis=17,foot=60,sx=-.050,x=.50):
    z=WH+np.sqrt(.525**2-sx*sx-.07**2)*.996
    return {**dict(S=(sx,z),chest=chest,pelvis=pelvis,head=13,clav=(13,1),pole=(1,.14,.02),wrist=(0,.275,WH),turn=14),**FL,**ball(foot,88,0,x,.100,2,knee=(-1,.14,-.25))}
def _air(chest,pelvis,x,z,foot,y=.098,sx=-.060):
    p=_plk(); p.update(S=(sx,WH+np.sqrt(.525**2-sx*sx-.07**2)*.997),chest=chest,pelvis=pelvis,ankle=(x,y,z),foot=foot,toe=foot+10,knee=(-1,.10,-.6)); return p
def _hops(spots,P):
    """lands on each spot in turn: 'in' = tuck, otherwise how far apart the feet are in the plank"""
    ts=[];ks=[]; n=len(spots)
    for i,a in enumerate(spots):
        b=spots[(i+1)%n]; t=i*P
        if a=='in': k=[_tk(-9,8,58),_tk(-1,18,64),_tk(-9,6,56)]
        else: k=[_plk(-3,-5,a),_plk(1.0,2.0,a),_plk(-4,-7,a)]
        k.append(_air(-14,-12,.800,.285,18) if 'in' in(a,b) else _air(9,1,1.165,.268,16,(a+b)/2,-.072))
        ts+=[t,t+.085,t+.20,t+.20+(P-.20)*.48]; ks+=k
    return Keys(ts,ks,n*P)
def _hopping(name,spots,P):
    def f(t):
        if name not in _L: _L[name]=_hops(spots,P)
        t=t%(P*len(spots)); i=int(t/P); q=_L[name](t); a=spots[i]
        if t-i*P>.20: return q
        if a=='in':                                 # the toes stay where they landed
            for s in 'LR': g=ball(float(q[s]['foot']),88,0,.50,.100,2); q[s]['ankle']=np.array(g['ankle']); q[s]['toe']=88.
            return q
        return _toes(q,a)
    return f
in_out=_hopping('io',[.095,'in'],.56); in_out_wide=_hopping('iw',[.095,'in',.095,.300],.55)
# ---------------------------------------------------------------- sitting on the floor
SX=LX-.004
_behind=lambda **k:dict(wrist=(.965,.285,WH),flat=1,palm=(0,-1,0),pole=(1,.35,.0),rel=0,turn=20,**k)
_sz=lambda th:.086-.001*np.interp(th,[4,13,22,33,45,60],[-3,3,9,17,22,25])        # height of the hip joints that brings his seat onto the floor, for how far the thighs are raised
def _seat(chest,pelvis,head,clav,legs,arms,z=_sz(60)):
    return dict(hip=(SX,z),pelvis=pelvis,chest=chest,head=head,clav=clav,**arms,**legs)
def _shins(th,kn,pf=24,y=.100):
    q=_leg(th,kn,y,(SX,_sz(th)+.002),pf); q['yaw']=4; return q
def _sitting():
    f=ball(90,90); f['knee']=(-1,.30,.6); return dict(hip=(SX,_sz(60)),pelvis=92,chest=92,head=86,clav=(-8,4),**_behind(),**f)
def to_seated(t,D=1.55):
    """he squats and sits down behind his feet, hands on the floor behind him"""
    if 'st' not in _L: k=_recline(); _L['st']=Keys([0,.08,.66,.94,1.14,1.38,1.55],[k(x) for x in(0,.08,.66,.94,1.14)]+[_sitting()]*2)
    return _L['st'](t)
def _swing(D,a,b,quick=.12):
    """from a to b and back once in D seconds, a little quicker on the way in"""
    def f(t): w=2*np.pi*t/D; u=.5-.5*np.cos(w+quick*np.sin(w)); return [x+(y-x)*u for x,y in zip(a,b)]
    return f
def _seated(D,a,b,y=.100):
    """a and b: thigh, knee bend, chest, pelvis, head, shoulder-blade height"""
    g=_swing(D,a,b)
    def f(t): th,kn,ch,pe,hd,up=g(t); return _seat(ch,pe,hd,(-9,up),_shins(th,kn,y=y),_behind(),_sz(th))
    return f
seat_io=_seated(1.2,(63,106,107,112,92,3),(4,4,132,138,111,12))
seat_band=_seated(1.24,(64,70,107,112,92,3),(13,4,132,138,111,12),.074)          # feet close together, the band goes around both
seat_vest=_seated(1.9,(64,96,107,112,92,3),(8,4,130,136,110,11))
# ------- a dumbbell held up at the chest, between both palms
DB=dict(at=(-.268,0,.010),tilt=26,half=.047)          # its middle, from the point between the shoulders of a man standing up; how far it points up; half the width of its ends
def hold_db(p):
    q={**p,'wrist':(p['hip'][0]-.2,.1,.5),'pole':(0,1,-1),'palm':(0,-1,0),'turn':20,'flat':0}; H=solve2(q)[1]; m=(H['upperarm01.L']+H['upperarm01.R'])/2; c=p['chest']-90; o=lambda v:turned(v,p['chest'],0)
    mid=m+o(DB['at']); a=np.radians(DB['tilt']); ax=np.array([-np.cos(a),0,np.sin(a)]); up=np.array([np.sin(a),0,np.cos(a)]); f=np.radians(52); hf=ax*np.cos(f)+up*np.sin(f)
    w=mid+o(np.array([0,DB['half']+.017,0])-hf*.068); p.update(wrist=(w[0],w[1],w[2]),rel=0,flat=0,hx=1,hf=tuple(o(hf)),hn=(0,-1,0),fist=.10,grip=0,turn=20,palm=(0,-1,0),pole=tuple(o((.35,.55,-1)))); return p
def _dbframe(p):
    H=solve2(p)[1]; m=(H['upperarm01.L']+H['upperarm01.R'])/2; c=float(p['chest']); a=np.radians(DB['tilt']); return m+turned(DB['at'],c,0),turned((-np.cos(a),0,np.sin(a)),c,0)
def dumbbell(p,cyl):
    """for the quick preview"""
    m,ax=_dbframe(p); return [cyl(m-ax*.075,m+ax*.075,.016),cyl(m-ax*.115,m-ax*.055,.046,6),cyl(m+ax*.055,m+ax*.115,.046,6)]
def _heldup(th,kn,chest,pelvis,head,feet=None):
    return hold_db(_seat(chest,pelvis,head,(4,0),feet or _shins(th,kn),{},_sz(60 if feet else th)))
_db=_swing(1.24,(56,62,116,120,101),(12,5,123,127,106))
def seat_db(t): return _heldup(*_db(t))
def _held(): f=ball(90,90); f['knee']=(-1,.28,.6); return _heldup(0,0,112,114,99,f)
def to_held(t,D=1.0):
    if 'sh' not in _L:
        a=_sitting(); b=_held(); m=key(_sitting()); m['chest']=101; m['pelvis']=103; m['head']=92; m=both(m,wrist=(.700,.360,.300),flat=0,hx=.5,hf=(-.8,-.1,.5),hn=(0,-1,0),pole=(1,.6,-.4)); n=lerp(m,key(b),.62); n=both(n,wrist=(.590,.185,.470)); _L['sh']=Keys([0,.10,.45,.72,.95,1.0],[a,a,m,n,b,b])
    return _L['sh'](t)
# ---------------------------------------------------------------- a bench behind him, hands on its edge
BX,BH,SH=.720,.450,.600         # front edge of the bench and the stool; their heights
FX,FH=-.335,.450                # near edge of the bench in front of him, and its height
def edge(H,y=.225):
    """the heel of the hand on top, the fingers over the edge"""
    a=np.radians(40); hn=np.array([np.sin(a),0,-np.cos(a)]); hf=np.array([-np.cos(a),0,-np.sin(a)]); w=np.array([BX+.004,y,H-.006])-hf*.052-hn*.020
    return dict(wrist=tuple(w),hx=1,hf=tuple(hf),hn=tuple(hn),fist=.30,flat=0,palm=(0,-1,0),turn=14,rel=0,pole=(1,.18,.0))
def backward(H,y=.215): return dict(wrist=(BX+.062,y,H+WH),flat=1,hz=H,palm=(0,-1,0),turn=158,rel=0,pole=(1,.22,.0),hx=0,hf=(1,0,0),hn=(0,0,-1))
def heel(f,x,y,z=0,yaw=5,knee=(-1,.06,1)):
    """a foot resting on its heel, toes up"""
    d=shoe(f,f,'L'); return dict(ankle=(x-d[0],y,z-d[1]-mo.SINK),foot=f,toe=f,yaw=yaw,knee=knee)
def _bd(sx,sz,chest,pelvis,head,clav,hand,feet,H=BH): return {**dict(S=(BX+sx,H+sz),chest=chest,pelvis=pelvis,head=head,clav=clav),**hand,**feet}
def _bench(H,ft,hand=edge,lean=0):
    """top and bottom of a bench dip"""
    h=hand(H); w=np.array(h['wrist']); top=lambda sx:np.sqrt((.5251*.997)**2-(w[1]-.207)**2-(w[0]-BX-sx)**2)+w[2]-H
    a=_bd(-.100-lean,top(-.100-lean),112,112,100,(-5,-9),h,ft,H); b=_bd(-.186,.272,84,90,84,(-9,12),h,ft,H); m=_bd(-.140-.5*lean,.410,95,99,91,(-8,3),h,ft,H); return a,m,b
def _dipper(name,D,build,ks=(0,.10,.46,.84,.94,1.32,1.70)):
    """down in the first half, up in the second"""
    def f(t):
        if name not in _L: a,m,b=build(); k=np.array(ks)*D/1.9; _L[name]=Keys(k,[a,a,m,b,b,m,a],D)
        return _L[name](t)
    return f
FLOORX=BX-1.012
bench_dip=_dipper('bd',1.95,lambda:_bench(BH,heel(150,FLOORX,.105)))
_narrow=lambda H,y=0:edge(H,.165)          # the stool is less wide
def _stool(): return _bench(SH,heel(143,BX-.945,.105),_narrow,.070)
stool_dip=_dipper('sd',1.72,_stool)
def _supi():
    h=backward(BH); ft=heel(146,BX-1.013,.105); w=h['wrist']; z=np.sqrt((.5251*.997)**2-(w[1]-.207)**2-.075**2)+WH
    return _bd(-.013,z,133,136,130,(-14,-6),h,ft),_bd(-.095,.400,112,116,108,(-13,4),h,ft),_bd(-.160,.285,92,97,98,(-13,12),h,ft)
supi_dip=_dipper('sp',2.15,_supi)
HIGHF=heel(166,FX-.060,.100,FH)
def _highs():
    h=edge(BH); a=_bd(-.100,_bench(BH,HIGHF)[0]['S'][1]-BH,104,104,93,(-5,-9),h,HIGHF); m=_bd(-.130,.410,99,103,91,(-8,3),h,HIGHF); b=_bd(-.166,.272,96,102,90,(-9,12),h,HIGHF); return a,m,b
high_dip=_dipper('hd',1.88,_highs)
def _across(p,H):
    """the free arm across the front of his chest"""
    q=dict(p); q['R']=dict(rel=1,wr=(-.235,-.190,-.020),pole=(-.55,1,-.35),flat=0,hx=1,hf=(.10,-1,.02),hn=(.95,.10,-.25),fist=.35,palm=(0,-1,0),clav=(8,-2)); return q
ONEF=lambda x=.010:{**ball(90,90,0,x,.135,10),'knee':(-1,.16,.6)}
def _ones():
    h=edge(BH,.190); ft=ONEF(); r=dict(rollc=-3,y=-.018); w=np.array(h['wrist'])
    a=_across({**_bd(-.060,.552,109,108,93,(-3,-9),h,ft),**r},BH); m=_across({**_bd(-.110,.415,98,99,88,(-6,2),h,ft),**r,'rollc':-4},BH); b=_across({**_bd(-.170,.275,90,92,84,(-8,12),h,ft),**r,'rollc':-5},BH); return a,m,b
one_dip=_dipper('od',2.0,_ones)
def _sitback(H,hand,y=.225):
    """from standing: hips back and down, hands find the edge behind him"""
    st=STAND0; h=hand(H,y); w=np.array(h['wrist']); F=ball(90,90); F['knee']=(-1,.36,.1); no=dict(flat=0,palm=(0,-1,0),turn=14,rel=0); u=(H-BH)
    r1=dict(hip=(AX+.080,.850),pelvis=70,chest=68,head=80,clav=(-2,1),wrist=(w[0]-.170,.350,w[2]+.270),pole=(1,.45,-.1),hx=.5,hf=(-.3,0,-1),hn=(0,-1,-.3),fist=.15,**no,**F)
    r2=dict(hip=(BX-.235,.665+u*.75),pelvis=72,chest=72,head=84,clav=(-6,5),wrist=(w[0]-.015,y+.040,w[2]+.075),pole=(1,.35,0),hx=1,hf=h['hf'],hn=h['hn'],fist=.12,**{**no,'turn':h['turn']},**F)
    r3=dict(hip=(BX-.225,.610+u*.85),pelvis=82,chest=82,head=88,clav=(-7,5),**h,**F)
    return st,r1,r2,r3
def _step(q,s,**k): q=key(q); q[s]={**q[s],**{a:np.array(b,float) if np.ndim(b) else b for a,b in k.items()}}; return q
def _walkout(H,hand,top,y=.225):
    """hands on the edge, then one foot after the other goes out onto its heel"""
    st,r1,r2,r3=_sitback(H,hand,y); T=key(top); g=T['L']; f0=ball(90,90); mid=(np.array(f0['ankle'])+np.array(g['ankle']))/2+[0,0,.10]
    fl=dict(ankle=mid,foot=112,toe=112,yaw=10,knee=(-1,.2,.8)); on={k:g[k] for k in('ankle','foot','toe','yaw','knee')}; k3=key(r3); a=lerp(k3,T,.35); b=lerp(k3,T,.6); c=lerp(k3,T,.8); own={k:k3['L'][k] for k in on}
    return Keys([0,.08,.46,.76,.94,1.14,1.34,1.40,1.60,1.80,2.05,2.1],[st,st,r1,r2,r3,_step(_step(a,'L',**fl),'R',**own),_step(_step(b,'L',**on),'R',**own),_step(_step(b,'L',**on),'R',**own),_step(_step(c,'L',**on),'R',**fl),T,T,T])
def _to(name,build):
    def f(t):
        if name not in _L: _L[name]=build()
        return _L[name](t)
    return f
to_bench=_to('tb',lambda:_walkout(BH,edge,_bench(BH,heel(150,FLOORX,.105))[0]))
to_stool=_to('ts',lambda:_walkout(SH,_narrow,_stool()[0],.165))
to_bench_back=_to('tw',lambda:_walkout(BH,backward,_supi()[0],.215))
def _stepup():
    st,r1,r2,r3=_sitback(BH,edge); T=key(_highs()[0]); g=T['L']; on={k:g[k] for k in('ankle','foot','toe','yaw','knee')}; k3=key(r3); own={k:k3['L'][k] for k in on}
    up=dict(ankle=(-.020,.120,.520),foot=125,toe=128,yaw=8,knee=(-1,.15,1)); ov=dict(ankle=(-.200,.105,.640),foot=150,toe=152,yaw=6,knee=(-1,.10,1)); a,b,c,d=[lerp(k3,T,u) for u in(.15,.35,.6,.85)]; S=lambda q,l,r:_step(_step(q,'L',**l),'R',**r)
    return Keys([0,.08,.46,.76,.94,1.16,1.36,1.52,1.60,1.82,2.02,2.18,2.4,2.45],[st,st,r1,r2,r3,S(a,own,up),S(b,own,ov),S(b,own,on),S(b,own,on),S(c,up,on),S(d,ov,on),T,T,T])
to_high=_to('th',_stepup)
def _toone():
    st,r1,r2,r3=_sitback(BH,edge,.190); T=key(_ones()[0]); k3=key(r3); on={k:T['L'][k] for k in('ankle','foot','toe','yaw','knee')}; own={k:k3['L'][k] for k in on}; mid=dict(ankle=(.190,.150,.150),foot=88,toe=92,yaw=14,knee=(-1,.24,.5))
    arm=T['R']; hold={k:k3['R'][k] for k in arm if k not in on}; a,b,c=[lerp(k3,T,u) for u in(.2,.45,.7)]; S=lambda q,l,r,h=None:_step(_step(q,'L',**l),'R',**{**r,**(hold if h is None else h)})
    w=np.array(T['R']['wrist']); fr=dict(wrist=(.440,.330,.700),rel=0,flat=0,hx=.7,hf=(-.8,-.5,.2),hn=(.2,-.9,-.3),fist=.3,pole=(.2,1,-.6),clav=(2,0),hz=0); end={**{k:T['R'][k] for k in hold},'rel':0}
    return Keys([0,.08,.46,.76,.94,1.10,1.26,1.32,1.48,1.64,1.98,2.30,2.35],[st,st,r1,r2,r3,S(a,mid,own),S(b,on,own),S(b,on,own),S(c,on,mid),S(c,on,on),S(lerp(k3,T,.9),on,on,fr),S(T,on,on,end),S(T,on,on,end)])
to_one=_to('to',_toone)
# ---------------------------------------------------------------- hands on the floor, heels on a bench: hips up in one line
LEANF=heel(163,FX-.070,.100,FH)
def _lean(br=0):
    w=_behind()['wrist']; sx=w[0]+.012; z=WH+np.sqrt((.5251*.998)**2-(w[1]-.207)**2-.012**2)
    return dict(S=(sx,z+.001*br),chest=179+.5*br,pelvis=181+.3*br,head=189-.5*br,clav=(-17,-2),**_behind(),**{**LEANF,'knee':(-.2,.03,1)})
def lean_hold(t,D=4.0): return _lean(np.sin(2*np.pi*t/D)+.3*np.sin(2*np.pi*t*7/D))
def _tolean():
    a=key(_sitting()); T=key(_lean()); on={k:T['L'][k] for k in('ankle','foot','toe','yaw','knee')}; own={k:a['L'][k] for k in on}; S=lambda q,l,r:_step(_step(q,'L',**l),'R',**r)
    up=dict(ankle=(.030,.120,.560),foot=128,toe=130,yaw=6,knee=(-1,.12,1)); ov=dict(ankle=(-.190,.105,.640),foot=150,toe=152,yaw=5,knee=(-1,.08,1))
    b=key(dict(hip=(.700,.200),pelvis=112,chest=108,head=98,clav=(-12,2),**_behind(),**{k:own[k] for k in own})); c=key(dict(hip=(.655,.260),pelvis=128,chest=122,head=110,clav=(-14,1),**_behind(),**own)); d=key(dict(hip=(.600,.370),pelvis=150,chest=146,head=140,clav=(-16,0),**_behind(),**own))
    return Keys([0,.06,.34,.60,.78,.86,1.12,1.36,1.54,2.15,2.3],[a,a,S(b,own,up),S(b,own,ov),S(b,own,on),S(b,own,on),S(c,up,on),S(c,ov,on),S(d,on,on),T,T])
to_lean=_to('tl',_tolean)
# ---------------------------------------------------------------- feet on a box behind him: pike push-ups
BOX=dict(x=.660,h=.500); PT=.800; TOE=dict(L=PT,R=PT)
def _ep(d,g):
    """d=0 arms straight, d=1 head just above the floor; g: how the hands are placed"""
    m=lambda a,b:np.array(a,float)*(1-d)+np.array(b,float)*d; y=g['y']; sx=float(m(g.get('sx',(.030,-.030))[0],g.get('sx',(.030,-.030))[1])); top=WH+np.sqrt((.5251*.997)**2-(y-.197)**2-.030**2); z=top+(g['low']-top)*d
    p=dict(S=(sx,z),chest=float(m(-76,-84)),pelvis=float(m(-73,-78)),head=float(m(-88,-74)),clav=tuple(m((9,17),(3,8))),pole=tuple(m(*g['pole'])),wrist=(0,y,WH),turn=g['turn'],palm=(0,-1,0),flat=1,knee=(-1,.04,0),yaw=0); p['ankle']=planted(TOE,86,base=BOX['h'],wide=.100); return p
PIKES=dict(regular=dict(y=.262,turn=14,low=.350,pole=((1,.25,.1),(1,.72,.25))),diamond=dict(y=.147,turn=-32,low=.352,pole=((1,.45,.1),(1,.80,.25)),sx=(.035,-.006)),wide=dict(y=.400,turn=24,low=.345,pole=((.8,.6,.1),(.55,1,.25))))
def _pikes(kind,D,ks):
    g=PIKES[kind]
    def f(t): return _ep(seg(t,ks[0],ks[1])-seg(t,ks[2],ks[3]),g)
    return f
pike_high=_pikes('regular',2.5,(.15,1.12,1.22,2.28)); pike_dia=_pikes('diamond',2.3,(.14,1.04,1.12,2.08)); pike_dia_hold=_pikes('diamond',3.2,(.14,1.04,2.04,3.0)); pike_wide=_pikes('wide',2.05,(.10,.94,1.00,1.86))
def _climbup(top,edge_x,z0,T0,hips):
    """hands on the floor, then one foot after the other goes up onto the box"""
    st=STAND0; cr=crouch(); T=key(top); on={k:T['L'][k] for k in('ankle','foot','toe','yaw','knee')}; c0=key(cr); own={k:c0['L'][k] for k in on}; S=lambda q,l,r:_step(_step(q,'L',**l),'R',**r)
    lift=dict(ankle=(edge_x-.200,.115,z0+.100),foot=20,toe=26,yaw=6,knee=(-1,.18,-.4)); ov=dict(ankle=(edge_x+.120,.105,z0+.230),foot=22,toe=40,yaw=3,knee=(-1,.10,-.5)); K=lambda h,pe,ch,hd:key({**cr,'hip':h,'pelvis':pe,'chest':ch,'head':hd,'clav':(11,4)}); a,b,c=[K(*h) for h in hips]
    w=both(key(lerp(STAND0,c0,.55)),wrist=(-.030,.300,.420),flat=.2); w['hip']=np.array(w['hip'])+[.06,0]
    return Keys([0,.05,.46,.84,.92,1.20,1.42,1.60,1.68,1.96,2.18,2.36,2.62,2.7],[st,st,w,cr,cr,S(a,own,lift),S(b,own,ov),S(b,own,on),S(b,own,on),S(c,lift,on),S(c,ov,on),lerp(S(c,on,on),T,.6),T,T])
PHIPS=[((.330,.735),-24,-36,-20),((.300,.815),-38,-48,-34),((.200,.930),-58,-64,-60)]
def to_box(t):
    if 'bx' not in _L: _L['bx']=_climbup(_ep(0,PIKES['regular']),BOX['x'],BOX['h'],PT,PHIPS)
    q=_L['bx'](t); return q
def _handstep(kind):
    """each hand in turn moves to its new place"""
    A,B=key(_ep(0,PIKES['regular'])),key(_ep(0,PIKES[kind])); arm=('wrist','turn','pole','clav'); D=.95
    def f(t):
        k='hs'+kind
        if k not in _L:
            m=lerp(A,B,.5); K=[A,A]; half=lerp(A,B,.5); half={**half,'L':{**half['L'],**{a:B['L'][a] for a in arm}},'R':{**half['R'],**{a:A['R'][a] for a in arm}}}; _L[k]=Keys([0,.08,.44,.50,.86,D],[A,A,half,half,B,B])
        q=_L[k](t)
        for s,a,b in(('L',.08,.44),('R',.50,.86)):
            u=(t-a)/(b-a)
            if 0<u<1: w=np.array(q[s]['wrist'],float); w[2]+=.050*np.sin(np.pi*u); q[s]['wrist']=w; q[s]['flat']=1-.2*np.sin(np.pi*u)
        return _toes(q,.100,BOX['h'],TOE)
    return f
to_dia,to_wide=_handstep('diamond'),_handstep('wide')
# ---------------------------------------------------------------- pseudo push-up to pike press: hands by the waist, feet on a bench further back
FAR=dict(x=.930,h=.450); FT=dict(L=1.075,R=1.075)
def _far(S,chest,pelvis,head,clav,pole,toe=84):
    p=dict(S=S,chest=chest,pelvis=pelvis,head=head,clav=clav,pole=pole,wrist=(0,.265,WH),turn=42,palm=(0,-1,0),flat=1,knee=(-.2,.03,-1),yaw=0); p['ankle']=planted(FT,toe,base=FAR['h'],wide=.100); return p
def _pp():
    pl=_far((-.135,.522),-11,-18,8,(14,0),(1,.20,.02)); dn=_far((-.180,.360),-12,-14,10,(4,-1),(1,.35,.3)); bt=_far((-.200,.212),-15,-13,8,(-4,-2),(1,.40,.45)); md=_far((-.040,.410),-42,-34,-14,(7,3),(1,.40,.25)); tp=_far((.185,.503),-70,-64,-62,(11,16),(1,.25,.1)); bk=_far((.035,.543),-40,-34,-26,(13,8),(1,.20,.05)); return pl,dn,bt,md,tp,bk
def pseudo(t,D=5.25):
    if 'pp' not in _L: pl,dn,bt,md,tp,bk=_pp(); _L['pp']=Keys([0,.12,.75,1.22,1.42,2.15,2.85,3.35,4.15,4.85],[pl,pl,dn,bt,bt,md,tp,tp,bk,pl],D)
    return _toes(_L['pp'](t),.100,FAR['h'],FT)
def to_far(t):
    if 'tf' not in _L: _L['tf']=_climbup(_pp()[0],FAR['x'],FAR['h'],FT['L'],[((.400,.640),-8,-18,2),((.440,.640),-8,-14,4),((.420,.610),-6,-6,8)])
    return _L['tf'](t)
MOVES.update({'plank-in-and-outs':(in_out,1.12),'plank-in-and-out-and-open-and-closed':(in_out_wide,2.2),
       'to-seated':(to_seated,1.55),'to-seated-hold':(to_held,1.0),'seated-in-and-outs':(seat_io,1.2),'seated-in-and-out-dumbbell':(seat_db,1.24),'seated-in-and-outs-resistance-band':(seat_band,1.24),'seated-in-and-outs-weighted-vest':(seat_vest,1.9),
       'to-stool':(to_stool,2.1),'to-bench':(to_bench,2.1),'to-bench-reversed':(to_bench_back,2.1),'to-two-benches':(to_high,2.45),'to-one-arm-bench':(to_one,2.35),'to-lean-hold':(to_lean,2.3),
       'beginner-bench-dips':(stool_dip,1.72),'bench-dips':(bench_dip,1.95),'supinated-bench-dips':(supi_dip,2.15),'elevated-bench-dips':(high_dip,1.88),'one-arm-bench-dips':(one_dip,2.0),'elevated-bench-dip-lean-hold':(lean_hold,4.0),
       'to-box-pike':(to_box,2.7),'to-diamond-pike':(to_dia,.95),'to-wide-pike':(to_wide,.95),'to-bench-plank':(to_far,2.7),
       'elevated-pike-push-up':(pike_high,2.5),'elevated-diamond-pike-push-up':(pike_dia,2.3),'elevated-diamond-pike-push-ups-and-hold':(pike_dia_hold,3.2),'elevated-wide-pike-push-up':(pike_wide,2.05),'elevated-pseudo-push-ups-to-pike-press':(pseudo,5.25)})
