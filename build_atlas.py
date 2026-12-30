"""Build a self-contained English atlas using only the published figure tables."""
from pathlib import Path
import csv,json,os,math
import numpy as np
os.chdir(Path(__file__).resolve().parent)
def read(name):
    with open(name+'.csv',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def num(s):
    if s in ['True','False']:return s=='True'
    if s in ('','nan'):return None
    try:return int(s)
    except ValueError:pass
    try:return float(s)
    except ValueError:return s
def parse(name):return [{k:num(v) for k,v in row.items()} for row in read('data/'+name)]
one,two,three,four,five,cycle,coverage=map(parse,['Fig1','Fig2','Fig3','Fig4','Fig5','Fig4_cycle','Coverage'])
segments=read('inputs/segments')
assert len(segments)==len(coverage)==125 and len(two)==87 and len(three)==72
rivers=[]
for a in one:
    i=a['ID']
    d=next(o for o in four if o['ID']==i)
    e=next(o for o in five if o['ID']==i)
    assert a['system']==d['system']==e['River'] and abs(a['combined_Gt']-d['net_Gt'])<1e-6
    assert abs(e['Projection_pct'])<=e['Amplitude_ratio_pct']+1.e-8
    rivers.append({**a,**d,**e})
assert sum(d['paired'] for d in rivers)==87 and sum(d['available'] for d in rivers)==124
assert sum(d['delta_Gt']>0 for d in rivers)==8 and sum(q['interference_pct']>0 for q in two)==56
for q in coverage:
    meta=segments[q['seg']]
    assert q['system']==meta['system'] and q['reach']==int(meta['reach'])
    q.update(up=meta['up'],down=meta['down'])
    if q['coverage']=='RC':
        pair=next(p for p in two if p['seg']==q['seg'])
        q.update({k:pair[k] for k in ('phase_deg','K','interference_pct','supported')})
def project(xy):
    lon,lat=np.deg2rad(np.array(xy)[:,:2].T)
    t=np.arcsin(np.sqrt(3)/2*np.sin(lat));u=t*t
    x=lon*2*np.sqrt(3)/3*np.cos(t)/(1.340264-.243318*u+u**3*(.006251+.034164*u))
    y=t*(1.340264-.081106*u+u**3*(.000893+.003796*u))
    return np.column_stack([500+x*179,247-y*179])
def simplify(p,threshold):
    if len(p)<3:return p
    a,b=p[0],p[-1];r=b-a;v=p-a
    distances=np.linalg.norm(v-np.clip((v@r)/(r@r+1e-18),0,1)[:,None]*r,axis=1)
    k=distances.argmax()
    if distances[k]<=threshold:return p[[0,-1]]
    return np.vstack((simplify(p[:k+1],threshold)[:-1],simplify(p[k:],threshold)))
def path(p,t):
    a=simplify(p,t)
    return 'M'+' '.join('%.1f,%.1f'%tuple(e) for e in a)
def draw(ft,t):
    g=ft['geometry'];pp=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    return ''.join(path(project(p[0]),t)+'Z' for p in pp if np.max(np.array(p[0])[:,1])>-60 and np.ptp(np.asarray(p[0])[:,0])>.12)
base=''.join(draw(g,.42) for g in json.load(open('inputs/world.json'))['features'] if g['properties'].get('NAME')!='Antarctica')
b={f['properties']['system']:draw(f,.14) for f in json.load(open('inputs/Basins.geojson'))['features']}
geo=[];profiles=[]
with np.load('data/Profiles.npz') as db,np.load('inputs/routes.npz') as rt:
    for d in rivers:
        k=d['system'];p=project(rt[k]);geo.append([b[k],path(p,.10),*p[len(p)//2].round(2).tolist()])
        x,ok,r,c,z=[db["%02d_"%d['ID']+v] for v in ('x','ok','R','C','RC')]
        # Preserve each change in grid-cell amplitudes and both edges of every masked interval.
        mat=np.round(np.abs(np.c_[r,c,z])*1000,8)
        change=np.r_[True,np.any(np.diff(np.nan_to_num(mat,nan=-1),axis=0)!=0,axis=1)]
        keep=change|np.r_[change[1:],True]
        profiles.append([[round(float(x[ix]),4),*(mat[ix].tolist() if ok[ix] else [None]*3)] for ix in np.where(keep)[0]])
data={'basins':rivers,'reaches':coverage,'case':three,'cycles':cycle,'land':base,'geo':geo,'profiles':profiles}
s=Path('template.html').read_text().replace('/*STYLE*/',Path('atlas.css').read_text()).replace('/*APP*/',Path('atlas.js').read_text())
j=json.dumps(data,allow_nan=False,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')
Path('index.html').write_text(s.replace('/*DATA*/',j))
for name,group in [('Basin_summary',rivers),('Reach_summary',coverage)]:
    keys=list(dict.fromkeys(k for q in group for k in q))
    with open('data/'+name+'.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,keys);w.writeheader();w.writerows(group)
print('Atlas:',len(rivers),'basins,',len(coverage),'reaches,',sum(map(len,profiles)),'profile vertices')
