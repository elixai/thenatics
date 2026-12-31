# ================================================================= chin ups: the same as pull ups, with the palms toward him
# ------- leaning back from the low bar
CIN=dict(regular=.34,wide=.72,close=.10)          # how far his elbows go out to the sides; closer to his ribs than in a pull up
CG={k:{s:hold(y,1) for s in 'LR'} for k,y in LY.items()}
def _cb(kind): return bottom('chin-'+kind,CG[kind])
def _cpull(kind,d,phi=0,more=0,hands=None,**k):
    """d=0 hanging back on long arms, d=1 chest at the bar"""
    b=_cb(kind); return _row(b+(TOP+more-b)*d,hands or CG[kind],phi,out=k.pop('out',CIN[kind]),d=d,**k)
def _creps(kind,D,ks,lo=0,hi=1,**k):
    """down at t=0; up between ks[0] and ks[1], down between ks[2] and ks[3]"""
    return lambda t:_cpull(kind,lo+(hi-lo)*(seg(t,ks[0],ks[1])-seg(t,ks[2],ks[3])),**k)
def _crow3(P,C,less=0,n=3):
    """n pulls with each grip: wide, at shoulder width, close; P: seconds for one pull, C: for moving the hands"""
    r=n*P+C; names=['wide','regular','close']
    def f(t):
        t=t%(3*r); i=int(t/r); v=t-i*r; a,b=names[i],names[(i+1)%3]; w=v%P if v<n*P else 0; d=seg(w,.05,.52*P)-seg(w,.60*P,P-.02) if v<n*P else 0
        u=v-n*P; q={'L':seg(u,-.06,C*.52),'R':seg(u,C*.46,C)}; H={s:change(hold(LY[a],1),hold(LY[b],1),q[s],.055) for s in 'LR'}; k=(q['L']+q['R'])/2
        A,B=_cb(a),_cb(b); s_=np.sin(np.pi*k)**.5 if 0<k<1 else 0; lo=(A*(1-k)+B*k)*(1-s_)+max(A,B)*s_; return _row(lo+(TOP-less-lo)*d,H,out=CIN[a]*(1-k)+CIN[b]*k,d=d)
    return f
def chin_archer(t):
    """over to one hand while the other arm stays long"""
    d=seg(t,.07,.72)-seg(t,.84,1.50); return _cpull('wide',d,phi=15.5*d**1.15,more=.3,out=.72-.20*d)
def _celev(d):
    lo=TH.get('chin-box')
    if lo is None: lo=TH['chin-box']=_reachable(CG['regular'],-6,20,x=BOXX,z=BOXH)
    return _row(lo+(17.2-lo)*d,CG['regular'],0,x=BOXX,z=BOXH,out=CIN['regular'],d=d,head=3+8*d)
chin_box=lambda t:_celev(seg(t,.10,.88)-seg(t,1.02,1.98))
# ------- hanging from the high bar
UY=dict(regular=.255,wide=.420,close=.056,over=.300,overwide=.450,overclose=.120)          # over...: his palms away from him
def _upgrip(y,a=0,under=1):
    """a hand closed over the high bar, palm toward him; a: how far its forearm leans back (degrees)"""
    r=np.radians(a); s_=1 if under else -1; hf=np.array([np.sin(r),0,np.cos(r)]); hn=s_*np.array([np.cos(r),0,-np.sin(r)]); return dict(wrist=np.array([BAR[0],y,BAR[1]])-hf*.076-hn*.032,hf=hf,hn=hn,hx=1.,grip=1.,fist=0.)
