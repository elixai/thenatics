# ================================================================= squat lunges: from a wide squat into a lunge and back, over a hop with the feet together (or one big jump), or stepping
# P: seconds for one squat and one lunge, starting at the top of the jump into the squat. WIDE, TOGETHER: how far each foot is from the middle, and how far it points out
# k: feet land wide, at the bottom of the squat, starts up, off the floor, [feet land together, off again,] front foot down, back toes down, at the bottom of the lunge, starts up, back toes off, front foot off, [land together, off again]
FRONT_=-.250; BEHIND_=.920          # in the lunge: the front ankle from where he stands, and the back one (if it stood flat) from the front one
HOPS=dict(
    hop=dict(P=3.20,k=(.105,.495,.765,1.145,1.375,1.575,1.765,1.895,2.135,2.435,2.660,2.735,2.965,3.095),wide=(.310,32),near=(.125,14)),
    jump=dict(P=2.83,k=(.165,.605,.805,1.245,None,None,1.595,1.715,2.015,2.255,2.615,2.665,None,None),wide=(.245,25),near=(.170,14)))
HOPS['goblet']=dict(HOPS['hop'],P=3.06,k=tuple(x*3.06/3.20 for x in HOPS['hop']['k']))
def _hopped(kind):
    G=HOPS[kind]; P=G['P']; w1,s1,s2,o1,n1,o2,f1,b1,l1,l2,b2,f2,n2,o3=G['k']; g=9.81; (W,Wy),(N,Ny)=G['wide'],G['near']; hop=n1 is not None
    per=lambda q:PchipInterpolator(np.r_[np.array([a for a,_ in q])-P,[a for a,_ in q],np.array([a for a,_ in q])+P],np.tile([b for _,b in q],3))
    def herm(q): t,z,v=[np.array(x,float) for x in zip(*q)]; return CubicHermiteSpline(np.r_[t-P,t,t+P],np.tile(z,3),np.tile(v,3))
    SZ,LZ=.472,.505; fl=lambda a,b,z:(z+g/8*(b-a)**2,g*(b-a)/2)          # a jump from a to b that leaves and lands at height z: its top, and its speed at both ends
    if hop:
        t0,v0=fl(o3-P,w1,.946); t1,v1=fl(o1,n1,.962); t2,v2=fl(o2,f1,.953); t3,v3=fl(f2,n2,.953)
        Z=herm([(0,t0,0),(w1,.946,-v0),((w1+s1)/2,.690,-1.75),(s1,SZ+.004,-.10),(s2,SZ+.003,.10),((s2+o1)/2,.675,1.75),(o1,.962,v1),((o1+n1)/2,t1,0),(n1,.962,-v1),((n1+o2)/2,.913,0),(o2,.953,v2),((o2+f1)/2,t2,0),(f1,.953,-v2),(b1,.815,-1.15),((b1+l1)/2,.640,-1.45),(l1,LZ+.004,-.08),(l2,LZ+.003,.08),((l2+f2)/2,.690,1.75),(f2,.953,v3),((f2+n2)/2,t3,0),(n2,.953,-v3),((n2+o3)/2,.921,0),(o3,.946,v0)])
        X=per([(0,.005),(w1,.030),(s1,.205),(s2,.205),(o1,.030),((o1+n1)/2,.005),(n1,.010),((n1+o2)/2,.035),(o2,.012),(f1,-.010),(b1,.035),(l1,.180),(l2,.180),(f2,.020),(n2,.008),((n2+o3)/2,.030)])
    else:
        t0,v0=fl(f2-P,w1,.935); t1,v1=fl(o1,f1,.945)
        Z=herm([(0,t0,0),(w1,.935,-v0),((w1+s1)/2,.680,-1.70),(s1,SZ+.004,-.10),(s2,SZ+.003,.10),((s2+o1)/2,.670,1.65),(o1,.945,v1),((o1+f1)/2,t1,0),(f1,.945,-v1),(b1,.765,-1.45),((b1+l1)/2,.610,-1.05),(l1,LZ+.004,-.08),(l2,LZ+.003,.08),((l2+f2)/2,.690,1.60),(f2,.935,v0)])
        X=per([(0,.005),(w1,.030),(s1,.205),(s2,.205),(o1,.035),((o1+f1)/2,.005),(f1,-.010),(b1,.045),(l1,.180),(l2,.180),(f2,.020)])
    A=lambda up,sq,lu,dip:[(0,up),(w1,up+(sq-up)*.10),(s1,sq),(s2,sq),(o1,up+(sq-up)*.05)]+([((o1+n1)/2,up),((n1+o2)/2,dip),(o2,up)] if hop else [((o1+f1)/2,up)])+[(b1,up+(lu-up)*.35),(l1,lu),(l2,lu),(f2,up+(lu-up)*.10)]+([((n2+o3)/2,dip)] if hop else [])
    B=dict(pelvis=per(A(88,50,78,84)),chest=per(A(88,60,74,81)),head=per(A(88,80,77,85)))
    m=(W+N)/2; my=(Wy+Ny)/2; S=[(w1,0,W,0,80,90,Wy),(w1+.055,0,W,0,90,90,Wy),((s1+s2)/2,0,W,0,90,90,Wy),(o1-.16,0,W,0,89,90,Wy),(o1,0,W,0,64,88,Wy)]          # time, forward from where he stands, aside, height, foot, toes, yaw
    land=lambda n,o:[(n,0,N,0,72,90,Ny),(n+.06,0,N,0,85,90,Ny),(o-.045,0,N,0,82,90,Ny),(o,0,N,0,64,88,Ny)]
    if hop: S=[(0,0,m,.026,72,78,my)]+S+[((o1+n1)/2,0,m,.026,64,74,my)]+land(n1,o2); mid=(o2+f1)/2; back=[((f2+n2)/2,'x',.115,.026,64,74,9)]+land(n2,o3)
    else: S=[(0,0,W-.035,.075,62,70,Wy-3)]+S+[((o1+f1)/2,-.03,.150,.072,66,74,12)]; mid=(o1+f1)/2; back=[]
    Fl=[((mid+f1)/2,FRONT_*.72,.116,.028 if hop else .040,80,84,7),(f1,FRONT_,.112,0,86,90,5),(f1+.055,FRONT_,.112,0,90,90,5),((l1+l2)/2,FRONT_,.112,0,90,90,5),(f2-.13,FRONT_,.112,0,89,90,5),(f2,FRONT_,.112,0,62,86,5)]
    E_=FRONT_+BEHIND_; Bl=[((mid+b1)/2,E_*.62,.114,.034 if hop else .045,50,58,5),(b1-.012,E_,.112,.004,45,64,5),(b1,E_,.112,0,45,86,5),(l1,E_,.112,0,25,90,5),(l2,E_,.112,0,25,90,5),((l2+b2)/2,E_,.112,0,33,90,5),(b2,E_,.112,0,45,82,5),(b2+.035,E_-.035,.112,.016,46,64,5)]
    fix=lambda q,x:[(a,x if c=='x' else c,*r) for a,c,*r in q]
    legs={}
    for n,q in(('f',S+Fl+fix(back,-.095)),('b',S+Bl+fix(back,.110))):
        q=sorted(q); ts=[x[0] for x in q]; legs[n]={c:per([(a,x[i+1]) for a,x in zip(ts,q)]) for i,c in enumerate(('x','y','h','ft','to','yaw'))}
    C=per([(0,.10),(w1+.02,.40),((w1+s1)/2+.05,.93),(s1,1),(s2,1),((s2+o1)/2,.62),(o1,.10),((o1+n1)/2,0),((n1+o2)/2,0),(o2,.10),(f1,.52),(b1+.06,.97),(l1,1),(l2+.03,1),((l2+f2)/2,.62),(f2-.02,.12),((f2+n2)/2,0),((n2+o3)/2,0)] if hop else
          [(0,0),(w1,.12),((w1+s1)/2+.06,.75),(s1,1),(s2,1),((s2+o1)/2,.60),(o1-.03,.10),((o1+f1)/2,0),(f1,.10),(b1,.45),((b1+l1)/2+.06,.92),(l1,1),(l2,1),((l2+f2)/2,.60),(f2-.05,.12)])
    back_=per([(0,.25),(s1,0),(s2,0),(o1,.35),((o1+(n1 or f1))/2,.7),((n1+o2)/2 if hop else f1,1. if hop else .5),(b1,0),(l2,0),(f2,.4)]+([((n2+o3)/2,1.)] if hop else []))
    return dict(P=P,Z=Z,X=X,B=B,legs=legs,C=C,back=back_)
