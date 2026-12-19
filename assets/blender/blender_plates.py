# -*- coding: utf-8 -*-
"""
blender_plates.py -- 《相对论 · 你的导航》V2 · Blender 3D plates (Cycles / OptiX, Blender 5.3)

  Plate A 轨道全景 (P0) : 1920x1080, 30 fps, 120 frames = 4.0 s, pure-black void, no text, no bloom/grain.
      camera: low & close on the horizon -> pulls back + tilts up in 1.5 s -> settles (Earth diameter ~3000 px,
              apex y~390, limb arc cut by both frame edges) -> slow drift -> eases back to the opening pose
              so frame 120 == frame 1 (seamless 4 s loop).
      sun   : rakes the planet from the right; night side sits lower-left (~30 % of frame) with golden city lights.
      sat   : enters from the right edge at plate t=0.55 s, slides up-left, parks around (580,300) wingspan ~490 px
              from t~2.4 s to 3.2 s, then sweeps back out through the right edge (t~3.9 s).

  USAGE
      still        :  blender -b -P blender_plates.py -f 84 -o "//renders/plates/_stillA_"
      animation    :  blender -b -P blender_plates.py -a -o "//renders/plates/plateA_"
      quick look   :  HERO_QUICK=1 blender -b -P blender_plates.py -f 84 -o "//_tmp/qa_"
      (HERO_QUICK=1 -> 960x540 / 12 spp;  PLATE_SPP env overrides samples)

  Requires (same folder): plate_lib.py, assets/earth_equirect.jpg, assets/earth_day.jpg, assets/earth_lights.jpg
      -> python make_earth_grade.py   (bakes earth_day / earth_lights from the Apollo-17 un-projection)
"""
import bpy, os, sys, math
from math import radians, sin, cos, pi
from mathutils import Vector, Matrix, Euler, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import plate_lib as L

QUICK = os.environ.get("HERO_QUICK", "0") == "1"
FPS = 30
NF = 120                 # 4.0 s
LOOP_T = NF / float(FPS)
PLATE = os.environ.get("PLATE", "A")

# ---------------------------------------------------------------- look-dev constants
L.SUN_DIR = Vector((0.936, 0.187, 0.309)).normalized()     # towards the sun: right / slightly behind / up
L.EARTH_R = 9.0
L.EARTH_POS = Vector((0.0, 13.5, -6.0))
L.EARTH_SPIN0 = radians(float(os.environ.get('SPIN0', '-50')))  # longitude spin to pick the continent in view
L.EARTH_TILT = radians(18.0)                              # roll of the polar axis in frame
L.CAM_LENS = 35.0
L.SAT_SCALE = 1.0
L.DAY_GAIN = 1.58
L.LIGHTS_GAIN = 5.2
L.QUICK = QUICK
L.RES_X, L.RES_Y = (960, 540) if QUICK else (1920, 1080)
L.SAMPLES = int(os.environ.get("PLATE_SPP", "12" if QUICK else "20"))

# ---------------------------------------------------------------- camera choreography (seconds -> pose)
AWAY = (L.CAM_POS - L.EARTH_POS).normalized()              # settle cam (origin) away from Earth centre
POSE_START = dict(loc=Vector((0.0, 5.9, 1.2)), tau=4.6, roll=-0.30)
POSE_SETTLE = dict(loc=Vector((0.0, 0.0, 0.0)), tau=9.0, roll=-1.20)
POSE_DRIFT = dict(loc=Vector((0.10, 0.0, 0.0)) + AWAY * 0.50, tau=9.45, roll=-1.60)
T_SETTLE = 1.5
T_DRIFT_END = 2.9


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def mix_pose(a, b, e):
    return dict(loc=a['loc'].lerp(b['loc'], e), tau=a['tau'] + (b['tau'] - a['tau']) * e,
                roll=a['roll'] + (b['roll'] - a['roll']) * e)


def cam_pose(t):
    t = t % LOOP_T
    if t <= T_SETTLE:
        u = t / T_SETTLE
        e = 0.82 * (1 - (1 - u) ** 3.0) + 0.18 * smooth(u)       # pull back fast, settle softly
        return mix_pose(POSE_START, POSE_SETTLE, e)
    if t <= T_DRIFT_END:
        e = smooth((t - T_SETTLE) / (T_DRIFT_END - T_SETTLE))
        return mix_pose(POSE_SETTLE, POSE_DRIFT, e)
    e = smooth((t - T_DRIFT_END) / (LOOP_T - T_DRIFT_END))
    return mix_pose(POSE_DRIFT, POSE_START, e)


