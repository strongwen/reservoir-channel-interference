"""Run a data tier in a working directory, without downloading any source products."""
from pathlib import Path
import argparse,csv,hashlib,subprocess,sys,zipfile,shutil
here=Path(__file__).resolve().parent
def extract(file,base):
    arc=here/file
    if not arc.exists():raise SystemExit(f'{file} is local-only. Choose figures for the public reproduction.')
    with zipfile.ZipFile(arc) as f:
        for n in f.namelist():
            if not (base/n).resolve().is_relative_to(base.resolve()):raise SystemExit('Unsafe archive member')
        f.extractall(base)
def run(folder,*args):
    subprocess.run([sys.executable,*args],cwd=folder,check=True)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tier',choices=['figures','analysis','reconstruct','sources','atlas','all'])
    parser.add_argument('--work',type=Path,default=Path('work'))
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    out=args.work.resolve()
    if out==here:raise SystemExit('Use a separate work folder.')
    out.mkdir(parents=True,exist_ok=True)
    if args.tier in ('sources','all'):
        base=out/'source'
        for z in sorted(here.glob('0[1-5]_*.zip')):extract(z.name,base)
        with (here/'source_index.csv').open(encoding='utf-8') as f:
            rows=list(csv.DictReader(f))
        for row in rows:
            assert hashlib.sha256((base/row['path']).read_bytes()).hexdigest()==row['sha256'],row['path']
        print(len(rows),'verified source files',base)
        if args.tier=='sources':return
    if args.tier in ('reconstruct','all'):
        base=out/'reconstruction'
        extract('reconstruction.zip',base)
        joint=base/'Annual748/Joint211'
        run(joint,'reproduce.py')
        if args.tier=='reconstruct':return
    base=out/'paper'
    extract('figure_data.zip',base)
    for p in here.glob('*.py'):shutil.copyfile(p,base/p.name)
    for name in ['template.html','atlas.js','atlas.css']:shutil.copyfile(here/name,base/name)
    if args.tier in ('analysis','all'):
        extract('analysis_inputs.zip',base)
        if args.tier=='all':
            import numpy as np
            for name in ['monthly.csv','objects.csv']:shutil.copyfile(joint/name,base/'inputs'/name)
            np.savez_compressed(base/'inputs/volumes.npz',V=np.load(joint/'volumes.npz')['main'])
        run(base,'compute.py')
        run(base,'-c','from validate import verify;verify()')
        run(base,'Results/check_results.py')
        run(base,'Methods/Checks/reproduce.py')
    if args.tier!='atlas':
        for f in ('fig123.py','fig4.py','fig5.py'):
            run(base,f,*(['preview'] if args.preview else []))
        fig=base/'figures'
        for p in list(fig.glob('Fig1.*'))+list(fig.glob('Fig1_*')):
            if 'basins' in p.name or '_reaches' in p.name:continue
            p.replace(p.with_name(p.name.replace('Fig1','Fig1_reaches',1)))
        for p in list(fig.glob('Fig1_basins*')):
            shutil.copyfile(p,p.with_name(p.name.replace('Fig1_basins','Fig1',1)))
        if not args.preview:
            if shutil.which('pdfunite'):
                subprocess.run(['pdfunite',*[str(fig/f'Fig{i}.pdf') for i in range(1,6)],str(fig/'Main.pdf')],check=True)
            run(base,'-c','from validate import verify;verify(True)' if args.tier in ('analysis','all') else 'from validate import verify;verify(True,export=False)')
    run(base,'build_atlas.py')
    print('Outputs:',base)
if __name__=='__main__':main()
