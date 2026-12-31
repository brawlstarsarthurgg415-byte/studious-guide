"""Procedural cinematic walk test for Arthur.
Runs in Blender background mode; uses no external assets or paid services.
"""
import bpy
import math
import os
from mathutils import Vector

OUT = os.path.abspath("output/frames")
os.makedirs(OUT, exist_ok=True)

# Clean scene deterministically.
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
    pass

def mat(name, color, metallic=0.0, roughness=0.42, emission=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission:
        socket = bsdf.inputs.get("Emission Color") or bsdf.inputs.get("Emission")
        if socket:
            socket.default_value = (*emission, 1.0)
        if bsdf.inputs.get("Emission Strength"):
            bsdf.inputs["Emission Strength"].default_value = strength
    return m

# Carefully controlled palette: Arthur's energy stays crimson red.
shirt = mat("Arthur | matte graphite fabric", (0.012, 0.016, 0.025), roughness=0.58)
pants = mat("Arthur | charcoal trousers", (0.022, 0.027, 0.038), roughness=0.62)
hair = mat("Arthur | obsidian hair", (0.004, 0.006, 0.012), roughness=0.28)
skin = mat("Arthur | warm porcelain skin", (0.83, 0.66, 0.54), roughness=0.46)
face_ink = mat("Arthur | stylized facial ink", (0.008, 0.009, 0.014), roughness=0.34)
crimson = mat("Arthur | crimson red", (0.58, 0.006, 0.018), metallic=0.16, roughness=0.25, emission=(1.0, 0.003, 0.012), strength=2.8)
aura_hot = mat("Aura | hot red plasma", (0.9, 0.008, 0.018), roughness=0.22, emission=(1.0, 0.005, 0.015), strength=7.0)
aura_soft = mat("Aura | red light", (0.7, 0.006, 0.014), roughness=0.24, emission=(1.0, 0.004, 0.012), strength=3.8)
silver = mat("Arthur | polished silver", (0.72, 0.79, 0.87), metallic=0.78, roughness=0.2)
white = mat("Arthur | sneaker white", (0.91, 0.94, 0.98), metallic=0.05, roughness=0.28)
green = mat("Arthur | pendant emerald", (0.018, 0.36, 0.14), metallic=0.62, roughness=0.2)
gold = mat("Arthur | chain gold", (0.86, 0.49, 0.07), metallic=0.88, roughness=0.2)
stone = mat("Environment | dark slate", (0.035, 0.049, 0.07), roughness=0.88)
mountain = mat("Environment | distant mountain", (0.065, 0.085, 0.12), roughness=0.95)
rock_light = mat("Environment | rock highlights", (0.10, 0.13, 0.17), roughness=0.9)

def preserve_parent(obj, parent):
    world = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_world = world
    return obj

def smooth(obj, material):
    if material:
        obj.data.materials.append(material)
    if obj.type == "MESH":
        for poly in obj.data.polygons:
            poly.use_smooth = True
    return obj

def uv(name, loc, scale, material, parent=None, segments=64, rings=40):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    smooth(obj, material)
    if parent:
        preserve_parent(obj, parent)
    return obj

def soft_box(name, loc, dims, material, parent=None, bevel=0.12, subd=1):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        mod = obj.modifiers.new("Sculpted rounded edges", "BEVEL")
        mod.width = bevel
        mod.segments = 6
    if subd:
        mod = obj.modifiers.new("Surface refinement", "SUBSURF")
        mod.levels = subd
        mod.render_levels = subd
    obj.modifiers.new("Weighted corner normals", "WEIGHTED_NORMAL")
    smooth(obj, material)
    if parent:
        preserve_parent(obj, parent)
    return obj

def rod(name, a, b, radius, material, parent=None, vertices=32):
    direction = Vector(b) - Vector(a)
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=direction.length,
                                        location=(Vector(a) + Vector(b)) * 0.5)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    smooth(obj, material)
    bevel = obj.modifiers.new("Soft cylinder rims", "BEVEL")
    bevel.width = radius * 0.28
    bevel.segments = 4
    obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    if parent:
        preserve_parent(obj, parent)
    return obj

def curve(name, points, material, radius=0.025, parent=None, cyclic=False):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.resolution_u = 24
    data.bevel_depth = radius
    data.bevel_resolution = 5
    spline = data.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for bp, point in zip(spline.bezier_points, points):
        bp.co = point
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"
    spline.use_cyclic_u = cyclic
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(material)
    if parent:
        preserve_parent(obj, parent)
    return obj

