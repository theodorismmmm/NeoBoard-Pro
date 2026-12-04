#!/usr/bin/env python3
import math
import os
import sys

import bpy
from mathutils import Euler, Matrix, Vector

ROOT = "/workspace"
STL = os.path.join(ROOT, "cad", "stl")
OUT = os.path.join(ROOT, "docs", "renders", "black")
os.makedirs(OUT, exist_ok=True)

CASE_W = 0.322
CASE_H = 0.138
SIDEBAR_W = 0.086
U = 0.01905
MM = 0.001


def clear_scene():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
        for block in list(coll):
            if block.users == 0:
                coll.remove(block)


def make_material(name, color, metallic=0.9, roughness=0.25):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    nodes = nt.nodes
    links = nt.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.4
    links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    mat.diffuse_color = (color[0], color[1], color[2], 1.0)
    return mat


def world_bbox(obj):
    corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    mins = Vector((min(c.x for c in corners), min(c.y for c in corners), min(c.z for c in corners)))
    maxs = Vector((max(c.x for c in corners), max(c.y for c in corners), max(c.z for c in corners)))
    return mins, maxs


def place_min_corner(obj, target):
    mins, _ = world_bbox(obj)
    obj.location += Vector(target) - mins


def import_stl(path, mat, name=None):
    before = set(bpy.data.objects)
    bpy.ops.wm.stl_import(filepath=path)
    obj = list(set(bpy.data.objects) - before)[0]
    if name:
        obj.name = name
    obj.data = obj.data.copy()
    obj.rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
    obj.scale = (MM, MM, MM)
    bpy.context.view_layer.update()
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    obj.active_material = mat
    return obj

def setup_world():
    world = bpy.data.worlds.new("DarkStudio")
    bpy.context.scene.world = world
    world.use_nodes = True
    nodes = world.node_tree.nodes
    links = world.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputWorld")
    bg = nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.008, 0.008, 0.01, 1.0)
    bg.inputs["Strength"].default_value = 0.35
    links.new(bg.outputs["Background"], out.inputs["Surface"])


def add_lights(target):
    def area(name, energy, offset, size):
        data = bpy.data.lights.new(name=name, type="AREA")
        data.energy = energy
        data.shape = "DISK"
        data.size = size
        data.color = (1.0, 0.97, 0.94)
        obj = bpy.data.objects.new(name, data)
        bpy.context.collection.objects.link(obj)
        obj.location = target + Vector(offset)
        direction = target - obj.location
        obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        return obj

    area("Key", 70, (0.22, -0.32, 0.28), 0.32)
    area("Fill", 22, (-0.28, -0.18, 0.2), 0.5)
    area("Rim", 35, (0.08, 0.38, 0.24), 0.28)
def add_ground(center, span):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(center.x, center.y, -0.0008))
    plane = bpy.context.active_object
    plane.scale = (span * 1.6, span * 1.2, 1)
    plane.is_shadow_catcher = True
    mat = make_material("Floor", (0.01, 0.01, 0.012), metallic=0.0, roughness=1.0)
    plane.data.materials.append(mat)
    return plane