_tab=lambda v:PchipInterpolator(np.linspace(0,1,len(v)),np.array(v,float))
# from hanging on long arms to the top: where his shoulders are behind the bar and how far below it, how he leans, his shoulder blades, where the elbows go and where his feet hang
def _style(x,top,chest,pelvis,head,cf,cu,e0,e1,feet,drop,foot): return dict(x=_tab(x),top=top,chest=_tab(chest),pelvis=_tab(pelvis),head=_tab(head),cf=_tab(cf),cu=_tab(cu),e0=e0,e1=e1,feet=_tab(feet),drop=drop,foot=foot)
CHIN=dict(
    regular=_style((.030,.082,.128,.152),.185,(91,95,99,101),(90.5,93,96,97),(100,102,106,103),(4,0,-5,-7),(27,14,2,-5),(-1,.22,-.12),(-.42,.24,-1),(.120,.095,.070,.050),.843,60),
    wide=_style((.030,.078,.126,.152),.195,(91,95,99,101),(90.5,93,96,97),(100,103,107,103),(4,0,-5,-7),(27,14,2,-4),(-.75,.62,-.15),(-.30,.62,-1),(.120,.095,.070,.050),.843,60),
    close=_style((.030,.085,.130,.155),.200,(91,96,101,104),(90.5,94,98,100),(100,103,108,106),(6,3,0,-2),(27,15,3,-4),(-1,.10,-.10),(-.45,.40,-1),(.120,.080,.040,.015),.843,60),
    head=_style((.030,.030,.006,-.018),.262,(91,90,86,82),(90.5,90,88,86),(102,92,74,60),(3,-2,-6,-6),(26,14,4,1),(-.85,.45,-.15),(-.15,.85,-1),(.120,.120,.125,.130),.843,60),
    over=_style((.030,.078,.118,.150),.181,(91,97,100,101),(90.5,93,96,97),(94,103,109,111),(4,-2,-6,-7),(27,11,2,-7),(-.25,.90,-.35),(-.25,.66,-1),(.120,.075,.040,.020),.843,60),
    overwide=_style((.030,.076,.120,.150),.195,(91,96,100,101),(90.5,93,96,97),(94,103,109,109),(4,-1,-5,-7),(27,14,3,-5),(-.25,1,-.20),(-.18,.85,-1),(.120,.080,.050,.030),.843,60),
    overclose=_style((.030,.082,.128,.158),.190,(91,97,101,103),(90.5,94,97,99),(94,103,109,110),(6,2,-1,-3),(27,14,3,-5),(-.80,.55,-.20),(-.45,.62,-1),(.120,.075,.040,.018),.843,60),
    neck=_style((.026,.018,-.002,-.014),.190,(88,85,80,76),(91,94,98,101),(80,74,64,58),(3,-1,-4,-4),(26,15,5,0),(-.85,.45,-.15),(-.05,.75,-1),(.070,-.050,-.200,-.290),.852,52))
def _chin(d,kind='regular',y=None,hands=None,body=None):
    """d=0 hanging on long arms, d=1 at the top; hands: for each side its grip, when they aren't the same; body: a mix of two kinds"""
    a,b,u=body or (kind,kind,0); A,B=CHIN[a],CHIN[b]; d=float(np.clip(d,0,1.06)); e=min(d,1.); m=lambda k:float(A[k](e))*(1-u)+float(B[k](e))*u; n=lambda k:np.array(A[k],float)*(1-u)+np.array(B[k],float)*u
    ys={s:(UY.get(kind,UY['regular']) if y is None else y) for s in 'LR'}; ang={s:0. for s in 'LR'}; x=BAR[0]+m('x')
    p=dict(S=(x,1.7),pelvis=m('pelvis'),chest=m('chest'),head=m('head'),clav=(m('cf'),m('cu')),palm=(0,-1,0),turn=14,flat=0,rel=0,ankle=(.25,.1,.25),foot=n('foot'),toe=n('foot')+10,yaw=6,knee=(-1,.10,0)); p['pole']=_swing_to(n('e0'),n('e1'),e**.7)
    for _ in range(3):
        for s in 'LR': p[s]=dict(hands[s] if hands else _upgrip(ys[s],ang[s],not kind.startswith('over')))
        H=solve2(p)[1]; far=[]
        for s,sg in(('L',-1),('R',1)):
            if p[s].get('grip',1)<.5: continue
            w=np.array(p[s]['wrist'],float)*[1,sg,1]; sh=H['upperarm01.'+s]; far.append(w[2]-np.sqrt((.5251*.9975)**2-(w[1]-sh[1])**2-(w[0]-sh[0])**2)-sh[2]+p['S'][1])          # as low as this arm lets him hang
        lo=max(far); p['S']=(x,lo+(BAR[1]-n('top')-lo)*d)
        if hands: break
        H=solve2(p)[1]
        for s in 'LR': v=H['wrist.'+s]-H['lowerarm01.'+s]; ang[s]=.75*float(np.clip(np.degrees(np.arctan2(v[0],v[2])),-40,30))
    return _hips(p,m('feet'),np.sqrt(n('drop')**2-m('feet')**2))          # drop: how long his legs are, from hip to ankle
