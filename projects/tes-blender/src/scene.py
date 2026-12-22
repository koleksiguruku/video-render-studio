import bpy, math, os, sys
from mathutils import Vector

# Bersihkan adegan bawaan
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def mat(name, rgb, rough=0.85):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*rgb, 1)
    bsdf.inputs["Roughness"].default_value = rough
    return m

GRASS = mat("rumput", (0.22, 0.55, 0.18))
SOIL1 = mat("tanah atas", (0.35, 0.22, 0.12))
CLAY  = mat("tanah liat", (0.62, 0.30, 0.16))
SAND  = mat("pasir", (0.85, 0.70, 0.42))
WALL  = mat("dinding", (0.92, 0.88, 0.80))
ROOF  = mat("genteng", (0.62, 0.25, 0.14), 0.7)
WHITE = mat("putih", (0.95, 0.95, 0.95), 0.5)
CONC  = mat("beton", (0.62, 0.62, 0.60))
WATER = mat("air", (0.10, 0.45, 0.85), 0.08)
DARK  = mat("lubang", (0.16, 0.10, 0.06))
WOOD  = mat("kayu", (0.45, 0.30, 0.16))

def box(name, loc, scale, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(material)
    return o

def cyl(name, loc, radius, depth, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(location=loc, rotation=rot, radius=radius, depth=depth, vertices=40)
    o = bpy.context.object; o.name = name
    o.data.materials.append(material)
    return o

# Diorama tanah cutaway: rumput di atas, lapisan tanah terbuka di depan
box("rumput", (0, 0.6, 0), (4.2, 2.6, 0.18), GRASS)
box("tanah atas", (0, -1.2, -0.55), (4.2, 0.8, 0.55), SOIL1)
box("tanah liat", (0, -1.2, -1.55), (4.2, 0.8, 0.5), CLAY)
box("pasir", (0, -1.2, -2.45), (4.2, 0.8, 0.45), SAND)

# Rumah sederhana atap genteng
box("dinding rumah", (-1.9, 1.5, 1.05), (1.5, 1.1, 0.9), WALL)
box("atap kiri", (-2.62, 1.5, 2.25), (0.95, 1.35, 0.09), ROOF, (0, math.radians(38), 0))
box("atap kanan", (-1.18, 1.5, 2.25), (0.95, 1.35, 0.09), ROOF, (0, math.radians(-38), 0))
box("pintu", (-1.9, 0.38, 0.85), (0.34, 0.04, 0.68), WOOD)
box("jendela", (-2.75, 0.38, 1.35), (0.34, 0.04, 0.34), WATER)
# Talang dan pipa turun
cyl("talang", (-0.45, 0.45, 1.95), 0.07, 2.2, WHITE, (math.radians(90), 0, 0))
cyl("pipa turun", (-0.45, -0.55, 1.15), 0.06, 1.7, WHITE)
cyl("pipa ke sumur", (0.35, -0.55, 0.32), 0.06, 1.7, WHITE, (0, math.radians(90), 0))

# Sumur resapan: cincin beton berpori terlihat di cutaway
cyl("cincin beton", (1.55, -0.55, -0.85), 0.78, 1.9, CONC)
cyl("isi kerikil", (1.55, -0.55, -1.15), 0.66, 1.3, SAND)
cyl("mulut lubang", (1.55, -0.55, 0.13), 0.72, 0.06, DARK)
water = cyl("air meresap", (1.55, -0.55, -0.25), 0.62, 0.10, WATER)
# Air naik perlahan selama 5 detik
water.keyframe_insert("location", frame=1)
water.location.z = 0.02
water.keyframe_insert("location", frame=150)

# Pohon kecil
cyl("batang", (3.1, 1.6, 0.75), 0.12, 1.5, WOOD)
bpy.ops.mesh.primitive_ico_sphere_add(location=(3.1, 1.6, 1.95), radius=0.85, subdivisions=2)
tree = bpy.context.object; tree.name = "tajuk"; tree.data.materials.append(GRASS)

# Cahaya matahari dan langit
bpy.ops.object.light_add(type='SUN', location=(6, -4, 9))
sun = bpy.context.object; sun.data.energy = 4.5
sun.rotation_euler = (math.radians(48), math.radians(12), math.radians(35))
world = bpy.data.worlds.new("langit"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.62, 0.80, 0.95, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.9

# Kamera master: orbit sambil push-in, selalu bergerak, menatap sumur
bpy.ops.object.empty_add(location=(0.6, -0.2, -0.2))
target = bpy.context.object; target.name = "target kamera"
bpy.ops.object.camera_add()
cam = bpy.context.object; scene.camera = cam
cam.data.lens = 42
track = cam.constraints.new(type='TRACK_TO')
track.target = target; track.track_axis = 'TRACK_NEGATIVE_Z'; track.up_axis = 'UP_Y'
for frame, ang, dist, height in [(1, -32, 12.5, 5.2), (75, -6, 10.2, 4.0), (150, 20, 8.4, 3.1)]:
    a = math.radians(ang)
    cam.location = (0.6 + dist * math.sin(a), -0.2 - dist * math.cos(a), height)
    cam.keyframe_insert("location", frame=frame)

# Render: Eevee, vertikal, 5 detik 30 fps
scene.frame_start, scene.frame_end = 1, 150
scene.render.fps = 30
scene.render.resolution_x, scene.render.resolution_y = 720, 1280
scene.render.resolution_percentage = 100
try:
    scene.render.engine = 'BLENDER_EEVEE_NEXT'
    scene.eevee.taa_render_samples = 32
except Exception as e:
    print("Eevee tidak tersedia, pakai Cycles:", e)
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 16
    scene.cycles.use_denoising = True
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "frames")
os.makedirs(out, exist_ok=True)
scene.render.filepath = os.path.join(out, "f")
scene.render.image_settings.file_format = 'PNG'
print("ENGINE:", scene.render.engine)
bpy.ops.render.render(animation=True)
print("RENDER SELESAI")