def cam_target(pose):
    tau = radians(pose['tau'])
    return pose['loc'] + Vector((0.0, 10.0 * cos(tau), 10.0 * sin(tau)))


def cam_basis(loc, tgt, roll_deg):
    f = (Vector(tgt) - Vector(loc)).normalized()
    r = f.cross(Vector((0.0, 0.0, 1.0))).normalized()
    u = r.cross(f)
    if roll_deg:
        a = radians(roll_deg)
        r, u = r * cos(a) + u * sin(a), -r * sin(a) + u * cos(a)
    return f, r.normalized(), u.normalized()


def ray_through(loc, f, r, u, lens, px, py):
    dx = (px - 960.0) / 960.0 * (18.0 / lens)
    dy = (540.0 - py) / 540.0 * (10.125 / lens)
    return (f + r * dx + u * dy).normalized()


def project(P, loc, f, r, u, lens):
    v = Vector(P) - Vector(loc)
    z = v.dot(f)
    return (960.0 + 960.0 * (lens / 18.0) * v.dot(r) / z, 540.0 - 540.0 * (lens / 10.125) * v.dot(u) / z, z)


# ---------------------------------------------------------------- satellite path (plate-screen coords)
# (t seconds, centre px, centre py, on-screen wingspan px)
# ============================== PLATE C : night-side close-up (S11⑤) ==============================
# 102 frames @30 fps = 3.4 s, monotonic slow drift to the right + micro roll, no loop, no satellite, pure black void.
C_NF = 102
C_T = C_NF / float(FPS)
C_TX0, C_TX1 = -2.06, -2.74            # aim offset in metres (x): decreasing = content drifts right (~140 px over 3.4 s)
C_TAU = 8.0                            # elevation of the optical axis (deg)
C_ROLL0, C_ROLL1 = 1.1, -0.9           # micro roll (deg)


def c_pose(t):
    u = min(1.0, max(0.0, t / C_T))
    e = 0.5 * (u * u * (3 - 2 * u)) + 0.5 * u          # near-linear drift, soft start / soft landing
    return dict(loc=Vector((0.0, 0.0, 0.0)), tx=C_TX0 + (C_TX1 - C_TX0) * e, tau=C_TAU,
                roll=C_ROLL0 + (C_ROLL1 - C_ROLL0) * e)


def c_target(pose):
    tau = radians(pose['tau'])
    return pose['loc'] + Vector((pose['tx'], 10.0 * cos(tau), 10.0 * sin(tau)))


if PLATE == 'C':
    L.SUN_DIR = Vector((0.895, 0.290, 0.339)).normalized()   # sun ~84 deg off the view axis, upper right: night 2/3 + terminator clouds right
    L.EARTH_R = 9.0
    L.EARTH_POS = Vector((0.0, 10.5, -6.0))
    L.EARTH_SPIN0 = radians(float(os.environ.get('SPIN0', '0')))
    L.EARTH_TILT = radians(18.0)
    L.CAM_LENS = 35.0
    L.CAM_POS = Vector((0.0, 0.0, 0.0))
    L.CAM_TGT = Vector((C_TX0, 10.0 * cos(radians(C_TAU)), 10.0 * sin(radians(C_TAU))))
    L.DAY_DOT = (-0.11, 0.07)            # ramp tuned for the grazing sun of this view (visible dot range ~ -0.30 .. +0.12)
    L.NIGHT_DOT = (-0.22, 0.015)
    L.DAY_GAIN = 1.0
    L.LIGHTS_GAIN = 5.4
    L.SCREEN_CALM = dict(cx=960.0, cy=560.0, rx=430.0, ry=300.0, depth=0.88)   # calm zone for the gold/white dots + rose crack
    L.LIGHTS_MODE = 'none'
    L.SHELLS = [
        ("AtmoRim", 1.012, [(0.50, 0.0), (0.865, 1.0), (1.0, 0.06)], 2.6, (0.05, 0.32, 0.92), (0.55, 0.88, 1.0), -0.14, 0.06),
        ("AtmoLine", 1.030, [(0.712, 0.0), (0.768, 1.0), (0.830, 0.0)], 1.35, (0.42, 0.80, 1.0), (0.72, 0.95, 1.0), -0.40, -0.25),
        ("AtmoHalo", 1.050, [(0.690, 0.0), (0.810, 0.80), (0.930, 0.12), (1.0, 0.0)], 0.30, (0.06, 0.36, 1.0), (0.14, 0.50, 1.0), -0.05, 0.09),
    ]

