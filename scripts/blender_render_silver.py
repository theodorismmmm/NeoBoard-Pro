import bmesh
import bpy
import json
import math
import os
import sys
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
D = json.load(open(os.path.join(ROOT, "cad", "common", "layout60.json")))
KB, SB, U = D["keyboard"], D["sidebar"], D["unit"]
TILT = math.radians(KB["tilt_deg"])
LEG = os.path.join(ROOT, "cad", "legends")
SCR = os.path.join(ROOT, "cad", "screens")


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = {"view": "assembly-attached", "samples": 96, "out": "", "pct": 100, "check": ""}
    i = 0
    while i < len(argv):
        k = argv[i].lstrip("-")
        a[k] = argv[i + 1]
        i += 2
    a["samples"] = int(a["samples"])
    a["pct"] = int(a["pct"])
    return a


ARGS = parse_args()
VIEW = ARGS["view"]
STATE = {"assembly-attached": "attached", "assembly-detached": "detached", "assembly-exploded": "exploded",
         "assembly-top": "attached", "connector-closeup": "connector", "knob-closeup": "attached",
         "screens-closeup": "attached", "legends-closeup": "attached"}.get(VIEW, "attached")

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
for m in list(bpy.data.meshes):
    bpy.data.meshes.remove(m)
scene = bpy.context.scene
col = scene.collection


def new_obj(name, mesh, parent=None, mats=None):
    o = bpy.data.objects.new(name, mesh)
    col.objects.link(o)
    if parent:
        o.parent = parent
    for m in mats or []:
        o.data.materials.append(m)
    return o


def empty(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    e = bpy.data.objects.new(name, None)
    col.objects.link(e)
    e.parent = parent
    e.location = loc
    e.rotation_euler = rot
    e.scale = (scale, scale, scale)
    return e


def smooth(o, angle=35):
    me = o.data
    for p in me.polygons:
        p.use_smooth = True
    try:
        me.set_sharp_from_angle(angle=math.radians(angle))
    except Exception:
        pass


def node_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    return m, nt, bsdf


def mat_alu(name, color=(0.74, 0.75, 0.77), rough=0.36, grain=0.035):
    m, nt, b = node_mat(name)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = rough
    if grain > 0:
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 9000.0
        n.inputs["Detail"].default_value = 2.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = grain
        bump.inputs["Distance"].default_value = 0.00005
        nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
        r = nt.nodes.new("ShaderNodeMapRange")
        r.inputs["To Min"].default_value = rough - 0.04
        r.inputs["To Max"].default_value = rough + 0.04
        nt.links.new(n.outputs["Fac"], r.inputs["Value"])
        nt.links.new(r.outputs["Result"], b.inputs["Roughness"])
    return m


def mat_simple(name, color, rough=0.5, metal=0.0, spec=0.5, coat=0.0, transm=0.0, emit=None, emit_s=0.0):
    m, nt, b = node_mat(name)
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Transmission Weight"].default_value = transm
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_s
    return m


def mat_screen(name, img_path, strength):
    m, nt, b = node_mat(name)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(img_path)
    tex.interpolation = "Cubic"
    b.inputs["Base Color"].default_value = (0.0, 0.0, 0.0, 1)
    b.inputs["Roughness"].default_value = 0.06
    b.inputs["Coat Weight"].default_value = 0.2
    b.inputs["Coat Roughness"].default_value = 0.05
    b.inputs["Specular IOR Level"].default_value = 0.15
    nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = strength
    return m


def mat_keycap(name, base, legend_col, img_path):
    m, nt, b = node_mat(name)
    b.inputs["Roughness"].default_value = 0.52
    b.inputs["Specular IOR Level"].default_value = 0.45
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*base, 1)
    mix.inputs[7].default_value = (*legend_col, 1)
    if img_path and os.path.exists(img_path):
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(img_path)
        tex.image.colorspace_settings.name = "Non-Color"
        tex.interpolation = "Cubic"
        tex.extension = "CLIP"
        nt.links.new(tex.outputs["Color"], mix.inputs[0])
    else:
        mix.inputs[0].default_value = 0.0
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 4000.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.04
    bump.inputs["Distance"].default_value = 0.00003
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


