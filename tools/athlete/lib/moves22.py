# ================================================================= crunches from the bar, superman, the bar behind his back, negative dips with a jump, box squats, the high plank
# ------- hanging from the bar: his hips roll up under him, his legs come forward a little, his arms stay long
# k: up from, up, down from, down; tilt: how far his hips roll; legs: how far his legs swing forward
HBC=dict(plain=dict(P=1.45,k=(.06,.56,.66,1.20)),vest=dict(P=1.11,k=(.03,.45,.52,.97)),tilt=29.,legs=26.)
def _barcrunch(c):
    K=HBC; p=_dead(.24*c); p.update(pelvis=p['pelvis']+K['tilt']*c,chest=p['chest']-6*c,head=p['head']-13*c); H=solve2(p)[1]; w={s:H['wrist.'+s] for s in 'LR'}
    hi=min(w[s][2]-np.sqrt((.5251*.9975)**2-(w[s][0]-H['upperarm01.'+s][0])**2-(w[s][1]-H['upperarm01.'+s][1])**2)-H['upperarm01.'+s][2] for s in 'LR'); p['S']=(p['S'][0]+.012*c,p['S'][1]+hi)
    H=solve2(p)[1]; h=(H['upperleg01.L']+H['upperleg01.R'])/2; a=np.radians(-8.2+K['legs']*c); r=.8406+.0235*c; p['ankle']=(h[0]-r*np.sin(a),.098-.012*c,h[2]-r*np.cos(a)); p['foot']=p['foot']+(K['legs']-7)*c; p['toe']=p['toe']+(K['legs']-7)*c; return p
def _barcrunches(kind):
    k=HBC[kind]['k']; return lambda t:_barcrunch(float(seg(t,k[0],k[1])-seg(t,k[2],k[3])))
# ------- superman: flat on the floor, then chest, arms and legs all come up
SPM=dict(P=2.42,k=(.22,.88,1.20,2.06),x=.415,z=(.150,.156),pelvis=(2.,4.),chest=(5.,37.),head=(17.,41.),legs=(3.2,21.),foot=(6.,-52.))
def _superman(u):
    K=SPM; m=lambda a:a[0]+(a[1]-a[0])*u; p=dict(hip=(K['x'],m(K['z'])),y=0,pelvis=m(K['pelvis']),chest=m(K['chest']),head=m(K['head']),rollc=0,rollp=0,clav=(9,16+6*u),palm=(0,-1,0),turn=6,flat=0,rel=1,wrist=(0,0,0),wr=(-.5,0,0),hf=(-1,.03,0),hn=(0,0,-1),hx=1,fist=.03,grip=0,pole=(.2,1.,-.1),knee=(0,0,-1),yaw=0,ankle=(1.28,.085,.2),foot=m(K['foot']),toe=m((72.,-46.)))
    H=solve2(p)[1]; h=(H['upperleg01.L']+H['upperleg01.R'])/2; a=np.radians(m(K['legs'])); p['ankle']=(h[0]+.8655*np.cos(a),.085,h[2]+.8655*np.sin(a)); sh=H['upperarm01.L'][2]
    lo=WH+.004-sh; e=np.radians(np.degrees(np.arcsin(np.clip(lo/.516,-1,1)))*(1-u)+19*u); p['wr']=(-.516*np.cos(e),.012,.516*np.sin(e)); g=e*u-np.radians(3)*(1-u); p['hf']=(-np.cos(g),.03,np.sin(g)); p['hn']=(-np.sin(g),0,-np.cos(g)); return p
def superman(t): k=SPM['k']; return _superman(float(seg(t,k[0],k[1])-seg(t,k[2],k[3])))
# ------- the bar behind his back. Chin up: palms facing down, on top of the bar, thumbs out, elbows back. Pull up: palms facing up, under it, thumbs in, hands close, elbows out.
# x: where his toes are; hi: how steep he is at the top (how steep at the bottom follows from his long arms)
RBAR=dict(chin=dict(P=2.85,k=(.16,.82,1.46,2.68),x=.720,hi=62.5),pull=dict(P=2.45,k=(.14,.84,1.16,2.10),x=.940,hi=52.,y=.105))
def _reardown(d,e):
    a=np.radians(e); hf=np.array([np.cos(a),0,np.sin(a)]); hn=np.array([np.sin(a),0,-np.cos(a)]); return hf,hn,np.array([RB[0],.205-.020*d,RB[1]])-hf*.076-hn*.032
