"""Rebuild all main-figure series from the 2023–25 Joint211 main reconstruction."""
import csv, os
from collections import defaultdict,Counter
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
def read(file,folder='inputs'):
    with open(folder+'/'+file+'.csv',encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def save(file,rows):
    with open('data/'+file+'.csv','w',newline='',encoding='utf-8-sig') as f:
        d=csv.DictWriter(f,list(rows[0]));d.writeheader();d.writerows(rows)
def close(x,y,tol=1.e-7):
    np.testing.assert_allclose(x,y,rtol=2.e-8,atol=tol,equal_nan=True)
def check(d,ref,keys):
    close([d[k] for k in keys],[float(ref[k] or 'nan') for k in keys])
months=list(np.arange('2023-01','2026-01',dtype='datetime64[M]').astype(str))
t=np.arange(36);w=t*np.pi/6
X=np.c_[np.ones(36),(t-17.5)/12,np.cos(w),np.sin(w),np.cos(2*w),np.sin(2*w)]
def fit(v):
    b=np.linalg.lstsq(X,v,rcond=None)[0]
    return b[2]+1j*b[3]
def I(r,c):return 200*(r*c.conjugate()).real/(abs(r)**2+abs(c)**2)
def xyz(coords):
    x,y=np.radians(coords.T)
    return np.c_[np.cos(x)*np.cos(y),np.sin(x)*np.cos(y),np.sin(y)]
def key(q):return int(q['seg']),q['kind']
def main():
    for folder in ('data','figures'):Path(folder).mkdir(exist_ok=True)
    meta=read('segments');names=list(dict.fromkeys(q['system'] for q in meta))
    obj={key(q):q for q in read('objects')};monthly=read('monthly')
    assert len(meta)==125 and len(names)==13 and len(obj)==211 and len(monthly)==211*36
    assert Counter(k[1] for k in obj)=={'R':109,'C':102}
    groups=defaultdict(list)
    for q in monthly:groups[key(q)].append(q)
    assert set(groups)==set(obj)
    signal={};values={}
    for k,rows in groups.items():
        assert [r['month'] for r in rows]==months
        assert all(meta[k[0]][col]==obj[k][col] for col in ['reach','system'])
        values[k]=np.array([float(r['dynamic_km3']) for r in rows])
        signal[k]=fit(values[k]);close(abs(signal[k]),float(obj[k]['amp']))
        close(values[k].mean(),0)
    print('Sources',Counter(q['source'] for q in monthly))
    first=[];pairs=[];counts=Counter();allseg=[]
    f2_check={int(q['seg']):q for q in read('Fig2-87','checks')}
    for k,m in enumerate(meta):
        n=m['system'];i=names.index(n)+1;j=int(m['reach'])
        status=''.join(a for a in 'RC' if (k,a) in obj) or 'NA';counts[status]+=1
        r,c=[signal.get((k,a),0j) for a in 'RC']
        allseg.append(dict(ID=i,system=n,reach=j,seg=k,coverage=status,R_Gt=abs(r) if 'R' in status else '',C_Gt=abs(c) if 'C'in status else '',available_net_Gt=abs(r+c) if status!='NA' else ''))
        if status!='RC':continue
        strength=2*abs(r)*abs(c)/(abs(r)**2+abs(c)**2)
        phase=abs(np.angle(r/c,deg=True));score=I(r,c)
        close(score,100*strength*np.cos(np.deg2rad(phase)))
        good=all(obj[k,a]['support']=='True' for a in 'RC')
        row=dict(ID=i,seg=k,system=n,reach=j,up=m['up'],down=m['down'],R_Gt=abs(r),C_Gt=abs(c),combined_Gt=abs(r+c),phase_deg=phase,K=strength,interference_pct=score,supported=good)
        check(row,f2_check[k],['phase_deg','K','interference_pct'])
        assert str(good)==f2_check[k]['supported']
        pairs.append(row)
    assert counts=={'RC':87,'C':15,'R':22,'NA':1}
    assert sum(r['supported'] for r in pairs)==61
    print('Reaches',counts,'positive',sum(a['interference_pct']>0 for a in pairs),'R>C',sum(a['R_Gt']>a['C_Gt'] for a in pairs))
    save('Coverage',allseg);save('Fig2',pairs)
    ons={(q['reservoir'],q['month']):q for q in read('ONS')}
    toc=[]
    for pair in pairs:
        if pair['system']!='Tocantins' or pair['reach'] not in (5,6):continue
        k=pair['seg'];dam={5:'Lajeado',6:'Estreito'}[pair['reach']]
        print('Tocantins',pair)
        for l,mm in enumerate(months):
            r,c=[values[k,a][l]*1.e3 for a in 'RC']
            src=[groups[k,a][l]['source'] for a in 'RC']
            toc.append(dict(reach=pair['reach'],**ons[dam,mm],R_Mt=r,C_Mt=c,combined_Mt=r+c,R_source=src[0],C_source=src[1],I_pct=pair['interference_pct']))
    assert len(toc)==72
    save('Fig3',toc)
    # Source elements are in Mt. All further amplitudes and cell contributions use Gt.
    v=np.load('inputs/volumes.npz')['V']/1000
    sid_annual=fit(v.T);sources=read('mascon_weights')
    byobject=defaultdict(lambda:np.zeros(36));sw=np.zeros(len(v))
    ids=np.load('inputs/mascon_ID.npz')['ID']
    for s in sources:
        sid=int(s['sid']);a=float(s['w']);k=key(s);sw[sid]+=a
        s['z']=sid_annual[sid]*a;byobject[k]+=v[sid]*a
        assert s['system']==meta[k[0]]['system'] and s['reach']==meta[k[0]]['reach']
        assert int(s['ID'])==int(ids[int((float(s['lat'])+90)*2),int((float(s['lon'])%360)*2)])
    close(sw,1);assert set(byobject)==set(values)
    for k,y in values.items():close(byobject[k],y)
    checks={f:{q['system']:q for q in read('Fig'+str(f)+'-211','checks')} for f in (1,4,5)}
    checks12={(q['system'],int(q['month'])):q for q in read('Fig4-211-cycle','checks')}
    gmonthly=read('JPL_BasinMonthly');cells=read('cells')
    land={(q['system'],q['ID']):float(q['land_area']) for q in read('native')}
    deg,gw=np.loadtxt('inputs/weights.csv',delimiter=',',skiprows=1).T
    close(deg,np.arange(61))
    beta=np.log(2)/(1-np.cos(300/6371));tmp=0.;weights=np.ones(61)
    for l in range(3000,0,-1):
        tmp=1/((2*l+1)/beta+tmp)
        if l<=60:weights[l]=tmp
    close(gw,np.cumprod(weights))
    locdata=np.load('inputs/locations.npz');profiles={};four=[];five=[];cycle=[];ym=[]
    for i,n in enumerate(names,1):
        src=[s for s in sources if s['system']==n]
        coords,ix=np.unique(np.array([[float(s['lon']),float(s['lat'])] for s in src]),axis=0,return_inverse=True)
        loc=xyz(coords);ix=ix.ravel()
        reach,rid=np.unique([int(s['reach']) for s in src],return_inverse=True);rid=rid.ravel();m=len(reach)
        zs=np.array([s['z'] for s in src])
        kind=np.array([int(s['kind']=='C') for s in src])
        M=np.zeros((len(loc),2*m),complex)
        np.add.at(M,(ix,2*rid+kind),zs)
        Z=M.sum(0).reshape(m,2).sum(1)
        r,c=M.sum(0).reshape(m,2).sum(0)
        close([r,c],[sum(a for (k,t),a in signal.items() if t==tp and meta[k]['system']==n) for tp in 'RC'])
        net=abs(Z.sum());gross=abs(Z).sum()
        a=dict(ID=i,system=n,reservoirs_Gt=abs(r),channels_Gt=abs(c),combined_Gt=net,delta_Gt=net-abs(r),relative_change_pct=100*(net/abs(r)-1),direction='Increase' if net>abs(r) else 'Decrease')
        check(a,checks[1][n],list(a)[2:-1]);first.append(a)
        # Spatial scalar products via the spherical harmonic addition theorem.
        K=np.polynomial.legendre.legval(np.clip(loc@loc.T,-1,1),(2*deg+1)*gw**2/(4*np.pi))
        G=(M.conj().T@(K@M)).real;close(G,G.T)
        H=G.reshape(m,2,m,2).sum(axis=(1,3));A=G.reshape(m,2,m,2).sum(axis=(0,2))
        ig=200*A[0,1]/np.trace(A)
        p=np.where((np.diag(G)[::2]>0)&(np.diag(G)[1::2]>0))[0]*2
        within=200*G[p,p+1].sum()/(G[p,p]+G[p+1,p+1]).sum()
        between=100*(H.sum()/H.trace()-1)
        normratio=100*np.sqrt(H.sum())/np.sqrt(H.diagonal()).sum()
        cent=np.array([6371*np.average(loc[ix[rid==j]],axis=0,weights=abs(zs[rid==j])) for j in range(m)])
        harm=(np.exp(-1j*np.arange(12)[:,None]*np.pi/6)*Z).real
        for mm,d in enumerate(harm-np.roll(harm,1,axis=0),1):
            pos=d.clip(0);neg=(-d).clip(0);matched=min(pos.sum(),neg.sum())
            dist=np.linalg.norm((pos/pos.sum()-neg/neg.sum())@cent) if matched else np.nan
            mon=dict(system=n,month=mm,net_change_Gt=d.sum(),matched_Gt=matched,distance_km=dist,moment_Gt_km=dist*matched if matched else 0.)
            check(mon,checks12[n,mm],list(mon)[2:]);cycle.append(mon)
        mean=lambda k: np.nanmean([a[k] for a in cycle[-12:]])
        a=dict(ID=i,system=n,available=m,paired=len(p),sum_Gt=gross,net_Gt=net,CT_pct=100*(1-net/gross),mean_Gt=mean('matched_Gt'),distance_km=mean('distance_km'),moment_Gt_km=mean('moment_Gt_km'),within_pct=within,between_pct=between,norm_ratio_pct=normratio)
        check(a,checks[4][n],list(a)[2:]);four.append(a)
        # JPL native land mascon redistribution, followed by basin intersection.
        loads=defaultdict(lambda:np.zeros(2,complex))
        for s,k0 in zip(src,kind):loads[s['ID']][k0]+=s['z']
        qload=np.zeros(2,complex);T=0j
        for row in cells:
            if row['system']!=n:continue
            cell=row['ID'];area=float(row['km2'])
            qload+=loads[cell]*area/land[n,cell]
            T+=complex(float(row['cosG']),float(row['sinG']))*area/1.e6
        gr=[q for q in gmonthly if q['river']==n];assert [q['month'] for q in gr]==months
        close(T,fit([float(q['TWS_anomaly_Gt']) for q in gr]))
        S=qload.sum();ratio=100*abs(S/T);pr=100*(S/T).real
        assert abs(pr)<=ratio+1e-9
        b=dict(ID=i,River=n,IT_pct=I(r,c),IG_pct=ig,Amplitude_ratio_pct=ratio,Projection_pct=pr,G_Gt=abs(T),R_Gt=abs(qload[0]),C_Gt=abs(qload[1]),RC_Gt=abs(S),phase_TWS_deg=abs(np.angle(S/T,deg=True)))
        close([abs(qload[0]),abs(qload[1]),abs(S),abs(T),ratio,pr],[float(checks[5][n][kk]) for kk in ('R_Gt','C_Gt','RC_Gt','G_Gt','new_RC','projection_pct')])
        five.append(b)
        # Forward field at 0.5 degree cell centres. No second mascon averaging here.
        pref=f'{i:02d}_'
        x,ok,lon,lat,area=[locdata[pref+k] for k in ('x','ok','lon','lat','area')]
        pixels,rev=np.unique(np.c_[np.floor((lon[ok]%360)*2)/2+.25,np.floor((lat[ok]+90)*2)/2-89.75],axis=0,return_inverse=True)
        response=np.polynomial.legendre.legval(np.clip(xyz(pixels)@loc.T,-1,1),(2*deg+1)*gw/(4*np.pi*6371**2))
        out=np.full((len(x),2),np.nan+0j,complex)
        out[ok]=(response@M.reshape(len(loc),m,2).sum(1))[rev.ravel()]*area[ok,None]
        R,C=out.T;RC=R+C;delta=abs(RC)-abs(R)
        assert np.all(np.isfinite(RC)==ok) and np.all(area[ok]>0)
        for tag,value in dict(x=x,ok=ok,R=R,C=C,RC=RC,delta=delta).items():profiles[pref+tag]=value
        ymax=np.nanmax(abs(np.r_[R,C,RC]))*1e3;dymax=np.nanmax(abs(delta))*1e3
        ym.append((ymax,dymax))
        print(f'{i:02} {n:17} IT {I(r,c):6.2f} IG {ig:6.2f} ratio {ratio:5.2f} P {pr:6.2f} max {ymax:6.2f} d {dymax:6.3f}')
    assert sum(q['available'] for q in four)==124 and sum(q['paired'] for q in four)==87
    assert sum(q['delta_Gt']>0 for q in first)==8
    four.sort(key=lambda a:-a['CT_pct']);five.sort(key=lambda a:-a['Amplitude_ratio_pct'])
    save('Fig1',first);save('Fig4',four);save('Fig4_cycle',cycle);save('Fig5',five)
    np.savez_compressed('data/Profiles.npz',**profiles)
    print('All checks passed.')
if __name__=='__main__':main()
