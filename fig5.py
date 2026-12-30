"""Figure 5. Surface-water amplitude along rivers and basin comparisons."""
from style import *
import style as page
import sys
from matplotlib.ticker import NullLocator
from matplotlib import font_manager
W=180/25.4*72
H=617
try:font_manager.findfont('Arial',fallback_to_default=False);family='Arial'
except ValueError:family='Liberation Sans' if 'Liberation Sans' in font_manager.get_font_names() else 'DejaVu Sans'
mpl.rcParams.update({'font.family':family,'font.size':7.2,'axes.linewidth':.40,
    'xtick.major.width':.42,'ytick.major.width':.42,'hatch.linewidth':.35,'pdf.fonttype':42,
    'svg.fonttype':'none','path.simplify':True,'path.simplify_threshold':.042,'lines.solid_capstyle':'butt'})
violet='#83449d';blue='#0577b4';gold='#945313';ochre='#be7d24'
green='#007c73';red='#bd4c25';teal='#97d1c5';orange='#f6b48e'
light='#d3dfe5';band='#f2f6f8'
rdash=(0,(4.3,2.05));cdash=(0,(1.85,1.36))
from compute import read
rows=[{k: v if k=='River' else int(v) if k=='ID' else float(v) for k,v in q.items()} for q in read('Fig5','data')]
Z={}
with np.load('data/Profiles.npz') as db:
    for row in rows:
        i=row['ID'];assert names[i-1]==row['River']
        z={k[3:]:db[k] for k in db.files if k.startswith(f'{i:02}_')}
        z['g']=row['G_Gt'];Z[i]=z
        np.testing.assert_allclose(z['R']+z['C'],z['RC'],atol=1e-10)
        np.testing.assert_allclose(abs(z['RC'])-abs(z['R']),z['delta'],atol=1e-10)
# Per-cell mass amplitude in milligigatonnes (10^-3 Gt).
upper=[12,2,90,30,5,72,45,25,14,28,11,44,26]
span=[2,.2,3,1.2,3,3,1.2,3.5,.15,1.6,1.2,16,24]
def draw_sample(x,y,clr,style,label,wt=1.15):
    line(x,y,x+11.5,y,clr,wt,ls=style)
    txt(x+14.1,y,label,7.25,clr if clr!=ochre else gold,True)
def swatch(x,y,fc,ec=None):
    page.fig.add_artist(Rectangle((x/W,1-(y+2.35)/H),8.2/W,4.7/H,fc=fc,ec=ec or 'none',lw=.37,hatch='////' if ec else None))
def heading(x,y,letter):
    txt(x,y,'('+letter+')',9.5,ink,True)
def marker(x,y,num):
    page.fig.add_artist(mpl.patches.Ellipse((x/W,1-y/H),9.25/W,9.25/H,
        facecolor=ink,edgecolor='none',transform=page.fig.transFigure))
    txt(x,y+.05,str(num),6.3,'white',True,'center')
