# De-Luca-Siegel: schwere Medaille aus Kupfer/Lehm mit erhabenem „DL"-Monogramm (Anton), dreht sich ins Licht.
# Bildfolge für die Startseite (Runde 2, 15.11.2026). Hintergrund fast schwarz, Seite setzt per mix-blend-mode: screen ein.
# Aufruf: Blender -b -P siegel.py -- --out /pfad/ordner [--res 640] [--frames 30] [--samples 96]
import bpy, math, sys, os
from mathutils import Vector
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(n, d): return argv[argv.index(n) + 1] if n in argv else d
OUT = arg("--out", "/tmp/siegel"); RES = int(arg("--res", "640")); FR = int(arg("--frames", "30")); SAMPLES = int(arg("--samples", "96"))
FONT = arg("--font", os.path.expanduser("~/Claude/vsl-funnel/brand/linkedin/Anton-Regular.ttf"))
ONLY = arg("--only", "")

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type = "METAL"; prefs.get_devices()
    for d in prefs.devices: d.use = True
    sc.cycles.device = "GPU"
except Exception: pass
sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = RES
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = 0.0
sc.render.film_transparent = False

def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)

w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True
nt0 = w.node_tree; nt0.nodes.clear(); bg = nt0.nodes.new("ShaderNodeBackground"); ow = nt0.nodes.new("ShaderNodeOutputWorld"); nt0.links.new(bg.outputs[0], ow.inputs[0]); bg.inputs[0].default_value = (0.0009, 0.0008, 0.0007, 1); bg.inputs[1].default_value = 1

def metall(name, farbe, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(farbe); b.inputs["Metallic"].default_value = 1; b.inputs["Roughness"].default_value = rough
    return m, b
m_kupfer, bk = metall("Kupfer", "#e08a62", 0.22)
# feine Bürstung über Noise auf der Rauheit
nt = m_kupfer.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 180; nz.inputs["Detail"].default_value = 2
mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.16; mr.inputs["To Max"].default_value = 0.32
nt.links.new(nz.outputs[0], mr.inputs[0]); nt.links.new(mr.outputs[0], bk.inputs["Roughness"])
m_poliert, _ = metall("Poliert", "#f0a77f", 0.2)
m_dunkel, _ = metall("Dunkel", "#3a2018", 0.55)

piv = bpy.data.objects.new("Pivot", None); bpy.context.collection.objects.link(piv)

# Münzkörper: Zylinder, gefaste Kante
bpy.ops.mesh.primitive_cylinder_add(vertices=192, radius=1.0, depth=0.16, location=(0, 0, 0), rotation=(math.pi / 2, 0, 0))
koerper = bpy.context.object; koerper.data.materials.append(m_kupfer)
bv = koerper.modifiers.new("b", "BEVEL"); bv.width = 0.035; bv.segments = 4
bpy.ops.object.shade_smooth(); koerper.parent = piv
# Vertiefte Innenfläche (dunkler) + polierter Ring
bpy.ops.mesh.primitive_cylinder_add(vertices=192, radius=0.86, depth=0.02, location=(0, -0.075, 0), rotation=(math.pi / 2, 0, 0))
innen = bpy.context.object; innen.data.materials.append(m_dunkel); innen.parent = piv
bpy.ops.mesh.primitive_torus_add(major_radius=0.875, minor_radius=0.022, major_segments=192, minor_segments=16, location=(0, -0.085, 0), rotation=(math.pi / 2, 0, 0))
ring = bpy.context.object; ring.data.materials.append(m_poliert); bpy.ops.object.shade_smooth(); ring.parent = piv
# Perlrand: 60 kleine Kugeln
for i in range(60):
    a = i / 60 * math.tau
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.018, location=(math.cos(a) * 0.94, -0.085, math.sin(a) * 0.94))
    o = bpy.context.object; o.data.materials.append(m_poliert); o.parent = piv

def text(body, size, z, depth, mat, fnt):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = body; cu.font = fnt; cu.size = size; cu.extrude = depth
    cu.bevel_depth = 0.006; cu.bevel_resolution = 2; cu.space_character = 1.0 if size > 0.5 else 1.35; cu.align_x = "CENTER"; cu.align_y = "CENTER"
    o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o)
    o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, -0.09 - depth, z); cu.materials.append(mat); o.parent = piv
    return o
fnt = bpy.data.fonts.load(FONT)
text("DL", 1.05, 0.0, 0.07, m_poliert, fnt)
text("LEGACY", 0.19, -0.6, 0.025, m_poliert, fnt)
text("MMIV", 0.17, 0.6, 0.02, m_poliert, fnt)

# Licht: großes warmes Softbox oben links, kühler Kantenstreif rechts, schmaler Glanzstreifen, der über die Münze wandert
def area(loc, farbe, e, size, sx=None):
    bpy.ops.object.light_add(type="AREA", location=loc); l = bpy.context.object; l.data.energy = e; l.data.color = lin(farbe)[:3]
    if sx: l.data.shape = "RECTANGLE"; l.data.size = sx[0]; l.data.size_y = sx[1]
    else: l.data.size = size
    l.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return l
area((-2.4, -2.6, 2.2), "#ffd9bf", 260, 2.2)
area((2.8, -0.6, 0.6), "#a9c1e0", 120, 0.4, (0.25, 3.0))
streif = area((0, -3.2, 0), "#fff1e6", 150, 0, (0.18, 4.0))
area((1.2, -5.5, 2.2), "#ffcfae", 140, 2.5)  # weiches Front-Licht von rechts oben: Buchstaben leuchten frontal

cd = bpy.data.cameras.new("K"); cd.lens = 90; cd.dof.use_dof = True; cd.dof.aperture_fstop = 5.6
cam = bpy.data.objects.new("K", cd); bpy.context.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -7.0, 0); cam.rotation_euler = (math.pi / 2, 0, 0); cd.dof.focus_distance = 6.9

sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear()
rl = nt.nodes.new("CompositorNodeRLayers"); co = nt.nodes.new("CompositorNodeComposite")
g = nt.nodes.new("CompositorNodeGlare"); g.glare_type = "FOG_GLOW"; g.quality = "HIGH"; g.threshold = 1.2; g.size = 7
nt.links.new(rl.outputs["Image"], g.inputs["Image"]); nt.links.new(g.outputs["Image"], co.inputs["Image"])

os.makedirs(OUT, exist_ok=True)
sc.render.image_settings.file_format = "PNG"
frames = [int(x) for x in ONLY.split(",")] if ONLY else range(FR)
for i in frames:
    t = i / max(1, FR - 1)
    e = 1 - (1 - t) ** 2.2                               # bremst am Ende: Münze kommt frontal zur Ruhe
    piv.rotation_euler = (math.radians(-10 + 10 * e), 0, math.radians(-88 + 88 * e))  # dreht ins Licht, endet frontal
    streif.location = (-3.5 + 5.0 * e, -3.2, 0.3)
    streif.rotation_euler = (Vector((0, 0, 0)) - streif.location).to_track_quat("-Z", "Y").to_euler()
    streif.rotation_euler[1] += 0.5
    sc.render.filepath = os.path.join(OUT, f"{i:03d}.png")
    bpy.ops.render.render(write_still=True)
print("OK", OUT)