def _rearup(d,e):
    a,b=np.radians(e),np.radians(9+37*d); hf=np.array([np.cos(a)*np.cos(b),-np.cos(a)*np.sin(b),np.sin(a)]); hn=np.array([0,0,1.])-hf*hf[2]; hn/=np.linalg.norm(hn); return hf,hn,np.array([RB[0],RBAR['pull']['y'],RB[1]])-hf*.076-hn*.034
def _rearbar(kind,d,th=None):
    """d: 0 down on long arms, 1 pulled up; th: how steep his body is above the floor"""
    K=RBAR[kind]; up=kind=='pull'; m=lambda a,b:a+(b-a)*d
    if th is None:
        if 'lo' not in K:
            a,b=28,56
            for _ in range(14):
                c=(a+b)/2; p=_rearbar(kind,0,c); H=solve2(p)[1]; miss=np.linalg.norm(mir(p['wrist'],1)-H['upperarm01.L']); a,b=(a,c) if miss<.5215 else (c,b)
            K['lo']=b
        th=m(K['lo'],K['hi'])
    r=np.radians(th); grip=_rearup if up else _reardown
    def g(e): hf,hn,w=grip(d,e); return dict(wrist=w,hf=hf,hn=hn,hx=1.,grip=1.,fist=0.)
    p=dict(pelvis=th-m(1,0),chest=th+(m(-5,2) if up else m(-3,3)),head=th+m(8,14),clav=(m(-14,-9),m(2,-4)),pole=(m(.5,.45),m(.45,1.),m(.6,.10)) if up else (m(.55,.85),.32,m(1,.75)),palm=(0,-1,0),turn=14,flat=0,rel=0,yaw=0,knee=(-.3,.03,-1)); e=m(18,-6) if up else m(2,-8); p.update(g(e)); p['ankle']=planted(dict(L=K['x'],R=K['x']),88,wide=.100); an=np.array([K['x']+.060,.100,.165])
    for _ in range(3): p['hip']=(an[0]-.866*np.cos(r),an[2]+.866*np.sin(r)); H=solve2(p)[1]; an=np.array([p['_footL'][0][0],.1,p['_footL'][0][2]])
    v=H['wrist.L']-H['lowerarm01.L']; f=np.degrees(np.arctan2(v[2],np.hypot(v[0],v[1]) if up else v[0])); p.update(g(float(np.clip(.3*e+.7*f,-40 if up else -16*d-4,30)))); return p
def _rearrows(kind):
    K=RBAR[kind]; k=K['k']; return lambda t:_rearbar(kind,float(seg(t,k[0],k[1])-seg(t,k[2],k[3])))
# ------- the same between two dip bars, a hand on each, from almost upright down until his shoulders are lower than the bars
# x: where his hands are on the bars; legs, body: how steep they are above the floor, down and up
ADV=dict(P=3.35,k=(.22,1.72,1.96,3.08),x=.500,legs=(54.,70.),body=(36.,72.))
ADT={}
def _pelican(d,toe=None):
    """d: 1 up, elbows behind him; 0 down, on long arms, bent a little at the hips"""
    K=ADV
    if toe is None:
        if 'L' not in ADT:
            a,b=.60,1.25
            for _ in range(16):
                c=(a+b)/2; p=_pelican(0,c); H=solve2(p)[1]; miss=np.linalg.norm(mir(p['wrist'],1)-H['upperarm01.L']); a,b=(c,b) if miss>.5205 else (a,c)
            ADT.update(L=b,R=b)
        toe=ADT['L']
    X=dict(L=toe,R=toe); m=lambda a,b:a+(b-a)*d; lg,bd=m(*K['legs']),m(*K['body']); r=np.radians(lg)
    hf,hn=_turnhand(((.78,.62,-.10),(.07,-.25,-.97)),((.05,.93,-.36),(.02,-.36,-.93)),d); hf,hn=np.array(hf),np.array(hn); w=np.array([K['x'],DY,DZ])-hf*.072-hn*.035
    p=dict(pelvis=.4*lg+.6*bd,chest=bd+m(-5,3),head=bd+m(0,8),clav=(m(-15,-10),m(4,1)),pole=(m(.25,.90),m(.28,.14),m(1,.50)),palm=(0,-1,0),turn=14,flat=0,rel=0,yaw=0,knee=(-.3,.03,-1),wrist=w,hf=hf,hn=hn,hx=1.,grip=1.,fist=0.); p['ankle']=planted(X,88,wide=.085); an=np.array([toe+.060,.085,.165])
    for _ in range(3): p['hip']=(an[0]-.866*np.cos(r),an[2]+.866*np.sin(r)); H=solve2(p)[1]; an=np.array([p['_footL'][0][0],.085,p['_footL'][0][2]])
    return p