def profile(i,left,top,width):
    z=Z[i];x=z['x'];g=z['g'];n=names[i-1]
    ok=z['ok'];r,c,a=[np.abs(z[k])*1e3 for k in ('R','C','RC')]
    d=(a-r);M=upper[i-1];B=span[i-1]
    assert np.nanmax(np.r_[r,c,a])<M and np.nanmax(np.abs(d))<B
    lo=left+17.0;wi=width-24.8
    marker(lo+1.3,top+5,i)
    txt(lo+8.5,top+5,n,8.25 if i!=13 else 7.95,ink,True)
    # Upper reference for the entire basin. The interval between ranges is omitted.
    au=axes(lo,top+16.9,wi,11.1)
    au.set_xlim(0,x[-1]);au.set_ylim(12,255);au.set_yscale('log');au.set_xticks([])
    au.yaxis.set_minor_locator(NullLocator());au.set_yticks([])
    au.spines[:].set_visible(False)
    ln=au.axhline(g,color=ochre,lw=.9,zorder=3)
    ln.set_gid(f'Basin_TWS_{i:02d}')
    au.annotate(f'{g:.2f} Gt',(.968,g),xycoords=('axes fraction','data'),xytext=(0,1.35),
          textcoords='offset points',ha='right',va='bottom',fontsize=7.1,weight='bold',color=gold,zorder=4)
    for offset in (0.,1.95):line(lo-1.55,top+28.6+offset,lo+1.55,top+27.3+offset,mid,.59)
    ax=axes(lo,top+32.5,wi,36.1)
    dd=axes(lo,top+74.6,wi,14.6)
    for aa in [ax,dd]:
        aa.spines[['top','right']].set_visible(False)
        aa.spines['left'].set_color('#72909e');aa.spines['bottom'].set_color('#a4bac4')
        aa.set_xlim(x[0],x[-1])
        aa.set_axisbelow(True)
        aa.tick_params(axis='both',labelsize=6.85,pad=1.7,length=1.7)
        for p,q in gapspans(z):
            aa.axvspan(p,q,facecolor='#f2f5f7',hatch='////',edgecolor='#92a5af',lw=0,zorder=.7)
    ax.set_ylim(0,M);ax.set_xticks([])
    ax.set_yticks([0,M/2,M],[f'{v:g}' for v in (0,M/2,M)])
    ax.grid(axis='y',color=light,lw=.37)
    for sign,fill in [(a>=r,teal),(a<r,orange)]:
        ax.fill_between(x,r,a,where=sign,color=fill,lw=0,interpolate=True,zorder=1)
    for tag,series,col,ww,ls,order in [('Combined',a,ink,1.33,'-',3),('Reservoirs',r,violet,.84,rdash,4),('Channels',c,blue,.85,cdash,5)]:
        ln=ax.plot(x,series,color=col,lw=ww,ls=ls,zorder=order,solid_joinstyle='round',dash_joinstyle='round',
              path_effects=[] if tag=='Combined' else [pe.withStroke(linewidth=ww+.27,foreground='white')])[0]
        ln.set_gid(f'{tag}_{i:02d}')
    dd.set_ylim(-B,B)
    dd.set_yticks([-B,B],[f'−{B:g}',f'+{B:g}'])
    dd.tick_params(axis='y',labelsize=6.65)
    vs=ticks(x[-1],4 if wi>93 else 3)
    dd.set_xticks(vs,[str(round(v)) for v in vs])
    dd.axhline(0,color='#748d98',lw=.43,zorder=1.3)
    for inc,color,fill in [(True,green,teal),(False,red,orange)]:
        sel=d>=0 if inc else d<0
        dd.fill_between(x,0,d,where=sel,color=fill,lw=0,interpolate=True,zorder=1)
        ln=dd.plot(x,np.where(sel,d,np.nan),lw=.65,color=color,zorder=2)[0]
        ln.set_gid(f'Delta_{"gain" if inc else "loss"}_{i:02d}')
def top_part():
    heading(2.8,8.7,'a')
    for j,i in enumerate([1,8,10,11]):profile(i,7+j*125.0,3.8,124.1)
    for j,i in enumerate([2,3]):profile(i,5.4,107.1+j*103,105.6)
    for j,i in enumerate([9,12]):profile(i,399.5,107.1+j*103,108.1)
    for j,i in enumerate([5,4,7,6,13]):profile(i,2+j*101.1,313.4,100.65)
    draw_sample(113.5,114.3,ink,'-','Reservoirs + channels',1.6)
    draw_sample(209.3,114.3,violet,rdash,'Reservoirs',1.12)
    draw_sample(269.9,114.3,blue,cdash,'Channels',1.08)
    draw_sample(324.5,114.3,ochre,'-','Basin TWS',1.05)
    txt(W/2,127.4,'Basin TWS from JPL GRACE-FO (Gt)     2023–2025',7.3,mid,False,'center')
    mapdraw(axes(111.7,135.2,286,128.2))
    txt(W/2,271.5,'Distance downstream (km)     Annual amplitude per 0.5° cell (10$^{-3}$ Gt)',7.65,ink,True,'center')
    swatch(132,284.4,teal);txt(143.3,284.4,'Increase',7.15,green,True)
    swatch(190,284.4,orange);txt(201.3,284.4,'Decrease',7.15,red,True)
    swatch(253,284.4,'#f2f5f7','#92a5af');txt(264,284.4,'Outside basin or land mask',7.05,mid)
    txt(W/2,297.7,'ΔA = combined amplitude − reservoir-only amplitude (10$^{-3}$ Gt)',7.25,ink,False,'center')