SAT_KEYS = [
    (0.000, 2760.0, 20.0, 618.0),
    (0.520, 2090.0, 104.0, 592.0),
    (0.950, 1770.0, 142.0, 580.0),
    (1.400, 1430.0, 192.0, 566.0),
    (1.850, 1065.0, 245.0, 548.0),
    (2.350, 660.0, 292.0, 524.0),
    (2.800, 580.0, 304.0, 492.0),
    (3.200, 660.0, 290.0, 486.0),
    (3.560, 1160.0, 232.0, 494.0),
    (3.9667, 2700.0, 52.0, 604.0),
]
WING_HALF = 1.62 * L.SAT_SCALE          # local half wingspan (tip rail at ~1.63 m)


def hermite_keys(keys, t):
    n = len(keys)
    if t <= keys[0][0]:
        k0, k1 = keys[0], keys[1]
        u = (t - k0[0]) / (k1[0] - k0[0])
        return [k0[j] + (k1[j] - k0[j]) * u for j in (1, 2, 3)]
    if t >= keys[-1][0]:
        k0, k1 = keys[-2], keys[-1]
        u = (t - k0[0]) / (k1[0] - k0[0])
        return [k0[j] + (k1[j] - k0[j]) * u for j in (1, 2, 3)]
    i = 0
    while i < n - 2 and keys[i + 1][0] <= t:
        i += 1
    p0, p1, p2, p3 = keys[max(i - 1, 0)], keys[i], keys[i + 1], keys[min(i + 2, n - 1)]
    u = (t - p1[0]) / (p2[0] - p1[0])
    h = (p2[0] - p1[0])
    u2, u3 = u * u, u * u * u
    h00 = 2 * u3 - 3 * u2 + 1; h10 = u3 - 2 * u2 + u; h01 = -2 * u3 + 3 * u2; h11 = u3 - u2
    out = []
    for j in (1, 2, 3):
        m1 = (p2[j] - p0[j]) / (p2[0] - p0[0]) * h
        m2 = (p3[j] - p1[j]) / (p3[0] - p1[0]) * h
        out.append(h00 * p1[j] + h10 * m1 + h01 * p2[j] + h11 * m2)
    return out


# hero shot orientation expressed in camera coordinates (x right, y up, z towards viewer)
_WC_HERO = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
_R_HERO = Euler((radians(-16.0), radians(-24.0), radians(28.0)), 'XYZ').to_matrix()
M_CAM_SAT = _WC_HERO.transposed() @ _R_HERO


def sat_world(t):
    """returns (pos, rot_matrix) of the satellite root at plate time t"""
    pose = cam_pose(t)
    tgt = cam_target(pose)
    f, r, u = cam_basis(pose['loc'], tgt, pose['roll'])
    px, py, span = hermite_keys(SAT_KEYS, t)
    d = ray_through(pose['loc'], f, r, u, L.CAM_LENS, px, py)
    beta = radians(-6.0 + 12.0 * smooth((t - 0.35) / (3.2 - 0.35))) + radians(2.2) * sin(2 * pi * t / LOOP_T)
    R_cam = Matrix.Rotation(beta, 3, 'Z') @ M_CAM_SAT
    Wc = Matrix(((r.x, u.x, -f.x), (r.y, u.y, -f.y), (r.z, u.z, -f.z)))
    R_world = Wc @ R_cam
    z = 6496.0 / max(span, 1.0)                     # first guess for the distance
    for _ in range(6):
        pos = pose['loc'] + d * z
        a = project(pos + R_world @ Vector((WING_HALF, 0, 0)), pose['loc'], f, r, u, L.CAM_LENS)
        b = project(pos + R_world @ Vector((-WING_HALF, 0, 0)), pose['loc'], f, r, u, L.CAM_LENS)
        cur = math.hypot(a[0] - b[0], a[1] - b[1])
        z *= cur / max(span, 1.0)
    pos = pose['loc'] + d * z
    return pos, R_world


