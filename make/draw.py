# blender -b -P make/draw.py -- hero|one|turn NUMBER OUT.png [samples] [scale]
import bpy, sys, json, math
from pathlib import Path
from mathutils import Vector, Matrix
root = Path(__file__).resolve().parent.parent
what, k, out, *rest = sys.argv[sys.argv.index("--") + 1:]
k = int(k); samples = int(rest[0]) if rest else 64; scale = float(rest[1]) if len(rest) > 1 else 1
S = json.load(open(root / "solve/quarter-5.json"))[k - 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.view_settings.view_transform = "Standard"
COLOURS = ["#e5352b", "#f28a1c", "#f4c20d", "#7bb526", "#1f9e6e", "#17a2b8", "#2f6fdb", "#6a4bd0", "#c23fae", "#ef6f8f"]
def rgb(h): 
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)
def paint(name, h, rough=.45):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = rgb(h); b.inputs["Roughness"].default_value = rough
    return m
mat = paint("cube", COLOURS[k - 1])
bpy.ops.mesh.primitive_cube_add(size=1.0); cube = bpy.context.object
bev = cube.modifiers.new("b", "BEVEL"); bev.width = .035; bev.segments = 3
bpy.ops.object.modifier_apply(modifier="b"); bpy.ops.object.shade_smooth()
cube.data.materials.append(mat)
body = bpy.data.objects.new("body", None); sc.collection.objects.link(body)
for c in S:
    o = bpy.data.objects.new("c", cube.data); sc.collection.objects.link(o)
    o.location = [x - 2 for x in c]; o.parent = body
bpy.data.objects.remove(cube)
def sun(direction, strength, angle=.0, on=None, by=None):
    l = bpy.data.lights.new("s", "SUN"); l.energy = strength; l.angle = angle
    o = bpy.data.objects.new("s", l); sc.collection.objects.link(o)
    o.rotation_euler = Vector(direction).to_track_quat("-Z", "Y").to_euler()
    if on: o.light_linking.receiver_collection = on; o.light_linking.blocker_collection = by
def group(name, things):
    g = bpy.data.collections.new(name)
    for o in things: g.objects.link(o)
    return g
def wall(loc, normal, size, m):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc)
    o = bpy.context.object; o.rotation_euler = Vector(normal).to_track_quat("Z", "Y").to_euler(); o.data.materials.append(m); return o
def world(h, s):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = rgb(h); w.node_tree.nodes["Background"].inputs[1].default_value = s
def camera(pos, look, lens=None, ortho=None):
    d = bpy.data.cameras.new("c"); o = bpy.data.objects.new("c", d); sc.collection.objects.link(o); sc.camera = o
    o.location = pos; o.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    if ortho: d.type = "ORTHO"; d.ortho_scale = ortho
    else: d.lens = lens
if what == "hero":
    # Three suns, each square on to one wall. A sun gives nothing to a wall it runs along, so each wall gets one shadow.
    w = paint("wall", "#2f8fa3", .95); D = 5.0
    walls = group("walls", [wall((0, 0, -D), (0, 0, 1), 60, w), wall((-D, 0, 0), (1, 0, 0), 60, w), wall((0, -D, 0), (0, 1, 0), 60, w)])
    # The drawn cubes have rounded edges, which would let pinpricks of light through where four corners meet.
    # The printed block is welded there, so the walls are shaded by plain square cubes instead.
    pretty = group("pretty", body.children); plain = []
    bpy.ops.mesh.primitive_cube_add(size=1.02); sharp = bpy.context.object
    for c in S:
        o = bpy.data.objects.new("p", sharp.data); sc.collection.objects.link(o); o.location = [x - 2 for x in c]; plain.append(o)
        for ray in ("camera", "diffuse", "glossy", "transmission"): setattr(o, "visible_" + ray, False)
    bpy.data.objects.remove(sharp); plain = group("plain", plain)
    for way, power in (((0, 0, -1), 3.0), ((-1, 0, 0), 2.1), ((0, -1, 0), 2.5)):
        sun(way, power, .004, walls, plain); sun(way, power, .004, pretty, pretty)
    world("#ffffff", .22)
    camera((21, 17, 14), (-1.5, -1.5, -1.6), lens=62)
    sc.render.resolution_x, sc.render.resolution_y = int(1800 * scale), int(1350 * scale)
else:
    sc.render.film_transparent = True
    world("#ffffff", .55); sun((-.5, -.9, -1.3), 2.6, .15)
    a, h = (0, 0)
    if what == "one": a, h = 33, 24
    else: a, h = [(0, 0), (12, 6), (25, 14), (45, 35.26)][int(what[4:])]
    a, h = math.radians(a), math.radians(h)
    camera((30 * math.sin(a) * math.cos(h), 30 * math.cos(a) * math.cos(h), 30 * math.sin(h)), (0, 0, 0), ortho=8.6 if what == "one" else 8.8)
    sc.render.resolution_x = sc.render.resolution_y = int(900 * scale)
sc.render.filepath = str(Path(out).resolve()); bpy.ops.render.render(write_still=True)
