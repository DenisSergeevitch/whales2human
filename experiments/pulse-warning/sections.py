"""Read only the selected ranges of the ETH archive. No prediction or scoring."""
from argparse import ArgumentParser
from datetime import datetime, timedelta
from pathlib import Path
import sys

import h5py
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from fixed import HERE, load, roster, digest, locked


def one(r,args,lib):
    name = r['file']
    home = args.data/name[:10]
    home.mkdir(parents=True,exist_ok=True)
    start,n = int(r['offset']),int(r['seconds'])
    when = datetime.fromisoformat(r['begin_utc'][:-1])
    if (when!=datetime.strptime(name[:20],'%Y-%m-%d--%H-%M-%S')+timedelta(seconds=start)
            or n!=120 or start!=720):
        raise ValueError('Section time')
    reader = args.local/name if args.local else lib.Remote(name,args.cache)
    results = []
    with h5py.File(reader,'r') as h:
        for k in h.get('emissions',{}):
            t = datetime.strptime(k,'%Y-%m-%d--%H-%M-%S')
            if -21<(t-when).total_seconds()<n:
                raise ValueError('Overlapping broadcast')
        for b in r['sides' if args.part=='sides' else 'targets']:
            box = h['recorders/Rec-'+b]
            if args.part=='sides':
                track = box['track']
                times = track['time'][start:start+n]
                xyz = np.column_stack([track[c][start:start+n] for c in 'xyz']).astype('<f8')
                if len(times)!=n or xyz.shape!=(n,3) or not np.isfinite(xyz).all():
                    raise ValueError('Track coverage')
                for i,t in enumerate(times):
                    if isinstance(t,bytes):
                        t=t.decode()
                    if datetime.fromisoformat(t)!=when+timedelta(seconds=i):
                        raise ValueError('Track clock')
                hashes = lib.store(home,b+'-positions',xyz,lib.digest(xyz.tobytes()))
                results.append([name[:10],b,'positions',*hashes])
            for channel in (lib.SIDES if args.part=='sides' else ('Top',)):
                stem=b+'-'+channel
                values = lib.cached(home,stem,(n*16000,),'<f4')
                if values is None:
                    raw = lib.section(box['channels/Tetra-'+channel],
                                      None if args.local else reader,start,n)
                    values = lib.store(home,stem,lib.reduced(raw),lib.digest(raw.tobytes()))
                    del raw
                print(name[:10],stem,values[1][:12],flush=True)
                results.append([name[:10],b,channel,*values])
    return results


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('part',choices=['sides','top'])
    p.add_argument('reader',type=Path,help='four pinned programs of T-4710')
    p.add_argument('data',type=Path)
    p.add_argument('manifest',type=Path,help='official ETH SHA256SUMS.txt')
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument('--cache',type=Path)
    src.add_argument('--local',type=Path)
    p.add_argument('--dates',nargs='+',help='resume just these days, then run without --dates')
    args = p.parse_args()
    if args.part=='top':
        locked()
    for f in (args.data,args.cache):
        if f and f.resolve().is_relative_to(HERE.parents[1]):
            p.error('Keep audio and metadata outside the checkout')
    _,lib = load(args.reader,['ranges','read_sections'])
    if digest(args.manifest)!=lib.INPUTS:
        p.error('Unexpected ETH listing')
    official = args.manifest.read_text().splitlines()
    out = []
    for r in roster():
        if r['archive_sha256']+'  Recordings/'+r['file'] not in official:
            p.error('Check file identity')
        if not args.dates or r['file'][:10] in args.dates:
            out.extend(one(r,args,lib))
    if not out:
        p.error('No dates')
    if not args.dates:
        dest = args.data/(args.part+'.csv')
        dest.write_text(lib.render(out))
        pinned = HERE/dest.name
        if pinned.exists() and dest.read_bytes()!=pinned.read_bytes():
            raise ValueError('Different channel digests')


if __name__=='__main__':
    main()
