import sys, os, json, numpy as np, trimesh
W = os.environ.get('KNIT_WORK', 'output/knit-gift/work').rstrip('/') + '/'
d=np.load(W+'lounge_F4.npz'); V,F=d['V'],d['F']
pj=json.load(open(W+'press_U1h.json')); C,e_up,e_n=map(np.array,(pj['C'],pj['e_up'],pj['e_n'])); o=pj['opt']
front=C-o['depth']*e_n; ex=np.array([1.,0,0])
m=trimesh.Trimesh(V,F,process=False)
def rr(w,h,r,n=24):
    pts=[]
    for cx,cy,a0 in [(w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)]:
        for a in np.radians(np.linspace(a0,a0+90,n)): pts.append((cx+r*np.cos(a),cy+r*np.sin(a)))
    return np.array(pts)
out=rr(152.6,102.6,10)
print('front origin', front.round(1), 'e_up', e_up.round(3), 'e_n', e_n.round(3))
for beta in [0,10,20,33.0]:
    # direction: -e_n rotated upward by beta about x (toward horizontal back)
    b=np.radians(beta); s=-e_n*np.cos(b)+e_up*np.sin(b); s/=np.linalg.norm(s)
    P=front+np.outer(out[:,0],ex)+np.outer(out[:,1],e_up)+np.outer(-5.0-out[:,0]**2/500,e_n)
    loc,ri,ti=m.ray.intersects_location(P,np.repeat(s[None],len(P),0),multiple_hits=True)
    dist=np.full(len(P),np.nan); ez=np.full(len(P),np.nan)
    for k in range(len(P)):
        h=loc[ri==k]
        if len(h): dd=(h-P[k])@s; j=np.argmax(dd); dist[k]=dd[j]; ez[k]=h[j,2]
    c=front+np.outer([-5.0],e_n)[0]
    lc,rc,_=m.ray.intersects_location(c[None],s[None],multiple_hits=True)
    dc=((lc-c)@s).max() if len(lc) else np.nan
    print('beta %4.1f dir %s  tunnel length outline %.0f..%.0f (centre %.0f)  exit z %.0f..%.0f  lowest tunnel z inside %.0f'%(beta,s.round(2),np.nanmin(dist),np.nanmax(dist),dc,np.nanmin(ez),np.nanmax(ez),np.nanmin(P[:,2]+np.nan_to_num(dist)*s[2])))
print('back skin distance behind the litho back face (n=-5), along -e_n, rows lt from top to bottom, cols x')
s=-e_n; xs=np.arange(-70,71,14); ts=np.arange(48,-49,-12)
G=np.array([[front[0]+x, *(front[1:]+t*e_up[1:]+(-5-x*x/500)*e_n[1:])] for t in ts for x in xs])
loc,ri,_=m.ray.intersects_location(G,np.repeat(s[None],len(G),0),multiple_hits=True)
D=np.full(len(G),np.nan)
for k in range(len(G)):
    h=loc[ri==k]
    if len(h): D[k]=((h-G[k])@s).max()
D=D.reshape(len(ts),len(xs))
print('      '+' '.join('%5d'%x for x in xs))
for t,row in zip(ts,D): print('%5d '%t+' '.join('%5.0f'%v for v in row))
