import sys, numpy as np, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import phonecheck as PC
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
for t in sys.argv[1:]:
    face, win, roll, V = PC.points(W + f'lounge_{t}.npz', W + f'press_{t}.json')
    p = PC.phone_pose(face, win, roll)
    if p is None:
        print(t, 'no pose'); continue
    wa, wo = win @ p['d'], win @ p['nf']
    g = p['c'] - wo
    lo, hi = wa.min(), wa.max(); span = hi - lo
    parts = [g[(wa >= lo + span * k / 3) & (wa <= lo + span * (k + 1) / 3)].min() for k in range(3)]
    print(t, 'angle %.1f gap bottom/middle/top: %.1f %.1f %.1f  above %.1f  contact z %.0f' % (np.degrees(p['alpha']), *parts, p['overhang'], p['contact'][1]))
