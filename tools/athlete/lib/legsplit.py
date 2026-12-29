"""Shorts: two separate legs below the crotch, each following its own thigh only."""
import numpy as np
def apart(S,rest,top=-.004,full=-.040,gap=.0036):
    """the two legs never cross the middle, so they are not welded together later"""
    S=S.copy(); r=np.clip((top-rest[:,2])/(top-full),0,1); s=np.sign(rest[:,0]); m=(rest[:,2]<top)&(s!=0); S[m,0]=np.where(s[m]>0,np.maximum(S[m,0],gap*(.75+.25*r[m])),np.minimum(S[m,0],-gap*(.75+.25*r[m]))); return S
def legsplit(V,W,names,top=.012,full=-.030):
    V=np.asarray(V,float); W=np.array(W,float); side=np.sign(V[:,0]); k=np.clip((top-V[:,2])/(top-full),0,1); k=k*k*(3-2*k); ix={n:i for i,n in enumerate(names)}
    for n in names:
        if n.endswith('.L') and n[:-1]+'R' in ix:
            a,b=ix[n],ix[n[:-1]+'R']
            for keep,drop,s in((a,b,1),(b,a,-1)): m=np.where(side==s,k,0)*W[:,drop]; W[:,keep]+=m; W[:,drop]-=m
    return W
