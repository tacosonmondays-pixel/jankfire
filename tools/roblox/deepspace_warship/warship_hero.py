# Deep Space warship: painted hero renders of the round-4 ship (closed + the open-jaw reveal) for the owner.
# Paint = the bundle's deep-space palette kept quiet (less-colourful rule): dark violet armour plates with seams and
# lit chamfer edges, a faint gas + sparse stars on a few plates; gold ONLY on the halo ring and the chine strake;
# warm window slots; violet engine glow + plumes; the core a black sphere with a hot rim, an accretion disc when open.
#   blender -b --factory-startup -P warship_hero.py -- <out dir> [samples] [variant N1|N2|N3] [shots q,side,rear,open]
import os, sys
_here = os.path.dirname(os.path.abspath(__file__))
os.environ['WAR7_NORENDER'] = '1'
exec(open(os.path.join(_here, 'warship7.py'), encoding='utf-8').read())

VAR = ARGS[2] if len(ARGS) > 2 else 'F1'
SHOTS = (ARGS[3] if len(ARGS) > 3 else 'q,side,rear,open').split(',')
KW = {'F1': {}, 'F2': dict(tower=1.18), 'F3': dict(tower=1.32)}[VAR]
OPEN_DEG = 30.0
p_ship('closed', I4, 0.0, **KW)
p_ship('open', I4, OPEN_DEG, **KW)
XC = 32.8; ZC = cat(p_rows(KW.get('beam', 14.6)), 24.0)[4]


# ------------------------------------------------------------------ materials
def nodes(m):
    m.use_nodes = True; return m.node_tree.nodes, m.node_tree.links


def mat_hull():
    m = bpy.data.materials.new('armour'); N, L = nodes(m); p = N['Principled BSDF']
    at = N.new('ShaderNodeAttribute'); at.attribute_type = 'GEOMETRY'; at.attribute_name = 'tone'
    ramp = N.new('ShaderNodeValToRGB'); E = ramp.color_ramp.elements
    E[0].position = 0.0; E[0].color = (0.010, 0.008, 0.022, 1); E[1].position = 1.0; E[1].color = (0.085, 0.058, 0.16, 1)
    e2 = ramp.color_ramp.elements.new(0.2); e2.color = (0.028, 0.02, 0.06, 1)
    L.new(at.outputs['Fac'], ramp.inputs['Fac'])
    # faint gas over the plates (object space, big and soft)
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.05; nz.inputs['Detail'].default_value = 3.0
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    gas = N.new('ShaderNodeValToRGB'); G = gas.color_ramp.elements
    G[0].position = 0.5; G[0].color = (0, 0, 0, 1); G[1].position = 0.78; G[1].color = (0.06, 0.025, 0.09, 1)
    L.new(nz.outputs['Fac'], gas.inputs['Fac'])
    add = N.new('ShaderNodeMix'); add.data_type = 'RGBA'; add.blend_type = 'ADD'; add.inputs['Factor'].default_value = 1.0
    L.new(ramp.outputs['Color'], add.inputs['A']); L.new(gas.outputs['Color'], add.inputs['B'])
    # lit chamfers: where the bevelled normal leaves the face normal
    bv = N.new('ShaderNodeBevel'); bv.inputs['Radius'].default_value = 0.14; bv.samples = 6
    geo = N.new('ShaderNodeNewGeometry'); dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'
    L.new(bv.outputs['Normal'], dt.inputs[0]); L.new(geo.outputs['Normal'], dt.inputs[1])
    em = N.new('ShaderNodeMapRange'); em.inputs['From Min'].default_value = 0.995; em.inputs['From Max'].default_value = 0.95
    em.inputs['To Min'].default_value = 0.0; em.inputs['To Max'].default_value = 1.0; L.new(dt.outputs['Value'], em.inputs['Value'])
    edge = N.new('ShaderNodeMix'); edge.data_type = 'RGBA'; edge.inputs['B'].default_value = (0.16, 0.12, 0.27, 1)
    L.new(em.outputs['Result'], edge.inputs['Factor']); L.new(add.outputs['Result'], edge.inputs['A'])
    L.new(edge.outputs['Result'], p.inputs['Base Color'])
    L.new(bv.outputs['Normal'], p.inputs['Normal'])
    # sparse stars on the brightest plates only
    vo = N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 2.2; L.new(tc.outputs['Object'], vo.inputs['Vector'])
    st = N.new('ShaderNodeMapRange'); st.inputs['From Min'].default_value = 0.05; st.inputs['From Max'].default_value = 0.0
    L.new(vo.outputs['Distance'], st.inputs['Value'])
    gate = N.new('ShaderNodeMapRange'); gate.inputs['From Min'].default_value = 0.9; gate.inputs['From Max'].default_value = 0.93
    L.new(at.outputs['Fac'], gate.inputs['Value'])
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; L.new(st.outputs['Result'], mul.inputs[0]); L.new(gate.outputs['Result'], mul.inputs[1])
    p.inputs['Emission Color'].default_value = (0.85, 0.8, 1.0, 1); L.new(mul.outputs[0], p.inputs['Emission Strength'])
    rn = N.new('ShaderNodeMapRange'); rn.inputs['To Min'].default_value = 0.32; rn.inputs['To Max'].default_value = 0.55
    L.new(nz.outputs['Fac'], rn.inputs['Value']); L.new(rn.outputs['Result'], p.inputs['Roughness'])
    p.inputs['Metallic'].default_value = 0.35
    return m