def _cups(kind,ks,y=None): return lambda t:_chin(seg(t,ks[0],ks[1])-seg(t,ks[2],ks[3]),kind,y)
def _hang0(kind):
    if 'hang-'+kind not in _L: _L['hang-'+kind]=_chin(0,kind)
    return _L['hang-'+kind]
def _cup3(reps,P,C,stay=0.,names=('wide','regular','close')):
    """reps pulls with each grip, the hands moving one after the other while he hangs; stay: seconds at the top in the last one"""
    r=reps*P+C
    def f(t):
        t=t%(3*r+stay); i=min(int(t/r),2); v=t-i*r; a,b=names[i],names[(i+1)%3]
        if stay and i==2:
            z=(reps-1)*P+.50*P
            if v>z: v=max(z,v-stay)
        w=v%P if v<reps*P else 0; d=seg(w,.06,.44*P)-seg(w,.52*P,.96*P) if v<reps*P else 0; u=v-reps*P
        if u<=-.05: return _chin(d,a)
        q={'L':seg(u,-.05,C*.54),'R':seg(u,C*.46,C+.0)}; k=(q['L']+q['R'])/2; h=lambda n,s:{x:_hang0(n)[s][x] for x in('wrist','hf','hn','hx','grip','fist')}; H={s:_mix(h(a,s),h(b,s),q[s]) for s in 'LR'}; l={s:np.sin(np.pi*q[s]) for s in 'LR'}
        for s in 'LR': H[s]['wrist']=np.array(H[s]['wrist'],float)+np.array([-.030*l[s],0,.045*l[s]]); H[s]['grip']=1-.5*l[s]
        p=_chin(0,hands=H,body=(a,b,k)); g=l['L']-l['R']          # he leans over to the hand that holds on
        p['y']=.030*g; p['rollc']=-2.5*g; return _hips(p,.120,.834)
    return f
# ---------------------------------------------------------------- one arm
def _freearm(p,s='R',up=0.,fwd=0.):
    """the free arm hangs beside him, however he leans"""
    H=solve2({**p,s:{'clav':(0,-2),**p.get(s,{}),'wrist':(0,.3,1.),'pole':(1,.3,0)}})[1]; sg=1 if s=='L' else -1; a=H['upperarm01.'+s]; c,rl=float(p['chest']),float(p.get('rollc',0)); o=lambda v:turned((v[0],-sg*v[1],v[2]),c,rl); w=a+o((-.075-fwd,.092,-.500+up)); f=o((-.10,-.03,-1)); n=o((.12,-1,.0)); m=o((1,.35,0)); q=lambda v:np.array([v[0],-sg*v[1],v[2]]); p[s]={**p.get(s,{}),**dict(wrist=q(w),hf=q(f),hn=q(n),hx=1.,grip=0.,fist=.16,pole=q(m),clav=(0,-2))}; return p
OY1=.075          # how far to his left the hand holds the bar
def _onearm(d):
    e=float(d); m=lambda a,b,c=None:a+(b-a)*e if c is None else float(_tab((a,c,b))(e))
    p=dict(S=(BAR[0]+m(.035,.150,.105),1.7),y=m(.115,.035,.085),rollc=m(-9,-13,-10),rollp=m(-4,-22,-9),rollh=m(-4,3),pelvis=m(91,112,96),chest=m(92,104,96),head=m(103,104),clav=(0,0),palm=(0,-1,0),turn=14,flat=0,rel=0,ankle=(.25,.1,.25),foot=60,toe=70,yaw=6,knee=(-1,.10,0))
    a=0.
    for _ in range(3):
        p['L']=dict(_upgrip(OY1,a),clav=(m(6,-2),m(30,-2)),pole=_swing_to((-1,.10,-.15),(-.55,.30,-1),e**.7)); p=_freearm(p); H=solve2(p)[1]; sh=H['upperarm01.L']; w=np.array(p['L']['wrist'],float)*[1,-1,1]; lo=w[2]-np.sqrt((.5251*.9975)**2-(w[1]-sh[1])**2-(w[0]-sh[0])**2)-sh[2]+p['S'][1]; p['S']=(p['S'][0],lo+(BAR[1]-.215-lo)*e); H=solve2(p)[1]; v=H['wrist.L']-H['lowerarm01.L']; a=.75*float(np.clip(np.degrees(np.arctan2(v[0],v[2])),-40,30))
    p=_freearm(p); H=solve2(p)[1]; fw,sd=m(.095,-.300,-.02),m(.020,.330,.090)          # his legs swing out ahead of him and to the side he holds on with
    for s,sg in(('L',-1),('R',1)): h=H['upperleg01.'+s]; w=h+[fw,-sd-sg*.012,-np.sqrt(m(.842,.856)**2-fw*fw-sd*sd)]; p[s].update(ankle=(w[0],sg*w[1],w[2]))
    return p
