import bpy, numpy as np, pickle, math, os
EYE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','makehuman','eyes','materials','brown_eye.png')
D=pickle.load(open('assets.pkl','rb')); M=D['mesh']
def reset(w=1280,h=720,samples=32):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
    sc.render.engine='CYCLES'; c=sc.cycles; c.samples=samples; c.use_denoising=True; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=2
    c.use_adaptive_sampling=True; c.adaptive_threshold=.03
    sc.render.use_persistent_data=True
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.view_settings.view_transform='Standard'
    return sc
def mat(name,col,rough=.5,spec=.5,bump=None,sss=0,coat=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(col,)*3+(1,) if np.isscalar(col) else (*col,1); b.inputs['Roughness'].default_value=rough
    for k in('Specular IOR Level',):
        if k in b.inputs: b.inputs[k].default_value=spec
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.012,.006,.004); b.inputs['Subsurface Scale'].default_value=1
    if bump:
        at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='rest'; prev=None
        for (kind,scale,dist,stretch) in bump:
            mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; nt.links.new(at.outputs['Vector'],mp.inputs['Vector'])
            tx=nt.nodes.new('ShaderNodeTexNoise' if kind=='noise' else 'ShaderNodeTexWave'); tx.inputs['Scale'].default_value=scale
            if kind=='noise': tx.inputs['Detail'].default_value=3
            nt.links.new(mp.outputs['Vector'],tx.inputs['Vector'])
            bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=dist; bp.inputs['Strength'].default_value=1
            nt.links.new(tx.outputs[0 if kind=='noise' else 1],bp.inputs['Height'])
            if prev: nt.links.new(prev.outputs[0],bp.inputs['Normal'])
            prev=bp
        nt.links.new(prev.outputs[0],b.inputs['Normal'])
    return m
OBJ={}
HAIR=[]
def add(name,key,m,sub=0,solid=0):
    V,F,W=M[key]; me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],[list(map(int,f)) for f in F]); me.shade_smooth()
    a=me.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',V.astype(np.float32).ravel())
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    if solid: s=o.modifiers.new('t','SOLIDIFY'); s.thickness=solid; s.offset=-1; s.use_rim=True
    if sub: s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=sub
    OBJ[key]=o; return o
def setv(key,V):
    me=OBJ[key].data; me.vertices.foreach_set('co',np.asarray(V,np.float32).ravel()); me.update()
def athlete(skin=(.33,.20,.13)):
    sk=mat('skin',skin,.56,.36,[('noise',260,.00025,(1,1,1)),('noise',45,.0006,(1,1,1))],sss=.12)
    o=add('body','body',sk,1)
    import hair as HR; nt=sk.node_tree
    # mottle: faint natural variation in skin tone
    q=nt.nodes.new('ShaderNodeAttribute'); q.attribute_name='rest'; n1=nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=16; n1.inputs['Detail'].default_value=5; nt.links.new(q.outputs['Vector'],n1.inputs['Vector'])
    rp=nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=.32; rp.color_ramp.elements[1].position=.70; rp.color_ramp.elements[0].color=(*[c*.945 for c in skin],1); rp.color_ramp.elements[1].color=(*[c*1.045 for c in skin],1)
    nt.links.new(n1.outputs[0],rp.inputs[0]); nt.links.new(rp.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
    global HAIR; HAIR=HR.build(mat('hair',(.018,.013,.010),.45,.4),only=(2,))
    sh=mat('shorts',(.022,.022,.025),.72,.3,[('noise',11,.012,(1.5,1.5,.8)),('noise',800,.0004,(1,1,1))]); add('shorts','shorts',sh,0,.0022)
    te=mat('tee',(.012,.012,.0125),.88,.22,[('noise',900,.0003,(1,1,1))]); add('tee','tee',te,0,.0016); add('collar','collar',mat('collar',(.016,.016,.0165),.9,.2,[('noise',700,.0005,(1,1,1))]),0,.0012)
    up=mat('upper',(.05,.05,.055),.75,.3,[('noise',420,.0007,(1,1,1))]); so=mat('sole',(.82,.82,.82),.6,.3); lc=mat('lace',(.75,.75,.75),.8,.2); sock=mat('sock',(.70,.70,.70),.95,.1,[('noise',600,.0008,(1,1,.3))])
    for s in 'LR':
        add('upper'+s,'upper'+s,up,0,.003); add('sole'+s,'sole'+s,so); add('lace'+s,'lace'+s,lc); add('sock'+s,'sock'+s,sock)
    # eyes with the open iris texture
    m=mat('eye',.8,.45,.15); nt=m.node_tree; im=nt.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(EYE); gm=nt.nodes.new('ShaderNodeGamma'); gm.inputs['Gamma'].default_value=2.4; nt.links.new(im.outputs[0],gm.inputs[0]); nt.links.new(gm.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.3,.3,.3,1); nt.links.new(im.outputs[1],nt.nodes['Principled BSDF'].inputs['Alpha'])
    V,F,W=M['eyes']; uv,fu=D['eyeuv']; o=add('eyes','eyes',m); l=o.data.uv_layers.new(name='uv'); l.data.foreach_set('uv',np.array([uv[i] for f in fu for i in f],np.float32).ravel())
def area(loc,at,e,size,sy=None):
    import mathutils
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(mathutils.Vector(at)-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def camera(loc,at,lens=50,ortho=None):
    import mathutils
    c=bpy.data.cameras.new('c'); c.lens=lens
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=(mathutils.Vector(at)-mathutils.Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o; return o
def world(v,s):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(v,v,v,1); b.inputs[1].default_value=s
def render(p): bpy.context.scene.render.filepath=p; bpy.ops.render.render(write_still=True)