def mat_gold(name, dashes=0):
    m = bpy.data.materials.new(name); N, L = nodes(m); p = N['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.95, 0.64, 0.26, 1); p.inputs['Metallic'].default_value = 1.0; p.inputs['Roughness'].default_value = 0.27
    if dashes:
        tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0])
        a2 = N.new('ShaderNodeMath'); a2.operation = 'ARCTAN2'; L.new(sp.outputs['Z'], a2.inputs[0]); L.new(sp.outputs['Y'], a2.inputs[1])
        k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = float(dashes); L.new(a2.outputs[0], k.inputs[0])
        sn = N.new('ShaderNodeMath'); sn.operation = 'SINE'; L.new(k.outputs[0], sn.inputs[0])
        g = N.new('ShaderNodeMapRange'); g.inputs['From Min'].default_value = 0.93; g.inputs['From Max'].default_value = 0.97
        g.inputs['To Max'].default_value = 7.0; L.new(sn.outputs[0], g.inputs['Value'])
        # only on the band's outer face (object-space radius near the max)
        ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
        yz = N.new('ShaderNodeCombineXYZ'); L.new(sp.outputs['Y'], yz.inputs['Y']); L.new(sp.outputs['Z'], yz.inputs['Z']); L.new(yz.outputs[0], ln.inputs[0])
        ax = N.new('ShaderNodeMath'); ax.operation = 'ABSOLUTE'; L.new(sp.outputs['X'], ax.inputs[0])
        side = N.new('ShaderNodeMapRange'); side.inputs['From Min'].default_value = 1.6; side.inputs['From Max'].default_value = 1.75
        side.inputs['To Min'].default_value = 1.0; side.inputs['To Max'].default_value = 0.0; L.new(ax.outputs[0], side.inputs['Value'])
        mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; L.new(g.outputs['Result'], mm.inputs[0]); L.new(side.outputs['Result'], mm.inputs[1])
        p.inputs['Emission Color'].default_value = (0.7, 0.45, 1.0, 1); L.new(mm.outputs[0], p.inputs['Emission Strength'])
    return m


def mat_flat(name, col, rough=0.4, metal=0.0, emit=None, k=0.0):
    m = bpy.data.materials.new(name); N, L = nodes(m); p = N['Principled BSDF']
    p.inputs['Base Color'].default_value = col + (1,); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if emit: p.inputs['Emission Color'].default_value = emit + (1,); p.inputs['Emission Strength'].default_value = k
    return m


