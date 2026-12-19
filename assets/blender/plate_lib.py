# -*- coding: utf-8 -*-
"""
blender_hero.py  --  《GPS 靠相对论》 镜头 1 · 深空英雄镜头 (Cycles / OptiX, Blender 5.3)

  Hero shot: a gold-foil GPS (Navstar-class) satellite in the upper-right, the huge
  blue limb of Earth sweeping across the lower-left, deep space with procedural stars
  and a faint milky-way band, warm sun key + cold blue rim + earthshine fill,
  AgX Punchy grade, subtle Bloom in the compositor.

USAGE
  still test :  blender -b -P blender_hero.py -o "//test_render_" -f 1
  final still:  blender -b -P blender_hero.py -o "//hero_" -f 1
  animation  :  blender -b -P blender_hero.py -o "//hero_anim_" -a      (90 frames, 24 fps)
  quick look :  HERO_QUICK=1 blender -b -P blender_hero.py -o "//quick_" -f 1

ASSETS
  assets/earth_equirect.jpg  (4096x2048 equirect, un-projected from NASA Apollo-17 "Blue Marble"
                              full-disk photo by ../gps-relativity/assets/earth_apollo17.jpg;
                              regenerated automatically by ensure_earth_equirect() if missing)
"""
import bpy, os, sys, math, random
from math import radians, sin, cos, pi
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
EARTH_TEX = os.path.join(ASSETS, "earth_equirect.jpg")
APOLLO_TEX = os.path.normpath(os.path.join(HERE, "..", "gps-relativity", "assets", "earth_apollo17.jpg"))

QUICK = os.environ.get("HERO_QUICK", "0") == "1"
FPS, NFRAMES = 24, 90

# ----------------------------------------------------------------------------------------------
#  Look-dev constants (world units ~ metres, hero satellite ~3.2 m wingspan, Earth R = 6.5)
# ----------------------------------------------------------------------------------------------
SUN_DIR = Vector((0.936, 0.187, 0.309)).normalized()       # direction TOWARDS the sun (Plate A)
EARTH_R = 9.0
EARTH_POS = Vector((0.0, 13.5, -6.0))
EARTH_SPIN0 = radians(0.0)                                 # longitude spin for composition
DAY_GAIN = 1.0
LIGHTS_GAIN = 2.6
DAY_DOT = (-0.10, 0.24)        # dot(N,sun) ramp (from,to) of the day-side emission
NIGHT_DOT = (-0.20, 0.03)      # dot(N,sun) ramp of the night-side city lights (lights=1 below 'from', 0 above 'to')
SCREEN_CALM = None             # None | dict(cx, cy, rx, ry, depth): thin the city lights around a frame-anchored zone
LIGHTS_MODE = 'sat'            # 'sat' = satellite area-light rig | 'none' = sun only
SHELLS = [                     # (name, radius factor, stops, strength, c_inner, c_outer, sun_lo, sun_hi)
    ("AtmoRim", 1.012, [(0.50, 0.0), (0.865, 1.0), (1.0, 0.06)], 5.8, (0.06, 0.38, 0.95), (0.72, 0.95, 1.0), 0.045, 0.25),
    ("AtmoLine", 1.030, [(0.712, 0.0), (0.768, 1.0), (0.830, 0.0)], 3.0, (0.55, 0.90, 1.0), (0.85, 0.98, 1.0), 0.055, 0.24),
    ("AtmoHalo", 1.050, [(0.690, 0.0), (0.810, 0.80), (0.930, 0.12), (1.0, 0.0)], 0.46, (0.07, 0.42, 1.0), (0.16, 0.55, 1.0), 0.05, 0.28),
]
EARTH_TILT = radians(18.0)                                 # roll of the polar axis in frame
SAT_POS = Vector((0.0, 0.0, 0.0))    # driven per-frame by blender_plates.py
SAT_ANCHOR = Vector((0.0, 0.0, 0.0)) # light rig anchor (set by blender_plates.py)
SAT_SCALE = 1.0
SAT_ROT = Euler((radians(-16.0), radians(-24.0), radians(28.0)), 'XYZ')
CAM_POS = Vector((0.0, 0.0, 0.0))
CAM_TGT = Vector((0.0, 10.0 * cos(radians(9.0)), 10.0 * sin(radians(9.0))))
CAM_LENS = 35.0

RES_X, RES_Y = (960, 540) if QUICK else (1920, 1080)
SAMPLES = 12 if QUICK else 20

random.seed(7)


# ----------------------------------------------------------------------------------------------
#  small utilities
# ----------------------------------------------------------------------------------------------
def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    return m, t


def bsdf_out(t, b):
    out = t.nodes.new('ShaderNodeOutputMaterial')
    t.links.new(b.outputs['BSDF'], out.inputs['Surface'])


def NN(t, kind, **kw):
    """create a node, set attributes / inputs by name."""
    n = t.nodes.new(kind)
    for k, v in kw.items():
        if k.startswith('in_'):
            name = k[3:].replace('_', ' ')
            if name in n.inputs:
                n.inputs[name].default_value = v
            else:
                print("  [warn] input not found:", kind, name)
        else:
            setattr(n, k, v)
    return n


def simple_mat(name, color, rough=0.4, metal=0.0, **extra):
    m, t = new_mat(name)
    b = t.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (*color, 1.0)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    for k, v in extra.items():
        if k in b.inputs:
            b.inputs[k].default_value = v
    bsdf_out(t, b)
    return m


def srgb(hexstr):
    """sRGB hex -> linear rgb tuple (Blender wants linear in default_value)."""
    h = hexstr.lstrip('#')
    r, g, b = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (f(r), f(g), f(b))


def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def parent_to(o, p):
    o.parent = p
    return o


# ----------------------------------------------------------------------------------------------
#  primitives
# ----------------------------------------------------------------------------------------------
def cube(name, dims, loc, mat, bev=0.0, rot=(0, 0, 0), parent=None, segs=2):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.transform(Matrix.Diagonal((dims[0], dims[1], dims[2], 1.0)))
    if mat is not None:
        o.data.materials.append(mat)
    if bev > 0:
        md = o.modifiers.new("Bevel", "BEVEL")
        md.width = bev
        md.segments = segs
        md.limit_method = 'ANGLE'
        md.angle_limit = radians(40)
    if parent is not None:
        parent_to(o, parent)
    return o


def cyl(name, r, depth, loc, mat, verts=32, rot=(0, 0, 0), r2=None, bev=0.0, parent=None, do_smooth=True, segs=2):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    if mat is not None:
        o.data.materials.append(mat)
    if do_smooth:
        smooth(o)
    if bev > 0:
        md = o.modifiers.new("Bevel", "BEVEL")
        md.width = bev
        md.segments = segs
        md.limit_method = 'ANGLE'
        md.angle_limit = radians(50)
    if parent is not None:
        parent_to(o, parent)
    return o


