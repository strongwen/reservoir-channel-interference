"""Aggregate ONS daily records and test against the monthly inputs of Fig. 3."""
from pathlib import Path
import csv,zipfile,io,statistics,math,argparse,calendar
from collections import defaultdict

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--daily',type=Path,default=Path('downloads/Global/Basins/Grace/Joint/Toc'))
    parser.add_argument('--out',type=Path,default=Path('ONS_monthly.csv'))
    args=parser.parse_args()
    rows=defaultdict(dict)
    for year in range(2023,2026):
        with (args.daily/f'ons{year}.csv').open(encoding='latin-1') as f:
            for r in csv.DictReader(f,delimiter=';'):
                n=r['nom_reservatorio'].strip().title()
                if n not in ('Lajeado','Estreito') or r['nom_bacia'].strip()!='TOCANTINS':continue
                date=r['din_instante'][:10]
                assert date.startswith(str(year)) and date not in rows[n,date[:7]]
                rows[n,date[:7]][date]=[float(r['val_'+k].replace(',','.')) for k in ('nivelmontante','vazaoafluente','vazaodefluente')]
    assert len(rows)==72
    with zipfile.ZipFile(Path(__file__).with_name('figure_data.zip')) as z:
        reference=list(csv.DictReader(io.StringIO(z.read('data/Fig3.csv').decode('utf-8-sig'))))
    out=[]
    for r in reference:
        n,t=r['reservoir'],r['month']
        day=rows[n,t]
        assert len(day)==calendar.monthrange(*map(int,t.split('-')))[1]
        b=[statistics.mean(col) for col in zip(*day.values())]
        names=['ONS_level_m','ONS_Qin_m3s','ONS_Qout_m3s']
        for key,x in zip(names,b):
            assert math.isclose(x,float(r[key]),abs_tol=1e-6,rel_tol=1e-8),(n,t,key,x,r[key])
        out.append([n,t,*b])
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open('w',newline='',encoding='utf-8') as f:
        csv.writer(f).writerows([['reservoir','month',*names],*out])
    print(len(out),'reservoir-months verified against Fig. 3')
if __name__=='__main__':main()
