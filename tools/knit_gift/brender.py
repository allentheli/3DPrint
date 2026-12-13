"""Small Blender (bpy) helpers: build meshes from numpy, soft studio, Cycles renders."""
import bpy, addon_utils, numpy as np, math, mathutils

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable('cycles', default_set=True)

def mesh(name, V, F, color=(0.55, 0.6, 0.48), rough=0.85, smooth=True, mat=None, emit=None):
    me = bpy.data.meshes.new(name)
    V = np.asarray(V, np.float32); F = np.asarray(F, np.int32)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set('loop_start', np.arange(0, F.size, F.shape[1], dtype=np.int32))
    me.update(); me.validate()
    me.polygons.foreach_set('use_smooth', np.full(len(F), smooth))
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if mat is None:
        mat = material(name + '_m', color, rough, emit=emit)
    ob.data.materials.append(mat)
    return ob

def material(name, color, rough=0.85, sheen=0.0, emit=None, emit_strength=3.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen
    if emit is not None:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = emit_strength
    return m

def studio(floor_z=0.0, size=3000, bg=(0.80, 0.76, 0.70), exposure=0.0, key=(-0.6, -1.0, 1.1), key_power=2.2e6, center=(0, 0, 0), sweep=True):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in [i.identifier for i in sc.view_settings.bl_rna.properties['look'].enum_items_static] else 'None'
    sc.unit_settings.scale_length = 0.001
    sc.view_settings.exposure = exposure
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (*bg, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.35
    cx, cy, cz = center
    # floor + backdrop sweep
    if sweep:
        n = 64; ys = np.linspace(-size / 2, size / 2, n)
        prof = []
        for t in np.linspace(0, 1, 40):
            prof.append((cy + 250 + 600 * math.sin(t * math.pi / 2), floor_z + 600 * (1 - math.cos(t * math.pi / 2))))
        prof = [(cy - size, floor_z), (cy + 250, floor_z)] + prof[1:] + [(cy + 850, floor_z + 2500)]
        V, F = [], []
        xs = [cx - size, cx + size]
        for i, (y, z) in enumerate(prof):
            for x in xs:
                V.append((x, y, z))
        for i in range(len(prof) - 1):
            F.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        mesh('floor', V, F, color=bg, rough=0.95)
    def area(name, loc, power, sizem, color=(1, 0.97, 0.93)):
        ld = bpy.data.lights.new(name, 'AREA'); ld.energy = power; ld.size = sizem; ld.color = color
        ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob)
        ob.location = loc
        d = mathutils.Vector(center) - mathutils.Vector(loc)
        ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
        return ob
    k = np.array(key, float); k /= np.linalg.norm(k)
    area('key', tuple(np.array(center) + k * 900), key_power, 700)
    f = np.array([1.0, -0.6, 0.5]); f /= np.linalg.norm(f)
    area('fill', tuple(np.array(center) + f * 1000), key_power * 0.35, 900, color=(0.93, 0.96, 1.0))
    r = np.array([0.3, 1.0, 1.2]); r /= np.linalg.norm(r)
    area('rim', tuple(np.array(center) + r * 900), key_power * 0.3, 500)

def camera(eye, target, lens=85, sensor=36):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new('cam'); cd.lens = lens; cd.sensor_width = sensor; cd.clip_start = 5; cd.clip_end = 20000
    ob = bpy.data.objects.new('cam', cd); sc.collection.objects.link(ob)
    ob.location = eye
    d = mathutils.Vector(target) - mathutils.Vector(eye)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = ob
    return ob

def render(out, size=(900, 900), samples=64):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = size; sc.render.resolution_percentage = 100
    sc.cycles.samples = samples
    sc.render.filepath = out
    sc.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)
    return out

def look(eye_dir, target, dist, lens=85):
    e = np.array(eye_dir, float); e /= np.linalg.norm(e)
    return camera(tuple(np.array(target) + e * dist), target, lens)
