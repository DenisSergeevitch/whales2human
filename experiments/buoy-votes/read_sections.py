"""Read only the enumerated WhaleSonic channels and seconds. No scoring."""
from argparse import ArgumentParser
import csv
import hashlib
import io
import json
from pathlib import Path
import sys

import h5py
import numpy as np
from scipy.signal import resample_poly

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from ranges import Remote

HERTZ = 100000
INPUTS = 'd7287c580b60cfe8e07f210d67327cd11735b0e2ad9eb6a4e5183366ac4fa699'
SET = 'ABCD'
SIDES = ('A','B','C')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def manifest():
    with (HERE/'sections.csv').open(newline='') as f:
        data = list(csv.DictReader(f))
    if len(data)!=11 or len({x['file'] for x in data})!=11:
        raise ValueError('Unexpected sections')
    return data


def entries(h, start, duration):
    if (h.dtype.str!='<f4' or h.chunks!=(HERTZ,) or h.compression!='gzip'
            or not h.fletcher32 or not h.shuffle or len(h)<HERTZ*(start+duration)):
        raise ValueError('Check channel format or coverage')
    out = []
    for j in range(start,start+duration):
        e = h.id.get_chunk_info_by_coord((j*HERTZ,))
        if (e.filter_mask!=0 or e.byte_offset is None or e.size<=0
                or e.chunk_offset!=(j*HERTZ,)):
            raise ValueError(('Unstored or unexpected HDF5 chunk',j))
        out.append((e.byte_offset,e.byte_offset+e.size))
    # Combine nearby chunks from just this channel, up to 24 MiB per request.
    spans = []
    for left,right in sorted(out):
        if spans and 0<=left-spans[-1][1]<=16384 and right-spans[-1][0]<=24*1024**2:
            spans[-1][1] = right
        else:
            spans.append([left,right])
    return spans


def section(h, reference, start, duration):
    spans = entries(h,start,duration)
    if reference is not None:
        reference.data = [(left,reference.fetch(left,right-left)) for left,right in spans]
    try:
        # Let libhdf5 decode and validate the compressed chunks (Fletcher32).
        a = np.asarray(h[start*HERTZ:(start+duration)*HERTZ],dtype='<f4')
    finally:
        if reference is not None:
            reference.data.clear()
    if len(a)!=HERTZ*duration or not np.isfinite(a).all() or not np.any(a):
        raise ValueError('Bad channel')
    return a


def reduced(a):
    out = resample_poly(np.asarray(a,dtype=np.float64),4,25,window=('kaiser',5.0),
                        padtype='constant', cval=0.)
    return np.asarray(out/512.,dtype='<f4')


def store(folder, stem, a, original):
    tmp = folder/(stem+'.part')
    with tmp.open('wb') as f:
        np.save(f,a,allow_pickle=False)
    tmp.replace(folder/(stem+'.npy'))
    hashes = [original,digest(a.tobytes())]
    (folder/(stem+'.json')).write_text(json.dumps(hashes)+'\n')
    return hashes


def cached(folder,stem,shape,dtype):
    summary=folder/(stem+'.json')
    target=folder/(stem+'.npy')
    if not summary.exists() or not target.exists():
        return None
    hashes = json.loads(summary.read_text())
    a = np.load(target,allow_pickle=False)
    if a.shape!=shape or a.dtype.str!=dtype or digest(a.tobytes())!=hashes[1]:
        raise ValueError('Changed local array '+stem)
    return hashes


def get(row, folder, channels, cache, local):
    name = row['file']
    start = int(row['offset'])
    seconds = int(row['seconds'])
    day = name[:10]
    folder = folder/day
    folder.mkdir(parents=True,exist_ok=True)
    source = local/name if local else Remote(name, cache)
    records = []
    with h5py.File(source,'r') as f:
        for device in SET:
            g = f['recorders/Rec-'+device]
            if channels==SIDES:
                stem=device+'-positions'
                track = g['track']
                coordinates = np.column_stack([track[c][start:start+seconds] for c in 'xyz']).astype('<f8')
                if coordinates.shape!=(seconds,3) or not np.isfinite(coordinates).all():
                    raise ValueError(('Check track',name,device))
                fingerprint = digest(coordinates.tobytes())
                records.append([day,device,'positions',*store(folder,stem,coordinates,fingerprint)])
            for channel in channels:
                stem=device+'-'+channel
                hashes=cached(folder,stem,(16000*seconds,),'<f4')
                if hashes is None:
                    wave=section(g['channels/Tetra-'+channel],None if local else source,start,seconds)
                    hashes=store(folder,stem,reduced(wave),digest(wave.tobytes()))
                    del wave
                print(day,stem,hashes[1][:12],flush=True)
                records.append([day,device,channel,*hashes])
            data = render(records)
            (folder/('sides.partial' if channels==SIDES else 'top.partial')).write_text(data)
    return records


def render(rows):
    s = io.StringIO()
    w = csv.writer(s,lineterminator='\n')
    w.writerow(['file_date','buoy','channel','native_sha256','array_sha256'])
    w.writerows(rows)
    return s.getvalue()


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('part',choices=['sides','top'])
    p.add_argument('output',type=Path,help='external folder for selected arrays')
    p.add_argument('checksums',type=Path,help='official ETH SHA256SUMS.txt')
    p.add_argument('--cache',type=Path,help='cache folder for metadata pages')
    p.add_argument('--local',type=Path,help='folder containing the original HDF5 files')
    p.add_argument('--one',help='fetch a single file date')
    args = p.parse_args()
    if (args.output.resolve().is_relative_to(HERE.parents[1])
            or (args.cache and args.cache.resolve().is_relative_to(HERE.parents[1]))):
        p.error('Use external directories for all caches')
    if args.part=='top':
        if not (HERE/'predictions.lock').is_file():
            p.error('Commit the predictions before opening Top')
        for line in (HERE/'predictions.lock').read_text().splitlines():
            pin, name=line.split()
            if digest((HERE/name).read_bytes())!=pin:
                raise ValueError('Prediction version differs: '+name)
    if not args.cache and not args.local:
        p.error('Specify --cache or --local')
    listing = args.checksums.read_bytes()
    if digest(listing)!=INPUTS:
        raise ValueError('Check the ETH manifest version')
    official = listing.decode().splitlines()
    results = []
    for r in manifest():
        if args.one and r['file'][:10]!=args.one:
            continue
        if r['archive_sha256']+'  Recordings/'+r['file'] not in official:
            raise ValueError('Missing archive pin')
        results.extend(get(r,args.output,SIDES if args.part=='sides' else ('Top',),args.cache,args.local))
    if not results:
        p.error('Check selection')
    if not args.one:
        out = args.output/(args.part+'.csv')
        out.write_text(render(results))
        expected = HERE/out.name
        if expected.exists() and out.read_text()!=expected.read_text():
            raise ValueError('Check array digests against '+expected.name)


if __name__=='__main__':
    main()