def torus(name, R, r, loc, mat, rot=(0, 0, 0), parent=None, mseg=28, nseg=10):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=mseg, minor_segments=nseg,
                                     location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    if mat is not None:
        o.data.materials.append(mat)
    smooth(o)
    if parent is not None:
        parent_to(o, parent)
    return o


def ico(name, r, loc, mat, subdiv=2, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=r, location=loc)
    o = bpy.context.object
    o.name = name
    if mat is not None:
        o.data.materials.append(mat)
    smooth(o)
    if parent is not None:
        parent_to(o, parent)
    return o


def rod(name, p1, p2, r, mat, verts=14, r2=None, parent=None):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    mid = (p1 + p2) * 0.5
    o = cyl(name, r, d.length, mid, mat, verts=verts, r2=r2, parent=parent)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return o


def dup(proto, offset, parent):
    c = proto.copy()                      # linked duplicate (shares mesh data)
    link(c)
    c.location = Vector(proto.location) + Vector(offset)
    c.parent = parent
    return c


# ----------------------------------------------------------------------------------------------
#  EARTH TEXTURE  (equirectangular 2:1 map, generated from the Apollo-17 disk photo)
# ----------------------------------------------------------------------------------------------
def ensure_earth_equirect():
    if os.path.exists(EARTH_TEX) and os.path.getsize(EARTH_TEX) > 500000:
        return EARTH_TEX
    import numpy as np
    print("[earth] generating equirect map from", APOLLO_TEX)
    os.makedirs(ASSETS, exist_ok=True)
    src = bpy.data.images.load(APOLLO_TEX)
    S = 2048
    src.scale(S, S)
    buf = np.empty(S * S * 4, dtype=np.float32)
    src.pixels.foreach_get(buf)
    a = buf.reshape(S, S, 4)[::-1, :, :3].copy()            # top-down RGB
    lum = a @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    ys, xs = np.nonzero(lum > 0.06)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    R = ((x1 - x0) + (y1 - y0)) / 4.0 * 1.004
    W, H = 4096, 2048
    u = (np.arange(W, dtype=np.float32) + 0.5) / W
    v = (np.arange(H, dtype=np.float32) + 0.5) / H
    LON, LAT = np.meshgrid((u - 0.5) * 2 * np.pi, (0.5 - v) * np.pi)
    dx = np.cos(LAT) * np.sin(LON)
    dy = np.sin(LAT)
    front = np.cos(LON) >= 0
    r = np.sqrt(dx * dx + dy * dy)
    sc_ = np.minimum(r, 0.955) / np.maximum(r, 1e-6)
    sx = np.where(front, dx, dx * sc_)
    sy = np.where(front, dy, dy * sc_)
    px = np.clip(cx + sx * R, 0, S - 1.001)
    py = np.clip(cy - sy * R, 0, S - 1.001)
    x0i = np.floor(px).astype(np.int32); y0i = np.floor(py).astype(np.int32)
    fx = (px - x0i)[..., None]; fy = (py - y0i)[..., None]
    out = ((a[y0i, x0i] * (1 - fx) + a[y0i, x0i + 1] * fx) * (1 - fy) +
           (a[y0i + 1, x0i] * (1 - fx) + a[y0i + 1, x0i + 1] * fx) * fy)
    rgba = np.ones((H, W, 4), dtype=np.float32)
    rgba[..., :3] = out[::-1]                                # blender images are bottom-up
    img = bpy.data.images.new("earth_equirect_tmp", W, H)
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = EARTH_TEX
    img.file_format = 'JPEG'
    sc = bpy.context.scene
    old_q = sc.render.image_settings.quality if hasattr(sc.render.image_settings, 'quality') else None
    try:
        sc.render.image_settings.quality = 93
    except Exception:
        pass
    img.save()
    bpy.data.images.remove(img)
    print("[earth] saved", EARTH_TEX)
    return EARTH_TEX


# ----------------------------------------------------------------------------------------------
#  WORLD : pure black void (the 2.5D comp layer adds every star / nebula / glow)
# ----------------------------------------------------------------------------------------------
def make_world():
    w = bpy.data.worlds.new("PlateVoid")
    bpy.context.scene.world = w
    w.use_nodes = True
    t = w.node_tree
    t.nodes.clear()
    out = t.nodes.new('ShaderNodeOutputWorld')
    bg = t.nodes.new('ShaderNodeBackground')
    bg.inputs['Color'].default_value = (0.0, 0.0, 0.0, 1.0)
    bg.inputs['Strength'].default_value = 0.0
    t.links.new(bg.outputs['Background'], out.inputs['Surface'])
    return w


# ----------------------------------------------------------------------------------------------
#  EARTH  (V2 actor: graded day map + baked city lights + 3 atmosphere shells)
# ----------------------------------------------------------------------------------------------
def make_atmo_mat(name, stops, strength, c_inner, c_outer, sun_lo, sun_hi, blend=0.5):
    """Additive fresnel shell, sun-gated.  stops = [(facing_pos, value), ...] on LayerWeight.Facing"""
    m, t = new_mat(name)
    lw = t.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = blend
    ramp = t.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'EASE'
    els = ramp.color_ramp.elements
    els[0].position = stops[0][0]; els[0].color = (stops[0][1],) * 3 + (1,)
    els[1].position = stops[1][0]; els[1].color = (stops[1][1],) * 3 + (1,)
    for pos, val in stops[2:]:
        e = els.new(pos); e.color = (val,) * 3 + (1,)
    t.links.new(lw.outputs['Facing'], ramp.inputs['Factor'])
    rimf = t.nodes.new('ShaderNodeMath'); rimf.operation = 'ADD'; rimf.inputs[1].default_value = 0.0
    t.links.new(ramp.outputs['Color'], rimf.inputs[0])
    rimf.use_clamp = True

    geo = t.nodes.new('ShaderNodeNewGeometry')
    dotn = t.nodes.new('ShaderNodeVectorMath'); dotn.operation = 'DOT_PRODUCT'
    t.links.new(geo.outputs['Normal'], dotn.inputs[0])
    dotn.inputs[1].default_value = SUN_DIR
    sf = t.nodes.new('ShaderNodeMapRange'); sf.interpolation_type = 'SMOOTHSTEP'; sf.clamp = True
    sf.inputs['From Min'].default_value = sun_lo; sf.inputs['From Max'].default_value = sun_hi
    sf.inputs['To Min'].default_value = 0.0; sf.inputs['To Max'].default_value = 1.0
    t.links.new(dotn.outputs['Value'], sf.inputs['Value'])

    fac = t.nodes.new('ShaderNodeMath'); fac.operation = 'MULTIPLY'; fac.use_clamp = True
    t.links.new(rimf.outputs[0], fac.inputs[0]); t.links.new(sf.outputs['Result'], fac.inputs[1])

    col = t.nodes.new('ShaderNodeMixRGB'); col.blend_type = 'MIX'
    col.inputs['Color1'].default_value = (*c_inner, 1.0); col.inputs['Color2'].default_value = (*c_outer, 1.0)
    t.links.new(rimf.outputs[0], col.inputs['Factor'])

    em = t.nodes.new('ShaderNodeEmission')
    t.links.new(col.outputs['Color'], em.inputs['Color'])
    st = t.nodes.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.inputs[1].default_value = strength
    t.links.new(fac.outputs[0], st.inputs[0])
    t.links.new(st.outputs[0], em.inputs['Strength'])

    tr = t.nodes.new('ShaderNodeBsdfTransparent')
    mix = t.nodes.new('ShaderNodeMixShader')
    t.links.new(fac.outputs[0], mix.inputs['Factor'])
    t.links.new(tr.outputs['BSDF'], mix.inputs[1])
    t.links.new(em.outputs['Emission'], mix.inputs[2])
    out = t.nodes.new('ShaderNodeOutputMaterial')
    t.links.new(mix.outputs['Shader'], out.inputs['Surface'])
    return m


