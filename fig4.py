"""Regenerate Fig. 4 and Fig. S2. All dimensions use typographic points at 180 mm width."""
from pathlib import Path
import os, sys, math
import numpy as np
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from matplotlib.ticker import NullLocator
from compute import read,ROOT
os.chdir(ROOT)
W=180/25.4*72
try:font_manager.findfont('Arial',fallback_to_default=False);family='Arial'
except ValueError:family='Liberation Sans' if 'Liberation Sans' in font_manager.get_font_names() else 'DejaVu Sans'
ink='#112f48';mid='#496577';mut='#859ca8';band='#f2f6f8';grid='#cbdbe2';white='#ffffff'
blue='#3c7fa4';green='#007c73';red='#bd4c25';violet='#86509b'
mpl.rcParams.update({'font.family':family,'font.size':7.5,'axes.linewidth':.44,'axes.spines.top':False,'axes.spines.right':False,
 'xtick.major.width':.45,'ytick.major.width':.45,'pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'annual-redistribution-v1',
 'lines.solid_capstyle':'butt','text.color':ink,'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,'axes.edgecolor':mut,
 'savefig.facecolor':'white','axes.unicode_minus':True})
def start(h):
    global H,fig
    H=h;fig=plt.figure(figsize=(W/72,H/72))
def tx(x,y,s,fs=7.6,col=ink,b=False,ha='left',**kw):
    return fig.text(x/W,1-y/H,s,fontsize=fs,color=col,weight='bold' if b else 'normal',ha=ha,va='center',**kw)
def line(x,y,x2,y2,c=ink,lw=.6,**kw):
    fig.add_artist(Line2D([x/W,x2/W],[1-y/H,1-y2/H],transform=fig.transFigure,color=c,lw=lw,**kw))
def dot(x,y,ms,c,ec,lw=.8):
    line(x,y,x,y,c,0,marker='o',ms=ms,mfc=c,mec=ec,mew=lw)
def title(x,y,l,t):
    tx(x,y,'('+l+')',9.55,ink,True)
    tx(x+17.4,y,t,8.25,ink,True)
def axat(x,y,w,h):return fig.add_axes([x/W,1-(y+h)/H,w/W,h/H])
def panel(x,y,w,h,lim,ticks,lab,labels=None):
    ax=axat(x,y,w,h)
    ax.set_ylim(12.5,-.5);ax.set_axisbelow(True);ax.spines[:].set_visible(False);ax.set_yticks([])
    ax.xaxis.grid(True,color=grid,lw=.46);ax.set_xlim(*lim)
    ax.tick_params(axis='x',pad=3.2,length=0,labelsize=7.3)
    ax.set_xticks(ticks,labels)
    ax.set_xlabel(lab,fontsize=7.65,labelpad=5.0)
    for i in range(0,13,2):ax.axhspan(i-.49,i+.49,fc=band,lw=0,zorder=-1)
    if lim[0]<=0:ax.axvline(0,color=ink if lim[0]<-3 else '#6d8c9d',lw=.65 if lim[0]<0 else .43,zorder=1.7)
    return ax
def namelist(data,y0,h):
    for j,r in enumerate(data):
        y=y0+h*(j+.5)/len(data)
        tx(11.1,y,f"{r['ID']:02d}",7.1,mid,False,'right')
        tx(15.4,y,r['system'],7.65)
def label(ax,v,j,s,dx,clr=ink,fs=7.4):
    bg=white if j%2 else band
    return ax.annotate(s,(v,j),xytext=(dx,0),textcoords='offset points',ha='left' if dx>0 else 'right',va='center',
              color=clr,fontsize=fs,bbox=dict(boxstyle='square,pad=0.035',fc=bg,ec='none'),zorder=4)
def bars(ax,rows,key,fmt,col,diverge=False):
    for j,r in enumerate(rows):
        v=r[key];id=r['ID']
        if not np.isfinite(v):
            ax.text(0,j,'No pair',fontsize=7.4,color=mid,ha='center',va='center',style='italic',
              bbox=dict(boxstyle='square,pad=.12',fc=band if j%2==0 else white,ec='none')).set_gid(f'NoPair_{id:02d}')
            continue
        c=(red if v<0 else green) if diverge else col
        bar=ax.barh(j,v,height=.531,fc=c,lw=0,zorder=2.5)[0]
        bar.set_gid(f'{key}_{id:02d}')
        s=format(v,'+.3f' if diverge and 0<abs(v)<.005 else fmt).replace('-','−')
        label(ax,v,j,s,2.7 if v>=0 else -2.7,('#a93d17' if v<0 else '#00685f') if diverge else ink)
def paired(ax,rows):
    for j,r in enumerate(rows):
        a,b=r['sum_Gt'],r['net_Gt']
        diff=(a-b)*207/22
        dy=math.sqrt(max(0,5.8**2-diff**2))*.5/(151.3/13)
        ax.plot([b,a],[j+dy,j-dy],c='#83a1b1',lw=1.28,zorder=2.2)[0].set_gid('Connection_%02d'%r['ID'])
        for v,k,off,delta,fc,ms in [(a,'sum_Gt',4.3,-dy,white,4.95),(b,'net_Gt',-4.05,dy,ink,3.97)]:
            ax.plot(v,j+delta,marker='o',ms=ms,mfc=fc,mec=ink,mew=1.0 if fc==white else .42,zorder=3)[0].set_gid(k+'_%02d'%r['ID'])
            label(ax,v,j,f'{v:.2f}',off,ink,7.35)
