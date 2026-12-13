"""list a Bambu project's plates, objects, their bounds on the bed and their settings"""
import sys, re, zipfile, numpy as np
z = zipfile.ZipFile(sys.argv[1])
top = z.read('3D/3dmodel.model').decode(); cfg = z.read('Metadata/model_settings.config').decode()
subs = {}
for n in z.namelist():
    if n.startswith('3D/Objects/'):
        s = z.read(n).decode()
        for m in re.finditer(r'<object id="(\d+)"[^>]*>(.*?)</object>', s, re.S):
            v = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', m.group(2)), float)
            subs[(n, m.group(1))] = v
objs = {}
for m in re.finditer(r'<object id="(\d+)"[^>]*type="model">\s*<components>(.*?)</components>', top, re.S):
    pts = []
    for c in re.finditer(r'p:path="/([^"]+)" objectid="(\d+)"[^>]*transform="([^"]+)"', m.group(2)):
        t = np.array(c.group(3).split(), float)
        pts.append(subs[(c.group(1), c.group(2))] + t[9:12])
    objs[m.group(1)] = np.concatenate(pts)
for pm in re.finditer(r'<plate>(.*?)</plate>', cfg, re.S):
    pid = re.search(r'plater_id" value="(\d+)', pm.group(1)).group(1); pn = re.search(r'plater_name" value="([^"]*)', pm.group(1)).group(1)
    print(f'plate {pid}: {pn}')
    for oid in re.findall(r'object_id" value="(\d+)"', pm.group(1)):
        ob = re.search(rf'<object id="{oid}">(.*?)</object>', cfg, re.S).group(1)
        name = re.search(r'key="name" value="([^"]+)"', ob).group(1)
        sets = dict(re.findall(r'<metadata key="([a-z_]+)" value="([^"]*)"/>', ob.split('<part')[0]))
        sets.pop('name', None)
        v = objs[oid]; lo, hi = v.min(0), v.max(0)
        x0 = (int(pid) - 1) * 1.2 * 256
        print(f'   {name:14s} x {lo[0]-x0:6.1f}..{hi[0]-x0:6.1f}  y {lo[1]:6.1f}..{hi[1]:6.1f}  z {lo[2]:5.2f}..{hi[2]:6.1f}  {sets}')