def make_text(name, body, loc, size, material, parent=None, rotation=(math.pi/2, 0, 0)):
    data = bpy.data.curves.new(name, "FONT")
    data.body = body
    data.size = size
    data.extrude = 0.0015
    data.bevel_depth = 0.0008
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rotation
    data.materials.append(material)
    if parent:
        preserve_parent(obj, parent)
    return obj

# World and ground.
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = int(os.environ.get("ARTHUR_FRAMES", "120"))
scene.render.fps = 24
soft_box("Endless slate stage", (0, 0, -0.26), (200, 200, 0.42), stone, bevel=0.08, subd=0)

# Distant layered mountain silhouettes and foreground rock clusters.
for i in range(13):
    x = -11.0 + i * 1.85
    h = 2.4 + (i % 4) * 0.72
    ridge = uv("Distant mountain ridge", (x, 8.0 + (i % 3), h), (1.6, 1.35, h), mountain, segments=40, rings=24)
    ridge.rotation_euler[1] = (i % 2 - 0.5) * 0.18
for i in range(18):
    x = -8.5 + (i * 1.13)
    y = 2.9 + (i % 4) * 0.78
    size = 0.48 + (i % 3) * 0.2
    obj = uv("Weathered foreground boulder", (x, y, size * 0.58), (size, size * 0.9, size * 0.8),
             rock_light if i % 4 == 0 else mountain, segments=32, rings=20)
    obj.rotation_euler = (0.12 * (i % 3), 0.19 * (i % 2), i * 0.31)

# Arthur root keeps every body part reusable and animated as one character.
root = bpy.data.objects.new("ARTHUR | reusable character root", None)
bpy.context.collection.objects.link(root)

# Torso, neck and backpack: soft silhouettes rather than sharp default cubes.
uv("Black fitted T-shirt torso", (0, 0, 1.78), (0.53, 0.34, 0.67), shirt, root)
uv("T-shirt shoulder volume", (0, 0, 2.14), (0.64, 0.33, 0.28), shirt, root)
uv("Neck", (0, -0.005, 2.40), (0.19, 0.18, 0.23), skin, root)
# Subtle fabric seams and shoulder accents.
curve("T-shirt collar seam", [(-0.23, -0.31, 2.27), (-0.12, -0.345, 2.20), (0, -0.35, 2.18),
                              (0.12, -0.345, 2.20), (0.23, -0.31, 2.27)], silver, 0.012, root)
soft_box("Back accessory | main shell", (0, 0.34, 1.87), (0.72, 0.34, 0.86), shirt, root, 0.17, 2)
soft_box("Back accessory | upper plate", (0, 0.535, 2.12), (0.48, 0.045, 0.22), crimson, root, 0.06, 1)
for x in (-0.43, 0.43):
    soft_box("Red shoulder armor accent", (x, 0.0, 2.28), (0.19, 0.25, 0.17), crimson, root, 0.075, 1)

# Head with modeled facial features.
uv("Arthur | rounded head", (0, -0.015, 2.91), (0.57, 0.48, 0.62), skin, root, 80, 56)
# Ears.
for x in (-0.555, 0.555):
    uv("Ear", (x, -0.005, 2.90), (0.12, 0.15, 0.19), skin, root)
# Eyes with iris, pupil and catchlights.
for x in (-0.205, 0.205):
    uv("Eye | white", (x, -0.441, 2.99), (0.112, 0.055, 0.135), white, root, 48, 32)
    uv("Eye | dark iris", (x, -0.489, 2.985), (0.057, 0.027, 0.079), face_ink, root, 40, 28)
    uv("Eye | catchlight", (x - 0.018, -0.512, 3.022), (0.018, 0.012, 0.024), white, root, 24, 16)
# Expressive eyebrows.
curve("Left eyebrow", [(-0.32, -0.43, 3.19), (-0.21, -0.47, 3.225), (-0.10, -0.435, 3.19)], hair, 0.035, root)
curve("Right eyebrow", [(0.10, -0.435, 3.19), (0.21, -0.47, 3.225), (0.32, -0.43, 3.19)], hair, 0.035, root)
# Signature black stylized smile.
curve("Arthur | signature black smile", [(-0.16, -0.455, 2.73), (0, -0.49, 2.685), (0.16, -0.455, 2.73)],
      face_ink, 0.027, root)
# Small nose highlight.
uv("Nose highlight", (0, -0.468, 2.84), (0.045, 0.035, 0.04), skin, root, 32, 20)

