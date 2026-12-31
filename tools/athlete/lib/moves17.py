# ================================================================= three grips on the high bar, jump dips, an L-sit on the floor, box jumps and calf raises
def _oneout(h):
    """one hand far out, the other one still close: as high as the far one pulls him"""
    q=key(_chin(0,hands=dict(L=_upgrip(UY['overwide'],under=0),R=_upgrip(UY['over'],under=0)),body=('over','overwide',.5))); arm=('wrist','hf','hn','hx','grip','fist','pole','clav')
    for s in 'LR': q[s].update({k:h[s][k] for k in arm})
    return q
to_hang_wide=_handover(lambda:_dead(0),lambda:_chin(0,'overwide'),.90,'hgw',_oneout)
OVER=('overwide','over','overclose')
pull_three=_cup3(1,1.90,.55,names=OVER)
# ------- jumping up to the bar with each grip and letting himself down slowly
def _jumpover(kind,k,D):
    """as _jumpup, his palms away from him"""
    off,grab,top,down,hang,let,land,up=k; st,dp,sw,to,_,_,_,rl,ld,ab=_jposes(); y=UY[kind]-UY['over']; d0=.30
    for q,n in((to,1.),(rl,1.),(sw,.5 if y>0 else 1.),(ld,0. if y>0 else .7)): w=q['wr']; q['wr']=(w[0],w[1]+y*n,w[2])
    gr=_chin(d0,kind); gr.update(ankle=(AX+.035,.115,.360),foot=58,toe=72,yaw=9,knee=(-1,.18,0))
    T=[0,.06,off-.31,off-.14,off,grab]; Q=[st,st,dp,sw,to,gr]
    for u in(.35,.70): T.append(grab+(top-grab)*u); Q.append(_chin(d0+(1-d0)*seg(u,-.35,1),kind))
    T+=[top,down]; Q+=[_chin(1,kind)]*2
    for u in np.linspace(0,1,7)[1:]: T.append(down+(hang-down)*u); Q.append(_chin(1-seg(u,0,1.0),kind))
    T+=[hang+.05,let,land-.02,land+.14,up,D]; Q+=[_chin(0,kind),rl,ld,ab,st,st]; return Keys(T,Q)
