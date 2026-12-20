"""A smaller (or bigger) copy of the stand's inputs (Allen, 2026-12-20: "the stand is kind of big, anyway we can make it a
little smaller?"). The simulated cloth, the back bolster and the pressed photo plate are scaled about the table's
centre (x = y = 0, z = 0), so the pillow keeps its exact shape; what is not part of the pillow keeps its size:
  - the knit stitches (5.4 x 3.9 mm): the knit coordinates are scaled too, so there are fewer stitches, not smaller ones,
  - the LED puck's pocket, its tunnel and crush ribs, the plug, the light hole and the cable slot (the light is 59 mm),
  - the photo's fit: the recess is the smaller photo plus the same 0.3 mm gap, the same 3 mm ledge behind its border,
    the same 3 mm skin and 2 mm walls, the same lithophane thickness (0.8-3.0 mm).
Writes <src>_<tag>.npz, <extra>_<tag>.npz and <press>_<tag>.json into the work folder and prints the stand_solid.py
and litho.py settings that go with them (every other stand_solid setting as for stand14).
    python scale_stand.py s=0.85 tag=s85 [src=lounge_U1h_iron2.npz extra=bolster_B2.npz press=press_U1h.json]"""
import sys, os, json, numpy as np
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
opt = dict(s=0.85, tag='s85', src='lounge_U1h_iron2.npz', extra='bolster_B2.npz', press='press_U1h.json')
for a in sys.argv[1:]:
    k, v = a.split('=', 1); opt[k] = type(opt[k])(v)
s, tag = opt['s'], opt['tag']

# stand14's settings: the ones that are sizes of the pillow or of the photo scale; everything else stays
FULL = dict(k=8.0, zcut=3.0, rec_r=10.0, win_r=9.0, ch_r=7.0, ch_back=-45.0, puck_lt=19.0, puck_back=-43.0,
            ch_lim_t0=-10.0, ch_lim_n0=-46.5, ch_lim_t1=-45.0, ch_lim_n1=-40.0, flat_mid=25.0, flat_r=40.0,
            flat_inset=12.0, flat_round=4.0, bump_t=28.0, bump_x=45.0)
PW, PH, PR = 152.0, 102.0, 9.7                    # the full-size lithophane (litho.py)


def scaled_name(name):
    b, ext = os.path.splitext(name)
    return f'{b}_{tag}{ext}'


d = dict(np.load(W + opt['src'], allow_pickle=True))
d['uvk'] = (d['uvk'] if 'uvk' in d else d['uv']) * s     # knit coordinates in mm of cloth: same stitch size
d['V'] = d['V'] * s
np.savez_compressed(W + scaled_name(opt['src']), **d)
e = dict(np.load(W + opt['extra'], allow_pickle=True))
e['uvk'] = (e['uvk'] if 'uvk' in e else e['uv']) * s
e['V'] = e['V'] * s
np.savez_compressed(W + scaled_name(opt['extra']), **e)
pj = json.load(open(W + opt['press']))
pj['C'] = (np.array(pj['C']) * s).tolist()
for k in ('s_c', 'depth', 'PW', 'PH', 'PR', 'RC', 'seat_depth'):
    if k in pj['opt']:
        pj['opt'][k] *= s
pj['opt']['scale'] = s
json.dump(pj, open(W + scaled_name(opt['press']), 'w'))

pw, ph = PW * s, PH * s
st = {k: round(v * s, 3) for k, v in FULL.items()}
st.update(rec_w=round(pw + 0.6, 3), rec_h=round(ph + 0.6, 3), win_w=round(pw - 6.0, 3), win_h=round(ph - 6.0, 3),
          ch_w=round(pw + 0.6 - 6.0, 3), ch_h=round(ph + 0.6 - 6.0, 3))
lit = dict(w=round(pw, 3), h=round(ph, 3), r=round(st['rec_r'] - 0.3, 3), iw=round(pw - 6.0, 3), ih=round(ph - 6.0, 3),
           RC=round(250.0 * s, 3), press=scaled_name(opt['press']))
info = dict(scale=s, src=scaled_name(opt['src']), extra=scaled_name(opt['extra']), press=scaled_name(opt['press']),
            stand=st, litho=lit, photo_mm=[round(pw, 1), round(ph, 1)])
json.dump(info, open(W + f'scale_{tag}.json', 'w'), indent=1)
print('stand_solid.py src=%s extra=%s press=%s ' % (info['src'], info['extra'], info['press'])
      + ' '.join(f'{k}={v}' for k, v in st.items()))
print('litho.py ' + ' '.join(f'{k}={v}' for k, v in lit.items()))
print(f'photo {pw:.1f} x {ph:.1f} mm (was {PW:.0f} x {PH:.0f})')