def _hopleg(V,t):
    x,y,h,ft,to,yaw=(float(V[c](t)) for c in('x','y','h','ft','to','yaw')); h=max(h,0); f=ball(ft,to,h+1e-9,AX+x,y,yaw); an=np.array(f['ankle'],float); an[2]-=mo.SINK*max(0,1-h/.008); return dict(f,ankle=an,knee=(-1,np.tan(np.radians(yaw+4)),-.04))
def _swung(p,c,bk):
    """hands folded in front of his chin (c=1), hanging at his sides (c=0), or on their way; bk: how far they swing back"""
    up=key(ARMS['vest']({**p,'L':dict(p['L']),'R':dict(p['R'])},0)); b=dict(p,rel=1,wr=(.02+.13*bk,.155,-.470+.03*bk),pole=(1,.40,0),palm=(-.15,-1,0),clav=(1,-1),fist=.45,hx=0); dn=key({**b,'L':dict(p['L']),'R':dict(p['R'])})
    for s in 'LR':
        a,z=dn[s],up[s]; q=dict(z); q.update({k:a[k]+(z[k]-a[k])*c for k in('fist','grip')}); q['clav']=np.array(a['clav'],float)*(1-c)+np.array(z['clav'],float)*c; q['pole']=np.array(a['pole'],float)*(1-c)+np.array(z['pole'],float)*c; q['hx']=float(seg(c,.25,.95)); q['palm']=np.array(a['palm'],float)
        q['wrist']=np.array(a['wrist'],float)*(1-c)+np.array(z['wrist'],float)*c+np.array([-.150,.055,-.02])*np.sin(np.pi*c); q['rel']=0; p={**p,s:q}
    return p
