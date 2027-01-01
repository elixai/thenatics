# ================================================================= from the bar: legs level, long or bent, and held; face down: rows with a band between his hands, butterflies
HLS=dict(long=(1,.100,98,92.5,90,1,20,91,3,12,0),tuck=(1,.075,98.5,93,91,1,21,86,90,14,0))          # the columns are HANGS in moves23.py
def _levelhang(kind,u=1,b=0,w=0):
    """u: 0 hanging loose, 1 legs up; b and w: what moves while he holds it"""
    v={n:a+(c-a)*u for n,a,c in zip(HANGS,LOOSE[1:],HLS[kind][1:])}; v['dx']+=.003*b; v['pel']+=.5*b; v['ch']+=.4*b; v['th']+=.8*b+.35*w; v['kn']+=.5*w; return _onbar(v)
def _levelhold(kind,D=4.0): return lambda t:_levelhang(kind,1,np.sin(2*np.pi*t/D),.6*np.sin(6*np.pi*t/D)+.4*np.sin(10*np.pi*t/D))
def _tolevel(kind,D=1.05): return lambda t:_levelhang(kind,float(seg(t,.04,D-.03)))
# ------- rows on his stomach: the band between his fists comes to his chest
LBR=dict(P=2.60,k=(.34,1.02,1.52,2.26))
def _bandrow(d,g=1.,b=0):
    """as _prone in moves21.py, higher up and his hands nearer to his ribs; g: how far they are closed around the band"""
    p=_prone(d,b); p['chest']+=3*d; p['head']+=9*g; p['hip']=(p['hip'][0],p['hip'][1]-.006*g); w=np.array(p['wr'])+np.array([.012+.050*d,.020*(1-d)+.045*d,0])*g; sh=solve2(p)[1]['upperarm01.L'][2]; w[2]=w[2]*(1-g)+g*(.118-.022*d-sh); w*=min(1,.514/np.linalg.norm(w)); p.update(fist=.03*(1-g),grip=g,wr=tuple(w),hf=(-1,.03+.12*d*g,-.04-.06*d-.10*g)); return p
def band_rows(t): k=LBR['k']; return _bandrow(float(seg(t,k[0],k[1])-seg(t,k[2],k[3])),1.,float(np.sin(2*np.pi*t/LBR['P'])))
to_proneband=lambda t,D=.5: _bandrow(0,float(seg(t,.04,D-.04)))
# ------- butterflies: long arms from the floor in front of him out to the sides, high, and down beside his hips, and back
BTF=dict(P=3.25,rows=[(0,1,None,0),(.60,1,None,0),(.84,14,7,.20),(1.04,68,20,.58),(1.24,128,18,.88),(1.44,153,-6,1),(1.62,159,-19,1),(2.16,159,-19,1),(2.38,152,-5,1),(2.60,122,20,.90),(2.80,70,21,.62),(3.00,16,8,.25)])          # when, his arms from straight ahead (0) to straight back (180), how high above level, his chest
def _butterfly(az,el,c,low=0):
    """low: 1 while his hands lie on the floor in front of him"""
    K=BSQ; m=lambda a,b:a+(b-a)*c; f=float(np.clip(az/159,0,1)); p=dict(hip=(K['x'],m(K['z'][0],K['z'][1])-.006),y=0,pelvis=m(2,5),chest=m(8,27),head=m(23,39),rollc=0,rollp=0,clav=(9-17*f,16-22*f),palm=(0,-1,0),turn=6,flat=0,rel=1,wrist=(0,0,0),hx=1,fist=.03,grip=0,hf=(-1,.03,0),hn=(0,0,-1),wr=(-.5,0,0),pole=(.2,1,-.1),knee=(0,0,-1),yaw=0); p['ankle']=planted(XP,K['toe'],wide=.085)
    sh=solve2(p)[1]['upperarm01.L'][2]; fl=np.degrees(np.arcsin(np.clip((WH+.004-sh)/.516,-1,1))); e=np.radians(el*(1-low)+fl*low); a=np.radians(az); d=np.array([-np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)]); p['wr']=tuple(.516*d+np.array([0,.012,0])*(1-f))
    g=e*(1-low)*.9-np.radians(3)*low; h=np.array([-np.cos(a)*np.cos(g),np.sin(a)*np.cos(g),np.sin(g)]); p['hf']=tuple(h); p['hn']=tuple(np.array([np.cos(a)*np.sin(g),-np.sin(a)*np.sin(g),-np.cos(g)])); s_=np.sin(a); p['pole']=(.2+.7*s_,1.0*(1-f)+.30*f,-.1+1.1*f); return p
def butterflies(t):
    if 'btf' not in _L: _L['btf']=_table(('az','el','c'),[(a,b,-14. if e is None else e,c) for a,b,e,c in BTF['rows']],BTF['P'])
    v={n:float(f(t%BTF['P'])) for n,f in _L['btf'].items()}; return _butterfly(v['az'],v['el'],v['c'],float(1-seg(t,.56,.86)+seg(t,2.94,3.22)))
MOVES.update({'to-hanging-l':(_tolevel('long'),1.05),'hanging-l-sit-hold':(_levelhold('long'),4.0),'to-hanging-tuck':(_tolevel('tuck'),1.05),'hanging-tuck-l-sit-hold':(_levelhold('tuck'),4.0),
       'to-prone-band':(to_proneband,.5),'laying-band-rows':(band_rows,LBR['P']),'butterflies':(butterflies,BTF['P'])})