def advanced_reverse(t): k=ADV['k']; return _pelican(1-float(seg(t,k[0],k[1])-seg(t,k[2],k[3])))
def _stepback(T,ks,us,zs,pole=(.9,.30,.35),near=((.2,.5,-.6),(0,-.7,-.7))):
    """standing he takes hold behind him, then one foot after the other goes back onto its toes; ks: when, us, zs: how far he has leaned by then and how high his hips are, so that both feet reach; near: how he holds his hand just before"""
    st=both(key(STAND0),hf=(0,0,-1),hn=(0,-1,0)); T=key(T); W={k:T['L'][k] for k in('wrist','hf','hn')}; hands=dict(hx=1.,grip=1.,fist=0.,rel=0.,flat=0.,pole=pole); n=_own(T,'L'); o=_own(st,'L'); S=lambda q,l,r:_step(_step(q,'L',**l),'R',**r)
    near=both(st,hx=.8,fist=.10,grip=0.,rel=0.,pole=(1,.45,0),wrist=(np.array(st['L']['wrist'],float)+np.array(W['wrist'],float))/2+[.03,.05,.10],hf=near[0],hn=near[1]); on=both(st,**W,**hands); on.update(clav=np.array([-6.,3.]),chest=88.)
    lean=lambda i:{**both(lerp(on,T,us[i]),**W,**hands),'hip':(float(lerp(on,T,us[i])['hip'][0]),zs[i])}; mid=dict(n,ankle=(np.array(o['ankle'],float)+np.array(n['ankle'],float))/2+[0,0,.05],foot=(float(o['foot'])+float(n['foot']))/2-6)
    return Keys(ks,[st,st,near,on,S(lean(0),o,mid),S(lean(1),o,n),S(lean(2),mid,n),T,T])
to_bars_behind=_within(lambda:_stepback(_pelican(1),[0,.06,.34,.62,.84,1.06,1.30,1.56,1.64],(.25,.5,.8),(.945,.930,.962)),'tbh')
to_reverse_chin=_within(lambda:_stepback(_rearbar('chin',0),[0,.06,.34,.62,.90,1.16,1.44,1.84,1.94],(.12,.30,.58),(.935,.845,.826)),'lrc')
def _backsteps():
    """the same for the pull up: his feet go further back, so the first one stops halfway"""
    T=key(_rearbar('pull',0)); K=_stepback(T,[0,.06,.34,.62,.90,1.16,1.44,1.84,1.94],(.15,.3,.5),(.9,.9,.9),pole=(.6,1.,.25),near=((.6,.1,-.6),(.5,-.6,.4))); st,_,near,on=[key(K(t)) for t in(0,.06,.34,.62)]
    n,o=_own(T,'L'),_own(st,'L'); half=dict(ball(58,88,0,.640,.120,6),knee=(-1,.12,-.2)); arm={k:on['L'][k] for k in('wrist','hf','hn','hx','grip','fist','rel','flat','pole')}
    air=lambda a,b,h=.06:{**b,'ankle':(np.array(a['ankle'],float)+np.array(b['ankle'],float))/2+[0,0,h],'foot':(float(a['foot'])+float(b['foot']))/2-5}
    L=lambda u,h,l,r:_step(_step({**both(lerp(on,T,u),**arm),'hip':h},'L',**l),'R',**r)
    return Keys([0,.06,.34,.62,.84,1.04,1.26,1.48,1.70,1.90,2.02,2.10],[st,st,near,on,L(.14,(.330,.930),o,air(o,half)),L(.34,(.360,.880),o,half),L(.52,(.395,.810),air(o,n,.07),half),L(.64,(.400,.765),n,half),L(.80,(.370,.732),n,air(half,n)),L(.93,(.338,.704),n,n),T,T])