UPR=dict(at=(-.215,0,-.045),tilt=80)          # a dumbbell held upright by its upper end: its middle, from the point between his shoulders; how steep it stands
def _upright(p):
    """both hands around the upper end of the dumbbell, forearms on either side of it"""
    H=solve2(p)[1]; m=(H['upperarm01.L']+H['upperarm01.R'])/2; o=lambda v:turned(v,float(p['chest']),0); a=np.radians(UPR['tilt']); ax=np.array([-np.cos(a),0,np.sin(a)]); mid=m+o(UPR['at']); p={**p,'_db':(mid,o(ax))}
    for s,sd in(('L',-1),('R',1)):
        hf=np.array([-.34,-sd*.16,.93]); hf/=np.linalg.norm(hf); hn=np.array([-.06,-sd,.10]); hn-=hf*(hn@hf); hn/=np.linalg.norm(hn); w=mid+o(ax*.088+np.array([.010,sd*.060,0])-hn*.012-hf*.082)
        p[s]={**p[s],'wrist':_world(w,s),'hf':_world(o(hf),s),'hn':_world(o(hn),s),'hx':1,'grip':0,'fist':.20,'flat':0,'rel':0,'thumb':20,'pole':_world(o((.10,sd*.60,-1)),s),'clav':(9,1)}
    return p
def _squatlunge(kind):
    def f(t):
        k='hops-'+kind
        if k not in _L: _L[k]=_hopped(kind)
        S=_L[k]; P=S['P']; t=t%(2*P); m=t>=P; u=t-P if m else t; p=dict(hip=(AX+float(S['X'](u)),float(S['Z'](u))),y=0,clav=(3,0),rollc=0,rollp=0,palm=(0,-1,0),turn=14,flat=0,rel=0,wrist=(AX,.3,.9),pole=(1,.4,-.2),ankle=(0,0,0),foot=90,toe=90,yaw=0,knee=KN,**{n:float(g(u)) for n,g in S['B'].items()})
        p['L']=_hopleg(S['legs']['f'],u); p['R']=_hopleg(S['legs']['b'],u); p=_upright(p) if kind=='goblet' else _swung(p,float(np.clip(S['C'](u),0,1)),float(S['back'](u)))
        return flip(p) if m else p
    return f
