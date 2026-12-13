"""Blender cloth helpers (scene in metres; inputs in mm)."""
import numpy as np, bpy
S = 0.001

def cloth_object(name, init, rest, F, pin=None):
    import brender as B
    ob = B.mesh(name, init * S, F)
    ob.shape_key_add(name='Basis')
    k = ob.shape_key_add(name='rest'); k.data.foreach_set('co', (rest * S).astype(np.float32).ravel())
    k.value = 0.0
    if pin is not None:
        g = ob.vertex_groups.new(name='pin')
        idx = np.nonzero(pin > 0)[0]
        for i in idx:
            g.add([int(i)], float(pin[i]), 'REPLACE')
    return ob

def setup_cloth(ob, pressure, nf, tension=40, bend=0.05, mass=0.0002, quality=16, self_col=True, ramp=0.5,
                shrink=0.0, pin=False, pin_stiff=1.0, comp=None):
    mod = ob.modifiers.new('cloth', 'CLOTH'); s = mod.settings; c = mod.collision_settings
    s.quality = quality; s.mass = mass; s.air_damping = 2.0
    s.tension_stiffness = tension; s.compression_stiffness = tension if comp is None else comp; s.shear_stiffness = tension * 0.3
    s.bending_stiffness = bend
    s.tension_damping = s.compression_damping = 8; s.shear_damping = 8; s.bending_damping = 0.5
    s.rest_shape_key = ob.data.shape_keys.key_blocks['rest']
    s.use_pressure = True; s.target_volume = 0.0; s.pressure_factor = 1.0
    s.uniform_pressure_force = pressure * 0.15; s.keyframe_insert('uniform_pressure_force', frame=1)
    s.uniform_pressure_force = pressure; s.keyframe_insert('uniform_pressure_force', frame=max(2, int(nf * ramp)))
    if shrink:
        s.shrink_min = shrink
    if pin:
        s.vertex_group_mass = 'pin'; s.pin_stiffness = pin_stiff
    c.distance_min = 0.001; c.collision_quality = 4
    c.use_self_collision = self_col; c.self_distance_min = 0.0012; c.self_friction = 5
    mod.point_cache.frame_start = 1; mod.point_cache.frame_end = nf
    return mod

def collider(ob, thick=0.0006, friction=8):
    ob.modifiers.new('col', 'COLLISION'); ob.collision.thickness_outer = thick; ob.collision.cloth_friction = friction
    ob.collision.use_culling = False
    return ob

def run(nf, obs, every=None):
    import time
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, nf
    t = time.time()
    for f in range(1, nf + 1):
        sc.frame_set(f)
        if every and f % every == 0:
            print('frame', f, round(time.time() - t, 1), 's', flush=True)
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for ob in obs:
        ev = ob.evaluated_get(dg); me = ev.to_mesh()
        X = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', X)
        out.append(X.reshape(-1, 3).astype(float) / S); ev.to_mesh_clear()
    return out