M_ALU = mat_alu("alu_beadblast", color=(0.6, 0.61, 0.63), rough=0.42)
M_CHAMFER = mat_alu("alu_diamond_cut", color=(0.86, 0.87, 0.88), rough=0.1, grain=0.0)
M_KNOB = mat_alu("alu_knob", color=(0.62, 0.63, 0.65), rough=0.38, grain=0.03)
M_PLATE = mat_simple("plate_black_anod", (0.06, 0.06, 0.065), rough=0.4, metal=0.8)
M_SWITCH = mat_simple("ink_black_housing", (0.02, 0.02, 0.024), rough=0.18, spec=0.6, transm=0.25)
M_GLASS_BEZEL = mat_simple("screen_bezel", (0.004, 0.004, 0.005), rough=0.05, spec=0.6, coat=1.0)
M_MAGNET = mat_simple("n52_nickel", (0.9, 0.9, 0.92), rough=0.05, metal=1.0)
M_STEEL = mat_simple("steel_pin", (0.62, 0.63, 0.66), rough=0.18, metal=1.0)
M_GOLD = mat_simple("gold", (1.0, 0.72, 0.36), rough=0.15, metal=1.0)
M_INSERT = mat_simple("black_insert", (0.012, 0.012, 0.014), rough=0.6)
M_PCB = mat_simple("pcb_green_black", (0.012, 0.045, 0.025), rough=0.35, spec=0.6)
M_BATT = mat_simple("battery_pouch", (0.55, 0.56, 0.58), rough=0.35, metal=0.9)
M_LED = mat_simple("led_green", (0.1, 0.9, 0.3), rough=0.2, emit=(0.15, 1.0, 0.35), emit_s=8.0)
M_LOGO = mat_simple("logo_etch", (0.28, 0.29, 0.3), rough=0.55, metal=1.0)
M_HOLE = mat_simple("hole_dark", (0.01, 0.01, 0.01), rough=0.8)

ALPHA_COL = (0.032, 0.033, 0.037)
MOD_COL = (0.5, 0.505, 0.51)
WHITE = (0.85, 0.85, 0.85)
DARK = (0.008, 0.008, 0.01)


def rr_ring(cx, cy, w, h, r, nc=6, nx=16, ny=8):
    hw, hh = w / 2, h / 2
    r = min(r, hw - 1e-3, hh - 1e-3)
    pts = []

    def arc(ox, oy, a0):
        for i in range(nc + 1):
            a = math.radians(a0 + 90 * i / nc)
            pts.append((ox + r * math.cos(a), oy + r * math.sin(a)))

    def edge(p0, p1, n):
        for i in range(1, n):
            t = i / n
            pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t))

    arc(cx + hw - r, cy - hh + r, -90)
    edge((cx + hw, cy - hh + r), (cx + hw, cy + hh - r), ny)
    arc(cx + hw - r, cy + hh - r, 0)
    edge((cx + hw - r, cy + hh), (cx - hw + r, cy + hh), nx)
    arc(cx - hw + r, cy + hh - r, 90)
    edge((cx - hw, cy + hh - r), (cx - hw, cy - hh + r), ny)
    arc(cx - hw + r, cy - hh + r, 180)
    edge((cx - hw + r, cy - hh), (cx + hw - r, cy - hh), nx)
    return pts