def bottom_part():
    y=427.8
    timecolor='#133950';fieldcolor='#814294';barcolor='#3c7fa4'
    heading(2.7,y,'b');heading(250.5,y,'c');heading(365,y,'d')
    # Marker sizes, fonts and line weights are set in points at 180 mm print width.
    txt(20,y,'Basin',7.8,ink,True)
    line(92,y,92,y,timecolor,0,marker='o',ms=5.1,mfc='white',mec=timecolor,mew=1.05)
    txt(98,y,'Temporal, $I_T$',7.6,timecolor,True)
    line(153,y,153,y,fieldcolor,0,marker='D',ms=4.25,mfc=fieldcolor,mec=fieldcolor,mew=.42)
    txt(159,y,'Spatial, $I_G$',7.6,fieldcolor,True)
    txt(270,y,'Amplitude ratio',7.7,ink,True)
    txt(383.3,y,'Offsetting',7.6,red,True)
    txt(504.5,y,'Reinforcing',7.6,green,True,'right')
    # Identical length per percentage point in c and d.
    scale=2.61
    y0=437.45;hh=150.95
    a,b,c=[axes(x,y0,w,hh) for x,w in [(80.2,159.6),(251.0,38.3*scale),(365,54.5*scale)]]
    for q in (a,b,c):
        q.set_ylim(12.5,-.5);q.set_axisbelow(True);q.spines[:].set_visible(False)
        q.set_yticks([]);q.xaxis.grid(True,color='#cbdbe2',lw=.44)
        q.tick_params(axis='x',pad=3,length=0,labelsize=7.25)
        for j in range(0,13,2):q.axhspan(j-.49,j+.49,lw=0,fc=band,zorder=-1)
    a.set_xlim(-136,86);a.set_xticks([-100,-50,0,50])
    b.set_xlim(0,38.3);b.set_xticks([0,10,20,30])
    c.set_xlim(-37.45,17.05);c.set_xticks([-30,-20,-10,0,10])
    a.axvline(0,lw=.60,color='#708a99',zorder=1.6)
    b.axvline(0,lw=.55,color='#6a879a',zorder=1.8)
    c.axvline(0,lw=.65,color=ink,zorder=1.8)
    def number(v,sign=True):
        return (f'{v:+.2f}' if sign else f'{v:.2f}').replace('-','−')
    for j,row in enumerate(rows):
        i=row['ID'];n=row['River'];at,ag,ratio,project=[row[k] for k in ('IT_pct','IG_pct','Amplitude_ratio_pct','Projection_pct')]
        ymid=y0+hh*(j+.5)/13
        txt(11.2,ymid,f'{i:02d}',7.0,mid,False,'right')
        txt(15.45,ymid,n,7.55,ink)
        bg=band if j%2==0 else 'white'
        txtbox=dict(boxstyle='square,pad=0.03',fc=bg,ec='none')
        offset=np.sqrt(max(0.,5.7**2-((at-ag)*159.6/222.)**2))*.5/(hh/13)
        a.plot([at,ag],[j-offset,j+offset],color='#95a9b5',lw=1.18,zorder=2)[0].set_gid(f'Pair_{i:02d}')
        for value,dy,col,mk,ms,side,key in [(at,-offset,timecolor,'o',4.6,at<ag,'Temporal'),(ag,offset,fieldcolor,'D',3.7,ag<at,'Spatial')]:
            obj=a.plot(value,j+dy,marker=mk,mfc='white' if mk=='o' else col,mec=col if mk=='o' else bg,ms=ms,mew=1.02 if mk=='o' else .34,zorder=3.5)[0]
            obj.set_gid(f'{key}_{i:02d}')
            a.annotate(number(value),(value,j),xytext=(-4.25 if side else 4.25,0),textcoords='offset points',
                ha='right' if side else 'left',va='center',color=col,fontsize=7.15,bbox=txtbox,zorder=4)
        for q,v,col,key in ((b,ratio,barcolor,'Ratio'),(c,project,green if project>0 else red,'Projection')):
            q.barh(j,v,height=.53,fc=col,lw=0,zorder=2.5)[0].set_gid(f'{key}_{i:02d}')
            q.annotate(number(v,q is c),(v,j),xytext=(2.7 if v>=0 else -2.7,0),textcoords='offset points',
                  ha='left' if v>=0 else 'right',va='center',color=ink if q is b else ('#00685f' if v>0 else '#a93d17'),fontsize=7.35,bbox=txtbox)
    for ax,tit in zip((a,b,c),('Reservoir–channel interference (%)','Surface water / TWS (%)','Projection onto GRACE TWS (%)')):
        ax.set_xlabel(tit,fontsize=7.45,labelpad=5.25)
def build(preview=False):
    make(W,H);top_part();bottom_part()
    fig=page.fig;fig.canvas.draw()
    fig.savefig('figures/Fig5_preview.png',dpi=141)
    if not preview:
        fig.savefig('figures/Fig5.pdf',metadata={'Title':'Figure 5','Creator':'Matplotlib'},dpi=350)
        fig.savefig('figures/Fig5.png',dpi=600)
        fig.savefig('figures/Fig5.svg',dpi=300)
    plt.close(fig)
if __name__=='__main__':build('preview' in sys.argv)