# ------- a dumbbell in each hand: a squat, then a step forward into a lunge
STEP=dict(P=4.38,k=(.05,.60,.72,1.42,1.62,2.05,2.62,2.80,3.23,3.70),front=-.900)
def _stepping():
    P=STEP['P']; a,b,c,d,e,f,g,h,i,j=STEP['k']; F=STEP['front']; per=lambda q:PchipInterpolator(np.r_[np.array([x for x,_ in q])-P,[x for x,_ in q],np.array([x for x,_ in q])+P],np.tile([y for _,y in q],3)); x0=.006; H=.9655
    V=dict(hx=per([(0,x0),(a,x0),((a+b)/2,.125),(b,.205),(c,.205),((c+d)/2,.120),(d,x0),(e,-.012),((e+f)/2,-.200),(f,-.425),(g,-.470),(h,-.470),(i,-.415),((i+j)/2,-.200),(j,-.015),(j+.2,x0)]),
           hz=per([(0,H),(a,H),((a+b)/2,.735),(b,.472),(c,.472),((c+d)/2,.735),(d,H),(e,.963),((e+f)/2,.932),(f,.838),((f+g)/2,.630),(g,.505),(h,.505),((h+i)/2,.660),(i,.838),((i+j)/2,.930),(j,.962),(j+.2,H)]),
           hy=per([(0,0),(d,0),(e,.055),((e+f)/2,.040),(f,.010),(g,0),(h,0),(i,.010),((i+j)/2,.040),(j-.05,.050),(j+.25,0)]),
           pelvis=per([(0,90),(a,90),(b,51),(c,51),(d,90),(f,86),(g,82),(h,82),(i,86),(j,90)]),chest=per([(0,90),(a,90),(b,61),(c,61),(d,89),(f,86),(g,81),(h,81),(i,85),(j,90)]),head=per([(0,88.5),(b,79),(c,79),(d,88),(g,84),(h,84),(j,88.5)]),deep=per([(0,0),(a,0),((a+b)/2,.80),(b,1),(c,1),((c+d)/2,.80),(d,.05),(e,.20),(f,.45),(i,.45),(j,.20),(j+.25,0)]),
           x=per([(0,0),(e,0),(e+(f-e)*.45,F*.45),(f-.02,F),(f+.1,F),(i-.02,F),(i+(j-i)*.55,F*.45),(j,0)]),y=per([(0,AY),(e,AY),(f-.02,.120),(i-.02,.120),(j,AY)]),h=per([(0,0),(e,0),(e+(f-e)*.4,.055),(f-.03,.006),(f,0),(i-.02,0),(i+(j-i)*.45,.050),(j-.03,.010),(j,0)]),
           ft=per([(0,90),(e-.10,90),(e,82),(e+(f-e)*.45,94),(f-.03,101),(f,100),(f+.13,90),(i-.12,90),(i,96),(i+(j-i)*.5,92),(j-.03,84),(j+.05,90)]),yaw=per([(0,YAW),(e,YAW),(f-.03,6),(i,6),(j,YAW)]),
           bf=per([(0,90),(e,90),((e+f)/2,80),(f,62),(g,26),(h,26),(i,62),((i+j)/2,80),(j-.05,90)]))
    return V
def _handsout(p,out):
    """a dumbbell in each hand, arms long, this far out to the side"""
    p=_hanging(p,0); H=solve2(p)[1]
    for s,sd in(('L',-1),('R',1)): sh=H['upperarm01.'+s]; y=out+sd*p['y']; dy=y-abs(sh[1]); p[s]['wrist']=(sh[0]-.012,y,sh[2]-np.sqrt(.514**2-dy**2))
    return p
def squat_and_lunge(t):
    if 'steps' not in _L: _L['steps']=_stepping()
    V=_L['steps']; P=STEP['P']; t=t%(2*P); m=t>=P; u=t-P if m else t; v={k:float(g(u)) for k,g in V.items()}
    p=dict(hip=(AX+v['hx'],v['hz']),y=v['hy'],pelvis=v['pelvis'],chest=v['chest'],head=v['head'],clav=(2,-1),rollc=0,rollp=0,palm=(0,-1,0),turn=14,flat=0,rel=0,wrist=(AX,.3,.9),pole=(1,.35,0),ankle=(0,0,0),foot=90,toe=90,yaw=0,knee=KN)
    p['L']=dict(ball(v['ft'],max(90,v['ft']),max(v['h'],0),AX+v['x'],v['y'],v['yaw'],knee=(-1,np.tan(np.radians(v['yaw']+4)),0))); p['R']=dict(ball(v['bf'],90,0,AX,AY,YAW,knee=(-1,np.tan(np.radians(YAW+4))*(1-.75*(90-v['bf'])/64),-.05*(90-v['bf'])/64)))
    p=_handsout(p,.318+.105*v['deep']); return flip(p) if m else p
def to_goblet(t,D=.95):
    if 'gob' not in _L:
        st=both(STAND0,hf=(0,0,-1),hn=(0,-1,0)); g=key({k:v for k,v in _upright(both(STAND0)).items() if k!='_db'}); H=solve2(st)[1]; m=(H['upperarm01.L']+H['upperarm01.R'])/2
        a=both(st,wrist=(m[0]-.300,.190,m[2]-.330),hx=.8,hf=(-.80,-.12,.55),hn=(-.10,-1.,.1),pole=(.4,.75,-1),fist=.18,clav=(6,0)); _L['gob']=Keys([0,.06,.48,D-.07,D],[st,st,a,g,g])
    return _L['gob'](t)
MOVES.update({'to-stand-goblet':(to_goblet,.95),'squat-lunge':(_squatlunge('hop'),2*HOPS['hop']['P']),'squat-lunge-dumbbells':(_squatlunge('goblet'),2*HOPS['goblet']['P']),'squat-lunge-weighted-vest':(_squatlunge('jump'),2*HOPS['jump']['P']),'dumbbell-squats-and-lunge':(squat_and_lunge,2*STEP['P'])})