def bubble(rows):
    title(2.8,414.8,'f','Temporal cancellation and mass redistribution')
    tx(244,414.8,'Matched mass (Gt)',7.6,ink,True)
    scale=15.7
    for x,mass in [(333,.10),(389,.50),(453,1.00)]:
        dot(x,414.8,scale*math.sqrt(mass),'#65a0bd','#215e82',.72)
        tx(x+scale*math.sqrt(mass)/2+4.0,414.8,f'{mass:.2f}',7.4,ink)
    ax=axat(44,431,460,136)
    ax.set_xscale('log');ax.set_yscale('log')
    ax.set_xlim(2.4,110);ax.set_ylim(18,1250)
    xx=[3,5,10,20,30,50,80,100];yy=[20,50,100,200,500,1000]
    ax.set_xticks(xx,[str(i) for i in xx]);ax.set_yticks(yy,[f'{i:,}' for i in yy])
    for a in (ax.xaxis,ax.yaxis):a.set_minor_locator(NullLocator())
    ax.tick_params(labelsize=7.3,length=2.25,pad=3)
    ax.grid(True,axis='both',color='#d2dfe5',lw=.43);ax.set_axisbelow(True)
    ax.set_xlabel('Temporal cancellation (%)',fontsize=7.8,labelpad=4.45)
    ax.set_ylabel('First mass moment (Gt km)',fontsize=7.8,labelpad=5.0)
    pos={1:(7,0),2:(-7,0),3:(7,0),4:(-8,-7),5:(-8,0),6:(-10,0),7:(-6,-3),
         8:(-7,0),9:(8,0),10:(8,6),11:(6,-1),12:(13,0),13:(-9,0)}
    for v in rows:
        i=v['ID'];x=v['CT_pct'];y=v['moment_Gt_km'];s=v['mean_Gt']*scale**2
        marker=ax.scatter(x,y,s=s,marker='o',facecolor='#65a0bdda',edgecolor='#215e82',lw=.72,zorder=3)
        marker.set_gid('Bubble_%02d'%i)
        dx,dy=pos[i]
        ax.annotate(v['system'],(x,y),xytext=(dx,dy),textcoords='offset points',ha='left' if dx>0 else 'right',
            va='center',fontsize=7.6,zorder=4,color=ink,bbox=dict(boxstyle='square,pad=.04',fc='white',ec='none'))
def finish(name,preview):
    name='figures/'+name
    fig.canvas.draw()
    renderer=fig.canvas.get_renderer()
    for t in fig.findobj(mpl.text.Text):
        if t.get_visible() and t.get_text() and t.get_window_extent(renderer).width>0:
            box=t.get_window_extent(renderer)
            if box.xmin<0 or box.xmax>fig.bbox.width or box.ymin<0 or box.ymax>fig.bbox.height:
                raise ValueError(('label outside page',t.get_text(),box.bounds))
    fig.savefig(name+'_preview.png',dpi=141)
    if not preview:
        fig.savefig(name+'.png',dpi=600)
        fig.savefig(name+'.pdf',metadata={'Title':name,'Creator':'Matplotlib'})
        fig.savefig(name+'.svg')
    plt.close(fig)
def main_figure(data,preview=False):
    start(598)
    y0=20.1;h=151.3
    title(2.6,9,'a','Annual mass amplitude')
    dot(125.5,9,5.1,white,ink,1);tx(131.5,9,'Sum of reach amplitudes',7.5)
    dot(237.0,9,4,ink,ink,.45);tx(242.5,9,'Net amplitude',7.5)
    title(305.6,9,'b','Temporal cancellation')
    namelist(data,y0,h)
    a=panel(82,y0,207,h,(-2.5,19.5),[0,4,8,12,16],'Annual amplitude (Gt)')
    b=panel(306,y0,201.2,h,(0,104),[0,20,40,60,80,100],'Cancellation (%)')
    paired(a,data);bars(b,data,'CT_pct','.1f',red)
    y0=221.6
    title(2.6,210.8,'c','Matched mass')
    title(229,210.8,'d','Centroid separation')
    title(372,210.8,'e','First mass moment')
    namelist(data,y0,h)
    c=panel(82,y0,130.2,h,(0,1.21),[0,.25,.50,.75,1], 'Monthly mean (Gt)',['0','0.25','0.50','0.75','1.00'])
    d=panel(230,y0,126.2,h,(0,1610),[0,400,800,1200],'Mean distance (km)',['0','400','800','1,200'])
    e=panel(372,y0,135.2,h,(0,1078),[0,200,400,600,800,1000],'Monthly mean (Gt km)',['0','200','400','600','800','1,000'])
    bars(c,data,'mean_Gt','.3f',blue);bars(d,data,'distance_km',',.1f',green);bars(e,data,'moment_Gt_km','.1f',violet)
    bubble(data)
    finish('Fig4',preview)
def supplementary(data,preview=False):
    start(213)
    y0=21;h=161.5
    title(2.6,9.3,'a','Within paired reaches')
    title(230.2,9.3,'b','Between available reaches')
    title(379.6,9.3,'c','Spatial norm ratio')
    namelist(data,y0,h)
    a=panel(82,y0,134,h,(-145,145),[-100,-50,0,50,100],'Spatial interference (%)')
    b=panel(231,y0,134,h,(-145,145),[-100,-50,0,50,100],'Spatial interference (%)')
    c=panel(381,y0,125.6,h,(0,105),[0,20,40,60,80,100],'Combined / sum of norms (%)')
    bars(a,data,'within_pct','+.2f',None,True);bars(b,data,'between_pct','+.2f',None,True)
    bars(c,data,'norm_ratio_pct','.1f','#235d7c')
    finish('FigS2',preview)
if __name__=='__main__':
    rows=[{k:v if k=='system' else int(v) if k=='ID' else float(v) for k,v in q.items()} for q in read('Fig4','data')]
    supp=rows
    main_figure(rows,'preview' in sys.argv);supplementary(supp,'preview' in sys.argv)