# Black hair cap with individually sculpted locks and crimson streaks.
uv("Hair | full crown", (0, 0.055, 3.39), (0.62, 0.52, 0.34), hair, root, 72, 48)
# Side/back volume.
for x, y, z, sx, sy, sz in [
    (-0.47, 0.03, 3.22, 0.22, 0.28, 0.30), (0.47, 0.06, 3.23, 0.22, 0.28, 0.29),
    (-0.27, 0.29, 3.34, 0.30, 0.25, 0.25), (0.20, 0.30, 3.36, 0.31, 0.24, 0.26),
]:
    uv("Hair | layered volume", (x, y, z), (sx, sy, sz), hair, root)

# Swept sculptural locks built as tapered, smoothed strands.
for i, x in enumerate([-0.43, -0.28, -0.12, 0.06, 0.24, 0.40]):
    start = (x, -0.16 + abs(x) * 0.07, 3.50 + 0.035 * math.cos(i))
    middle = (x * 0.85, -0.27, 3.68 + 0.035 * math.sin(i * 1.7))
    end = (x * 0.72 + 0.045, -0.20, 3.81 + 0.025 * math.cos(i * 1.2))
    strand = curve("Hair | swept sculpted lock", [start, middle, end], hair, 0.105 - 0.006 * (i % 3), root)
    strand.data.bevel_resolution = 6
# Red streaks are embedded into the hair silhouette, not recolored eyebrows.
for i, x in enumerate([-0.30, -0.06, 0.20, 0.36]):
    curve("Hair | vivid red streak", [(x, -0.255, 3.53), (x + 0.025, -0.31, 3.67),
                                     (x + 0.06, -0.245, 3.77)], crimson, 0.025, root)

# White/silver over-ear headphones, curved headband and inset details.
for x in (-0.58, 0.58):
    uv("Headphone | silver ear cup", (x, 0.015, 2.98), (0.15, 0.19, 0.23), silver, root)
    uv("Headphone | dark cushion", (x, -0.145, 2.98), (0.085, 0.045, 0.15), shirt, root)
    soft_box("Headphone | small red accent", (x * 0.99, -0.19, 2.98), (0.055, 0.025, 0.08), crimson, root, 0.018, 1)
headband = curve("Headphone | padded silver headband",
                 [(-0.56, 0.015, 3.02), (-0.49, 0.015, 3.40), (-0.25, 0.02, 3.63),
                  (0, 0.025, 3.69), (0.25, 0.02, 3.63), (0.49, 0.015, 3.40), (0.56, 0.015, 3.02)],
                 silver, 0.055, root)

# Green-and-yellow chain. The lettering is only on the pendant.
curve("Necklace | gold chain", [(-0.30, -0.27, 2.43), (-0.25, -0.35, 2.22), (0, -0.39, 2.09),
                                (0.25, -0.35, 2.22), (0.30, -0.27, 2.43)], gold, 0.026, root)
curve("Necklace | emerald inlay", [(-0.27, -0.291, 2.40), (-0.22, -0.37, 2.22), (0, -0.405, 2.11),
                                   (0.22, -0.37, 2.22), (0.27, -0.291, 2.40)], green, 0.012, root)
soft_box("Pendant | gold frame", (0, -0.438, 2.075), (0.27, 0.075, 0.32), gold, root, 0.035, 1)
soft_box("Pendant | emerald face", (0, -0.482, 2.075), (0.225, 0.035, 0.275), green, root, 0.022, 1)
make_text("Pendant | LIMITED U engraving", "LIMITED U", (-0.111, -0.507, 2.055), 0.043, white, root)