def jump_negative_three(t):
    i=int(t/JP)%6; n=OVER[i//2]
    if 'jo-'+n not in _L: _L['jo-'+n]=_jumpover(n,JN3,JP)
    return _L['jo-'+n](t-int(t/JP)*JP)
# ------- between the dip bars: his legs help him up, his arms let him down
def _tobars(): st,r1,r2,gr,*_=_betweenbars(); return Keys([0,.08,.36,.60,.84,.9],[st,st,r1,r2,gr,gr])
def _jumpdip():
    _,_,_,gr,dn,up,a=_betweenbars(); _,b,c=_dp(); toes=both(key(gr),**{k:np.array(v,float) if np.ndim(v) else float(v) for k,v in ball(56,88).items()}); toes['hip']=np.array(toes['hip'])+[-.004,.050]; lo=key(c)
    ld=lerp(toes,lo,.25); ld=both(ld,**{k:np.array(toes['L'][k]) if np.ndim(toes['L'][k]) else toes['L'][k] for k in('ankle','foot','toe','yaw','knee')})
    return Keys([0,.08,.36,.52,.68,.98,1.12,1.44,1.72,1.88,2.12,2.2],[gr,gr,dn,toes,up,a,a,b,lerp(key(b),lo,.75),ld,gr,gr])
# ------- on flat hands, legs straight out, nothing but his hands on the floor
LS=dict(x=.640,y=.262)
def _lsit(b=0,w=0):
    """b: breathing; w: his legs tremble a little"""
    y=LS['y']; z=WH+np.sqrt(.5215**2-(y-.207)**2-.012**2); p=dict(S=(LS['x']+.012,z+.0012*b),pelvis=99,chest=82+.5*b,head=88,clav=(6,-15),pole=(1,.22,0),palm=(0,-1,0),turn=8,flat=1,rel=0,wrist=(LS['x'],y,WH),knee=(-1,.04,1),yaw=2,ankle=(0,0,0),foot=150,toe=154)
    H=solve2(p)[1]; h=(H['upperleg01.L']+H['upperleg01.R'])/2; a=np.radians(5.5+.7*w); p['ankle']=(h[0]-.8675*np.cos(a),.066,h[2]+.8675*np.sin(a)); return p
def lsit(t,D=4.0): a=2*np.pi*t/D; return _lsit(np.sin(a),.6*np.sin(3*a)+.4*np.sin(5*a))
def _tolsit():
    """from sitting his hands come forward beside his hips, his legs stretch out, and he presses himself off the floor"""
    st=key(_sitting()); T=key(_lsit()); on=dict(wrist=(LS['x'],LS['y'],WH),turn=8,flat=1,rel=0,palm=(0,-1,0),pole=(1,.35,0)); air=dict(on,wrist=(.800,.330,.175),flat=.75,pole=(1,.6,-.2))
    a=key(_seat(88,90,84,(0,4),_shins(38,66,26,.095),air,_sz(38))); b=key(_seat(84,91,84,(2,9),_shins(7,14,30,.075),dict(on,pole=(1,.55,.1)),_sz(7)))
    return Keys([0,.06,.42,.80,.92,1.32,1.4],[st,st,a,b,b,T,T])
# ------- both feet onto the box, then down one after the other, as in the step-up
BXJ=dict(off=.80,land=1.27,up=1.84)
def _boxjump():
    st,on,fl,air,top,k=_atbox(); off,land,up=BXJ['off'],BXJ['land'],BXJ['up']; T=land-off; x0,z0,x1,z1=.262,.995,SX_+.165,SB['h']+.640; v=(z1-z0)/T+9.81*T/2; feet=lambda f,t=90:fl(f,t); K=[(0,st),(.05,st),(.24,k(.360,.840,0,68,70,80,feet(90),feet(90),-36,-36)),(.40,k(.455,.640,0,48,52,74,feet(90),feet(90),-54,-54)),(.50,k(.452,.652,0,49,53,75,feet(90),feet(90),-38,-38)),(.60,k(.415,.735,0,56,58,79,feet(87),feet(87),-6,-6)),
       (.70,k(.340,.865,0,69,68,85,feet(76),feet(76),34,34)),(off,k(x0,z0,0,84,82,92,feet(50,84),feet(50,84),76,76))]
    # in the air gravity moves his hips; his feet go up and over the edge
    P=PchipInterpolator([0,.18,.42,.68,.88,1],np.array([[AX-.030,.150,45],[AX-.045,.400,42],[AX-.120,.640,60],[SX_+.080,.735,82],[SX_+.010,.665,94],[SX_,ANK+SB['h']+.004,92]]))
    ar=PchipInterpolator([0,.22,.40,.75,1],[76,104,108,88,72])
    for u in(.10,.22,.36,.50,.64,.78,.90,1.):
        t=u*T; x,z,f=P(u); s=np.sin(np.pi*min(u*1.05,1)); q=air(float(x),.120,float(z),float(f),.24,.75*s,12); pe=84+(58-84)*seg(u,0,.75); ch=82+(60-82)*seg(u,0,.8); K.append((off+t,k(x0+(x1-x0)*u,z0+v*t-4.905*t*t,0,pe,ch,90-8*u,q,q,float(ar(u)),float(ar(u)))))
    K+=[(land+.03,k(x1-.006,z1-.045,0,56,58,81,on,on,70,70)),(land+.17,k(SX_+.172,SB['h']+.565,0,52,56,79,on,on,62,62)),(up-.02,k(SX_+.006,top,0,90,90,88.5,on,on,0,0,(1,-1.2)))]
    S=_stepmoments(); i=next(i for i,(a,_) in enumerate(S) if a>1.55); K+=[(up+.06+(a-S[i][0])/1.107,b) for a,b in S[i:]]; BXJ['D']=K[-1][0]; return Keys([a for a,_ in K],[both(b,rel=1.) if b is st else b for _,b in K])
def box_jump(t):
    if 'boxjump' not in _L: _L['boxjump']=_boxjump()
    return _L['boxjump'](t)
# ------- up onto his toes and down
CR=dict(P=1.75,k=(.06,.62,.80,1.62))
def calf_raise(t):
    k=CR['k']; u=seg(t,k[0],k[1])-seg(t,k[2],k[3]); f=ball(90-42*u,90); a=np.array(f['ankle'],float); x=AX+.006-.092*u; dx=x-a[0]; st=key(STAND0); q=both(st,**{n:np.array(v,float) if np.ndim(v) else float(v) for n,v in f.items()})
    q['hip']=np.array([x,a[2]+np.sqrt((.9655-ANK)**2-dx*dx)]); q['pelvis']=90-1.5*u; q['chest']=90-2.*u; q['head']=float(st['head'])+1.*u; return q
MOVES.update({'to-hang-wide':(to_hang_wide,.90),'pull-ups-wide-and-shoulder-and-close-grip':(pull_three,3*(1.90+.55)),'jump-negative-pull-ups-wide-shoulder-close':(jump_negative_three,6*JP),'to-dip-stand':(_once('dipstand',_tobars),.9),'jump-dips':(_once('jumpdip',_jumpdip),2.2),
       'l-sit-hold':(lsit,4.0),'to-l-sit':(_once('tolsit',_tolsit),1.4),'box-jumps':(box_jump,BXJ['up']+.06+1.50/1.107),'calf-raises':(calf_raise,CR['P'])})
