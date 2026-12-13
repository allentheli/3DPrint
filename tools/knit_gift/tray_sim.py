"""Cushion tray, pass 1: a small two-panel knit bag inflated on the table (flat start, gravity, pressure)."""
import sys, json, numpy as np, bpy, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brender as B, clothlib as C
from bag import bag
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
cfg = dict(tag='a', TW=152.0, TL=124.0, res=3.0, P=8.0, TEN=40.0, COMP=1.5, BEND=0.3, NF=130, mass=0.0002, FD=0.0, seed=2)
for a in sys.argv[1:]:
    k, v = a.split('=', 1); cfg[k] = type(cfg[k])(v)
B.reset()
b = bag(cfg['TW'], cfg['TL'], cfg['res'])
rest = b['rest'].copy(); rest[:, 1] -= cfg['TL'] / 2
init = rest.copy(); init[:, 2] *= 8.0
rng = np.random.default_rng(cfg['seed']); init[:, 2] += rng.normal(0, 0.12, len(init)) * (b['panel'] != 0)
init[:, 2] -= init[:, 2].min() - 1.5
ob = C.cloth_object('tray', init, init, b['F'])
mod = C.setup_cloth(ob, cfg['P'], cfg['NF'], tension=cfg['TEN'], bend=cfg['BEND'], ramp=0.55, comp=cfg['COMP'], mass=cfg['mass'])
mod.settings.fluid_density = cfg['FD']
bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, 0)); C.collider(bpy.context.object)
X, = C.run(cfg['NF'], [ob], every=40)
c = (np.abs(X[:, 0]) < 10) & (np.abs(X[:, 1]) < 10)
print(cfg['tag'], 'extents', np.round(X.max(0) - X.min(0), 1), 'center thickness', round(X[c, 2].max() - X[c, 2].min(), 1))
np.savez_compressed(W + f"tray_{cfg['tag']}.npz", V=X, F=b['F'], uv=b['uv'], panel=b['panel'], cfg=json.dumps(cfg))