def mat_emit(name, col, k):
    m = bpy.data.materials.new(name); N, L = nodes(m)
    for n in list(N): N.remove(n)
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = col + (1,); e.inputs['Strength'].default_value = k
    o = N.new('ShaderNodeOutputMaterial'); L.new(e.outputs[0], o.inputs[0]); return m


def mat_core():
    m = bpy.data.materials.new('core'); N, L = nodes(m)
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 7.0; L.new(lw.outputs['Facing'], pw.inputs[0])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (0, 0, 0, 1); mx.inputs['B'].default_value = (1.0, 0.55, 0.2, 1)
    L.new(pw.outputs[0], mx.inputs['Factor']); L.new(mx.outputs['Result'], em.inputs['Color']); em.inputs['Strength'].default_value = 14.0
    L.new(em.outputs[0], out.inputs['Surface']); return m


def mat_disc():
    m = bpy.data.materials.new('disc'); N, L = nodes(m)
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); tr = N.new('ShaderNodeBsdfTransparent'); ms = N.new('ShaderNodeMixShader')
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sp.inputs[0])
    yz = N.new('ShaderNodeCombineXYZ'); L.new(sp.outputs['Y'], yz.inputs['X']); L.new(sp.outputs['Z'], yz.inputs['Y'])
    ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(yz.outputs[0], ln.inputs[0])
    a2 = N.new('ShaderNodeMath'); a2.operation = 'ARCTAN2'; L.new(sp.outputs['Z'], a2.inputs[0]); L.new(sp.outputs['Y'], a2.inputs[1])
    lg = N.new('ShaderNodeMath'); lg.operation = 'LOGARITHM'; lg.inputs[1].default_value = 2.718; L.new(ln.outputs['Value'], lg.inputs[0])
    k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = 14.0; L.new(lg.outputs[0], k.inputs[0])
    sw = N.new('ShaderNodeMath'); sw.operation = 'ADD'; L.new(a2.outputs[0], sw.inputs[0]); L.new(k.outputs[0], sw.inputs[1])
    sn = N.new('ShaderNodeMath'); sn.operation = 'SINE'; L.new(sw.outputs[0], sn.inputs[0])
    bands = N.new('ShaderNodeMapRange'); bands.inputs['From Min'].default_value = -1.0; bands.inputs['To Min'].default_value = 0.35; L.new(sn.outputs[0], bands.inputs['Value'])
    rr = N.new('ShaderNodeMapRange'); rr.inputs['From Min'].default_value = 3.0; rr.inputs['From Max'].default_value = 7.5; L.new(ln.outputs['Value'], rr.inputs['Value'])
    col = N.new('ShaderNodeValToRGB'); C = col.color_ramp.elements
    C[0].position = 0.0; C[0].color = (1.0, 0.85, 0.5, 1); C[1].position = 1.0; C[1].color = (0.35, 0.12, 0.7, 1)
    c2 = col.color_ramp.elements.new(0.35); c2.color = (1.0, 0.45, 0.15, 1)
    L.new(rr.outputs['Result'], col.inputs['Fac']); L.new(col.outputs['Color'], em.inputs['Color'])
    fade = N.new('ShaderNodeMath'); fade.operation = 'SUBTRACT'; fade.inputs[0].default_value = 1.0; L.new(rr.outputs['Result'], fade.inputs[1])
    st = N.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; L.new(bands.outputs['Result'], st.inputs[0]); L.new(fade.outputs[0], st.inputs[1])
    s2 = N.new('ShaderNodeMath'); s2.operation = 'MULTIPLY'; s2.inputs[1].default_value = 9.0; L.new(st.outputs[0], s2.inputs[0])
    L.new(s2.outputs[0], em.inputs['Strength'])
    L.new(fade.outputs[0], ms.inputs['Fac']); L.new(tr.outputs[0], ms.inputs[1]); L.new(em.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], out.inputs['Surface'])
    m.blend_method = 'BLEND' if hasattr(m, 'blend_method') else None
    return m