def loft(name, rings, cap_first=True, cap_last=True, mat_idx=None):
    bm = bmesh.new()
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for i in range(len(vr) - 1):
        for j in range(n):
            f = bm.faces.new((vr[i][j], vr[i][(j + 1) % n], vr[i + 1][(j + 1) % n], vr[i + 1][j]))
            if mat_idx:
                f.material_index = mat_idx[i]
    if cap_first:
        bm.faces.new(list(reversed(vr[0])))
    if cap_last:
        bm.faces.new(vr[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def T(x, y, z, h_front):
    return (x, y * math.cos(TILT) - z * math.sin(TILT), h_front + y * math.sin(TILT) + z * math.cos(TILT))


def tub_mesh(name, W, Dp, h_front, r, ch, well, well_r, floor_z):
    nx, ny = 40, 16
    outer = lambda inset: rr_ring(W / 2, Dp / 2, W - 2 * inset, Dp - 2 * inset, r - inset, nx=nx, ny=ny)
    wx, wy, ww, wh = well
    wellr = lambda grow: rr_ring(wx + ww / 2, wy + wh / 2, ww + 2 * grow, wh + 2 * grow, well_r + grow, nx=nx, ny=ny)
    rings = []
    rings.append([(x, y * math.cos(TILT), 0.0) for x, y in outer(0.6)])
    rings.append([(x, y * math.cos(TILT), 0.6) for x, y in outer(0.0)])
    rings.append([T(x, y, -ch, h_front) for x, y in outer(0.0)])
    rings.append([T(x, y, 0.0, h_front) for x, y in outer(ch)])
    rings.append([T(x, y, 0.0, h_front) for x, y in wellr(0.45)])
    rings.append([T(x, y, -0.45, h_front) for x, y in wellr(0.0)])
    rings.append([T(x, y, floor_z, h_front) for x, y in wellr(0.0)])
    mats = [0, 0, 1, 0, 1, 0]
    me = loft(name, rings, mat_idx=mats)
    return me


def rbox(name, cx, cy, w, d, z0, z1, r, n=6):
    rings = [[(x, y, z0) for x, y in rr_ring(cx, cy, w, d, r, nc=n, nx=2, ny=2)],
             [(x, y, z1) for x, y in rr_ring(cx, cy, w, d, r, nc=n, nx=2, ny=2)]]
    return loft(name, rings)


def cyl(name, r, z0, z1, n=48):
    ring = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return loft(name, [[(x, y, z0) for x, y in ring], [(x, y, z1) for x, y in ring]])


def keycap_mesh(name, k):
    bw, bd, tw, td = k["base_w"], k["base_d"], k["top_w"], k["top_d"]
    h, tilt = k["h"], math.radians(k["tilt"])
    sy = D["cap"]["top_shift_y"]
    dish = D["cap"]["dish"] * (0.6 if k["w_u"] > 3 else 1.0)
    nx = max(8, int(8 * k["w_u"]))
    ny = 8

    def ztop(x, y):
        u = max(-1.0, min(1.0, 2 * x / tw))
        return h + math.tan(tilt) * (y - sy) - dish * (1 - u * u)

    base = rr_ring(0, 0, bw, bd, D["cap"]["base_r"], nx=nx, ny=ny)
    top = rr_ring(0, sy, tw + 0.5, td + 0.5, D["cap"]["top_r"] + 0.25, nx=nx, ny=ny)
    rings = []
    for t in [0.0, 0.12, 0.28, 0.45, 0.62, 0.78, 0.9, 1.0]:
        s = 1 - (1 - t) ** 1.12
        ring = []
        for (bx, by), (tx, ty) in zip(base, top):
            x = bx + (tx - bx) * s
            y = by + (ty - by) * s
            z = t * (ztop(tx, ty) - 0.55)
            ring.append((x, y, z))
        rings.append(ring)
    for inset, dz in [(0.18, -0.2), (0.4, -0.04), (0.6, 0.0)]:
        ring = rr_ring(0, sy, tw + 0.5 - 2 * inset, td + 0.5 - 2 * inset, D["cap"]["top_r"] + 0.25 - inset, nx=nx, ny=ny)
        rings.append([(x, y, ztop(x, y) + dz) for x, y in ring])
    last = rings[-1]
    for s in [0.82, 0.62, 0.42, 0.22]:
        rings.append([(x * s, sy + (y - sy) * s, ztop(x * s, sy + (y - sy) * s)) for x, y, _ in last])
    bm = bmesh.new()
    vr = [[bm.verts.new(p) for p in ring] for ring in rings]
    n = len(rings[0])
    for i in range(len(vr) - 1):
        for j in range(n):
            bm.faces.new((vr[i][j], vr[i][(j + 1) % n], vr[i + 1][(j + 1) % n], vr[i + 1][j]))
    c = bm.verts.new((0, sy, ztop(0, sy)))
    for j in range(n):
        bm.faces.new((vr[-1][j], vr[-1][(j + 1) % n], c))
    bm.faces.new(list(reversed(vr[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uvl = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for l in f.loops:
            x, y, z = l.vert.co
            if z > h - 1.5:
                u = (x + tw / 2) / tw
                v = (y - sy + td / 2) / td
            else:
                u, v = -0.5, -0.5
            l[uvl].uv = (u, v)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def switch_mesh():
    r0 = rr_ring(0, 0, 15.4, 15.4, 1.2, nc=3, nx=2, ny=2)
    r1 = rr_ring(0, 0, 11.4, 11.0, 1.6, nc=3, nx=2, ny=2)
    rings = [[(x, y, 0) for x, y in r0], [(x, y, 1.4) for x, y in r0], [(x, y, 5.2) for x, y in r1]]
    return loft("switch_top", rings)


def revolve(name, profile, n=96, knurl=None):
    bm = bmesh.new()
    rings = []
    for (r, z) in profile:
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n
            rr = r
            if knurl and knurl[0] <= z <= knurl[1] and r > 1:
                rr = r - (0.45 if (i // 3) % 2 else 0.0)
            ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for j in range(n):
            bm.faces.new((rings[i][j], rings[i][(j + 1) % n], rings[i + 1][(j + 1) % n], rings[i + 1][j]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def boolean(target, cutters, name):
    cc = bpy.data.collections.new(name)
    scene.collection.children.link(cc)
    for c in cutters:
        for coll in c.users_collection:
            coll.objects.unlink(c)
        cc.objects.link(c)
        c.hide_render = True
        c.hide_viewport = True
    md = target.modifiers.new(name, "BOOLEAN")
    md.operation = "DIFFERENCE"
    md.operand_type = "COLLECTION"
    md.collection = cc
    md.solver = "EXACT"
    return md


def flat_text_plane(name, cx, cy, w, h, z, parent, mat):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new((cx + dx * w / 2, cy + dy * h / 2, z)) for dx, dy in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
    f = bm.faces.new(vs)
    uvl = bm.loops.layers.uv.new("UVMap")
    for l, uv in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        l[uvl].uv = uv
    bm.to_mesh(me)
    bm.free()
    return new_obj(name, me, parent, [mat])


def logo_mat():
    m, nt, b = node_mat("logo_etch_mask")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(SCR, "logo_mask.png"))
    tex.image.colorspace_settings.name = "Non-Color"
    b.inputs["Base Color"].default_value = (0.36, 0.37, 0.38, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.6
    m.blend_method = "BLEND"
    nt.links.new(tex.outputs["Color"], b.inputs["Alpha"])
    return m


EXPL = STATE == "exploded"

root = empty("root", scale=0.001)
kb_root = empty("kb_root", root)
kb_tilt = empty("kb_tilt", kb_root, loc=(0, 0, KB["h_front"]), rot=(TILT, 0, 0))

case = new_obj("kb_case", tub_mesh("kb_case", KB["width"], KB["depth"], KB["h_front"], KB["corner_r"], KB["chamfer"], KB["well"], KB["well_r"], KB["floor_z"]), kb_root, [M_ALU, M_CHAMFER])
smooth(case, 30)

ms = D["mini_screen"]
cut_list = []
c = new_obj("cut_mini", rbox("cut_mini", ms["cx"], ms["cy"], ms["recess_w"], ms["recess_d"], -ms["depth"], 3, 1.2), kb_tilt)
cut_list.append(c)
kn = D["knob"]
c = new_obj("cut_knob", cyl("cut_knob", 4.0, -6, 3), kb_tilt)
c.location = (kn["cx"], kn["cy"], 0)
cut_list.append(c)
J = D["join"]
for y in J["magnet_ys"]:
    c = new_obj("cut_mag", cyl("cut_mag", J["magnet_d"] / 2 + 0.1, -J["magnet_h"] - 0.3, 2), kb_root)
    c.rotation_euler = (0, math.radians(90), 0)
    c.location = (KB["width"], y * math.cos(TILT), J["magnet_z"])
    cut_list.append(c)
ps = J["pogo_slot"]
c = new_obj("cut_pogo", rbox("cut_pogo", 0, 0, ps[0], ps[1], -ps[2], 3, 1.5), kb_root)
c.rotation_euler = (math.radians(90), 0, math.radians(90))
c.location = (KB["width"], J["pogo_y"], J["pogo_z"])
cut_list.append(c)
boolean(case, cut_list, "kb_cuts")

glass = new_obj("mini_glass", rbox("mini_glass", ms["cx"], ms["cy"], ms["glass_w"], ms["glass_d"], -ms["depth"] - 1.0, -0.22, 1.0), kb_tilt, [M_GLASS_BEZEL])
mini_on = flat_text_plane("mini_active", ms["cx"] + 0.6, ms["cy"], ms["active_w"], ms["active_d"], -0.215, kb_tilt, mat_screen("mini_ui", os.path.join(SCR, "mini_screen.png"), 2.2))
lg = D["logo"]
img = bpy.data.images.load(os.path.join(SCR, "logo_mask.png"))
lw = lg["size"] * img.size[0] / img.size[1] * 0.92
flat_text_plane("logo", lg["x"] + lw / 2, lg["cy"], lw, lg["size"] * 1.05, 0.01, kb_tilt, logo_mat())

knob_profile = [(0.0, 0.0), (7.9, 0.0), (8.5, 0.6), (8.5, 1.0), (8.5, 1.4), (8.5, kn["h"] - 1.8), (8.5, kn["h"] - 1.4), (8.5, kn["h"] - 1.0), (8.0, kn["h"] - 0.2), (7.4, kn["h"]), (3.0, kn["h"] - 0.25), (0.0, kn["h"] - 0.3)]
knob = new_obj("knob", revolve("knob", knob_profile, n=240, knurl=(1.3, kn["h"] - 1.7)), kb_tilt, [M_KNOB])
knob.location = (kn["cx"], kn["cy"], kn["lift"] + (175 if EXPL else 0))
smooth(knob, 25)
dot = new_obj("knob_dot", cyl("knob_dot", 0.6, 0, 0.05, n=24), knob, [mat_simple("dot", (0.9, 0.9, 0.92), rough=0.3)])
dot.location = (0, 5.2, kn["h"] - 0.18)
shaft = new_obj("knob_shaft", cyl("knob_shaft", 3.0, -6, 0.6), kb_tilt, [M_STEEL])
shaft.location = (kn["cx"], kn["cy"], (150 if EXPL else 0))
if EXPL:
    glass.location = (0, 0, 165)
    mini_on.location = (0, 0, 165)

plate_z = KB["plate_z"]
ex_plate = 58 if EXPL else 0
ex_sw = 98 if EXPL else 0
ex_cap = 148 if EXPL else 0
pl = new_obj("plate", rbox("plate", KB["well"][0] + KB["well"][2] / 2, KB["well"][1] + KB["well"][3] / 2, KB["well"][2] - 0.6, KB["well"][3] - 0.6, plate_z - KB["plate_t"], plate_z, 1.0), kb_tilt, [M_PLATE])
pl.location = (0, 0, ex_plate)
hole_cuts = []
for k in D["keys"]:
    hc = new_obj("hole", rbox("hole", k["cx"], k["cy"], 14.0, 14.0, plate_z - 3, plate_z + 1, 0.3, n=2), kb_tilt)
    hc.location = (0, 0, ex_plate)
    hole_cuts.append(hc)
boolean(pl, hole_cuts, "plate_holes")
pcb = new_obj("pcb", rbox("pcb", KB["well"][0] + KB["well"][2] / 2, KB["well"][1] + KB["well"][3] / 2, KB["well"][2] - 1.0, KB["well"][3] - 1.0, plate_z - 5.4, plate_z - 3.8, 1.0), kb_tilt, [M_PCB])
pcb.location = (0, 0, 24 if EXPL else 0)
if EXPL:
    bat = new_obj("battery", rbox("battery", 150, 55, 90, 50, KB["floor_z"] + 0.3, KB["floor_z"] + 5.5, 3), kb_tilt, [M_BATT])
    bat.location = (0, 0, 0)

sw_me = switch_mesh()
caps = []
for k in D["keys"]:
    s = new_obj("sw_" + k["id"], sw_me, kb_tilt, [M_SWITCH])
    s.location = (k["cx"], k["cy"], plate_z + ex_sw)
    mod = k["kind"] == "mod"
    mat = mat_keycap("cap_" + k["id"], MOD_COL if mod else ALPHA_COL, DARK if mod else WHITE, os.path.join(LEG, k["id"] + ".png"))
    o = new_obj("cap_" + k["id"], keycap_mesh("cap_" + k["id"], k), kb_tilt, [mat])
    o.location = (k["cx"], k["cy"], KB["cap_z"] + ex_cap)
    smooth(o, 60)
    caps.append(o)

sb_x = KB["width"] + {"attached": SB["attach_gap"], "detached": SB["detach_gap"], "exploded": SB["detach_gap"] + 40, "connector": 70.0}[STATE]
sb_root = empty("sb_root", root, loc=(sb_x, 0, 0))
sb_tilt = empty("sb_tilt", sb_root, loc=(0, 0, SB["h_front"]), rot=(TILT, 0, 0))
sbc = new_obj("sb_case", tub_mesh("sb_case", SB["width"], SB["depth"], SB["h_front"], SB["corner_r"], SB["chamfer"], SB["well"], SB["well_r"], KB["floor_z"]), sb_root, [M_ALU, M_CHAMFER])
smooth(sbc, 30)
bs, ol, led = D["big_screen"], D["oled"], D["led"]
sb_cuts = []
sb_cuts.append(new_obj("cut_big", rbox("cut_big", bs["cx"], bs["cy"], bs["recess_w"], bs["recess_d"], -bs["depth"], 3, 1.6), sb_tilt))
sb_cuts.append(new_obj("cut_oled", rbox("cut_oled", ol["cx"], ol["cy"], ol["recess_w"], ol["recess_d"], -ol["depth"], 3, 1.2), sb_tilt))
c = new_obj("cut_led", cyl("cut_led", led["d"] / 2 + 0.3, -1.2, 3), sb_tilt)
c.location = (led["cx"], led["cy"], 0)
sb_cuts.append(c)
for y in J["magnet_ys"]:
    c = new_obj("cut_smag", cyl("cut_smag", J["magnet_d"] / 2 + 0.1, -2, J["magnet_h"] + 0.3), sb_root)
    c.rotation_euler = (0, math.radians(90), 0)
    c.location = (0, y * math.cos(TILT), J["magnet_z"])
    sb_cuts.append(c)
for y in J["pin_ys"]:
    c = new_obj("cut_spin", cyl("cut_spin", J["pin_d"] / 2 + 0.15, -2, J["pin_len"] + 1.0), sb_root)
    c.rotation_euler = (0, math.radians(90), 0)
    c.location = (0, y * math.cos(TILT), J["pin_z"])
    sb_cuts.append(c)
c = new_obj("cut_spogo", rbox("cut_spogo", 0, 0, ps[0], ps[1], -3, ps[2], 1.5), sb_root)
c.rotation_euler = (math.radians(90), 0, math.radians(90))
c.location = (0, J["pogo_y"], J["pogo_z"])
sb_cuts.append(c)
boolean(sbc, sb_cuts, "sb_cuts")

ex_scr = 118 if EXPL else 0
bg = new_obj("big_glass", rbox("big_glass", bs["cx"], bs["cy"], bs["glass_w"], bs["glass_d"], -bs["depth"] - 1.0, -0.22, 1.4), sb_tilt, [M_GLASS_BEZEL])
ba = flat_text_plane("big_active", bs["cx"], bs["cy"] - 0.5, bs["active_w"], bs["active_d"], -0.215, sb_tilt, mat_screen("big_ui", os.path.join(SCR, "big_screen.png"), 2.0))
og = new_obj("oled_glass", rbox("oled_glass", ol["cx"], ol["cy"], ol["recess_w"] - 0.8, ol["recess_d"] - 0.8, -ol["depth"] - 1.0, -0.22, 1.0), sb_tilt, [M_GLASS_BEZEL])
oa = flat_text_plane("oled_active", ol["cx"], ol["cy"], ol["active_w"], ol["active_d"], -0.215, sb_tilt, mat_screen("oled_ui", os.path.join(SCR, "oled.png"), 2.4))
ld = new_obj("led", cyl("led", led["d"] / 2, -1.0, -0.1, n=32), sb_tilt, [M_LED])
ld.location = (led["cx"], led["cy"], 0)
for o in (bg, ba, og, oa):
    o.location = (0, 0, 0)

sb_plate_z = plate_z
for k in D["macro_keys"]:
    s = new_obj("sw_" + k["id"], sw_me, sb_tilt, [M_SWITCH])
    s.location = (k["cx"], k["cy"], sb_plate_z)
    mat = mat_keycap("cap_" + k["id"], ALPHA_COL, WHITE, os.path.join(LEG, k["id"] + ".png"))
    o = new_obj("cap_" + k["id"], keycap_mesh("cap_" + k["id"], k), sb_tilt, [mat])
    o.location = (k["cx"], k["cy"], KB["cap_z"])
    smooth(o, 60)
    caps.append(o)
spl = new_obj("sb_plate", rbox("sb_plate", SB["well"][0] + SB["well"][2] / 2, SB["well"][1] + SB["well"][3] / 2, SB["well"][2] - 0.6, SB["well"][3] - 0.6, plate_z - KB["plate_t"], plate_z, 1.0), sb_tilt, [M_PLATE])
spl.location = (0, 0, 0)

for y in J["magnet_ys"]:
    for side, parent, x in (("kb", kb_root, KB["width"] - J["magnet_h"] - 0.15), ("sb", sb_root, 0.15)):
        m = new_obj("mag_" + side, cyl("mag", J["magnet_d"] / 2, 0, J["magnet_h"]), parent, [M_MAGNET])
        m.rotation_euler = (0, math.radians(90), 0)
        m.location = (x, y * math.cos(TILT), J["magnet_z"])
        smooth(m, 40)
for y in J["pin_ys"]:
    p = new_obj("pin", revolve("pin", [(0, 0), (J["pin_d"] / 2, 0), (J["pin_d"] / 2, J["pin_len"] + 2 - 0.6), (J["pin_d"] / 2 - 0.5, J["pin_len"] + 2), (0, J["pin_len"] + 2)], n=40), kb_root, [M_STEEL])
    p.rotation_euler = (0, math.radians(90), 0)
    p.location = (KB["width"] - 2, y * math.cos(TILT), J["pin_z"])
    smooth(p, 40)
for side, parent, x0, sgn in (("kb", kb_root, KB["width"] - ps[2], 1), ("sb", sb_root, ps[2], -1)):
    ins = new_obj("pogo_insert_" + side, rbox("ins", 0, 0, ps[0] - 0.6, ps[1] - 0.6, 0, 0.6, 1.2), parent, [M_INSERT])
    ins.rotation_euler = (math.radians(90), 0, math.radians(90) * sgn)
    ins.location = (x0, J["pogo_y"], J["pogo_z"])
    for i in range(J["pogo_count"]):
        off = (i - (J["pogo_count"] - 1) / 2) * J["pogo_pitch"]
        if side == "kb":
            pm = revolve("pogo", [(0, 0), (0.75, 0), (0.75, 0.8), (0.45, 1.0), (0.45, 2.1), (0.3, 2.35), (0, 2.4)], n=24)
        else:
            pm = revolve("pad", [(0, 0), (0.95, 0), (0.95, 0.75), (0, 0.8)], n=24)
        po = new_obj("pogo_" + side, pm, parent, [M_GOLD])
        po.rotation_euler = (0, math.radians(90) * sgn, 0)
        po.location = (x0 + 0.3 * sgn, J["pogo_y"] + off, J["pogo_z"])
        smooth(po, 40)

stage = bpy.data.meshes.new("backdrop")
bm = bmesh.new()
prof = []
for i in range(25):
    t = i / 24
    a = t * math.pi / 2
    prof.append((0.9 + 0.6 * math.sin(a), 0.6 - 0.6 * math.cos(a)))
ys = [-2.0] + [p[0] for p in prof]
zs = [0.0] + [p[1] for p in prof]
rows = []
for y, z in zip(ys, zs):
    rows.append([bm.verts.new((x, y, z)) for x in (-2.5, 3.0)])
for i in range(len(rows) - 1):
    bm.faces.new((rows[i][0], rows[i][1], rows[i + 1][1], rows[i + 1][0]))
bm.to_mesh(stage)
bm.free()
st = new_obj("backdrop", stage, None, [mat_simple("backdrop", (0.3, 0.3, 0.31), rough=0.8, spec=0.2)])
for p in st.data.polygons:
    p.use_smooth = True


LSCALE = float(os.environ.get("LSCALE", "1"))


def light(name, loc, target, size, power, sy=None, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.shape = "RECTANGLE"
    ld.size = size
    ld.size_y = sy or size
    ld.energy = power * LSCALE
    ld.color = color
    o = bpy.data.objects.new(name, ld)
    col.objects.link(o)
    o.location = loc
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return o


CX, CY = 0.19, 0.064
light("key", (CX - 0.45, CY - 0.45, 0.75), (CX, CY, 0), 1.0, 6.0, 0.7)
light("fill", (CX + 0.7, CY - 0.5, 0.35), (CX, CY, 0), 0.8, 1.2)
light("rim", (CX + 0.1, CY + 0.7, 0.45), (CX, CY, 0.01), 1.4, 7.0, 0.35)
light("top", (CX, CY - 0.05, 1.1), (CX, CY, 0), 0.9, 0.6)
light("bgwash", (CX + 0.5, CY + 0.2, 0.9), (CX + 0.3, CY + 0.95, 0.15), 1.0, 5.0)
world = scene.world or bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
wnt = world.node_tree
wbg = wnt.nodes["Background"]
wtc = wnt.nodes.new("ShaderNodeTexCoord")
wsep = wnt.nodes.new("ShaderNodeSeparateXYZ")
wramp = wnt.nodes.new("ShaderNodeValToRGB")
wnt.links.new(wtc.outputs["Generated"], wsep.inputs[0])
wnt.links.new(wsep.outputs["Z"], wramp.inputs["Fac"])
wramp.color_ramp.elements[0].position = 0.45
wramp.color_ramp.elements[0].color = (0.004, 0.004, 0.005, 1)
wramp.color_ramp.elements[1].position = 0.95
wramp.color_ramp.elements[1].color = (0.32, 0.32, 0.34, 1)
mid = wramp.color_ramp.elements.new(0.58)
mid.color = (0.03, 0.03, 0.035, 1)
wnt.links.new(wramp.outputs["Color"], wbg.inputs["Color"])
wbg.inputs["Strength"].default_value = float(os.environ.get("WSTR", "0.6"))

cam_d = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cam_d)
col.objects.link(cam)
scene.camera = cam

VIEWS = {
    "assembly-attached": dict(loc=(0.25, -0.44, 0.43), tgt=(0.188, 0.066, 0.0), lens=56, f=8.0),
    "assembly-detached": dict(loc=(0.36, -0.52, 0.36), tgt=(0.205, 0.07, 0.0), lens=50, f=8.0),
    "assembly-exploded": dict(loc=(0.33, -0.55, 0.40), tgt=(0.205, 0.085, 0.09), lens=44, f=11.0),
    "assembly-top": dict(loc=(0.205, 0.064, 1.0), tgt=(0.205, 0.064, 0.0), lens=50, ortho=0.43),
    "connector-closeup": dict(loc=(0.385, -0.07, 0.075), tgt=(0.30, 0.058, 0.008), lens=60, f=5.6),
    "knob-closeup": dict(loc=(0.225, -0.035, 0.17), tgt=(0.272, 0.115, 0.026), lens=85, f=5.6),
    "screens-closeup": dict(loc=(0.33, -0.12, 0.22), tgt=(0.343, 0.085, 0.02), lens=60, f=5.6),
    "legends-closeup": dict(loc=(0.0, -0.08, 0.15), tgt=(0.058, 0.06, 0.022), lens=58, f=8.0),
}
v = VIEWS[VIEW]
cam.location = v["loc"]
dvec = Vector(v["tgt"]) - Vector(v["loc"])
cam.rotation_euler = dvec.to_track_quat("-Z", "Y").to_euler()
cam_d.lens = v["lens"]
cam_d.clip_start = 0.01
if "ortho" in v:
    cam_d.type = "ORTHO"
    cam_d.ortho_scale = v["ortho"]
    cam.rotation_euler = (0, 0, 0)
if v.get("f"):
    cam_d.dof.use_dof = True
    cam_d.dof.focus_distance = dvec.length
    cam_d.dof.aperture_fstop = v["f"]

r = scene.render
r.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = ARGS["samples"]
scene.cycles.use_denoising = True
scene.cycles.denoiser = "OPENIMAGEDENOISE"
scene.cycles.max_bounces = 8
scene.cycles.caustics_reflective = False
scene.cycles.caustics_refractive = False
r.resolution_x = 1920
r.resolution_y = 1080
r.resolution_percentage = ARGS["pct"]
r.film_transparent = False
scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = float(os.environ.get("EXPO", "-0.4"))
try:
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
r.image_settings.file_format = "PNG"
r.threads_mode = "FIXED"
r.threads = 8


def collision_report(path):
    dg = bpy.context.evaluated_depsgraph_get()

    def bvh(o):
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mw = o.matrix_world
        verts = [mw @ v.co for v in me.vertices]
        polys = [tuple(p.vertices) for p in me.polygons]
        t = BVHTree.FromPolygons(verts, polys)
        ev.to_mesh_clear()
        return t

    def local_box(o, frame):
        inv = frame.matrix_world.inverted()
        pts = [inv @ (o.matrix_world @ Vector(c)) for c in o.bound_box]
        return [min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts), max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)]

    def overlap2(a, b):
        return a[0] < b[3] and b[0] < a[3] and a[1] < b[4] and b[1] < a[4]

    rep = {"state": STATE, "keyboard_caps": 0, "sidebar_caps": 0, "aabb_cap_cap_overlaps": [], "aabb_cap_screen_overlaps": [],
           "aabb_cap_knob_overlaps": [], "caps_outside_well": [], "mesh_intersections": [], "min_gaps_mm": {}}
    kb_caps = [o for o in caps if o.parent == kb_tilt]
    sb_caps = [o for o in caps if o.parent == sb_tilt]
    rep["keyboard_caps"], rep["sidebar_caps"] = len(kb_caps), len(sb_caps)
    for group, frame in ((kb_caps, kb_tilt), (sb_caps, sb_tilt)):
        boxes = [(o.name, local_box(o, frame)) for o in group]
        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                if overlap2(boxes[i][1], boxes[j][1]):
                    rep["aabb_cap_cap_overlaps"].append([boxes[i][0], boxes[j][0]])
    kbb = {o.name: local_box(o, kb_tilt) for o in kb_caps}
    sbb = {o.name: local_box(o, sb_tilt) for o in sb_caps}
    scr = local_box(glass, kb_tilt)
    kno = local_box(knob, kb_tilt)
    big = local_box(bg, sb_tilt)
    ole = local_box(og, sb_tilt)

    def gap(a, b):
        dx = max(b[0] - a[3], a[0] - b[3], 0)
        dy = max(b[1] - a[4], a[1] - b[4], 0)
        return math.hypot(dx, dy)

    for n, b in kbb.items():
        if overlap2(b, scr):
            rep["aabb_cap_screen_overlaps"].append(n)
        if overlap2(b, kno):
            rep["aabb_cap_knob_overlaps"].append(n)
        w = KB["well"]
        if not (b[0] >= w[0] and b[1] >= w[1] and b[3] <= w[0] + w[2] and b[4] <= w[1] + w[3]):
            rep["caps_outside_well"].append(n)
    for n, b in sbb.items():
        for nm, other in (("big_screen", big), ("oled", ole)):
            if overlap2(b, other):
                rep["aabb_cap_screen_overlaps"].append(n + ":" + nm)
        w = SB["well"]
        if not (b[0] >= w[0] and b[1] >= w[1] and b[3] <= w[0] + w[2] and b[4] <= w[1] + w[3]):
            rep["caps_outside_well"].append(n)
    rep["min_gaps_mm"]["cap_to_mini_screen"] = round(min(gap(b, scr) for b in kbb.values()), 3)
    rep["min_gaps_mm"]["cap_to_knob"] = round(min(gap(b, kno) for b in kbb.values()), 3)
    rep["min_gaps_mm"]["cap_to_big_screen"] = round(min(gap(b, big) for b in sbb.values()), 3)
    rep["min_gaps_mm"]["cap_to_oled"] = round(min(gap(b, ole) for b in sbb.values()), 3)
    w = KB["well"]
    rep["min_gaps_mm"]["cap_to_case_wall"] = round(min(min(b[0] - w[0], b[1] - w[1], w[0] + w[2] - b[3], w[1] + w[3] - b[4]) for b in kbb.values()), 3)
    names = sorted(kbb)
    gaps = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = kbb[names[i]], kbb[names[j]]
            if abs((a[1] + a[4]) / 2 - (b[1] + b[4]) / 2) < 1 or abs((a[0] + a[3]) / 2 - (b[0] + b[3]) / 2) < 30:
                gaps.append(gap(a, b))
    rep["min_gaps_mm"]["cap_to_cap"] = round(min(gaps), 3)
    t_case, t_sb, t_knob, t_glass, t_big, t_oled = bvh(case), bvh(sbc), bvh(knob), bvh(glass), bvh(bg), bvh(og)
    for o in caps:
        tb = bvh(o)
        for nm, t in (("kb_case", t_case), ("sb_case", t_sb), ("knob", t_knob), ("mini_screen", t_glass), ("big_screen", t_big), ("oled", t_oled)):
            hits = tb.overlap(t)
            if hits:
                rep["mesh_intersections"].append([o.name, nm, len(hits)])
    for i in range(len(caps)):
        for j in range(i + 1, len(caps)):
            if caps[i].parent == caps[j].parent:
                a = local_box(caps[i], caps[i].parent)
                b = local_box(caps[j], caps[j].parent)
                if gap(a, b) < 0.5:
                    hits = bvh(caps[i]).overlap(bvh(caps[j]))
                    if hits:
                        rep["mesh_intersections"].append([caps[i].name, caps[j].name, len(hits)])
    rep["pass"] = not any([rep["aabb_cap_cap_overlaps"], rep["aabb_cap_screen_overlaps"], rep["aabb_cap_knob_overlaps"], rep["caps_outside_well"], rep["mesh_intersections"]])
    json.dump(rep, open(path, "w"), indent=1)
    print("COLLISION", json.dumps({k: rep[k] for k in ("pass", "min_gaps_mm", "keyboard_caps", "sidebar_caps")}))


if ARGS["check"]:
    collision_report(ARGS["check"])
if ARGS.get("blend"):
    bpy.ops.wm.save_as_mainfile(filepath=ARGS["blend"])
if ARGS["out"]:
    r.filepath = ARGS["out"]
    bpy.ops.render.render(write_still=True)
    print("RENDERED", ARGS["out"])
