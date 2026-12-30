"""Shared map, axis and style definitions for the reach profiles."""
from pathlib import Path
import os,csv,json,numpy as np
os.chdir(Path(__file__).resolve().parent)
basins={r['properties']['system']:r for r in json.load(open('inputs/Basins.geojson'))['features']}
routes=np.load('inputs/routes.npz')
names=list(dict.fromkeys(r['system'] for r in csv.DictReader(open('inputs/segments.csv',encoding='utf-8-sig'))))
def runs(v):return np.where(np.diff(np.r_[False,v,False].astype(int))!=0)[0].reshape(-1,2)
def parts(feat):
    g=feat['geometry']
    return g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]

import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib import patheffects as pe
from matplotlib.collections import PolyCollection
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
from matplotlib.backends.backend_pdf import PdfPages
ink='#112f48';mid='#496577';mut='#859ca8'; grid='#dbe4e8'
reinforce='#90cfc0';cancel='#fac39c';green='#00786d';red='#ad401b'
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':9.5,'pdf.fonttype':42,'svg.fonttype':'none',
 'text.color':ink,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,
 'axes.edgecolor':mut,'axes.linewidth':.65,'xtick.major.width':.65,'ytick.major.width':.65,
 'xtick.major.size':2.6,'ytick.major.size':2.6,'hatch.linewidth':.54,'lines.solid_capstyle':'round',
 'path.simplify':True,'path.simplify_threshold':.06,'savefig.facecolor':'white','axes.unicode_minus':True})

world=json.load(open('inputs/world.json'))['features']
def xyproj(x,y):
    # Equal Earth on the sphere
    t=np.arcsin(np.sqrt(3)/2*np.sin(np.deg2rad(y)));u=t*t
    return np.deg2rad(x)*2*np.sqrt(3)/3*np.cos(t)/(1.340264-.243318*u+u**3*(.006251+.034164*u)), t*(1.340264-.081106*u+u**3*(.000893+.003796*u))
def mapxy(r):
    return np.column_stack(xyproj(*np.array(r).T[:2]))
def polygons(fs):
    out=[]
    for feat in fs:
        if feat['properties'].get('NAME','')=='Antarctica':continue
        for poly in parts(feat):
            if np.max(np.array(poly[0])[:,1])<-60:continue
            p=mapxy(poly[0])
            if max(np.ptp(p,axis=0))>.001:out.append(p)
    return out
land=polygons(world)
borders=polygons(list(basins.values()))
def make(w,h):
    global fig,W,H
    W=w;H=h;fig=plt.figure(figsize=(W/72,H/72))
def axes(x,y,w,h):
    return fig.add_axes([x/W,1-(y+h)/H,w/W,h/H])
def txt(x,y,t,sz=10,c=ink,b=False,ha='left',**kw):
    return fig.text(x/W,1-y/H,t,color=c,weight='bold' if b else 'normal',fontsize=sz,ha=ha,va='center',**kw)
def line(x1,y1,x2,y2,c=ink,lw=1,**kwargs):
    fig.add_artist(Line2D([x1/W,x2/W],[1-y1/H,1-y2/H],transform=fig.transFigure,color=c,lw=lw,**kwargs))
def square(x,y,col,hat=False):
    fig.add_artist(Rectangle((x/W,1-(y+4.5)/H),16/W,9/H,fc=col,ec='#96a7b0' if hat else 'none',hatch='////' if hat else None,lw=.35))
def badge(x,y,num,sz):
    txt(x,y,str(num),sz,'white',True,'center',bbox=dict(boxstyle='circle,pad=.20',facecolor=ink,edgecolor='none'))
def mapdraw(ax):
    ax.axis('off');ax.set_aspect('equal');ax.set_xlim(-2.77,2.77);ax.set_ylim(-1.105,1.35)
    ax.add_collection(PolyCollection(land,facecolor='#ebece7',edgecolor='#cfcec7',lw=.24,zorder=1))
    ax.add_collection(PolyCollection(borders,facecolor='#bfdce5',edgecolor='#7197a8',lw=.48,zorder=2))
    locs=[(-70,54),(-143,30),(-91,-5),(-20,-9),(-88,-38),(-7,16),(60,-29),(4,66),(10,39),(123,66),(153,50),(149,25),(140,2)]
    for i,n in enumerate(names,1):
        p=mapxy(routes[n]);a,b=p[len(p)//2];xx,yy=xyproj(*locs[i-1])
        ax.plot(*p.T,lw=.77,color='#14516c',path_effects=[pe.withStroke(linewidth=1.29,foreground='white')],zorder=4)
        ax.annotate(str(i),xy=(a,b),xytext=(xx,yy),ha='center',va='center',size=6.35,color='white',weight='bold',
            bbox=dict(boxstyle='circle,pad=.22',fc=ink,ec='white',lw=.66),
            arrowprops=dict(arrowstyle='-',color='#36596e',lw=.55,shrinkA=0,shrinkB=.3),zorder=5)
    return ax
def distfmt(v):return f'{v:,.0f}'
def ampformat(y):return f'{y:.3f}' if y<1 else f'{y:.2f}'
def gapspans(f):
    x=f['x']
    for a,b in runs(~f['ok']):
        yield (x[a]+x[a-1])/2 if a else 0,(x[b-1]+x[b])/2 if b<len(x) else x[-1]
def ticks(end,nmax):
    if nmax<=5:
        candidates=[500,600,700,750,800,900,1000,1200,1500,2000]
        res=[]
        for a in candidates:
            u=np.arange(a,end,a);u=u[u<end*.80]
            if len(u)+2>nmax or not len(u):continue
            pref=0 if a in [500,1000,1500] else (.35 if a==750 else .58)
            res.append((pref+.55*(nmax-2-len(u))+abs(end/a-1-len(u))*.38, np.r_[0,u,end]))
        return min(res,key=lambda t:t[0])[1]
    step=500 if end<3400 else 1000
    u=np.arange(step,end,step);u=u[u<end*.887]
    return np.r_[0,u,end]