to_reverse_pull=_within(_backsteps,'lrp')
# ------- a jump up onto straight arms between the dip bars, then down as slowly as he can
JND=dict(P=4.20)
def _jumpneg():
    _,_,_,gr,dn,up,a=_betweenbars(); _,b,c=_dp(); F=lambda q:both(q,**{k:np.array(v,float) if np.ndim(v) else float(v) for k,v in ball(56,88).items()}); toes=F(key(gr)); toes['hip']=np.array(toes['hip'])+[-.004,.050]; lo=key(c); ld=lerp(toes,lo,.25); ld=both(ld,**{k:np.array(toes['L'][k]) if np.ndim(toes['L'][k]) else toes['L'][k] for k in('ankle','foot','toe','yaw','knee')}); m=lerp(key(a),key(b),.5); near=lerp(key(b),lo,.75)
    for q,u in((m,.7),(b:=key(b),1.),(near,1.),(ld,.8)): q['head']=float(q['head'])-20*u; q['chest']=float(q['chest'])-4*u
    return Keys([0,.10,.36,.52,.68,.98,1.16,1.90,2.62,3.26,3.62,4.02,4.20],[gr,gr,dn,toes,up,a,a,m,b,near,ld,gr,gr])
# ------- down onto the box behind him and up again
BXS=dict(P=2.84,k=(.14,.96,1.44,2.24),hip=(.588,.604))
def box_squat(t):
    k=BXS['k']; d=float(seg(t,k[0],k[1])-seg(t,k[2],k[3])); x0,z0=STAND0['hip']; hx,hz=BXS['hip']; lean=np.sin(min(d*1.08,1.)*np.pi/2)
    p=dict(hip=(x0+(hx-x0)*np.sin(d*np.pi/2)**1.25,z0+(hz-z0)*d),y=0,pelvis=STAND0['pelvis']-37*lean,chest=STAND0['chest']-35*lean,head=STAND0['head']-9*lean,clav=(3,0),rollc=0,rollp=0,palm=(0,-1,0),turn=14,flat=0,rel=0,wrist=(.2,.3,.9),pole=(1,.35,0),ankle=(0,0,0),foot=90,toe=90,yaw=0,knee=KN); F=ball(90,90,knee=(-1,np.tan(np.radians(YAW+6)),0)); p['L']=dict(F); p['R']=dict(F); return ARMS['vest'](p,d)
# ------- the top of a push-up, held
def high_hold(t,D=4.0):
    if 'hph' not in _L: _L['hph']=key(pushup(0))
    a=2*np.pi*t/D; b=np.sin(a); q={**_L['hph']}; q['hip']=np.array(q['hip'],float)+[0,-.0024*(1-np.cos(a))+.0005*np.sin(7*a)]; q['chest']=q['chest']+.30*b; q['pelvis']=q['pelvis']+.25*b; q['head']=q['head']+.8*b; return q
MOVES.update({'hanging-bar-crunches':(_barcrunches('plain'),HBC['plain']['P']),'hanging-bar-crunches-weighted-vest':(_barcrunches('vest'),HBC['vest']['P']),'superman-pumps':(superman,SPM['P']),'reverse-australian-chin-up':(_rearrows('chin'),RBAR['chin']['P']),'reverse-australian-pull-ups':(_rearrows('pull'),RBAR['pull']['P']),'to-reverse-bar':(to_reverse_pull,2.10),'to-reverse-bar-chin':(to_reverse_chin,1.94),
       'to-bars-behind':(to_bars_behind,1.64),'advanced-reverse-australian-chin-up':(advanced_reverse,ADV['P']),'jump-negative-dips':(_once('jumpneg',_jumpneg),JND['P']),'box-squats':(box_squat,BXS['P']),'high-plank-hold':(high_hold,4.0)})
