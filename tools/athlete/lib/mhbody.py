"""The body: MakeHuman's open base mesh (CC0), shaped by the recipe at the end of this file."""
import numpy as np, json, os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','makehuman','')
def load_obj(p):
    V=[];F=[];G=[];UV=[];FU=[];g=None
    for l in open(p):
        t=l.split()
        if not t: continue
        if t[0]=='v': V.append([float(x) for x in t[1:4]])
        elif t[0]=='vt': UV.append([float(x) for x in t[1:3]])
        elif t[0]=='g': g=t[1]
        elif t[0]=='f':
            F.append([int(x.split('/')[0])-1 for x in t[1:]]); G.append(g)
            FU.append([int(x.split('/')[1])-1 if '/' in x and x.split('/')[1] else 0 for x in t[1:]])
    return np.array(V),F,G,np.array(UV),FU
def target(name):
    I=[];O=[]
    for l in open(D+'targets/'+name+'.target'):
        if l.startswith('#') or not l.strip(): continue
        t=l.split(); I.append(int(t[0])); O.append([float(x) for x in t[1:4]])
    if not I: print('empty',name)
    return np.array(I,int),np.array(O,float).reshape(-1,3)
def build(recipe):
    V,F,G,UV,FU=load_obj(D+'3dobjs/base.obj')
    for n,w in recipe:
        I,O=target(n); V[I]+=O*w
    raw=V.copy()
    P=np.stack([V[:,0],-V[:,2],V[:,1]],1)*0.1
    return P,F,G,raw,UV,FU
def rig(P):
    s=json.load(open(D+'rigs/default.mhskel')); w=json.load(open(D+'rigs/default_weights.mhw'))['weights']
    J={k:P[v].mean(0) for k,v in s['joints'].items()}
    names=[];par={};head={};tail={}
    def add(n):
        if n in names: return
        p=s['bones'][n]['parent']
        if p: add(p)
        names.append(n);par[n]=p;head[n]=J[s['bones'][n]['head']];tail[n]=J[s['bones'][n]['tail']]
    for n in s['bones']: add(n)
    W=np.zeros((len(P),len(names)))
    for b,l in w.items():
        if b in names:
            for i,x in l: W[i,names.index(b)]=x
    return names,par,head,tail,W
def mhclo(path,raw):
    rows=[];sc={};on=False
    for l in open(path):
        t=l.split()
        if not t or t[0]=='#': continue
        if t[0] in('x_scale','y_scale','z_scale'): sc[t[0][0]]=(int(t[1]),int(t[2]),float(t[3]))
        elif t[0]=='verts': on=True
        elif on:
            if t[0].lstrip('-').isdigit() and len(t)>=9: rows.append([float(x) for x in t[:9]])
            elif len(t)==1 and t[0].isdigit(): rows.append([int(t[0]),0,0,1,0,0,0,0,0])
            else: on=False
    R=np.array(rows); I=R[:,:3].astype(int); B=R[:,3:6]; O=R[:,6:9].copy()
    for k,a in enumerate('xyz'):
        if a in sc: O[:,k]*=abs(raw[sc[a][0],k]-raw[sc[a][1],k])/sc[a][2]
    Q=(raw[I]*B[:,:,None]).sum(1)+O
    return np.stack([Q[:,0],-Q[:,2],Q[:,1]],1)*0.1, I[:,0]
RECIPE=[('macrodetails/caucasian-male-young',.4),('macrodetails/african-male-young',.35),('macrodetails/asian-male-young',.25),
 ('macrodetails/universal-male-young-maxmuscle-averageweight',.95),
 ('macrodetails/proportions/male-young-maxmuscle-averageweight-idealproportions',.6),
 ('stomach/stomach-tone-incr',.6),('torso/torso-vshape-incr',.35),('torso/torso-muscle-pectoral-incr',.3),('torso/torso-muscle-dorsi-incr',.3),
 ('chin/chin-width-incr',.25),('chin/chin-prominent-incr',.2),('neck/neck-scale-horiz-incr',.25)]+[(f'armslegs/{q}-{n}-incr',w) for q in 'lr' for n,w in (('upperarm-shoulder-muscle',.55),('upperarm-muscle',.6),('lowerarm-muscle',.45),('lowerleg-muscle',.2),('upperleg-muscle',.25))]
