# ================================================================= sitting against a wall
WX=.690          # the wall behind him: seat and shoulder blades press against it
SITS=dict(plain=dict(hip=(.597,.600),pelvis=90,chest=89,head=95),vest=dict(hip=(.593,.600),pelvis=89,chest=85,head=93))          # the vest needs room between his back and the wall
WKN=(-1,.24,0)
_heels=lambda up:{**ball(up,90),'knee':WKN}          # heels up, the toes where they are when he stands: 90 is flat
def _ahead(p,close=0,fist=0,drop=0):
    """both arms straight out at the height of his shoulders, palms down; close: hands nearer each other"""
    q={**p,'wrist':(p['hip'][0]-.4,.2,p['hip'][1]+.4),'pole':(0,1,-1),'palm':(0,-1,0),'turn':14,'flat':0,'rel':0}; H=solve2(q)[1]; sh=H['upperarm01.L']; y=-sh[1]*(1-close); r=.516; dy=y+sh[1]; dz=.062-.05*close
    d=np.radians(drop); hf=np.array([-np.cos(d),-.12*close,-np.sin(d)]); p.update(wrist=(sh[0]-np.sqrt(r*r-dy*dy-dz*dz),y,sh[2]+dz),hf=hf,hn=(-np.sin(d),0,-np.cos(d)),hx=1,grip=0,fist=fist,pole=(0,1,-.75),palm=(0,-1,0),turn=14,flat=0,rel=0); return p
def _wsit(t,D=4.0,vest=0,up=56):
    """back against the wall, thighs level, heels high; he only breathes"""
    b=np.sin(2*np.pi*t/D); w=np.sin(4*np.pi*t/D+.6); p=dict(SITS['vest' if vest else 'plain'],clav=(7,1+1.1*b),**_heels(up+.9*w*(up<90))); p['head']=p['head']-.6*b
    p=_ahead(p,.45*vest,.42*vest,-3+13*vest); p['wrist']=np.array(p['wrist'])+[0,0,.004*w]; return p
def _towall(up=56):
    """hands find the wall behind him, he sits back against it, then the arms come up and the heels lift"""
    st=both(STAND0,hf=(-.30,0,-1),hn=(.2,-1,-.06)); T=key(_wsit(0,up=up)); s=key(_wsit(0,up=90)); hx,hz=SITS['plain']['hip']; F=_heels(90); no=dict(flat=0,palm=(0,-1,0),turn=14,rel=0); wall=lambda y,z:dict(wrist=(WX-.046,y,z),hx=1,hf=(-.30,0,-1),hn=(1,0,-.30),fist=0.,grip=0,pole=(.7,.6,.5))
    a=dict(hip=(.420,.845),pelvis=68,chest=64,head=80,clav=(-4,2),**{**wall(.330,.770),'wrist':(WX-.115,.345,.760),'hx':.8},**no,**F); b=dict(hip=(hx-.035,.690),pelvis=73,chest=68,head=80,clav=(-10,6),**wall(.320,.720),**no,**F); c=dict(hip=(hx-.004,hz),pelvis=80,chest=75,head=82,clav=(-9,8),**wall(.320,.700),**no,**F)
    d=both(lerp(key(c),s,.62),wrist=(.330,.330,.640),hf=(-.75,-.05,-.66),hn=(-.3,-.8,-.5),hx=.8,fist=.08,pole=(.4,1,-.5))
    o=both(lerp(key(c),s,.18),wrist=(WX-.135,.375,.690),hf=(-.50,-.06,-.86),hn=(.55,-.75,-.30),pole=(.35,1,.10))
    if up==90: return Keys([0,.08,.62,.95,1.18,1.32,1.56,1.90,1.96],[st,st,a,b,c,o,d,s,s])          # his heels stay down
    return Keys([0,.08,.62,.95,1.18,1.32,1.56,1.90,1.96,2.24,2.3],[st,st,a,b,c,o,d,s,s,T,T])
def to_wall_sit(t):
    if 'wall-sit' not in _L: _L['wall-sit']=_towall()
    return _L['wall-sit'](t)
MOVES.update({'to-wall-sit':(to_wall_sit,2.3),'tip-toe-wall-sit':(lambda t:_wsit(t),4.0),'tip-toe-wall-sit-weighted-vest':(lambda t:_wsit(t,vest=1),4.0)})