def make_earth():
    ensure_earth_equirect()
    day_path = os.path.join(ASSETS, "earth_day.jpg")
    lit_path = os.path.join(ASSETS, "earth_lights.jpg")
    if not os.path.exists(day_path):
        raise RuntimeError("missing %s  -> run:  python make_earth_grade.py" % day_path)
    img_day = bpy.data.images.load(day_path, check_existing=True)
    img_lit = bpy.data.images.load(lit_path, check_existing=True)
    for im in (img_day, img_lit):
        try:
            im.colorspace_settings.name = 'sRGB'
        except Exception:
            pass
    print("[earth] day:", tuple(img_day.size), " lights:", tuple(img_lit.size))

    bpy.ops.mesh.primitive_uv_sphere_add(radius=EARTH_R, segments=224, ring_count=128, location=(0, 0, 0), calc_uvs=True)
    earth = bpy.context.object
    earth.name = "Earth"
    smooth(earth)

    # ---------------- surface material: emissive day/night actor + glossy ocean specular ----------------
    m, t = new_mat("EarthMat")
    tc = t.nodes.new('ShaderNodeTexCoord')
    uv = tc.outputs['UV']
    iday = t.nodes.new('ShaderNodeTexImage'); iday.image = img_day; iday.interpolation = 'Cubic'; iday.extension = 'EXTEND'
    t.links.new(uv, iday.inputs['Vector'])
    ilit = t.nodes.new('ShaderNodeTexImage'); ilit.image = img_lit; ilit.interpolation = 'Linear'; ilit.extension = 'EXTEND'
    t.links.new(uv, ilit.inputs['Vector'])

    geo = t.nodes.new('ShaderNodeNewGeometry')
    dotn = t.nodes.new('ShaderNodeVectorMath'); dotn.operation = 'DOT_PRODUCT'
    t.links.new(geo.outputs['Normal'], dotn.inputs[0]); dotn.inputs[1].default_value = SUN_DIR
    # day factor: 0 on the night side, 1 on the lit side (soft terminator)
    dayf = t.nodes.new('ShaderNodeMapRange'); dayf.interpolation_type = 'SMOOTHSTEP'; dayf.clamp = True
    dayf.inputs['From Min'].default_value = DAY_DOT[0]; dayf.inputs['From Max'].default_value = DAY_DOT[1]
    dayf.inputs['To Min'].default_value = 0.0; dayf.inputs['To Max'].default_value = 1.0
    t.links.new(dotn.outputs['Value'], dayf.inputs['Value'])
    # night factor: 1 on the night side, 0 on the lit side
    nday = t.nodes.new('ShaderNodeMapRange'); nday.interpolation_type = 'SMOOTHSTEP'; nday.clamp = True
    nday.inputs['From Min'].default_value = NIGHT_DOT[0]; nday.inputs['From Max'].default_value = NIGHT_DOT[1]
    nday.inputs['To Min'].default_value = 0.0; nday.inputs['To Max'].default_value = 1.0
    t.links.new(dotn.outputs['Value'], nday.inputs['Value'])
    nightf = t.nodes.new('ShaderNodeMath'); nightf.operation = 'SUBTRACT'; nightf.inputs[0].default_value = 1.0; nightf.use_clamp = True
    t.links.new(nday.outputs['Result'], nightf.inputs[1])

    sd = t.nodes.new('ShaderNodeMath'); sd.operation = 'MULTIPLY'; sd.inputs[1].default_value = DAY_GAIN
    t.links.new(dayf.outputs['Result'], sd.inputs[0])
    cd = t.nodes.new('ShaderNodeCombineXYZ')
    for k in ('X', 'Y', 'Z'):
        t.links.new(sd.outputs[0], cd.inputs[k])
    e1 = t.nodes.new('ShaderNodeMixRGB'); e1.blend_type = 'MULTIPLY'; e1.inputs['Factor'].default_value = 1.0
    t.links.new(iday.outputs['Color'], e1.inputs['Color1']); t.links.new(cd.outputs['Vector'], e1.inputs['Color2'])

    sn = t.nodes.new('ShaderNodeMath'); sn.operation = 'MULTIPLY'; sn.inputs[1].default_value = LIGHTS_GAIN
    t.links.new(nightf.outputs[0], sn.inputs[0])
    sn_out = sn.outputs[0]
    if SCREEN_CALM:
        # thin the city lights around a frame-anchored zone: calm = 1 - depth * exp(-1.5 * ((dx/rx)^2 + (dy/ry)^2))
        c = SCREEN_CALM
        def mth(op, a=None, b=None):
            n = t.nodes.new('ShaderNodeMath'); n.operation = op
            if a is not None: n.inputs[0].default_value = a
            if b is not None: n.inputs[1].default_value = b
            return n
        tcw = t.nodes.new('ShaderNodeTexCoord')
        sepw = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(tcw.outputs['Window'], sepw.inputs['Vector'])
        dxa = mth('SUBTRACT', b=c['cx'] / 1920.0); t.links.new(sepw.outputs['X'], dxa.inputs[0])
        dxb = mth('DIVIDE', b=c['rx'] / 1920.0); t.links.new(dxa.outputs[0], dxb.inputs[0])
        dx2 = mth('POWER', b=2.0); t.links.new(dxb.outputs[0], dx2.inputs[0])
        dya = mth('SUBTRACT', b=1.0 - c['cy'] / 1080.0); t.links.new(sepw.outputs['Y'], dya.inputs[0])
        dyb = mth('DIVIDE', b=c['ry'] / 1080.0); t.links.new(dya.outputs[0], dyb.inputs[0])
        dy2 = mth('POWER', b=2.0); t.links.new(dyb.outputs[0], dy2.inputs[0])
        s2 = mth('ADD'); t.links.new(dx2.outputs[0], s2.inputs[0]); t.links.new(dy2.outputs[0], s2.inputs[1])
        s3 = mth('MULTIPLY', b=-1.5); t.links.new(s2.outputs[0], s3.inputs[0])
        ex = mth('POWER'); ex.inputs[0].default_value = 2.718281828; t.links.new(s3.outputs[0], ex.inputs[1])
        dg = mth('MULTIPLY', b=c['depth']); t.links.new(ex.outputs[0], dg.inputs[0])
        calm = mth('SUBTRACT'); calm.inputs[0].default_value = 1.0; calm.use_clamp = True
        t.links.new(dg.outputs[0], calm.inputs[1])
        sn2 = mth('MULTIPLY'); t.links.new(sn.outputs[0], sn2.inputs[0]); t.links.new(calm.outputs[0], sn2.inputs[1])
        sn_out = sn2.outputs[0]
    cn = t.nodes.new('ShaderNodeCombineXYZ')
    for k in ('X', 'Y', 'Z'):
        t.links.new(sn_out, cn.inputs[k])
    e2 = t.nodes.new('ShaderNodeMixRGB'); e2.blend_type = 'MULTIPLY'; e2.inputs['Factor'].default_value = 1.0
    t.links.new(ilit.outputs['Color'], e2.inputs['Color1']); t.links.new(cn.outputs['Vector'], e2.inputs['Color2'])

    eall = t.nodes.new('ShaderNodeMixRGB'); eall.blend_type = 'ADD'; eall.inputs['Factor'].default_value = 1.0
    t.links.new(e1.outputs['Color'], eall.inputs['Color1']); t.links.new(e2.outputs['Color'], eall.inputs['Color2'])

    # weak diffuse base for physical sun shading + ocean specular
    base = t.nodes.new('ShaderNodeMixRGB'); base.blend_type = 'MULTIPLY'; base.inputs['Factor'].default_value = 1.0
    base.inputs['Color2'].default_value = (0.22, 0.22, 0.22, 1.0)
    t.links.new(iday.outputs['Color'], base.inputs['Color1'])
    bw = t.nodes.new('ShaderNodeRGBToBW'); t.links.new(iday.outputs['Color'], bw.inputs['Color'])
    rm = t.nodes.new('ShaderNodeMapRange'); rm.clamp = True
    rm.inputs['From Min'].default_value = 0.04; rm.inputs['From Max'].default_value = 0.45
    rm.inputs['To Min'].default_value = 0.34; rm.inputs['To Max'].default_value = 0.78
    t.links.new(bw.outputs['Val'], rm.inputs['Value'])

    b = t.nodes.new('ShaderNodeBsdfPrincipled')
    t.links.new(base.outputs['Color'], b.inputs['Base Color'])
    t.links.new(rm.outputs['Result'], b.inputs['Roughness'])
    t.links.new(eall.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = 1.0
    b.inputs['Metallic'].default_value = 0.0
    b.inputs['IOR'].default_value = 1.45
    for nm in ('Specular IOR Level', 'Specular'):
        if nm in b.inputs:
            b.inputs[nm].default_value = 0.24
            break
    bsdf_out(t, b)
    earth.data.materials.append(m)

    # ---------------- atmosphere shells (configured by SHELLS) ----------------
    shells = []
    for (nm, k, stops, strength, c_inner, c_outer, sun_lo, sun_hi) in SHELLS:
        mat = make_atmo_mat(nm + "Mat", stops=stops, strength=strength, c_inner=c_inner, c_outer=c_outer,
                            sun_lo=sun_lo, sun_hi=sun_hi, blend=0.5)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=EARTH_R * k, segments=144, ring_count=88, location=(0, 0, 0))
        sh = bpy.context.object
        sh.name = nm
        smooth(sh)
        sh.data.materials.append(mat)
        sh.visible_shadow = False
        sh.visible_diffuse = False
        sh.visible_glossy = False
        parent_to(sh, earth)
        shells.append(sh)

    # ---------------- orientation: photo disk centre (+lon 0) towards the camera ----------------
    me = earth.data
    uvl = me.uv_layers.active.data
    loops = me.loops
    best = None
    for li, lp in enumerate(loops):
        uv_ = uvl[li].uv
        dd = (uv_.x - 0.5) ** 2 + (uv_.y - 0.5) ** 2
        if best is None or dd < best[0]:
            best = (dd, li)
    d0 = me.vertices[loops[best[1]].vertex_index].co.normalized()
    e1 = Vector((d0.x, d0.y, 0.0)).normalized()
    e2 = Vector((0, 0, 1)).cross(e1).normalized()
    B = Matrix(((e1.x, e2.x, 0), (e1.y, e2.y, 0), (e1.z, e2.z, 1)))
    d = (CAM_POS - EARTH_POS).normalized()
    fwd = (CAM_TGT - CAM_POS).normalized()
    n1 = Matrix.Rotation(EARTH_TILT, 3, fwd) @ Vector((0, 0, 1))
    north = (n1 - n1.dot(d) * d).normalized()
    tt = north.cross(d).normalized()
    Bw = Matrix(((d.x, tt.x, north.x), (d.y, tt.y, north.y), (d.z, tt.z, north.z)))
    R_base = Bw @ B.transposed()
    earth.location = EARTH_POS
    earth.rotation_euler = (R_base @ Matrix.Rotation(EARTH_SPIN0, 3, 'Z')).to_euler('XYZ')
    return earth, R_base