# Waist and two articulated legs.
soft_box("Trousers | waist", (0, 0, 1.25), (0.77, 0.40, 0.24), pants, root, 0.09, 1)
limbs = []
for side, x, phase in [("left", -0.235, 0.0), ("right", 0.235, math.pi)]:
    pivot = bpy.data.objects.new("Arthur | " + side + " leg joint", None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent = root
    pivot.location = (x, 0, 1.25)
    # Relative geometry around the pivot origin.
    uv(side + " trouser leg", (x, 0, 0.77), (0.205, 0.235, 0.59), pants, pivot)
    uv(side + " knee contour", (x, -0.014, 0.92), (0.207, 0.238, 0.22), pants, pivot)
    # Sneakers have a distinct white sole, black upper, toe cap and laces.
    soft_box(side + " sneaker sole", (x, -0.12, 0.16), (0.43, 0.68, 0.12), white, pivot, 0.055, 1)
    uv(side + " sneaker upper", (x, -0.10, 0.285), (0.215, 0.32, 0.19), shirt, pivot)
    uv(side + " sneaker toe", (x, -0.32, 0.28), (0.21, 0.19, 0.13), shirt, pivot)
    for lace in range(3):
        z = 0.31 + lace * 0.047
        curve(side + " sneaker lace", [(x - 0.095, -0.34, z), (x, -0.37, z + 0.012),
                                      (x + 0.095, -0.34, z)], white, 0.012, pivot)
    limbs.append((pivot, side, "leg", phase))

# Articulated arms with red upper-arm bands, rounded sleeves, hands and fingers.
for side, x, phase in [("left", -0.62, math.pi), ("right", 0.62, 0.0)]:
    pivot = bpy.data.objects.new("Arthur | " + side + " arm joint", None)
    bpy.context.collection.objects.link(pivot)
    pivot.parent = root
    pivot.location = (x, 0, 2.16)
    uv(side + " sleeve", (x, 0, 1.88), (0.235, 0.26, 0.39), shirt, pivot)
    uv(side + " forearm", (x, -0.018, 1.55), (0.16, 0.19, 0.34), skin, pivot)
    uv(side + " hand", (x, -0.035, 1.30), (0.16, 0.17, 0.17), skin, pivot)
    # Small fingers add a hand silhouette without rigid block geometry.
    for finger in range(4):
        fx = x + (finger - 1.5) * 0.065
        uv(side + " finger", (fx, -0.075, 1.205), (0.038, 0.055, 0.10), skin, pivot, 24, 16)
    # Red element near the shoulder/upper arm, part of the protagonist's silhouette.
    uv(side + " crimson arm band", (x, -0.018, 1.99), (0.245, 0.27, 0.105), crimson, pivot)
    limbs.append((pivot, side, "arm", phase))

# Cinematic crimson aura: emissive rings, animated ribbons and orbiting sparks.
aura_rings = []
for i, (radius, z, tilt) in enumerate([(0.94, 1.55, 0.12), (1.10, 2.00, -0.18), (0.82, 2.57, 0.28)]):
    bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=0.023 if i == 0 else 0.017,
                                    major_segments=112, minor_segments=12, location=(0, 0, z))
    obj = bpy.context.object
    obj.name = "Aura | spinning crimson energy ring"
    obj.rotation_euler[0] = tilt
    smooth(obj, aura_hot if i == 1 else aura_soft)
    preserve_parent(obj, root)
    aura_rings.append(obj)

# Two spiral energy traces around the body.
for strand_index in range(2):
    points = []
    for j in range(25):
        t = j / 24.0
        angle = t * math.tau * 1.35 + strand_index * math.pi
        r = 0.93 + 0.06 * math.sin(t * math.tau * 2)
        points.append((r * math.cos(angle), r * math.sin(angle), 0.72 + t * 2.25))
    trace = curve("Aura | spiral energy filament", points, aura_soft, 0.014, root)
    trace.data.bevel_resolution = 5

sparks = []
for i in range(36):
    angle = i * 2.399963
    radius = 0.82 + 0.34 * ((i % 5) / 4.0)
    z = 0.48 + (i % 12) * 0.245
    obj = uv("Aura | floating crimson spark", (radius * math.cos(angle), radius * math.sin(angle), z),
             (0.025 + (i % 3) * 0.009,) * 3, aura_hot, root, 24, 16)
    sparks.append((obj, angle, radius, z))

# Red bounce-light source travels with Arthur.
bpy.ops.object.light_add(type="POINT", location=(0, 0, 1.9))
aura_light = bpy.context.object
aura_light.name = "Aura | red bounce light"
aura_light.data.energy = 150
aura_light.data.color = (1.0, 0.006, 0.012)
aura_light.data.shadow_soft_size = 1.7
preserve_parent(aura_light, root)

# Walk cycle and forward movement. The camera follows with a gentle orbit.
for frame in range(1, scene.frame_end + 1, 3):
    progress = (frame - 1) / max(1, scene.frame_end - 1)
    root.location = (0.0, -1.45 + 2.9 * progress, 0.035 * math.sin(progress * math.tau * 4))
    root.keyframe_insert(data_path="location", frame=frame)
    for pivot, side, kind, phase in limbs:
        gait = math.sin(progress * math.tau * 2 + phase)
        pivot.rotation_euler[0] = (0.48 if kind == "leg" else 0.31) * gait
        pivot.rotation_euler[1] = 0.035 * math.sin(progress * math.tau * 2 + phase)
        pivot.keyframe_insert(data_path="rotation_euler", frame=frame)
    for i, ring in enumerate(aura_rings):
        ring.rotation_euler[2] = frame * (0.024 if i % 2 == 0 else -0.031)
        ring.rotation_euler[1] = 0.08 * math.sin(progress * math.tau + i)
        ring.keyframe_insert(data_path="rotation_euler", frame=frame)
    for spark, angle, radius, z in sparks:
        a = angle + progress * (1.6 + (int(spark.name.split()[-1]) if spark.name.split()[-1].isdigit() else 1) * 0.006)
        spark.location = (radius * math.cos(a), radius * math.sin(a), z + 0.09 * math.sin(progress * math.tau * 2 + angle))
        spark.keyframe_insert(data_path="location", frame=frame)

