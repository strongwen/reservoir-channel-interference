"""Publication layouts at 180 mm. All displayed values come from compute.py."""
from style import *
import style as page
from compute import read
from matplotlib.ticker import NullLocator
from matplotlib import font_manager
import sys
W=180/25.4*72
try:font_manager.findfont('Arial',fallback_to_default=False);family='Arial'
except ValueError:family='Liberation Sans' if 'Liberation Sans' in font_manager.get_font_names() else 'DejaVu Sans'
mpl.rcParams.update({'font.family':family,'font.size':7.65,'axes.linewidth':.45,
    'xtick.major.width':.45,'ytick.major.width':.45,'pdf.fonttype':42,'svg.fonttype':'none',
    'path.simplify':True,'path.simplify_threshold':.042,'lines.solid_capstyle':'round','mathtext.fontset':'dejavusans'})
violet='#83449d';blue='#0577b4';green='#007c73';red='#bd4c25';teal='#97d1c5';orange='#f6b48e'
light='#d3dfe5';band='#f2f6f8';rule='#91aaba';white='white'
def finish(n):
    fig=page.fig;fig.canvas.draw()
    dest='figures/Fig'+str(n)
    fig.savefig(dest+'_preview.png',dpi=141)
    if 'preview' not in sys.argv:
        fig.savefig(dest+'.pdf',metadata={'Title':'Figure '+str(n),'Creator':'Matplotlib'},dpi=400)
        fig.savefig(dest+'.png',dpi=600)
        fig.savefig(dest+'.svg',dpi=400)
    plt.close(fig)
def dot(x,y,s,c,ec,ew=.8):
    line(x,y,x,y,c,0,marker='o',ms=s,mfc=c,mec=ec,mew=ew)
def heading(x,y,l):
    txt(x,y,'('+l+')',9.55,ink,True)
def shade(a,x,y,k=1.55):
    a.set_path_effects([pe.withStroke(linewidth=k,foreground=white),pe.Normal()])
    return a