# ----------------------------------------------------------------------------------------------
#  SATELLITE
# ----------------------------------------------------------------------------------------------
def sat_materials():
    M = {}

    def mli(name, c_dark, c_bright, vscale=30.0, r_lo=0.15, r_hi=0.44, bump=0.85, bdist=0.035, nscale=5.5):
        m, t = new_mat(name)
        tc = t.nodes.new('ShaderNodeTexCoord')
        oc = tc.outputs['Object']
        n1 = t.nodes.new('ShaderNodeTexNoise')
        n1.inputs['Scale'].default_value = nscale; n1.inputs['Detail'].default_value = 5.0
        n1.inputs['Roughness'].default_value = 0.62; n1.inputs['Distortion'].default_value = 0.6
        t.links.new(oc, n1.inputs['Vector'])
        r1 = t.nodes.new('ShaderNodeValToRGB')
        r1.color_ramp.elements[0].position = 0.36; r1.color_ramp.elements[0].color = (*c_dark, 1)
        r1.color_ramp.elements[1].position = 0.68; r1.color_ramp.elements[1].color = (*c_bright, 1)
        t.links.new(n1.outputs['Factor'], r1.inputs['Factor'])
        # crinkles: voronoi cells + fine noise
        v1 = t.nodes.new('ShaderNodeTexVoronoi'); v1.feature = 'F1'
        v1.inputs['Scale'].default_value = vscale; v1.inputs['Randomness'].default_value = 1.0
        t.links.new(oc, v1.inputs['Vector'])
        n2 = t.nodes.new('ShaderNodeTexNoise')
        n2.inputs['Scale'].default_value = vscale * 2.3; n2.inputs['Detail'].default_value = 2.0
        t.links.new(oc, n2.inputs['Vector'])
        m1 = t.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; m1.inputs[1].default_value = 0.8
        t.links.new(v1.outputs['Distance'], m1.inputs[0])
        m2 = t.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = 0.35
        t.links.new(n2.outputs['Factor'], m2.inputs[0])
        hsum = t.nodes.new('ShaderNodeMath'); hsum.operation = 'ADD'
        t.links.new(m1.outputs[0], hsum.inputs[0]); t.links.new(m2.outputs[0], hsum.inputs[1])
        bmp = t.nodes.new('ShaderNodeBump')
        bmp.inputs['Strength'].default_value = bump
        bmp.inputs['Distance'].default_value = bdist
        t.links.new(hsum.outputs[0], bmp.inputs['Height'])
        rmap = t.nodes.new('ShaderNodeMapRange'); rmap.clamp = True
        rmap.inputs['From Min'].default_value = 0.30; rmap.inputs['From Max'].default_value = 0.70
        rmap.inputs['To Min'].default_value = r_lo; rmap.inputs['To Max'].default_value = r_hi
        t.links.new(n1.outputs['Factor'], rmap.inputs['Value'])
        b = t.nodes.new('ShaderNodeBsdfPrincipled')
        t.links.new(r1.outputs['Color'], b.inputs['Base Color'])
        t.links.new(rmap.outputs['Result'], b.inputs['Roughness'])
        t.links.new(bmp.outputs['Normal'], b.inputs['Normal'])
        b.inputs['Metallic'].default_value = 1.0
        bsdf_out(t, b)
        return m

    M['gold'] = mli("MLI_Gold", (0.50, 0.245, 0.035), (1.0, 0.70, 0.20), vscale=26.0)
    M['gold2'] = mli("MLI_GoldDeep", (0.36, 0.14, 0.02), (0.92, 0.52, 0.11), vscale=34.0, r_lo=0.18, r_hi=0.48)
    M['gold_b'] = mli("MLI_GoldBright", (0.72, 0.40, 0.07), (1.0, 0.80, 0.34), vscale=40.0, r_lo=0.12, r_hi=0.34)
    M['silver'] = simple_mat("Alu", (0.78, 0.80, 0.84), rough=0.24, metal=1.0)
    M['white'] = simple_mat("WhitePaint", (0.72, 0.74, 0.78), rough=0.34, metal=0.25)
    M['dark'] = simple_mat("DarkAnod", (0.035, 0.038, 0.048), rough=0.36, metal=0.9)
    M['black'] = simple_mat("Black", (0.008, 0.008, 0.010), rough=0.5, metal=0.2)
    M['frame'] = simple_mat("PanelFrame", (0.16, 0.18, 0.22), rough=0.32, metal=0.85)
    M['ceramic'] = simple_mat("DishCeramic", (0.82, 0.83, 0.86), rough=0.28, metal=0.45)
    M['tip'] = simple_mat("TipGold", (1.0, 0.66, 0.20), rough=0.2, metal=1.0)

    # solar cells: brick pattern = offset rows of dark-blue cells with silver bus lines
    m, t = new_mat("SolarCells")
    tc = t.nodes.new('ShaderNodeTexCoord')
    sepn = t.nodes.new('ShaderNodeSeparateXYZ')
    t.links.new(tc.outputs['Object'], sepn.inputs['Vector'])
    comb = t.nodes.new('ShaderNodeCombineXYZ')
    t.links.new(sepn.outputs['X'], comb.inputs['X'])
    t.links.new(sepn.outputs['Z'], comb.inputs['Y'])
    t.links.new(sepn.outputs['Y'], comb.inputs['Z'])
    br = t.nodes.new('ShaderNodeTexBrick')
    br.offset = 0.5
    br.inputs['Color1'].default_value = (0.020, 0.060, 0.230, 1)
    br.inputs['Color2'].default_value = (0.042, 0.110, 0.350, 1)
    br.inputs['Mortar'].default_value = (0.62, 0.66, 0.74, 1)
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Mortar Size'].default_value = 0.0032
    br.inputs['Mortar Smooth'].default_value = 0.15
    br.inputs['Bias'].default_value = 0.0
    br.inputs['Brick Width'].default_value = 0.063
    br.inputs['Row Height'].default_value = 0.063
    t.links.new(comb.outputs['Vector'], br.inputs['Vector'])
    # slight gloss variation per cell
    b = t.nodes.new('ShaderNodeBsdfPrincipled')
    t.links.new(br.outputs['Color'], b.inputs['Base Color'])
    rr = t.nodes.new('ShaderNodeMapRange'); rr.clamp = True
    rr.inputs['From Min'].default_value = 0.0; rr.inputs['From Max'].default_value = 1.0
    rr.inputs['To Min'].default_value = 0.07; rr.inputs['To Max'].default_value = 0.30
    t.links.new(br.outputs['Factor'], rr.inputs['Value'])
    t.links.new(rr.outputs['Result'], b.inputs['Roughness'])
    mm = t.nodes.new('ShaderNodeMapRange'); mm.clamp = True
    mm.inputs['To Min'].default_value = 0.40; mm.inputs['To Max'].default_value = 0.92
    t.links.new(br.outputs['Factor'], mm.inputs['Value'])
    t.links.new(mm.outputs['Result'], b.inputs['Metallic'])
    # bus-line grooves
    inv = t.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    t.links.new(br.outputs['Factor'], inv.inputs[1])
    bmp = t.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.35; bmp.inputs['Distance'].default_value = 0.0025
    t.links.new(inv.outputs[0], bmp.inputs['Height'])
    t.links.new(bmp.outputs['Normal'], b.inputs['Normal'])
    bsdf_out(t, b)
    M['cell'] = m

    # emissive nav-light
    m, t = new_mat("NavLight")
    em = t.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (1.0, 0.10, 0.04, 1)
    em.inputs['Strength'].default_value = 45.0
    out = t.nodes.new('ShaderNodeOutputMaterial')
    t.links.new(em.outputs['Emission'], out.inputs['Surface'])
    M['led'] = m
    m, t = new_mat("NavLightGreen")
    em = t.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (0.10, 1.0, 0.35, 1)
    em.inputs['Strength'].default_value = 30.0
    out = t.nodes.new('ShaderNodeOutputMaterial')
    t.links.new(em.outputs['Emission'], out.inputs['Surface'])
    M['ledg'] = m
    return M


