import sys, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import phonecheck as PC
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
tags = sys.argv[1:]
fig, axs = plt.subplots(1, len(tags), figsize=(7 * len(tags), 7))
for ax, t in zip(np.atleast_1d(axs), tags):
    npz, pjf = W + f'lounge_{t}.npz', W + f'press_{t}.json'
    face, win, roll, V = PC.points(npz, pjf)
    sl = np.abs(V[:, 0]) < 4
    ax.plot(V[sl, 1], V[sl, 2], 'k.', ms=1)
    ax.plot(win[:, 0], win[:, 1], 'r.', ms=1)
    p = PC.phone_pose(face, win, roll)
    B, dd, nf = np.array(p['B']), np.array(p['d']), np.array(p['nf'])
    for off in (0, 10.5):
        a, b = B + nf * off, B + nf * off + dd * 150.5
        ax.plot([a[0], b[0]], [a[1], b[1]], 'b-')
    ax.plot(*p['contact'], 'go')
    ax.set_aspect('equal'); ax.grid(alpha=0.3)
    ax.set_title(f"{t}: angle {np.degrees(p['alpha']):.0f}, gap {p['gap']:.1f}, above {p['overhang']:.0f}")
plt.tight_layout(); plt.savefig(W + 'profile_' + '_'.join(tags) + '.png', dpi=55)
