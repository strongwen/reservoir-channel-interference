"""Check graphic and data consistency and export source data as long tables."""
from compute import *
import re,zipfile,xml.etree.ElementTree as ET
from PIL import Image
from subprocess import check_output
from collections import Counter
def first_basin_rows(rows):
    return [dict(ID=q['ID'],system=q['system'],R_Gt=q['reservoirs_Gt'],C_Gt=q['channels_Gt'],direction=q['direction']) for q in rows]
def verify(graphics=False,export=True):
    rows=[read('Fig'+str(i),'data') for i in range(1,6)]
    assert list(map(len,rows))==[13,87,72,13,13]
    assert len(read('Fig4_cycle','data'))==156
    print('Coverage',Counter(q['coverage'] for q in read('Coverage','data')))
    pairs=rows[1];good=[r['supported']=='True' for r in pairs]
    assert sum(good)==61 and len(good)-sum(good)==26
    assert sum(float(q['R_Gt'])>float(q['C_Gt']) for q in pairs)==70
    assert sum(float(q['interference_pct'])>0 for q in pairs)==56
    print('Pairs by sign and coverage',Counter(('positive' if float(q['interference_pct'])>0 else 'negative',q['supported'])for q in pairs))
    for i in '56':
        d=[q for q in rows[2] if q['reach']==i];assert len(d)==36
        q=next(a for a in pairs if a['system']=='Tocantins' and a['reach']==i)
        r,c,z=[np.array([float(a[k]) for a in d]) for k in ('R_Mt','C_Mt','combined_Mt')]
        close(r+c,z);close(I(fit(r),fit(c)),float(q['interference_pct']))
        close(np.abs(fit(np.array([r,c,z]).T))/1.e3,[float(q[k]) for k in ('R_Gt','C_Gt','combined_Gt')])
    print('Figs. 2 and 3 agree for both reaches, including the annual amplitudes.')
    index={a['ID']:a for a in rows[0]}
    for row in rows[3]:close(float(row['net_Gt']),float(index[row['ID']]['combined_Gt']))
    print('Figs. 1 and 4 agree for all 13 systems.')
    if export:
        tab=np.load('data/Profiles.npz');loc=np.load('inputs/locations.npz')
        with open('data/Fig5_profiles.csv','w',encoding='utf-8-sig',newline='') as fp:
            out=csv.writer(fp);out.writerow(['ID','system','distance_km','route_lon','route_lat','valid','cell_area_km2','reservoir_Gt','channel_Gt','combined_Gt','change_Gt','basin_TWS_Gt'])
            for a in sorted(rows[4],key=lambda q:int(q['ID'])):
                i=int(a['ID']);pre=f'{i:02d}_'
                x,ok,r,c,z,delta=[tab[pre+k] for k in ('x','ok','R','C','RC','delta')]
                close(r+c,z);close(abs(z)-abs(r),delta)
                lon,lat,area=[loc[pre+k] for k in ('lon','lat','area')]
                assert np.all(np.diff(x)>0)
                assert (np.isfinite(z)==ok).all()
                for j,t0 in enumerate(x):
                    f=[area[j],abs(r[j]),abs(c[j]),abs(z[j]),delta[j]] if ok[j] else ['']*5
                    out.writerow([i,a['River'],t0,lon[j],lat[j],int(ok[j]),*f,a['G_Gt']])
        print('Longitudinal profiles and basin TWS exported in Gt.')
    save('Fig1b',first_basin_rows(rows[0]))
    save('Fig1b_reaches',[{k:v for k,v in q.items() if k in ('ID','system','reach','seg','up','down','R_Gt','C_Gt','supported')} for q in pairs])
    save('FigS2',[{k:v for k,v in q.items() if k in ('ID','system','available','paired','within_pct','between_pct','norm_ratio_pct')} for q in rows[3]])
    if not graphics: return
    result={}
    for n in ['1','2','3','4','5','S2','1_reaches']:
        src=Path('figures')/('Fig'+n)
        ids=[x.get('id','') for x in ET.parse(src.with_suffix('.svg')).iter()];result[n]=ids
        with Image.open(src.with_suffix('.png')) as im:
            assert im.size[0] in [4251,4252,4253] and abs(im.info['dpi'][0]-600)<.1
            im.verify()
        assert Path(str(src)+'_caption.txt').exists()
        if not __import__('shutil').which('pdftotext'):continue
        text=check_output(['pdftotext',src.with_suffix('.pdf'),'-']).decode()
        assert '�' not in text and len(text)>120
    for fig,prefix,num in [('1_reaches','Reach_',87),('1','Basin_',13),('1','Scatter_',13),('2','open-',26),('2','filled-',61),('3','Mass_',6),('3','ONS_',6),('4','Bubble_',13),('5','Basin_TWS_',13),('5','Combined_',13),('5','Channels_',13),('5','Reservoirs_',13),('5','Temporal_',13),('5','Spatial_',13),('5','Projection_',13)]:
        assert sum(x.startswith(prefix) for x in result[fig])==num,(fig,prefix,num)
    print("Graphic checks passed.")
if __name__=="__main__": verify(True,export=Path("inputs/locations.npz").is_file())