def mat_plume():
    m = bpy.data.materials.new('plume'); N, L = nodes(m)
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); L.new(tr.outputs[0], out.inputs['Surface'])
    ve = N.new('ShaderNodeEmission'); ve.inputs['Color'].default_value = (0.55, 0.38, 1.0, 1)
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['To Max'].default_value = 0.35; L.new(sp.outputs['Z'], mr.inputs['Value'])
    cx = N.new('ShaderNodeCombineXYZ'); L.new(sp.outputs['X'], cx.inputs['X']); L.new(sp.outputs['Y'], cx.inputs['Y'])
    dv = N.new('ShaderNodeVectorMath'); dv.operation = 'DISTANCE'; dv.inputs[1].default_value = (0.5, 0.5, 0.0); L.new(cx.outputs[0], dv.inputs[0])
    rr = N.new('ShaderNodeMapRange'); rr.inputs['From Min'].default_value = 0.08; rr.inputs['From Max'].default_value = 0.5
    rr.inputs['To Min'].default_value = 1.0; rr.inputs['To Max'].default_value = 0.0; L.new(dv.outputs['Value'], rr.inputs['Value'])
    mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; L.new(mr.outputs['Result'], mm.inputs[0]); L.new(rr.outputs['Result'], mm.inputs[1])
    L.new(mm.outputs[0], ve.inputs['Strength']); L.new(ve.outputs[0], out.inputs['Volume']); return m


HULL = mat_hull()
MATS = {'hull': HULL, 'jawU': HULL, 'jawL': HULL, 'ring': mat_gold('halo', dashes=24), 'trim': mat_gold('strake'),
        'window': mat_emit('win', (1.0, 0.8, 0.55), 7.0), 'dark': mat_flat('recess', (0.01, 0.009, 0.016), 0.8, 0, (0.35, 0.2, 0.7), 0.35),
        'engine': mat_flat('bell', (0.035, 0.03, 0.06), 0.33, 0.8), 'engine_core': mat_emit('enginecore', (0.65, 0.42, 1.0), 16.0),
        'core': mat_core(), 'canopy': mat_flat('glass', (0.02, 0.02, 0.04), 0.1)}
for t in ('closed', 'open'):
    for o in TAKES[t]:
        o.data.materials.clear(); o.data.materials.append(MATS.get(ROLE.get(o.name, 'hull'), HULL))

# plumes behind the nozzles (positions as n_ship builds them)
PL = mat_plume()
for t in ('closed', 'open'):
    yp_ = KW.get('beam', 14.6) - 0.4
    for (y, z, r) in ((0, 3.0, 3.0), (-3.9, -2.4, 2.5), (3.9, -2.4, 2.5), (yp_, -0.4, 2.4), (-yp_, -0.4, 2.4)):
        L_ = r * 4.2
        bpy.ops.mesh.primitive_cone_add(radius1=r * 0.75, radius2=r * 1.6, depth=L_, location=(-54 - r * 1.5 - L_ / 2, y, z), rotation=(0, math.radians(90), 0), vertices=32)
        po = bpy.context.active_object; po.data.materials.append(PL); TAKES[t].append(po)
# the accretion disc (open state only), tilted
bpy.ops.mesh.primitive_circle_add(vertices=96, radius=7.5, fill_type='NGON', location=(XC, 0, ZC), rotation=(0, math.radians(90), 0))
disc = bpy.context.active_object; disc.rotation_euler = (math.radians(0), math.radians(90 - 22), math.radians(8))
disc.data.materials.append(mat_disc()); TAKES['open'].append(disc)