def add_cyl(loc, radius, depth, mat, name, rot=(0, math.radians(90), 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = Euler(rot, "XYZ")
    obj.data.materials.append(mat)
    return obj


def add_sphere(loc, radius, mat, name):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def magnet_ys():
    return [0.018, CASE_H * 0.35, CASE_H * 0.65, CASE_H - 0.018]


def align_ys():
    return [CASE_H * 0.22, CASE_H * 0.78]


def materials():
    return {
        "case": make_material("CaseBlack", (0.004, 0.004, 0.005), 0.45, 0.42),
        "accent": make_material("AccentBlack", (0.02, 0.02, 0.022), 0.4, 0.45),
        "plate": make_material("Plate", (0.01, 0.01, 0.012), 0.35, 0.5),
        "keycap": make_material("Keycap", (0.003, 0.003, 0.004), 0.0, 0.62),
        "legend": make_material("Legend", (0.18, 0.18, 0.2), 0.0, 0.55),
        "magnet": make_material("Magnet", (0.03, 0.03, 0.035), 0.85, 0.45),
        "pin": make_material("Pin", (0.12, 0.12, 0.13), 0.8, 0.4),
        "pogo": make_material("Pogo", (0.25, 0.25, 0.27), 0.85, 0.3),
        "gold": make_material("Gold", (0.65, 0.45, 0.1), 1.0, 0.22),
        "screen": make_material("Screen", (0.002, 0.01, 0.02), 0.05, 0.15),
    }
def place_keyboard(mats):
    objs = []
    bottom = import_stl(os.path.join(STL, "case", "case_bottom.stl"), mats["case"], "CaseBottom")
    place_min_corner(bottom, (0, 0, 0))
    objs.append(bottom)
    top = import_stl(os.path.join(STL, "case", "case_top.stl"), mats["case"], "CaseTop")
    place_min_corner(top, (0, 0, 0.0122))
    objs.append(top)
    plate = import_stl(os.path.join(STL, "plate.stl"), mats["plate"], "Plate")
    place_min_corner(plate, (0.006, 0.006, 0.0132))
    objs.append(plate)
    knob = import_stl(os.path.join(STL, "knob.stl"), mats["accent"], "Knob")
    place_min_corner(knob, (CASE_W - 0.039, CASE_H - 0.033, 0.0235))
    objs.append(knob)
    seed = import_stl(os.path.join(STL, "keycaps", "1u_r3.stl"), mats["keycap"], "KeySeed")
    for row in range(5):
        for col in range(15):
            if row == 4 and not (0 <= col <= 12):
                continue
            k = seed.copy()
            k.data = seed.data
            k.name = f"Key_{row}_{col}"
            bpy.context.collection.objects.link(k)
            place_min_corner(k, (0.014 + col * U, 0.022 + row * U, 0.023))
            objs.append(k)
    bpy.data.objects.remove(seed, do_unlink=True)
    return objs


def place_sidebar(mats, x_off):
    side = import_stl(os.path.join(STL, "sidebar", "sidebar_case.stl"), mats["case"], "Sidebar")
    place_min_corner(side, (CASE_W + x_off, 0, 0))
    screen = bpy.ops.mesh.primitive_cube_add(size=1)
    scr = bpy.context.active_object
    scr.name = "TFT"
    scr.scale = (0.029, 0.021, 0.0008)
    scr.location = (CASE_W + x_off + SIDEBAR_W / 2, CASE_H - 0.045, 0.021)
    scr.data.materials.append(mats["screen"])
    oled = bpy.ops.mesh.primitive_cube_add(size=1)
    ol = bpy.context.active_object
    ol.name = "OLED"
    ol.scale = (0.014, 0.007, 0.0006)
    ol.location = (CASE_W + x_off + SIDEBAR_W / 2, 0.03, 0.021)
    ol.data.materials.append(mats["screen"])
    return [side, scr, ol]


def place_join(mats, gap, include_sidebar=True):
    objs = []
    z = 0.0115
    for i, y in enumerate(magnet_ys()):
        objs.append(add_cyl((CASE_W - 0.0016, y, z), 0.003, 0.003, mats["magnet"], f"KbMag{i}"))
        if include_sidebar:
            objs.append(add_cyl((CASE_W + gap + 0.0016, y, z), 0.003, 0.003, mats["magnet"], f"SbMag{i}"))
    for i, y in enumerate(align_ys()):
        objs.append(add_cyl((CASE_W + 0.0025, y, z), 0.0015, 0.005, mats["pin"], f"Pin{i}"))
    pitch = 0.00254
    for i in range(6):
        y = CASE_H / 2 + (i - 2.5) * pitch
        objs.append(add_cyl((CASE_W - 0.0008, y, z), 0.00065, 0.004, mats["pogo"], f"KbPogo{i}"))
        objs.append(add_sphere((CASE_W + 0.0016, y, z), 0.0007, mats["gold"], f"KbTip{i}"))
        if include_sidebar:
            objs.append(add_cyl((CASE_W + gap + 0.0008, y, z), 0.00065, 0.004, mats["pogo"], f"SbPogo{i}"))
            objs.append(add_sphere((CASE_W + gap - 0.0016, y, z), 0.0007, mats["gold"], f"SbTip{i}"))
    return objs


def scene_bounds(objects):
    mins = Vector((1e9, 1e9, 1e9))
    maxs = Vector((-1e9, -1e9, -1e9))
    for obj in objects:
        a, b = world_bbox(obj)
        mins = Vector((min(mins.x, a.x), min(mins.y, a.y), min(mins.z, a.z)))
        maxs = Vector((max(maxs.x, b.x), max(maxs.y, b.y), max(maxs.z, b.z)))
    return (mins + maxs) * 0.5, maxs - mins


def frame_camera(objects, view):
    bpy.ops.object.camera_add()
    cam = bpy.context.active_object
    bpy.context.scene.camera = cam
    center, size = scene_bounds(objects)
    span = max(size.x, size.y, size.z, 0.08)
    if view == "top":
        cam.location = (center.x, center.y - span * 0.05, center.z + span * 1.55)
        cam.rotation_euler = Euler((0, 0, math.radians(-8)), "XYZ")
        cam.data.lens = 40
    elif view == "closeup_knob":
        target = Vector((CASE_W - 0.03, CASE_H - 0.025, 0.03))
        cam.location = target + Vector((0.04, -0.06, 0.035))
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = 85
    elif view == "closeup_connector":
        target = Vector((CASE_W + 0.015, CASE_H / 2, 0.012))
        cam.location = target + Vector((0.05, -0.07, 0.03))
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = 70
    elif view == "closeup_screens":
        target = Vector((CASE_W + SIDEBAR_W * 0.55, CASE_H * 0.62, 0.025))
        cam.location = target + Vector((0.07, -0.09, 0.05))
        cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = 60
    else:
        cam.location = (
            center.x + span * 0.7,
            center.y - span * 0.95,
            center.z + span * 0.48,
        )
        cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = 45
    return cam, center, span


def configure_render(path, engine="CYCLES", samples=64):
    scene = bpy.context.scene
    eng = "BLENDER_EEVEE" if engine.upper() in ("EEVEE", "BLENDER_EEVEE") else "CYCLES"
    scene.render.engine = eng
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.filepath = path
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "Filmic"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = -1.25
    scene.view_settings.gamma = 1.0
    scene.render.film_transparent = False
    if eng == "CYCLES":
        scene.cycles.samples = samples
        scene.cycles.use_denoising = True
        scene.cycles.device = "CPU"
        scene.cycles.preview_samples = samples
    else:
        scene.eevee.taa_render_samples = samples
        scene.eevee.use_bloom = False
        scene.eevee.use_gtao = True


def build_attached(mats):
    objs = place_keyboard(mats)
    objs += place_sidebar(mats, 0.0005)
    objs += place_join(mats, 0.0005, True)
    return objs


def build_detached(mats):
    gap = 0.03
    objs = place_keyboard(mats)
    objs += place_sidebar(mats, gap)
    objs += place_join(mats, gap, True)
    return objs


def build_exploded(mats):
    objs = []
    bottom = import_stl(os.path.join(STL, "case", "case_bottom.stl"), mats["case"], "CaseBottom")
    place_min_corner(bottom, (0, 0, -0.035))
    objs.append(bottom)
    plate = import_stl(os.path.join(STL, "plate.stl"), mats["plate"], "Plate")
    place_min_corner(plate, (0.006, 0.006, 0.0))
    objs.append(plate)
    top = import_stl(os.path.join(STL, "case", "case_top.stl"), mats["case"], "CaseTop")
    place_min_corner(top, (0, 0, 0.04))
    objs.append(top)
    knob = import_stl(os.path.join(STL, "knob.stl"), mats["accent"], "Knob")
    place_min_corner(knob, (CASE_W - 0.039, CASE_H - 0.033, 0.07))
    objs.append(knob)
    side = import_stl(os.path.join(STL, "sidebar", "sidebar_case.stl"), mats["case"], "Sidebar")
    place_min_corner(side, (CASE_W + 0.055, 0, 0.01))
    objs.append(side)
    for i, y in enumerate(magnet_ys()):
        objs.append(add_cyl((CASE_W + 0.02, y, 0.02), 0.003, 0.003, mats["magnet"], f"Mag{i}"))
    for i in range(6):
        y = CASE_H / 2 + (i - 2.5) * 0.00254
        objs.append(add_cyl((CASE_W + 0.03, y, 0.02), 0.00065, 0.004, mats["pogo"], f"Pogo{i}"))
        objs.append(add_sphere((CASE_W + 0.0325, y, 0.02), 0.0007, mats["gold"], f"Tip{i}"))
    return objs


def render_scene(name, builder, view, engine, samples):
    clear_scene()
    setup_world()
    mats = materials()
    objs = builder(mats)
    cam, center, span = frame_camera(objs, view)
    add_ground(center, span)
    add_lights(center)
    out_path = os.path.join(OUT, f"{name}.png")
    configure_render(out_path, engine=engine, samples=samples)
    bpy.ops.render.render(write_still=True)
    print(f"rendered {out_path}")


def main(argv):
    engine = "CYCLES"
    samples = 48
    only = None
    for a in argv:
        if a.startswith("--engine="):
            engine = a.split("=", 1)[1]
        elif a.startswith("--samples="):
            samples = int(a.split("=", 1)[1])
        elif a.startswith("--only="):
            only = a.split("=", 1)[1]
    jobs = [
        ("assembly-attached", build_attached, "three_quarter"),
        ("assembly-detached", build_detached, "three_quarter"),
        ("assembly-exploded", build_exploded, "three_quarter"),
        ("assembly-top", build_attached, "top"),
        ("connector-closeup", build_detached, "closeup_connector"),
        ("knob-closeup", build_attached, "closeup_knob"),
        ("screens-closeup", build_attached, "closeup_screens"),
    ]
    for name, builder, view in jobs:
        if only and only != name:
            continue
        render_scene(name, builder, view, engine, samples)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]
    main(args)