for obj in bpy.data.objects:
    if obj.animation_data and obj.animation_data.action:
        for fcurve in obj.animation_data.action.fcurves:
            for keyframe in fcurve.keyframe_points:
                keyframe.interpolation = "BEZIER"

# Camera is independently animated, tracking the character for genuine camera motion.
bpy.ops.object.camera_add(location=(4.1, -8.2, 3.75))
camera = bpy.context.object
camera.name = "Camera | cinematic tracking shot"
scene.camera = camera
target = bpy.data.objects.new("Camera | focus target", None)
bpy.context.collection.objects.link(target)
target.parent = root
target.location = (0, 0, 1.95)
track = camera.constraints.new("TRACK_TO")
track.target = target
track.track_axis = "TRACK_NEGATIVE_Z"
track.up_axis = "UP_Y"
camera.data.lens = 54
camera.data.dof.use_dof = True
camera.data.dof.focus_object = target
camera.data.dof.aperture_fstop = 5.6
for frame, x, y, z in [(1, 4.2, -8.3, 3.65), (max(2, scene.frame_end // 2), 3.35, -7.9, 3.35), (scene.frame_end, 4.0, -8.05, 3.55)]:
    camera.location = (x, y, z)
    camera.keyframe_insert(data_path="location", frame=frame)

# Three-point cinematic lighting plus cool environmental fill.
bpy.ops.object.light_add(type="AREA", location=(1.4, -4.6, 6.1))
key = bpy.context.object
key.name = "Light | large soft key"
key.data.energy = 1050
key.data.shape = "DISK"
key.data.size = 5.0
bpy.ops.object.light_add(type="AREA", location=(-4.2, 1.2, 4.0))
rim = bpy.context.object
rim.name = "Light | crimson rim"
rim.data.energy = 1350
rim.data.color = (1.0, 0.012, 0.025)
rim.data.size = 3.8
bpy.ops.object.light_add(type="AREA", location=(3.2, 2.0, 4.5))
fill = bpy.context.object
fill.name = "Light | cool fill"
fill.data.energy = 520
fill.data.color = (0.38, 0.52, 1.0)
fill.data.size = 4.5

world = bpy.data.worlds.new("Eryndor | midnight atmosphere") if not bpy.data.worlds else bpy.data.worlds[0]
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.018, 0.032, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.32

# Cycles CPU rendering. Do NOT enable OIDN: Ubuntu's packaged Blender build
# used by GitHub Actions does not include OpenImageDenoiser.
render_engine = os.environ.get("ARTHUR_ENGINE", "CYCLES").upper()
if render_engine == "BLENDER_EEVEE_NEXT":
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = int(os.environ.get("ARTHUR_SAMPLES", "8"))
elif render_engine == "BLENDER_EEVEE":
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = int(os.environ.get("ARTHUR_SAMPLES", "8"))
else:
    scene.render.engine = "CYCLES"
    scene.cycles.samples = int(os.environ.get("ARTHUR_SAMPLES", "20"))
    scene.cycles.use_denoising = False
scene.render.resolution_x = int(os.environ.get("ARTHUR_WIDTH", "540"))
scene.render.resolution_y = int(os.environ.get("ARTHUR_HEIGHT", "960"))
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "AgX"
scene.render.filepath = os.path.join(OUT, "frame_")

# A compositor glow makes emissive red energy read as light, not painted geometry.
scene.use_nodes = True
tree = scene.node_tree
tree.nodes.clear()
layers = tree.nodes.new("CompositorNodeRLayers")
glare = tree.nodes.new("CompositorNodeGlare")
glare.glare_type = "FOG_GLOW"
glare.quality = "HIGH"
glare.threshold = 1.1
glare.size = 7
composite = tree.nodes.new("CompositorNodeComposite")
tree.links.new(layers.outputs["Image"], glare.inputs["Image"])
tree.links.new(glare.outputs["Image"], composite.inputs["Image"])

scene.frame_set(1)
bpy.ops.render.render(animation=True)
print("ARTHUR_WALK_RENDER_OK", OUT, "frames=", scene.frame_end, "resolution=", scene.render.resolution_x, "x", scene.render.resolution_y)