# ------------------------------------------------------------------ world, lights, bloom
sc.render.engine = 'CYCLES'; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast' if False else 'None'
w = bpy.data.worlds.new('w'); w.use_nodes = True; sc.world = w
wn = w.node_tree.nodes; wl = w.node_tree.links; bg = wn['Background']; wo = wn['World Output']
bg.inputs['Color'].default_value = (0.002, 0.002, 0.006, 1)
tcw = wn.new('ShaderNodeTexCoord'); vw = wn.new('ShaderNodeTexVoronoi'); vw.inputs['Scale'].default_value = 260.0
wl.new(tcw.outputs['Generated'], vw.inputs['Vector'])
sr = wn.new('ShaderNodeMapRange'); sr.inputs['From Min'].default_value = 0.035; sr.inputs['From Max'].default_value = 0.0; sr.inputs['To Max'].default_value = 1.2
wl.new(vw.outputs['Distance'], sr.inputs['Value'])
sb = wn.new('ShaderNodeBackground'); sb.inputs['Color'].default_value = (0.85, 0.85, 1.0, 1); wl.new(sr.outputs['Result'], sb.inputs['Strength'])
addw = wn.new('ShaderNodeAddShader'); wl.new(bg.outputs[0], addw.inputs[0]); wl.new(sb.outputs[0], addw.inputs[1])
lp = wn.new('ShaderNodeLightPath'); b2 = wn.new('ShaderNodeBackground'); mxw = wn.new('ShaderNodeMixShader')
gr = wn.new('ShaderNodeTexGradient'); wl.new(tcw.outputs['Generated'], gr.inputs['Vector'])
cr = wn.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (0.05, 0.03, 0.09, 1); cr.color_ramp.elements[1].color = (0.45, 0.33, 0.3, 1)
wl.new(gr.outputs['Fac'], cr.inputs['Fac']); wl.new(cr.outputs['Color'], b2.inputs['Color']); b2.inputs['Strength'].default_value = 0.35
wl.new(lp.outputs['Is Camera Ray'], mxw.inputs['Fac']); wl.new(b2.outputs[0], mxw.inputs[1]); wl.new(addw.outputs[0], mxw.inputs[2])
wl.new(mxw.outputs[0], wo.inputs['Surface'])
for (loc_, rot_, sz_, en_) in (((20, -60, 70), (40, 0, -20), (120, 8), 9000), ((-40, 70, 50), (-45, 0, 150), (100, 6), 6000)):
    al = bpy.data.lights.new('strip', 'AREA'); al.shape = 'RECTANGLE'; al.size, al.size_y = sz_; al.energy = en_; al.color = (1.0, 0.95, 0.9)
    ao = bpy.data.objects.new('strip', al); sc.collection.objects.link(ao); ao.location = loc_; ao.rotation_euler = [math.radians(a) for a in rot_]
for (rot, en, col) in (((38, -18, 32), 2.4, (1.0, 0.93, 0.85)), ((-32, 160, -150), 5.0, (0.55, 0.65, 1.0))):
    ld = bpy.data.lights.new('sun', 'SUN'); ld.energy = en; ld.color = col
    lo = bpy.data.objects.new('sun', ld); sc.collection.objects.link(lo); lo.rotation_euler = [math.radians(a) for a in rot]
try:
    ct = bpy.data.node_groups.new('comp', 'CompositorNodeTree'); sc.compositing_node_group = ct
    rl = ct.nodes.new('CompositorNodeRLayers'); gl = ct.nodes.new('CompositorNodeGlare')
    go = ct.nodes.new('NodeGroupOutput'); ct.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    if 'Type' in gl.inputs:
        try: gl.inputs['Type'].default_value = 'Bloom'
        except Exception as e: print('glare type', e)
    for nm, v_ in (('Threshold', 1.4), ('Size', 0.5), ('Strength', 0.35)):
        if nm in gl.inputs: gl.inputs[nm].default_value = v_
    ct.links.new(rl.outputs['Image'], gl.inputs['Image']); ct.links.new(gl.outputs['Image'], go.inputs[0])
except Exception as e:
    print('NO BLOOM', e)

