"""Inspect or replay selected, archived provider requests. No network by default."""
import argparse,csv,hashlib,io,zipfile,subprocess
from pathlib import Path
from urllib.parse import urlsplit
from collections import Counter

def inventory():
    with zipfile.ZipFile(Path(__file__).with_name('01_download.zip')) as z:
        rows=list(csv.DictReader(io.StringIO(z.read('download_requests.csv').decode())))
    return rows

def fetch(q,dest):
    url=q['url']
    parsed=urlsplit(url)
    if parsed.scheme!='https' or parsed.hostname!=q['host'] or parsed.username:
        raise ValueError('Expected provider HTTPS URL')
    relative=Path(q['original_target'])
    if relative.is_absolute():
        relative=Path('cache')/str(relative).lstrip('/')
    else:
        sub=Path(q['config']).parent
        if sub.name in ('Fill','Review') and relative.parts[0]==sub.name:sub=sub.parent
        relative=sub/relative
    path=(dest/relative).resolve()
    if not path.is_relative_to(dest.resolve()):raise ValueError('Target outside download directory')
    if path.exists():print('Existing file, skipped',path);return
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+'.part')
    if tmp.exists():raise FileExistsError(tmp)
    cmd=['curl','--disable','--fail','--show-error','--silent','--location','--proto','=https',
         '--proto-redir','=https','--retry','2','--max-time','480','--connect-timeout','30']
    if parsed.hostname.endswith('.nasa.gov'):cmd+=['--netrc-optional']
    if q['byte_range']:cmd+=['--range',q['byte_range']]
    try:
        subprocess.run(cmd+['--output',str(tmp),url],check=True)
        with tmp.open('rb') as f:prefix=f.read(300).lower()
        if not prefix or b'<html' in prefix or b'<!doctype html' in prefix:
            raise RuntimeError('Empty file or HTML response. Check provider access.')
        if q['byte_range']:
            lo,hi=map(int,q['byte_range'].split('-'))
            if tmp.stat().st_size!=hi-lo+1:raise ValueError('Range response length mismatch')
        tmp.rename(path)
        with path.open('rb') as f:
            print(hashlib.file_digest(f,'sha256').hexdigest(),path)
    finally:
        tmp.unlink(missing_ok=True)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--match',help='Substring in original configuration path or host')
    ap.add_argument('--limit',type=int,default=1)
    ap.add_argument('--fetch',action='store_true',help='Explicitly enable HTTPS downloads')
    ap.add_argument('--dest',type=Path,default=Path('downloads'))
    args=ap.parse_args()
    rows=inventory()
    if not args.match:
        for k,n in sorted(Counter(q['config'] for q in rows).items()):print(f'{n:6d}',k)
        return
    if args.limit<1:ap.error('Use a positive limit.')
    chosen=[q for q in rows if args.match in q['config'] or args.match in q['host']]
    if not chosen:ap.error('No matching request group')
    for q in chosen[:args.limit]:
        if args.fetch:fetch(q,args.dest)
        else:print(q['url'],q['byte_range'],q['original_target'])
    print('Selected',min(args.limit,len(chosen)),'of',len(chosen),'matching requests.')
if __name__=='__main__':main()