def category(r):return green if float(r['delta_Gt'])>0 else red
def worldmap(rows):
    ax=axes(5,3.5,500,221.6)
    ax.axis('off');ax.set_aspect('equal');ax.set_xlim(-2.77,2.77);ax.set_ylim(-1.105,1.35)
    ax.add_collection(PolyCollection(land,facecolor='#ebece7',edgecolor='#cfcec7',lw=.28,zorder=1))
    ax.add_collection(PolyCollection(borders,facecolor='#bfdce5',edgecolor='#558497',lw=.56,zorder=2))
    locs=[(.355,.83),(.088,.558),(.191,.315),(.483,.246),(.229,.124),(.455,.448),(.663,.12),(.488,.926),(.458,.682),(.78,.95),(.913,.755),(.91,.573),(.857,.395)]
    for q,xy in zip(rows,locs):
        i=int(q['ID']);n=q['system'];p=mapxy(routes[n]);dest=p[len(p)//2];col=category(q)
        ax.plot(*p.T,color='#14516c',lw=.81,path_effects=[pe.withStroke(linewidth=1.38,foreground='white')],zorder=3)
        ax.plot(*dest,marker='o',ms=4.8,mfc=col,mec=white,mew=.62,zorder=4)
        r,c=[float(q[k]) for k in ('reservoirs_Gt','combined_Gt')]
        dp=3 if round(r,2)==round(c,2) else 2
        val=f'{r:.{dp}f} → {c:.{dp}f}'
        annot=ax.annotate(f'{i:02d}  {n}\n{val}',dest,xy,xycoords='data',textcoords='axes fraction',ha='center',va='center',
                     color=col,weight='bold',size=8.05,linespacing=1.14,
                     bbox=dict(boxstyle='square,pad=.13',fc=(1,1,1,.88),ec='none'),
                     arrowprops=dict(arrowstyle='-',color=col,lw=.61,shrinkA=1,shrinkB=2.3),zorder=5)
        annot.set_gid('Basin_%02d'%i)
    heading(2.8,9,'a')
def fig1(paired=False):
    make(W,532)
    first=read('Fig1','data')
    worldmap(first)
    txt(14,231,'Annual mass amplitude (Gt)',8.15,ink,True)
    txt(132,231,'Reservoirs  →  Reservoirs + channels',8.15,ink,True)
    for x,col,title in [(320,green,'Increase'),(412,red,'Decrease')]:
        dot(x,231,5.6,col,col,.4)
        txt(x+6,231,f'{title} ({sum(q["direction"]==title for q in first)})',8,col,True)
    heading(2.8,254.4,'b')
    ax=axes(47,271,449,225)
    ax.set_xscale('log');ax.set_yscale('log')
    ax.spines[['top','right']].set_visible(False)
    ax.tick_params(labelsize=7.7,pad=3,length=2.4)
    ax.grid(True,which='major',lw=.43,color=light);ax.set_axisbelow(True)
    ax.set_xlabel('Reservoir annual mass amplitude (Gt)',fontsize=8.5,labelpad=5.8)
    ax.set_ylabel('Channel annual mass amplitude (Gt)',fontsize=8.5,labelpad=5.5)
    for a in (ax.xaxis,ax.yaxis):a.set_minor_locator(NullLocator())
    if paired:
        pairs=read('Fig2','data')
        txt(24,254.4,'Paired reaches (87)',8.5,ink,True)
        ax.set_xlim(1.e-5,28);ax.set_ylim(1.e-7,3)
        ax.set_xticks(10.**np.arange(-5,2));ax.set_yticks(10.**np.arange(-7,1))
    else:
        txt(24,254.4,'Study rivers (13)',8.5,ink,True)
        ax.set_xlim(.1,30);ax.set_ylim(.018,11)
        xx=[.1,.2,.5,1,2,5,10,20];yy=[.02,.05,.1,.2,.5,1,2,5,10]
        ax.set_xticks(xx,[f'{v:g}' for v in xx]);ax.set_yticks(yy,[f'{v:g}' for v in yy])
    for x0,k,ls in [(209,1,(0,(6,3))),(303,.1,(0,(3.4,2.4))),(397,.01,(0,(1,1.9)))]:
        col=mid if k==1 else '#728e9d'
        line(x0,254.4,x0+17,254.4,col,1,ls=ls)
        txt(x0+21,254.4,'C / R = '+f'{k:g}',7.85,ink)
        xs=np.array(ax.get_xlim())
        ax.plot(xs,k*xs,lw=.86,ls=ls,c=col,zorder=1.4)
    if not paired:
        # Values are the two separate amplitudes. Colour is determined by the change in panel a.
        offsets={1:(-18,12),2:(10,-5),3:(10,15),4:(-18,-16),5:(-10,6),6:(8,-6),7:(7,-33),8:(-18,29),9:(15,-7),10:(-5,16),11:(-16,-6),12:(9,5),13:(-13,4)}
        for q in first:
            i=int(q['ID']);r=float(q['reservoirs_Gt']);c=float(q['channels_Gt']);col=category(q)
            dotobj=ax.scatter(r,c,s=37,ec=white,fc=col,lw=.8,zorder=5)
            dotobj.set_gid('Scatter_%02d'%i)
            dx,dy=offsets[i]
            a=ax.annotate(f"{i:02d}  {q['system']}",(r,c),(dx,dy),textcoords='offset points',va='center',ha='left' if dx>0 else 'right',
              fontsize=7.85,color=ink,arrowprops=dict(arrowstyle='-',shrinkB=3.1,shrinkA=.5,lw=.56,color=col),zorder=4)
            shade(a,dx,dy)
    else:
        select={('Missouri',4):(11,5),('Tocantins',7):(-6,12),('Lancang–Mekong',8):(13,9),
                ('Jinsha–Yangtze',8):(-12,4),('Yellow',12):(-10,10)}
        for q in pairs:
            r,c=float(q['R_Gt']),float(q['C_Gt'])
            sign=c>r
            obj=ax.scatter(r,c,s=20,ec=white,fc=blue if sign else violet,lw=.5,zorder=4)
            obj.set_gid("Reach_"+q['seg'])
            reg=(q['system'],int(q['reach']))
            if reg in select:
                dx,dy=select[reg]
                note=ax.annotate(f'{reg[0]} {reg[1]:02d}',(r,c),(dx,dy),textcoords='offset points',ha='right' if dx<0 else 'left',va='center',fontsize=7.55,
                        arrowprops=dict(arrowstyle='-',shrinkB=2.8,shrinkA=1,lw=.54,color=blue if sign else violet),zorder=3)
                shade(note,0,0,1.7)
        for y0,col,tt in [(0.94,blue,'Channel > reservoir (17)'),(.865,violet,'Reservoir > channel (70)')]:
            ax.plot(.027,y0,marker='o',color=col,ms=4.7,transform=ax.transAxes,zorder=5)
            ax.text(.044,y0,tt,transform=ax.transAxes,fontsize=7.6,color=ink,va='center',bbox=dict(fc=white,ec='none',pad=.8))
    finish('1' if paired else '1_basins')
def fig2():
    data=read('Fig2','data')
    labels={('Colorado',6):(49,.918),('Missouri',14):(80,.828),('Tocantins',5):(50,.66),
        ('Tocantins',6):(146,.774),('Paraná',4):(155,.596),('Volga',1):(151,.92),
        ('Jinsha–Yangtze',11):(128,.336),('Nile',2):(15,.318),('Missouri',13):(13,.952)}
    make(W,357)
    ax=axes(37,21,415,280)
    x=np.linspace(0,180,1201);k=np.linspace(0,1,701);z=100*k[:,None]*np.cos(np.deg2rad(x))
    cm=mpl.colors.LinearSegmentedColormap.from_list('I',['#a9311b','#ec8455','#f9d4b9','#f9f8f1','#b9e3dd','#4cb0a7','#006961'],512)
    im=ax.imshow(z,extent=(0,180,0,1),origin='lower',aspect='auto',cmap=cm,vmin=-100,vmax=100)
    ax.contour(x,k,z,[-75,-50,-25,-10,10,25,50,75],colors='white',linewidths=.59,linestyles='solid')
    ax.axvline(90,color=ink,ls=(0,(3,2.2)),lw=.72);ax.axhline(.5,color=ink,ls=':',lw=.68)
    ax.set_xticks(range(0,181,15),[f'{a}°' for a in range(0,181,15)]);ax.set_yticks(np.arange(0,1.01,.1))
    ax.set_xlabel('Annual phase difference between reservoir and channel',fontsize=8.55,labelpad=5.4)
    ax.set_ylabel('Amplitude matching coefficient, $K$',fontsize=8.55,labelpad=5.9)
    ax.tick_params(labelsize=7.75,pad=2.5)
    for pos,title,col,test in [(45,'Constructive',green,1),(135,'Destructive',red,-1)]:
        count=sum(test*float(q['interference_pct'])>0 for q in data)
        txt(37+415*pos/180,9.4,f'{title}  ·  {count}',9.55,col,True,'center')
    for q in data:
        xy=(float(q['phase_deg']),float(q['K']));key=(q['system'],int(q['reach']));sup=q['supported']=='True'
        mark=ax.scatter(*xy,s=26 if key in labels else 16,fc=ink if sup else white,ec=white if sup else ink,lw=.62 if sup else .9,clip_on=False,zorder=6 if sup else 7)
        mark.set_gid(('filled-' if sup else 'open-')+q['seg'])
        if key in labels:
            xx,yy=labels[key]
            label=f'{key[0]} {key[1]:02d}\n{float(q["interference_pct"]):+.1f}%'.replace('-','−')
            ann=ax.annotate(label,xy,(xx,yy),va='center',ha='right' if xx<xy[0] else 'left',fontsize=7.6,weight='bold',linespacing=1.04,
                         arrowprops=dict(arrowstyle='-',color=ink,lw=.55,shrinkB=2.9),zorder=5)
            shade(ann,xx,yy,1.55)
    cb=page.fig.colorbar(im,cax=axes(464,21,9.6,280),ticks=np.arange(-100,101,25))
    cb.set_label('Theoretical interference index, $I$ (%)',labelpad=5.4,fontsize=8.35)
    cb.outline.set_visible(False);cb.ax.tick_params(labelsize=7.5,length=2)
    for x0,h,c in [(106,'Higher',ink),(270,'Lower',white)]:
        count=sum((q['supported']=='True')==(h=='Higher') for q in data)
        dot(x0,345.7,4.9,c,ink,.85)
        txt(x0+7.6,345.7,f'{h} observation coverage ({count})',8.15)
    finish(2)
def fig3():
    data=read('Fig3','data')
    make(W,428)
    for xx,col,lab,dash in [(12,violet,'Reservoir','-'),(84,blue,'Channel','-'),(149,ink,'Combined','-'),(224,'#1683bd','Inflow','-'),(276,'#d35e2f','Outflow',(0,(3,2)))]:
        line(xx,10,xx+14,10,col,1.3 if lab=='Combined' else 1.0,ls=dash)
        txt(xx+18,10,lab,8)
    dot(351,10,4.5,'white',ink,.78);txt(358,10,'Includes gap-filled values',8)
    for h,id in enumerate([5,6]):
        d=[a for a in data if int(a['reach'])==id];I=float(d[0]['I_pct'])
        vv=lambda k:np.array([float(a[k]) for a in d])
        x=np.arange(36);left=42+243*h;width=215
        heading(left-13.5,35.3,'ab'[h])
        txt(left+3,35.3,'05   Peixe Angical – Lajeado' if not h else '06   Lajeado – Estreito',8.65,ink,True)
        txt(left+width-4,35.3,f'$I$ = {I:+.1f}%'.replace('-','−'),8.8,green if I>0 else red,True,'right')
        aa=[axes(left,top,width,height) for top,height in [(48,158),(224,74),(315,83)]]
        for j,ax in enumerate(aa):
            ax.set_axisbelow(True);ax.spines[['top','right']].set_visible(False)
            ax.set_xlim(-.4,35.4)
            ax.tick_params(axis='both',labelsize=7.45,pad=2,length=2.15)
            ax.grid(axis='y',color=light,lw=.43)
            for year in [11.5,23.5]:ax.axvline(year,color=rule,ls=(0,(2.4,2.4)),lw=.66,zorder=1)
            if not h:ax.set_ylabel(['Mass anomaly (Mt)','Water level (m)','Flow (10$^3$ m$^3$ s$^{-1}$)'][j],fontsize=8.35,labelpad=5)
            if j!=2:ax.set_xticks([])
            else:ax.set_xticks([0,6,12,18,24,30,35],['2023','Jul','2024','Jul','2025','Jul','Dec'])
        a,b,c=aa
        a.set_ylim(-650,930);a.set_yticks([-600,-400,-200,0,200,400,600,800]);a.axhline(0,lw=.58,c='#829ca9',zorder=1)
        mask=[np.array([q[k+'_source'] not in ('level','extra_SWOT') for q in d]) for k in 'RC']
        for ii,(k,col,m) in enumerate([('R',violet,mask[0]),('C',blue,mask[1]),('combined',ink,mask[0]|mask[1])]):
            y=vv(k+'_Mt')
            a.plot(x,y,color=col,lw=1.22 if ii==2 else .97,zorder=2+ii)[0].set_gid('Mass_%d_%s'%(id,k))
            for idx,fc,sz in [(~m,col,2.35),(m,white,3.5)]:
                a.plot(x[idx],y[idx],mfc=fc,ms=sz,mec=col,mew=.67,ls='',marker='o',zorder=5+ii)
        b.set_ylim(*((211.62,212.31) if h==0 else (152.85,156.15)))
        b.set_yticks([211.7,211.9,212.1,212.3] if not h else [153,154,155,156])
        b.plot(x,vv('ONS_level_m'),color=violet,lw=1.08,marker='o',ms=1.75)[0].set_gid('ONS_level_%d'%id)
        c.set_ylim(0,7.45);c.set_yticks([0,2,4,6])
        c.plot(x,vv('ONS_Qin_m3s')/1000,color='#1683bd',lw=1.18)[0].set_gid('ONS_inflow_%d'%id)
        c.plot(x,vv('ONS_Qout_m3s')/1000,color='#d35e2f',lw=1,ls=(0,(3,2)))[0].set_gid('ONS_outflow_%d'%id)
        txt(left+width/2,421.7,'Month',8.1,ink,False,'center')
    finish(3)
if __name__=='__main__':
    fig1();fig1(True);fig2();fig3()