def one_chin(t): return _onearm(seg(t,.35,1.72)-seg(t,1.98,3.42))
def explosive_chin(t):
    """a hard pull with both hands; at the top the right one lets go for a moment"""
    d=seg(t,.05,.64)-seg(t,1.00,1.55); g=seg(t,.48,.76)-seg(t,.80,1.08); p=_chin(d,'regular',y=.215); g=float(np.clip(g,0,1)); p=_hips(p,.120-.200*d,.838)
    if g<=0: return p
    q=_freearm({k:v for k,v in p.items()},'R',up=.05,fwd=.05); a={**{k:np.array(p[k]) if np.ndim(p[k]) else p[k] for k in('pole','clav')},**p['R']}; b=q['R']; k=np.sin(np.pi*g)
    r={n:np.array(a[n],float)*(1-g)+np.array(b[n],float)*g for n in('wrist','pole','clav')}; v=[(a['hf'],a['hn']),((-.75,.35,.55),(.45,-.35,.80)),((-.60,.45,-.65),(-.20,-.90,.35)),(b['hf'],b['hn'])]; i=min(int(g*3),2); r.update({n:_swing_to(v[i][j],v[i+1][j],g*3-i) for j,n in enumerate(('hf','hn'))}); r['hn']=r['hn']-r['hf']*(r['hn']@r['hf']); r['wrist']=r['wrist']+np.array([-.110,.035,.020])*k; r['hf']/=np.linalg.norm(r['hf']); r['hn']/=np.linalg.norm(r['hn']); p['R']={**p['R'],**r,'hx':1.,'grip':(1-g)**2,'fist':.16*g}; p['y']=-.022*g; p['rollc']=-3*g; return p
# ---------------------------------------------------------------- upside down: legs straight up in front of the bar, his back level with the floor
def _inverted(d):
    m=lambda a,b:a+(b-a)*d; y=UY['regular']; a=0.; p=dict(S=(BAR[0]+m(.030,.213),1.7),pelvis=m(214,206),chest=m(181,189),head=m(166,176),clav=(m(4,-9),m(10,-3)),palm=(0,-1,0),turn=14,flat=0,rel=0,ankle=(0,.1,2.),foot=m(262,264),toe=m(262,264),yaw=4,knee=(1,.05,.1)); p['pole']=_swing_to((-1,.25,.10),(-.30,.45,-1),d**.7)
    for _ in range(3):
        for s in 'LR': p[s]=_upgrip(y,a)
        H=solve2(p)[1]; w=np.array(p['L']['wrist'],float)*[1,-1,1]; sh=H['upperarm01.L']; lo=w[2]-np.sqrt((.5251*.9975)**2-(w[1]-sh[1])**2-(w[0]-sh[0])**2)-sh[2]+p['S'][1]; p['S']=(p['S'][0],lo+(BAR[1]-.252-lo)*d); H=solve2(p)[1]; v=H['wrist.L']-H['lowerarm01.L']; a=.75*float(np.clip(np.degrees(np.arctan2(v[0],v[2])),-45,30))
    H=solve2(p)[1]; h=(H['upperleg01.L']+H['upperleg01.R'])/2; fx=m(.085,.045); p['ankle']=(h[0]+fx,.070,h[2]+np.sqrt(.845**2-fx*fx)); return p