# ---------------------------------------------------------------- scene assembly
def setup_plate():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    L.setup_render()
    r = sc.render
    r.fps = FPS
    r.resolution_x, r.resolution_y, r.resolution_percentage = L.RES_X, L.RES_Y, 100
    sc.frame_start = 1
    sc.frame_end = NF
    r.filepath = os.path.join(HERE, "renders", "plates", "plateA_")
    # no compositor: plates stay clean (the 2.5D comp layer adds bloom / grain / vignette)
    L.make_world()
    earth, R_base = L.make_earth()
    root = L.build_satellite()
    L.SAT_ANCHOR = sat_world(2.80)[0]
    print("[plateA] light anchor:", tuple(round(v, 2) for v in L.SAT_ANCHOR))
    L.make_lights()
    cam = L.make_camera()
    return sc, cam, root, earth, R_base


def keyframe_all(sc, cam, root, earth, R_base):
    cam.rotation_mode = 'XYZ'
    for f in range(1, NF + 1):
        t = (f - 1) / float(FPS)
        pose = cam_pose(t)
        tgt = cam_target(pose)
        cam.location = pose['loc']
        q = (tgt - pose['loc']).to_track_quat('-Z', 'Y') @ Quaternion((0.0, 0.0, 1.0), radians(pose['roll']))
        cam.rotation_euler = q.to_euler('XYZ')
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_euler', frame=f)

        pos, R = sat_world(t)
        root.location = pos
        root.rotation_euler = R.to_euler('XYZ')
        root.keyframe_insert('location', frame=f)
        root.keyframe_insert('rotation_euler', frame=f)

        spin = L.EARTH_SPIN0 + radians(0.6) * 0.5 * (1 - cos(2 * pi * t / LOOP_T))
        earth.rotation_euler = (R_base @ Matrix.Rotation(spin, 3, 'Z')).to_euler('XYZ')
        earth.keyframe_insert('rotation_euler', frame=f)


def setup_plate_c():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    L.setup_render()
    r = sc.render
    r.fps = FPS
    r.resolution_x, r.resolution_y, r.resolution_percentage = L.RES_X, L.RES_Y, 100
    sc.frame_start = 1
    sc.frame_end = C_NF
    r.filepath = os.path.join(HERE, "renders", "plates", "plateC_")
    L.make_world()
    earth, R_base = L.make_earth()
    L.make_lights()
    cam = L.make_camera()
    return sc, cam, None, earth, R_base


def keyframe_c(sc, cam, earth, R_base):
    cam.rotation_mode = 'XYZ'
    for f in range(1, C_NF + 1):
        t = (f - 1) / float(FPS)
        pose = c_pose(t)
        tgt = c_target(pose)
        cam.location = pose['loc']
        q = (tgt - pose['loc']).to_track_quat('-Z', 'Y') @ Quaternion((0.0, 0.0, 1.0), radians(pose['roll']))
        cam.rotation_euler = q.to_euler('XYZ')
        cam.keyframe_insert('location', frame=f)
        cam.keyframe_insert('rotation_euler', frame=f)
        spin = L.EARTH_SPIN0 + radians(0.35) * (t / C_T)          # slow 0.35 deg spin for life (no loop needed)
        earth.rotation_euler = (R_base @ Matrix.Rotation(spin, 3, 'Z')).to_euler('XYZ')
        earth.keyframe_insert('rotation_euler', frame=f)


def main():
    if PLATE == 'C':
        sc, cam, root, earth, R_base = setup_plate_c()
        keyframe_c(sc, cam, earth, R_base)
        sc.frame_set(1)
        print("PLATE_C_SCENE_OK objects=%d samples=%d res=%dx%d frames=%d fps=%d quick=%s" % (
            len(bpy.data.objects), L.SAMPLES, L.RES_X, L.RES_Y, C_NF, FPS, QUICK))
        return
    sc, cam, root, earth, R_base = setup_plate()
    keyframe_all(sc, cam, root, earth, R_base)
    sc.frame_set(1)
    print("PLATE_A_SCENE_OK objects=%d samples=%d res=%dx%d frames=%d fps=%d loop=%.3fs quick=%s" % (
        len(bpy.data.objects), L.SAMPLES, L.RES_X, L.RES_Y, NF, FPS, LOOP_T, QUICK))


main()
