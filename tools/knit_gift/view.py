"""Clay render of a sim npz from given view directions."""
import sys, numpy as np, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import brender as B
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
f = sys.argv[1]; dist = float(sys.argv[2]); out = sys.argv[3]
d = np.load(W + f); V, F = d['V'].copy(), d['F']
V[:, 2] -= V[:, 2].min()
c = (V.min(0) + V.max(0)) / 2; c[2] = V[:, 2].max() * 0.4
from PIL import Image
ims = []
for k, dv in enumerate(sys.argv[4:]):
    dv = [float(x) for x in dv.split(',')]
    B.reset(); B.studio(center=tuple(c))
    B.mesh('m', V, F, color=(0.42, 0.47, 0.36), rough=0.9)
    B.look(dv, tuple(c), dist, lens=70)
    p = W + f'_v{k}.png'; B.render(p, (600, 600), 32); ims.append(Image.open(p))
s = Image.new('RGB', (600 * len(ims), 600))
for k, im in enumerate(ims): s.paste(im, (600 * k, 0))
s.save(W + out)