# a planet far behind for scale (placed per shot)
bpy.ops.mesh.primitive_uv_sphere_add(radius=700, segments=96, ring_count=48)
planet = bpy.context.active_object
for p_ in planet.data.polygons: p_.use_smooth = True
pm = bpy.data.materials.new('planet'); N, L = nodes(pm); pp = N['Principled BSDF']
tcp = N.new('ShaderNodeTexCoord'); nzp = N.new('ShaderNodeTexWave'); nzp.wave_type = 'BANDS'; nzp.bands_direction = 'Z'
nzp.inputs['Scale'].default_value = 2.2; nzp.inputs['Distortion'].default_value = 9.0; nzp.inputs['Detail'].default_value = 8.0; nzp.inputs['Detail Scale'].default_value = 2.2
L.new(tcp.outputs['Generated'], nzp.inputs['Vector'])
rp = N.new('ShaderNodeValToRGB'); RP = rp.color_ramp.elements
RP[0].position = 0.0; RP[0].color = (0.022, 0.02, 0.045, 1); RP[1].position = 1.0; RP[1].color = (0.07, 0.05, 0.1, 1)
Re = RP.new(0.45); Re.color = (0.04, 0.032, 0.07, 1); Rf = RP.new(0.7); Rf.color = (0.085, 0.06, 0.09, 1)
L.new(nzp.outputs['Fac'], rp.inputs['Fac']); L.new(rp.outputs['Color'], pp.inputs['Base Color']); pp.inputs['Roughness'].default_value = 0.8
lwp = N.new('ShaderNodeLayerWeight'); lwp.inputs['Blend'].default_value = 0.2
pwp = N.new('ShaderNodeMath'); pwp.operation = 'POWER'; pwp.inputs[1].default_value = 3.0; L.new(lwp.outputs['Fresnel'], pwp.inputs[0])
mkp = N.new('ShaderNodeMath'); mkp.operation = 'MULTIPLY'; mkp.inputs[1].default_value = 1.1; L.new(pwp.outputs[0], mkp.inputs[0])
pp.inputs['Emission Color'].default_value = (0.4, 0.5, 1.0, 1); L.new(mkp.outputs[0], pp.inputs['Emission Strength'])
planet.data.materials.append(pm)

cam_d = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam_d.clip_end = 20000; sc.render.image_settings.file_format = 'PNG'


fl_d = bpy.data.lights.new('camfill', 'SUN'); fl_d.color = (0.75, 0.7, 1.0); fl_o = bpy.data.objects.new('camfill', fl_d); sc.collection.objects.link(fl_o)
try:   # the fill lights the ship only, never the planet (light linking: an exclude-only receiver set)
    nofill = bpy.data.collections.new('nofill'); nofill.objects.link(planet)
    fl_o.light_linking.receiver_collection = nofill
    nofill.collection_objects[0].light_linking.link_state = 'EXCLUDE'
except Exception as e:
    print('NO LIGHT LINK', e)


def shoot(name, loc, look, lens, state='closed', planet_at=None, res=(1600, 900), fill=0.5):
    for t in ('closed', 'open'):
        for o in TAKES[t]: o.hide_render = (t != state)
    planet.hide_render = planet_at is None
    if planet_at is not None: planet.location = planet_at
    cam.location = loc; cam.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = lens
    fl_o.rotation_euler = cam.rotation_euler; fl_d.energy = fill
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = os.path.join(OUT, 'hero_%s_%s.png' % (VAR, name))
    bpy.ops.render.render(write_still=True); print('RENDERED', name)


if 'q' in SHOTS: shoot('q', (86, -78, -14), (-6, 0, 7), 28, planet_at=(-1500, 2300, 900))
if 'side' in SHOTS: shoot('side', (2, -150, 10), (0, 0, 3), 34, planet_at=(-600, 2600, -700))
if 'rear' in SHOTS: shoot('rear', (-104, 66, 30), (-8, 0, 2), 30, planet_at=(1900, -1700, -500), fill=2.2)
if 'open' in SHOTS: shoot('open', (84, -50, 14), (20, 0, 0), 30, state='open', planet_at=(-2400, 1800, -300))
print('HERO DONE')
