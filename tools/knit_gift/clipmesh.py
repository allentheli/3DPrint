"""Cut a triangle mesh exactly along the zero line of a per-vertex value f: keeps f >= 0.
Per-vertex arrays in attrs are interpolated onto the new boundary vertices."""
import numpy as np

def clip(V, F, f, attrs):
    V = list(map(tuple, V)); A = [list(map(lambda r: np.asarray(r), a)) for a in attrs]
    out, cache = [], {}
    def cut(i, j):
        key = (min(i, j), max(i, j))
        if key in cache:
            return cache[key]
        t = f[i] / (f[i] - f[j])
        V.append(tuple(np.asarray(V[i]) * (1 - t) + np.asarray(V[j]) * t))
        for a in A:
            a.append(a[i] * (1 - t) + a[j] * t)
        cache[key] = len(V) - 1
        return cache[key]
    for tri in F:
        s = f[tri] >= 0
        n = s.sum()
        if n == 3:
            out.append(tri); continue
        if n == 0:
            continue
        k = int(np.argmax(s if n == 1 else ~s))       # the odd vertex
        a, b, c = tri[k], tri[(k + 1) % 3], tri[(k + 2) % 3]
        ab, ac = cut(a, b), cut(a, c)
        if n == 1:                                     # only a is kept
            out.append([a, ab, ac])
        else:                                          # a is dropped, b and c kept
            out.append([ab, b, c]); out.append([ab, c, ac])
    return np.array(V), np.array(out), [np.array(a) for a in A]