def _inrow(ks): return lambda t:_inverted(seg(t,ks[0],ks[1])-seg(t,ks[2],ks[3]))
# ---------------------------------------------------------------- jumping up to the bar
def _jumpup(kind,k,D):
    """k: when he leaves the floor, holds the bar, is at the top, starts down, hangs, lets go, lands, stands again"""
    off,grab,top,down,hang,let,land,up=k; st=both(STAND0,hf=(0,0,-1),hn=(0,-1,0)); y=UY[kind]; g=_upgrip(y); G={n:g[n] for n in('hf','hn')}; W=np.array(g['wrist'],float); air=lambda x,h,f,z:dict(ankle=(x,.115,z),foot=f,toe=f+14,yaw=9,knee=(-1,.18,0))
    dp=base((AX+.105,.800),66,68,98,clav=(1,-2),**ball(90,90),**{'wr':(.10,.24,-.44),'pole':(1,.35,0),'palm':(-.7,-1,0)}); dp.update(hf=(.15,.05,-1),hn=(-.7,-.7,-.1),hx=.6)
    sw=base((AX+.045,.925),81,82,103,clav=(2,8),**ball(82,90),**{'wr':(-.36,.06+.5*(y-.25),-.14),'pole':(.5,.35,-1),'palm':(-.1,-.2,1)}); sw.update(hf=(-.85,0,.45),hn=(.45,-.05,.85),hx=.8)
    to=base((AX-.005,1.003),88,91,106,clav=(4,18),**ball(60,90),**{'wr':(-.20,y-.205+.02,.36),'pole':(-.9,.3,-.4),'palm':(1,-.2,0)}); to.update(**G,hx=.9,fist=.05)
    d0=.30; gr=_chin(d0,kind); gr.update({n:v for n,v in air(AX+.035,0,58,.360).items()})
    T=[0,.06,off-.31,off-.13,off,grab]; Q=[st,st,dp,sw,to,gr]
    for u in(.35,.70): T.append(grab+(top-grab)*u); Q.append(_chin(d0+(1-d0)*seg(u,-.35,1),kind))
    T+=[top,down]; Q+=[_chin(1,kind)]*2
    for u in np.linspace(0,1,7)[1:]: T.append(down+(hang-down)*u); Q.append(_chin(1-seg(u,0,1.0),kind))
    rl=base((AX-.005,1.045),90,91,96,clav=(3,18),**ball(58,86,.042),**{'wr':(-.20,y-.205+.05,.37),'pole':(-.8,.5,-.5),'palm':(1,-.2,0)}); rl.update(**G,hx=.9,grip=.15)
    ld=base((AX+.01,1.000),88,90,93,clav=(2,6),**ball(62,90),**{'wr':(-.24,.36,.02),'pole':(.4,.3,-1),'palm':(.3,-.3,.8)}); ld.update(hf=(-.70,.25,.55),hn=(.5,-.35,.7),hx=.8); ab=base((AX+.080,.845),74,78,92,clav=(2,0),**ball(90,90),**{'wr':(-.14,.30,-.34),'pole':(1,.4,-.2),'palm':(-.3,-1,.2)}); ab.update(hf=(-.55,.10,-.75),hn=(-.25,-.85,.1),hx=.6)
    T+=[hang+.05,let,land-.02,land+.14,up,D]; Q+=[_chin(0,kind),rl,ld,ab,st,st]; return Keys(T,Q)
def _jumpset(name,kind,k,D):
    def f(t):
        if name not in _L: _L[name]=_jumpup(kind,k,D)
        return _L[name](t%D)
    return f
