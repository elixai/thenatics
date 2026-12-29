from pose import *
M=D['mesh']; FPS=30; DUR=5.2; NF=int(DUR*FPS)
e5=lambda t:(lambda t:t*t*t*(t*(6*t-15)+10))(np.clip(t,0,1))
seg=lambda t,a,b:e5((t-a)/(b-a))
WY=.235; TX=1.055
_c={}
def shoe(foot,toe,s):
    """lowest point of the shoe relative to the ankle for a foot and toe pitch"""
    foot=float(foot); toe=float(toe); k=(round(foot,2),round(toe,2),s)
    if k not in _c:
        V,F,W=M['sole'+s]; A=rx([0,1,0],foot)@BASE; B=rx([0,1,0],toe)@BASE; an=head['foot.'+s]; tp=head['toe2-1.'+s]
        w=W[:,ix['toe2-1.'+s]][:,None]; Q=(1-w)*((V-an)@A.T)+w*((V-tp)@B.T+(tp-an)@A.T); i=Q[:,2].argmin(); _c[k]=(Q[i,0],Q[i,2])
    return _c[k]
def tip(foot,toe,s):
    """front contact point of the sole relative to the ankle"""
    V=M['sole'+s][0]; q=V[(V[:,1]<-.205)&(V[:,2]<-.822)].mean(0); an=head['foot.'+s]; tp=head['toe2-1.'+s]
    A=rx([0,1,0],foot)@BASE; B=rx([0,1,0],toe)@BASE; return ((q-tp)@B.T+(tp-an)@A.T)[0]
X0={}
SINK=.0045
def params(t,wh=.0265):
    dn=seg(t,.30,1.25)-seg(t,4.05,4.95)              # 0 = high plank, 1 = 90 degree hold
    lx=seg(t,.30,1.15)-seg(t,4.15,4.95)
    Sx=-.150-.150*lx; 
    zt=wh+np.sqrt(.525**2-.15**2-.025**2)*.9985; zb=.272
    Sz=zt+(zb-zt)*dn
    # taps: 1 = leg raised, 0 = toe on the floor
    upR=seg(t,1.30,1.72)-seg(t,1.98,2.42)+seg(t,2.95,3.38)-seg(t,3.62,4.02)
    upL=seg(t,2.12,2.55)-seg(t,2.82,3.24)
    b=dn*(.004*np.sin(2*np.pi*t*1.2)+.0005*np.sin(2*np.pi*t*6.3)*np.sin(np.pi*np.clip((t-1.2)/2.8,0,1)))
    chest=16.5*(1-dn)+2.0*dn; pel=14.5*(1-dn)+3.5*dn+1.2*max(upR,upL)
    toe0=80*(1-dn)+34*dn
    p=dict(S=(Sx,Sz+b),chest=chest,pelvis=pel,head=chest+(8*(1-dn)+17*dn),clav=(13*(1-dn)+7*dn,-8*dn),pole=(1,.16+.10*dn,.30*dn+.02),
           wristL=(0,-WY,wh),wristR=(0,WY,wh),turn=38,pnsign=-1,palm=.0,spread=1)
    for s,sg,up in (('L',-1,upL),('R',1,upR)):
        def ank(hp,L,up=up,sg=sg,s=s):
            y=sg*.095
            def at(f,toe,u):
                gz=shoe(f,toe,s)[1]; zf=-gz-SINK*(1-u); zu=hp[2]+L*np.sin(np.radians(9.5)); z=zf+(zu-zf)*u
                return np.array([hp[0]+np.sqrt(max((L*.9992)**2-(z-hp[2])**2-(y-hp[1])**2,0)),y,z])
            if s not in X0:                       # first call is the high plank: this is where the toes stay planted
                X0[s]=at(26,80,0)[0]+tip(26,80,s)
            lo,hi=-45.,50.                        # foot angle that keeps the toes on that spot
            g=lambda f:at(f,toe0,0)[0]+tip(f,toe0,s)-X0[s]
            for _ in range(18):
                mid=(lo+hi)/2
                if g(mid)>0: lo=mid
                else: hi=mid
            f0=(lo+hi)/2; f=f0+(6-f0)*up; toe=toe0+(4-toe0)*up
            return at(f,toe,up),f,toe
        p['ankle'+s]=ank
    return p
solve(params(0))
if __name__=='__main__':
    for t in np.arange(0,5.2,.2):
        p=params(t); Rm,T,R,H=solve(p); out=[round(t,2)]
        for s in 'LR': out+=[s,'foot',round(p['foot'+s],1),'toe',round(p['toe'+s],1),'tipx',(H['foot.'+s][0]+tip(p['foot'+s],p['toe'+s],s)).round(4),'low mm',round((H['foot.'+s][2]+shoe(p['foot'+s],p['toe'+s],s)[1])*1000,1)]
        print(*out)