def paraboloid(name, radius, focal, loc, quat, mat, parent=None, segs=48, rings=10, thick=0.007):
    verts, faces = [], []
    for i in range(rings + 1):
        r = radius * i / rings
        for j in range(segs):
            a = 2 * pi * j / segs
            verts.append((r * cos(a), r * sin(a), (r * r) / (4 * focal)))
    idx = lambda i, j: i * segs + (j % segs)
    for i in range(rings):
        for j in range(segs):
            faces.append((idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = bpy.data.objects.new(name, me)
    link(o)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    o.location = loc
    o.rotation_euler = quat.to_euler()
    md = o.modifiers.new("Solid", "SOLIDIFY")
    md.thickness = thick
    md.offset = -1.0
    if parent is not None:
        parent_to(o, parent)
    return o


def build_satellite():
    M = sat_materials()
    root = bpy.data.objects.new("SatRoot", None)
    root.empty_display_size = 0.5
    link(root)

    W, D, H = 0.60, 0.58, 0.90

    # ================= main bus =================
    cube("bus_core", (W, D, H), (0, 0, 0), M['gold2'], bev=0.012, parent=root)

    # gold MLI blankets wrapped over the bus faces
    cube("mli_front_up", (0.53, 0.012, 0.335), (0.0, -D / 2 - 0.004, 0.225), M['gold'], bev=0.006,
         rot=(radians(1.5), radians(2.0), 0), parent=root)
    cube("mli_front_lo", (0.53, 0.012, 0.30), (0.0, -D / 2 - 0.005, -0.245), M['gold_b'], bev=0.006,
         rot=(radians(-1.0), radians(-2.8), 0), parent=root)
    cube("mli_left_up", (0.012, 0.50, 0.335), (-W / 2 - 0.004, 0.0, 0.225), M['gold'], bev=0.006,
         rot=(radians(2.2), 0, 0), parent=root)
    cube("mli_left_lo", (0.012, 0.50, 0.30), (-W / 2 - 0.005, 0.0, -0.245), M['gold2'], bev=0.006,
         rot=(radians(-2.0), 0, 0), parent=root)
    cube("mli_right", (0.012, 0.50, 0.70), (W / 2 + 0.004, 0.0, 0.02), M['gold'], bev=0.006, parent=root)
    cube("mli_back", (0.52, 0.012, 0.72), (0.0, D / 2 + 0.004, 0.0), M['gold_b'], bev=0.006, parent=root)

    # silver equipment band across the middle of the front face
    cube("bay_strip", (0.63, 0.016, 0.10), (0, -D / 2 - 0.004, -0.035), M['dark'], bev=0.004, parent=root)
    cube("bay_box_a", (0.12, 0.040, 0.062), (-0.17, -D / 2 - 0.020, -0.035), M['silver'], bev=0.006, parent=root)
    cube("bay_box_b", (0.085, 0.034, 0.050), (0.00, -D / 2 - 0.017, -0.035), M['black'], bev=0.005, parent=root)
    cube("bay_box_c", (0.10, 0.036, 0.058), (0.15, -D / 2 - 0.018, -0.035), M['silver'], bev=0.006, parent=root)
    cyl("bay_conn_a", 0.020, 0.035, (0.262, -D / 2 - 0.020, -0.035), M['tip'], verts=18, rot=(radians(90), 0, 0), parent=root)
    cyl("bay_conn_b", 0.026, 0.032, (-0.272, -D / 2 - 0.018, -0.035), M['dark'], verts=18, rot=(radians(90), 0, 0), parent=root)

    # corner rails (aluminium)
    for sx in (-1, 1):
        cube("rail_f_%d" % sx, (0.024, 0.030, 0.88), (sx * (W / 2 + 0.006), -D / 2 - 0.010, 0.0), M['silver'], bev=0.005, parent=root)

    # top plate + earth deck plate
    cube("top_plate", (W + 0.06, D + 0.05, 0.05), (0, 0, 0.475), M['silver'], bev=0.008, parent=root)
    cube("earth_deck", (W + 0.07, D + 0.06, 0.05), (0, 0, -0.475), M['white'], bev=0.008, parent=root)

    # ================= earth-facing antenna array =================
    cyl("ant_plate", 0.335, 0.040, (0, 0, -0.520), M['white'], verts=64, bev=0.006, parent=root)
    cyl("ant_plate_ring", 0.300, 0.012, (0, 0, -0.545), M['dark'], verts=64, parent=root)

    # one helical element prototype, then linked duplicates
    proto = [
        cyl("_pe_base", 0.042, 0.028, (0, 0, 0.0), M['dark'], verts=18),
        torus("_pe_ring", 0.038, 0.0085, (0, 0, -0.016), M['gold_b'], mseg=20, nseg=8),
        cyl("_pe_body", 0.033, 0.072, (0, 0, -0.050), M['silver'], verts=18, bev=0.003),
        cyl("_pe_tip", 0.020, 0.026, (0, 0, -0.096), M['tip'], verts=16, r2=0.013),
    ]
    pos = [(0.0, 0.0)]
    for k in range(6):
        a = radians(30 + 60 * k)
        pos.append((0.132 * cos(a), 0.132 * sin(a)))
    for k in range(12):
        a = radians(15 * k)
        pos.append((0.262 * cos(a), 0.262 * sin(a)))
    for (x, y) in pos:
        for p in proto:
            dup(p, (x, y, -0.548), root)
    for p in proto:
        bpy.data.objects.remove(p, do_unlink=True)

    # ================= deployable dish on a boom (lower-left of bus) =================
    b1 = Vector((-0.30, -0.12, -0.34))
    b2 = Vector((-0.56, -0.32, -0.60))
    rod("dish_boom", b1, b2, 0.013, M['silver'])
    rod("dish_boom_b", Vector((-0.30, 0.10, -0.34)), Vector((-0.50, -0.22, -0.56)), 0.010, M['dark'])
    for o in (bpy.data.objects['dish_boom'], bpy.data.objects['dish_boom_b']):
        parent_to(o, root)
    dish_c = b2 + Vector((-0.02, -0.02, -0.045))
    dish_dir = Vector((-0.42, -0.50, -0.76)).normalized()
    dquat = dish_dir.to_track_quat('Z', 'Y')
    dmat = Matrix.Translation(dish_c) @ dquat.to_matrix().to_4x4()
    paraboloid("dish", 0.135, 0.080, dish_c, dquat, M['ceramic'], parent=root)
    # hub behind dish
    hub = cyl("dish_hub", 0.050, 0.055, (0, 0, 0), M['dark'], verts=24, parent=root)
    hub.matrix_basis = dmat @ Matrix.Translation((0, 0, -0.032))
    # feed horn + 3 struts to focus
    focus = dmat @ Vector((0, 0, 0.085))
    feed = cyl("dish_feed", 0.026, 0.050, (0, 0, 0), M['gold_b'], verts=18, r2=0.014, parent=root)
    feed.matrix_basis = dmat @ Matrix.Translation((0, 0, 0.070))
    for k in range(3):
        a = radians(90 + 120 * k)
        rimpt = dmat @ Vector((0.122 * cos(a), 0.122 * sin(a), (0.122 ** 2) / (4 * 0.080)))
        s = rod("dish_strut_%d" % k, rimpt, focus + dish_dir * (-0.025), 0.0055, M['silver'], verts=8)
        parent_to(s, root)

    # ================= whip antennas hanging from the deck corners =================
    for i, (p0, p1) in enumerate([((-0.315, -0.295, -0.50), (-0.345, -0.325, -0.93)),
                                  ((0.305, -0.300, -0.50), (0.335, -0.335, -0.84))]):
        r_ = rod("whip_%d" % i, p0, p1, 0.0075, M['dark'], verts=10)
        parent_to(r_, root)
        dd = (Vector(p1) - Vector(p0))
        tipc = Vector(p1) + dd.normalized() * 0.035
        t_ = cyl("whip_tip_%d" % i, 0.021, 0.090, tipc, M['gold_b'], verts=18, bev=0.004)
        t_.rotation_euler = dd.to_track_quat('Z', 'Y').to_euler()
        parent_to(t_, root)

    # ================= top-side hardware =================
    cyl("top_horn", 0.070, 0.10, (0.10, 0.03, 0.555), M['silver'], verts=28, r2=0.030, bev=0.004, parent=root)
    rod("top_mast", (0.10, 0.03, 0.60), (0.10, 0.03, 0.88), 0.0060, M['dark'], verts=10, parent=root)
    ico("top_led", 0.016, (0.10, 0.03, 0.885), M['led'], subdiv=2, parent=root)
    st1 = cyl("star_tracker", 0.036, 0.10, (-0.19, 0.06, 0.555), M['dark'], verts=22, r2=0.030, bev=0.004)
    st1.rotation_euler = (radians(28), radians(-18), 0)
    parent_to(st1, root)
    cyl("top_omni", 0.045, 0.030, (-0.20, -0.14, 0.515), M['white'], verts=24, bev=0.004, parent=root)
    cube("top_box", (0.16, 0.14, 0.035), (0.06, -0.16, 0.518), M['gold_b'], bev=0.006, parent=root)

    # ================= solar wings =================
    P_W, P_H, P_T, P_GAP = 0.30, 0.84, 0.020, 0.016
    PITCH = P_W + P_GAP
    X0 = 0.36
    for s in (1, -1):
        wing = bpy.data.objects.new("Wing_%s" % ('R' if s > 0 else 'L'), None)
        wing.empty_display_size = 0.2
        link(wing)
        parent_to(wing, root)
        # yoke
        cube("yoke_%d" % s, (0.075, 0.065, 0.15), (s * 0.345, 0, 0), M['dark'], bev=0.008, parent=wing)
        cyl("yoke_hub_%d" % s, 0.034, 0.075, (s * 0.40, 0, 0), M['silver'], verts=20, rot=(radians(90), 0, 0), parent=wing)
        rod("yoke_brace_t_%d" % s, (s * 0.295, 0, 0.27), (s * 0.44, 0, 0.075), 0.011, M['silver'], parent=wing)
        rod("yoke_brace_b_%d" % s, (s * 0.295, 0, -0.27), (s * 0.44, 0, -0.075), 0.011, M['silver'], parent=wing)
        for i in range(4):
            xc = s * (X0 + P_W / 2 + i * PITCH)
            cube("panel_fr_%d_%d" % (s, i), (P_W, P_T, P_H), (xc, 0, 0), M['frame'], bev=0.004, parent=wing)
            cube("panel_cf_%d_%d" % (s, i), (P_W - 0.016, 0.007, P_H - 0.020), (xc, -P_T / 2 - 0.0015, 0), M['cell'], parent=wing)
            cube("panel_cb_%d_%d" % (s, i), (P_W - 0.016, 0.007, P_H - 0.020), (xc, P_T / 2 + 0.0015, 0), M['cell'], parent=wing)
            # light aluminium edge caps at top/bottom of every panel
            for sz in (1, -1):
                cube("panel_cap_%d_%d_%d" % (s, i, sz), (P_W + 0.004, P_T + 0.012, 0.018),
                     (xc, 0, sz * (P_H / 2 + 0.004)), M['silver'], bev=0.003, parent=wing)
            if i < 3:
                gx = s * (X0 + i * PITCH + P_W + P_GAP / 2)
                cyl("hinge_%d_%d" % (s, i), 0.011, P_H - 0.06, (gx, 0, 0), M['dark'], verts=12, parent=wing)
                for sz in (1, -1):
                    cube("hinge_blk_%d_%d_%d" % (s, i, sz), (0.040, 0.050, 0.055),
                         (gx, 0, sz * (P_H / 2 - 0.075)), M['dark'], bev=0.006, parent=wing)
        # outer tip rail + nav light
        tx = s * (X0 + 3 * PITCH + P_W + 0.014)
        cube("tip_rail_%d" % s, (0.020, P_T + 0.022, P_H + 0.045), (tx, 0, 0), M['silver'], bev=0.005, parent=wing)
        ico("tip_led_%d" % s, 0.018, (tx, -P_T / 2 - 0.03, P_H / 2 - 0.03), M['ledg'] if s > 0 else M['led'], subdiv=2, parent=wing)
        # slight V dihedral
        wing.rotation_euler = (0, -s * radians(3.5), 0)

    return root


# ----------------------------------------------------------------------------------------------
#  LIGHTS
# ----------------------------------------------------------------------------------------------
def look_at(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat('-Z', 'Y').to_euler()


def area_light(name, loc, target, energy, color, size, shape='DISK'):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = energy
    ld.color = color
    ld.shape = shape
    ld.size = size
    o = bpy.data.objects.new(name, ld)
    link(o)
    o.location = loc
    look_at(o, target)
    return o


def make_lights():
    A = SAT_ANCHOR.copy()
    # warm-white sun: rakes the Earth from the right, rims the satellite
    ld = bpy.data.lights.new("SunKey", 'SUN')
    ld.energy = 5.2
    ld.color = (1.0, 0.93, 0.84)
    ld.angle = radians(1.4)
    sun = bpy.data.objects.new("SunKey", ld)
    link(sun)
    sun.rotation_euler = SUN_DIR.to_track_quat('Z', 'Y').to_euler()

    if LIGHTS_MODE == 'none':
        return sun
    # ice-blue rim from behind-right-top  (#6EE7FF)
    area_light("RimIce", A + Vector((5.2, 4.6, 3.8)), A, 2700.0, (0.36, 0.80, 1.0), 3.0)
    # warm key from camera-right / slightly front, makes the gold foil read as gold
    area_light("WarmKey", A + Vector((4.8, -6.0, 2.8)), A, 560.0, (1.0, 0.86, 0.68), 3.6)
    # soft ice fill from the left-front so the shadow side is not dead
    area_light("IceFill", A + Vector((-5.8, -5.4, 0.6)), A, 180.0, (0.40, 0.74, 1.0), 5.5)
    # earthshine: big dim blue bounce from the planet below
    area_light("EarthShine", A + Vector((-0.6, -1.6, -7.0)), A, 420.0, (0.10, 0.30, 0.95), 11.0)
    return sun


# ----------------------------------------------------------------------------------------------
#  CAMERA
# ----------------------------------------------------------------------------------------------
def make_camera():
    cd = bpy.data.cameras.new("HeroCam")
    cd.lens = CAM_LENS
    cd.sensor_width = 36.0
    cd.clip_start = 0.05
    cd.clip_end = 600.0
    cam = bpy.data.objects.new("HeroCam", cd)
    link(cam)
    cam.location = CAM_POS
    look_at(cam, CAM_TGT)
    bpy.context.scene.camera = cam
    return cam


# ----------------------------------------------------------------------------------------------
#  RENDER / COLOR / COMPOSITOR
# ----------------------------------------------------------------------------------------------
def setup_render():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        dev_ok = False
        for dev_type in ('OPTIX', 'CUDA'):
            try:
                prefs.compute_device_type = dev_type
                prefs.get_devices()
                gpus = [d for d in prefs.devices if d.type == dev_type]
                if gpus:
                    for d in prefs.devices:
                        d.use = (d.type == dev_type)
                    dev_ok = True
                    print("[render] GPU backend:", dev_type, [d.name for d in gpus])
                    break
            except Exception as e:
                print("[render] device type failed:", dev_type, e)
        sc.cycles.device = 'GPU' if dev_ok else 'CPU'
    except Exception as e:
        print("[render] prefs error:", e)
        sc.cycles.device = 'CPU'

    cy = sc.cycles
    cy.samples = SAMPLES
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.02
    cy.adaptive_min_samples = 8
    cy.use_denoising = True
    cy.denoiser = 'OPENIMAGEDENOISE'
    try:
        cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
        cy.denoising_prefilter = 'FAST'
    except Exception:
        pass
    cy.max_bounces = 6
    cy.diffuse_bounces = 3
    cy.glossy_bounces = 4
    cy.transmission_bounces = 4
    cy.volume_bounces = 0
    cy.transparent_max_bounces = 16
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.sample_clamp_indirect = 4.0
    cy.sample_clamp_direct = 0.0
    cy.blur_glossy = 1.0
    cy.use_light_tree = True

    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = RES_X, RES_Y, 100
    r.fps = FPS
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.image_settings.color_depth = '8'
    r.image_settings.compression = 20
    r.film_transparent = False
    r.use_motion_blur = False
    try:
        r.filter_width = 1.5
    except Exception:
        pass
    os.makedirs(os.path.join(HERE, "renders", "plates"), exist_ok=True)
    r.filepath = os.path.join(HERE, "renders", "plates", "plateA_")
    sc.frame_start = 1
    sc.frame_end = NFRAMES

    vs = sc.view_settings
    vs.view_transform = 'AgX'
    vs.look = 'AgX - Punchy'
    vs.exposure = 0.0
    vs.gamma = 1.0


def setup_compositor():
    sc = bpy.context.scene
    try:
        ng = bpy.data.node_groups.new("HeroComp", "CompositorNodeTree")
        ng.interface.new_socket(name="Image", in_out='OUTPUT', socket_type='NodeSocketColor')
        gout = ng.nodes.new("NodeGroupOutput")
        rl = ng.nodes.new("CompositorNodeRLayers")
        gl = ng.nodes.new("CompositorNodeGlare")
        gl.inputs['Type'].default_value = 'Bloom'
        gl.inputs['Quality'].default_value = 'High'
        gl.inputs['Threshold'].default_value = 1.15
        gl.inputs['Smoothness'].default_value = 0.35
        gl.inputs['Maximum'].default_value = 12.0
        gl.inputs['Strength'].default_value = 0.42
        gl.inputs['Saturation'].default_value = 1.0
        gl.inputs['Size'].default_value = 0.62
        ng.links.new(rl.outputs['Image'], gl.inputs['Image'])
        ng.links.new(gl.outputs['Image'], gout.inputs[0])
        sc.compositing_node_group = ng
        sc.render.use_compositing = True
        try:
            sc.render.compositor_device = 'GPU'
        except Exception:
            pass
        print("[comp] bloom attached")
    except Exception as e:
        import traceback
        traceback.print_exc()
        print("[comp] failed, skipping compositor:", e)


# ----------------------------------------------------------------------------------------------
#  ANIMATION  (90 frames, 24 fps)  -- frame 1 == hero still
# ----------------------------------------------------------------------------------------------
def animate(root, earth, R_base, cam, base_root_loc, base_root_rot, base_cam_loc, base_cam_tgt):
    keys = list(range(1, NFRAMES + 1, 3))
    if keys[-1] != NFRAMES:
        keys.append(NFRAMES)
    for f in keys:
        u = (f - 1) / float(NFRAMES - 1)
        e = u * u * (3 - 2 * u) * 0.35 + u * 0.65           # gentle ease
        # earth: slow spin about its polar axis
        spin = EARTH_SPIN0 + radians(2.6) * e
        earth.rotation_euler = (R_base @ Matrix.Rotation(spin, 3, 'Z')).to_euler('XYZ')
        earth.keyframe_insert('rotation_euler', frame=f)
        # satellite: slow orbital drift + gentle roll / yaw
        root.location = base_root_loc + Vector((0.10 * e, 0.05 * e, 0.07 * e - 0.03 * sin(pi * e)))
        root.rotation_euler = Euler((base_root_rot.x + radians(1.6) * e,
                                     base_root_rot.y + radians(-3.2) * e,
                                     base_root_rot.z + radians(4.5) * e), 'XYZ')
        root.keyframe_insert('location', frame=f)
        root.keyframe_insert('rotation_euler', frame=f)
        # camera: very slow push-in
        cam.location = base_cam_loc + (base_cam_tgt - base_cam_loc) * (0.045 * e + 0.008 * sin(pi * e))
        look_at(cam, base_cam_tgt + Vector((0.05 * e, 0, 0.02 * e)))
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_euler', frame=f)
    # linear-ish clean interpolation
    for o in (root, earth, cam):
        ad = o.animation_data
        if ad and ad.action:
            try:
                fcs = ad.action.fcurves
            except Exception:
                fcs = []
                try:
                    for layer in ad.action.layers:
                        for strip in layer.strips:
                            for cb in strip.channelbags:
                                fcs.extend(cb.fcurves)
                except Exception:
                    pass
            for fc in fcs:
                for kp in fc.keyframe_points:
                    kp.interpolation = 'BEZIER'
                    kp.handle_left_type = 'AUTO_CLAMPED'
                    kp.handle_right_type = 'AUTO_CLAMPED'


# ----------------------------------------------------------------------------------------------
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    setup_render()
    make_world()
    earth, R_base = make_earth()
    root = build_satellite()
    make_lights()
    cam = make_camera()
    setup_compositor()
    animate(root, earth, R_base, cam, SAT_POS.copy(), SAT_ROT.copy(), CAM_POS.copy(), CAM_TGT.copy())
    sc.frame_set(1)
    print("HERO_SCENE_OK  objects=%d  samples=%d  res=%dx%d  quick=%s" %
          (len(bpy.data.objects), SAMPLES, RES_X, RES_Y, QUICK))


if __name__ == '__main__':
    main()