JN3=(.74,.90,1.60,1.70,2.26,2.46,2.68,3.02); JP=3.06
def jump_three(t):
    i=int(t/JP)%6; return _jumpset('jn3'+str(i//2),['wide','regular','close'][i//2],JN3,JP)(t-int(t/JP)*JP)
# ---------------------------------------------------------------- getting there
def _tochinbar():
    """to the low bar as before, the palms from below"""
    y=LY['regular']; U=lambda e:_grip(y,e,1); T=_k(_cpull('regular',0)); st=both(STAND0,hf=U(-32)['hf'],hn=U(-32)['hn']); F=ball(90,90); no=dict(palm=(0,-1,0),turn=14,flat=0,rel=0); g=U(-32); g0={**g,'wrist':np.array(g['wrist'])+[.060,.020,-.055],'grip':.15}; pl=(.5,.45,-1)
    r0=dict(hip=(AX+.006,.962),pelvis=90,chest=89,head=80,clav=(6,0),pole=pl,**g0,**no,**F); r1={**r0,**g,'hip':(AX+.004,.958),'chest':88}
    a=_k(dict(hip=(.215,.885),pelvis=102,chest=100,head=92,clav=(4,2),pole=(.6,.45,-1),**U(-10),**no,**F)); b=_k(dict(hip=(.105,.790),pelvis=117,chest=113,head=108,clav=(7,3),pole=(.7,.45,-1),**U(3),**no,**F)); c=_k(dict(hip=(.050,.680),pelvis=133,chest=130,head=132,clav=(9,4),pole=(.8,.45,-1),**U(13),**no,**F))
    own=_own(a,'L'); on=_own(T,'L'); half={**ball(94,92,0,-.215,.120,10),'knee':(-1,.14,.3)}; up=dict(ankle=(.050,.140,.190),foot=100,toe=100,yaw=14,knee=(-1,.2,.4)); mid=dict(ankle=(-.200,.125,.200),foot=112,toe=114,yaw=12,knee=(-1,.14,.8)); m2=dict(ankle=(-.440,.112,.180),foot=122,toe=124,yaw=8,knee=(-1,.1,.8)); S=lambda q,l,r:_step(_step(q,'L',**l),'R',**r)
    return Keys([0,.08,.44,.60,.80,.98,1.03,1.22,1.42,1.47,1.62,1.80,2.04,2.1],[st,st,r0,r1,S(lerp(_k(r1),a,.7),own,up),S(a,own,half),S(a,own,half),S(b,mid,half),S(c,on,half),S(c,on,half),S(lerp(c,T,.35),on,m2),S(lerp(c,T,.7),on,on),T,T])
to_chin_bar=_within(_tochinbar,'clb')
to_chin_wide=_handover(lambda:_cpull('regular',0),lambda:_cpull('wide',0),.90,'clw'); to_chin_close=_handover(lambda:_cpull('regular',0),lambda:_cpull('close',0),.90,'clc')
def _tochinbox():
    A=_k(_cpull('regular',0)); T=_k(_celev(0)); o,n=_own(A,'L'),_own(T,'L'); S=lambda q,l,r:_step(_step(q,'L',**l),'R',**r)
    up=dict(ankle=(-.700,.115,.560),foot=135,toe=138,yaw=6,knee=(-1,.12,1)); ov=dict(ankle=(-1.060,.108,.690),foot=158,toe=160,yaw=5,knee=(-.8,.08,1)); a,b,c=[lerp(A,T,u) for u in(.12,.35,.62)]
    return Keys([0,.05,.36,.60,.78,.84,1.12,1.34,1.50,1.72,1.8],[A,A,S(a,o,up),S(a,o,ov),S(b,o,n),S(b,o,n),S(b,up,n),S(c,ov,n),S(lerp(A,T,.85),n,n),T,T])
to_chin_box=_within(_tochinbox,'clx')
def _mountbar(name,end,kind='regular',arms=2):
    """a small jump to the bar, then he lets himself down into a loose hang"""
    def f(t):
        if name not in _L:
            j=_jumpup(kind,(.75,.92,1.6,1.7,2.3,2.4,2.6,2.9),3.0); hg=key(end()); at=[j(0),j(0),j(.44),j(.62),j(.75)]; gr=key(_chin(.22,kind)); so=key(_chin(.10,kind)); gr=both(gr,ankle=np.array([AX+.03,.12,.31]))
            if arms==1:          # only his left hand goes up
                st=both(STAND0,hf=(0,0,-1),hn=(0,-1,0)); fr={k:st['R'][k] for k in('pole','palm','flat','turn','clav','hf','hn','hx','grip','fist','rel','wr','thumb','hz')}
                at=[at[0],at[0]]+[one(q,'R',**{**fr,'wr':np.array([-.03,.09,-.485]),'rel':1.,'clav':np.array([1.,-1.])}) for q in at[2:]]; gr=lerp(at[-1],hg,.75); so=lerp(at[-1],hg,.93)
                for q in(gr,so): q['L']={**q['L'],**{k:hg['L'][k] for k in('wrist','hf','hn','hx','grip','fist')}}; q['R'].update(rel=0.)
                gr['hip']=np.array([float(hg['hip'][0]),float(hg['hip'][1])+.075]); so['hip']=np.array([float(hg['hip'][0]),float(hg['hip'][1])+.018])
                for q,z in((gr,.33),(so,.29)): q['L']['ankle']=np.array([hg['L']['ankle'][0],hg['L']['ankle'][1],z]); q['R']['ankle']=np.array([hg['R']['ankle'][0],hg['R']['ankle'][1],z])
            _L[name]=Keys([0,.10,.42,.59,.73,.92,1.12,1.6,1.7],at+[gr,so,hg,hg])
        return _L[name](t)
    return f
def _toinverted(D=1.7):
    """from the hang his legs go up in front of him until his hips are above his shoulders"""
    A=key(_chin(0)); T=key(_inverted(0)); y=UY['regular']
    def q(u,S,pel,ch,hd,leg,cl=(2,14)):
        p=dict(S=S,pelvis=pel,chest=ch,head=hd,clav=cl,palm=(0,-1,0),turn=14,flat=0,rel=0,ankle=(.2,.1,.4),foot=leg[2],toe=leg[2]+4,yaw=5,knee=leg[3],pole=_swing_to((-1,.22,-.12),(-1,.25,.10),u),**_upgrip(y)); w=np.array(p['wrist'],float)*[1,-1,1]; sh=solve2(p)[1]['upperarm01.L']; p['S']=(S[0],w[2]-np.sqrt((.5251*S[1])**2-(w[1]-sh[1])**2-(w[0]-sh[0])**2)+(p['S'][1]-sh[2])); H=solve2(p)[1]; h=(H['upperleg01.L']+H['upperleg01.R'])/2; a=np.radians(leg[0]); p['ankle']=(h[0]-np.sin(a)*leg[1],.085,h[2]-np.cos(a)*leg[1]); return key(p)
    B=BAR[0]; a=q(.15,(B+.075,.990),104,99,108,(18,.835,74,(-1,.1,.1))); b=q(.40,(B+.130,.985),134,116,118,(72,.800,130,(-.7,.1,.8))); c=q(.70,(B+.120,.985),172,146,140,(128,.800,196,(0,.1,1))); d=q(.90,(B+.070,.990),202,169,158,(164,.825,244,(.6,.08,.6)))
    return Keys([0,.10,.42,.74,1.06,1.34,D-.06,D],[A,A,a,b,c,d,T,T])
def to_inverted(t):
    if 'inv' not in _L: _L['inv']=_toinverted()
    return _L['inv'](t)
# ---------------------------------------------------------------- holding still on the high bar
def chin_hold(t,D=4.0):
    """chin over the bar: he breathes, sinks a few millimeters and pulls himself back up, his feet drift a little"""
    a=2*np.pi*t/D; b=np.sin(a); s_=(1-np.cos(a))/2; p=_chin(1-.022*s_-.004*np.sin(3*a)**2); p['chest']+=.9*b; p['head']-=.5*b; p['ankle']=np.array(p['ankle'],float)+[.016*np.sin(a)-.006*s_,0,0]; return p
to_chin_top=lambda t:_chin(seg(t,.04,.92))
def bar_hang(t,D=5.0):
    """hanging loose, palms forward: he breathes and swings a finger's width"""
    a=2*np.pi*t/D; b=np.sin(a); p=_dead(.05*(1-np.cos(2*a))/2); p['pelvis']+=.7*b; p['chest']+=.5*b; p['ankle']=np.array(p['ankle'],float)+[-.028*b,0,0]; return p
MOVES.update({'chin-up-hold':(chin_hold,4.0),'to-chin-top':(to_chin_top,.95),'hanging-on-the-bar':(bar_hang,5.0),
       'to-low-bar-chin':(to_chin_bar,2.1),'to-low-bar-chin-wide':(to_chin_wide,.90),'to-low-bar-chin-close':(to_chin_close,.90),'to-low-bar-chin-box':(to_chin_box,1.8),
       'to-chin-hang':(_mountbar('ch',lambda:_chin(0)),1.7),'to-chin-hang-wide':(_mountbar('chw',lambda:_chin(0,'wide'),'wide'),1.7),'to-chin-hang-close':(_mountbar('chc',lambda:_chin(0,'close'),'close'),1.7),'to-chin-hang-one-arm':(_mountbar('ch1',lambda:_onearm(0),'close',1),1.7),'to-inverted-hang':(to_inverted,1.7),
       'australian-chin-ups':(_creps('regular',2.2,(.10,.95,1.08,2.10)),2.2),'australian-chin-ups-weighted-vest':(_creps('regular',1.75,(.06,.76,.86,1.68),more=-VEST),1.75),
       'australian-chin-up-close-grip':(_creps('close',2.15,(.10,.93,1.05,2.05)),2.15),'australian-chin-ups-close-grip-weighted-vest':(_creps('close',1.75,(.06,.76,.86,1.68),more=-VEST),1.75),
       'australian-chin-up-wide-grip':(_creps('wide',1.75,(.06,.76,.86,1.68)),1.75),'australian-chin-ups-wide-grip-weighted-vest':(_creps('wide',1.75,(.06,.76,.86,1.68),more=-VEST),1.75),
       'australian-chin-up-wide-and-shoulder-and-close-grip':(_crow3(1.32,.36),12.96),'australian-chin-ups-wide-and-shoulder-and-close-grip-weighted-vest':(_crow3(1.32,.36,VEST),12.96),
       'archer-australian-chin-ups':(chin_archer,1.58),'half-australian-chin-ups-bottom-half':(_creps('regular',1.5,(.05,.66,.74,1.44),0,.50),1.5),'elevated-australian-chin-ups':(chin_box,2.1),
       'chin-ups':(_cups('regular',(.12,.95,1.10,2.02)),2.25),'chin-ups-close-grip':(_cups('close',(.12,.92,1.08,1.98)),2.2),'chin-ups-wide-grip':(_cups('wide',(.10,.88,1.08,2.10)),2.35),
       'chin-ups-weighted-vest':(_cups('regular',(.08,.80,.92,1.68)),1.75),'chin-ups-wide-grip-weighted-vest':(_cups('wide',(.42,1.20,1.32,2.20)),2.5),
       'chin-ups-wide-and-shoulder-and-close-grip-and-hold':(_cup3(2,2.05,.50,3.0),16.8),'chin-ups-wide-and-shoulder-and-close-grip-weighted-vest':(_cup3(2,1.98,.62),13.74),
       'behind-the-head-chin-ups':(_cups('head',(.15,1.10,1.38,2.38)),2.57),'behind-the-back-chin-ups-weighted-vest':(_cups('neck',(.10,.85,1.05,1.92)),2.1),
       'one-arm-chin-ups':(one_chin,3.7),'explosive-chin-ups-to-one-arm':(explosive_chin,1.62),'inverted-row-chin-ups':(_inrow((.25,.88,1.14,1.82)),2.4),'inverted-row-chin-ups-weighted-vest':(_inrow((.15,.75,.90,1.55)),1.85),
       'jump-chin-ups':(_jumpset('jc','regular',(.75,.92,1.76,1.90,3.10,3.36,3.62,4.05),4.15),4.15),'jumping-close-grip-chin-ups':(_jumpset('jcc','close',(.74,.90,1.58,1.74,2.66,2.80,3.02,3.36),3.42),3.42),'jumping-wide-chin-ups':(_jumpset('jcw','wide',(.74,.90,1.58,1.72,2.56,2.70,2.92,3.26),3.32),3.32),
       'jump-negative-chin-ups':(_jumpset('jn','regular',(.75,.92,1.76,1.94,3.24,3.44,3.70,4.14),4.24),4.24),'jump-negative-chin-ups-weighted-vest':(_jumpset('jnv','regular',(.80,.98,2.05,2.25,3.75,3.92,4.18,4.62),4.72),4.72),'jump-negative-chin-ups-wide-shoulder-close':(jump_three,6*JP)})
