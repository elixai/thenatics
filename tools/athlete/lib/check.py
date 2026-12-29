"""numbers for every new movement: contacts, slips, reach, jumps in the motion, loop closure"""
import sys; only=sys.argv[1:]; sys.argv=['x']
from skin import *; from pose import nz,ix
import rig
reset(64,64,1); athlete(); prep()
WB=np.asarray(D['W'] if 'W' in D else M['body_full'][2] if 'body_full' in M else W0); nm=po.names
def grp(*k): 
    m=np.zeros(len(nm),bool)
    for i,n in enumerate(nm): m[i]=n.startswith(k)
    return m
Wf=W0/np.maximum(W0.sum(1,keepdims=True),1e-9)
part=lambda pre,s:Wf[:,[i for i,n in enumerate(nm) if n.startswith(pre) and n.endswith('.'+s)]].sum(1)>.6
HAND={s:part(('wrist','finger','metac'),s) for s in 'LR'}; ARM={s:part(('lowerarm','upperarm02'),s) for s in 'LR'}; LEGp={s:part(('lowerleg','upperleg'),s) for s in 'LR'}; HD=part(('head',),'L')
headm=Wf[:,[i for i,n in enumerate(nm) if n in('head','jaw') or n.startswith(('oculi','temporal','eye','oris'))]].sum(1)>.6
for n,(f,d) in rig.MOVES.items():
    if only and n not in only: continue
    N=int(round(d*30)); loop=not n.startswith('to-'); T=np.linspace(0,d,N+1); X=[];rows=[];spot=[]
    for t in T:
        p=f(min(t,d-1e-6) if not loop else t%d); R,H=rig.solve2(p); o=deform_pose(R,H,1,offsets(n,p,R,H)); X.append(np.stack([H[b] for b in nm])); r=[t]
        for s in 'LR':
            m={**p,**p.get(s,{})}; r+=[o['sole'+s][:,2].min()*1000,o['_full'][HAND[s]][:,2].min()*1000,o['_full'][ARM[s]][:,2].min()*1000,o['_full'][LEGp[s]][:,2].min()*1000]; fo=p['_foot'+s]; spot.append(fo[0][0]+rig.tip(fo[1],fo[2],s)*np.cos(np.radians(m.get('yaw',0))))
        r+=[o['_full'][headm][:,2].min()*1000]; rows.append(r)
    X=np.array(X); A=np.array(rows); v=np.linalg.norm(np.diff(X,axis=0),axis=2)*30; a=np.linalg.norm(np.diff(X,2,axis=0),axis=2)*900; i=np.unravel_index(a.argmax(),a.shape); sp=np.array(spot).reshape(-1,2)
    down=A[:,[1,5]]<2; dn=[]; 
    for q in(0,1):
        k=down[1:,q]&down[:-1,q]; dn.append(abs(np.diff(sp[:,q]))[k].max()*1000 if k.any() else 0)
    print(f"{n:22s} loop gap {np.linalg.norm(X[0]-X[-1],axis=1).max()*1000:.1f}mm | top speed {v.max():.1f} m/s {nm[v.max(0).argmax()]} | top accel {a.max():.0f} at t={T[i[0]+1]:.2f} {nm[i[1]]}")
    print('    low points mm: shoe L [%.1f %.1f] R [%.1f %.1f]  hand L [%.1f %.1f] R [%.1f %.1f]  forearm L [%.1f %.1f] R[%.1f %.1f]  leg L %.0f R %.0f  head %.0f'%(A[:,1].min(),A[:,1].max(),A[:,5].min(),A[:,5].max(),A[:,2].min(),A[:,2].max(),A[:,6].min(),A[:,6].max(),A[:,3].min(),A[:,3].max(),A[:,7].min(),A[:,7].max(),A[:,4].min(),A[:,8].min(),A[:,9].min()),' toe step while planted mm/frame',np.round(dn,1))
