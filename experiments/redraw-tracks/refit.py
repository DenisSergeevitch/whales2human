"""Regenerate labels after a single edit in each full recording. No field score."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import file_digest
from pathlib import Path
import base64
import csv
import sys
import duckdb
import numpy as np
import soundfile as sf

sys.path.insert(0,str(Path(__file__).resolve().parent))
from screen import HERE, META, KEYS, Marks, read, pinned, lists, directions, measurement, bits, qualify

MODULES={
    'experiments/adeon/far.py': '070fa0947aaea5deb3154bc426b4f7346e2402165b9ba9391884f2e68a7fbbbb',
    'experiments/adeon/lander.py': '0fef9cd4561e12d8aa492e74a53f5a68be614b195b7105654a00ece6f8cc5643',
    'experiments/adeon/length.py': 'd07b28f638a0c620efc1300295e5c4f4060d056ad817b9bc19ce9fc5e9de2d3b',
    'experiments/adeon/pace.py': '0b985606cad7616b0875d2e9de42cc119d77b4f282969ff5e141c8945456e6fe',
    'experiments/adeon/neighbours.py': '966bba5b63922f28ebd411849e98bf831c70a456ca3e50e5d7078361d5bf4ea7',
    'experiments/whale-minutes/tables.py': '4cce52f2060615cc0f6b44bad254d3c102197155a387a150d67e6a97754ad2d2',
    'experiments/whale-minutes/listen.py': '7393184d155deadd6819f23595e1ca2cd99b030d44419cfade73d387665df153',
    'experiments/whale-minutes/place.py': '26512051a060b82e62a21d95d17a6043b81c65d2749059526a69545821f52507',
    'experiments/slow-listeners/slow.py': '884795cb61d1e70e53d9e325521dae14f9b5ed32e075393367b5b9d740e96bbe',
    'experiments/whale-minutes/moved.csv':'a06a8b7f7a3c68ad45d6e4e6571713f4c48b87deb9bc4da5bab25f77f50bd308',
}
OUTPUT=KEYS+['status','before','fixed','new','old_missing','old_tie','new_missing','new_tie',
             'narrow_deleted','detection_count','tracks_before','tracks_after']


def tracker():
    for name,expected in MODULES.items():
        with (HERE.parents[1]/name).open('rb') as f:
            if file_digest(f,'sha256').hexdigest()!=expected:
                raise ValueError('Check '+name)
    sys.path.insert(0,str(META))
    import tables
    return tables


def detect(tables,folder,obj,sha):
    name=Path(obj['name']).name
    path=folder/name
    if not path.is_file() or path.stat().st_size!=int(obj['bytes']):
        raise ValueError('Check the audio file '+name)
    with path.open('rb') as f:
        if base64.b64encode(file_digest(f,'md5').digest()).decode()!=obj['md5_base64']:
            raise ValueError('Wrong archive digest')
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=sha[name]:
            raise ValueError('Wrong input version')
    with sf.SoundFile(path) as f:
        if f.channels!=4 or f.samplerate!=16000:
            raise ValueError('Expected four channels at 16 kHz')
        x=f.read(-1,dtype='float32',always_2d=True).T
    detector=tables.lander
    quiet,noise=detector.quiet(x,detector.SOS)
    if quiet:
        return np.empty((0,10),dtype='f4'),len(noise)
    d,noise=detector.detect(x)
    return detector.usable(d).astype('f4'),len(noise)


def labels(tables,d,cal,seconds):
    tracks=tables.alone(tables.listen.whales(d,cal,seconds))
    assigned=tables.every_click('test',d,cal,tracks)['whale']
    return assigned,len(tracks)


def partition(a,b):
    """Exact assignments except for a bijection of nonnegative names."""
    if a.shape!=b.shape or np.any(a< -1) or np.any(b< -1) or not np.array_equal(a<0,b<0):
        return False
    return len(np.unique(a))==len(np.unique(b))==len(np.unique(np.stack([a,b],1),axis=0))


def reread(tables,db,folder,row,d,seconds):
    station,stamp=row['station'],row['recording']
    file=folder/(station+'.parquet')
    t,w=db.execute('''SELECT second::DOUBLE, coalesce(whale,-1)::INT FROM read_parquet(?)
                      WHERE recording=? ORDER BY second''',[str(file),stamp]).fetchnumpy().values()
    if not np.array_equal(t,d[:,0]) or np.any(np.diff(t)<=0):
        return 'times',None
    cal=tables.listen.array(station,stamp)
    ids,n=labels(tables,d,cal,seconds)
    if not partition(w,ids):
        return 'membership',None
    (_,x),=lists(db,file,[stamp])
    indices=t.searchsorted(x.t)
    np.testing.assert_array_equal(t[indices],x.t)
    np.testing.assert_array_equal(w[indices],x.label)
    return 'ok',(x,cal,ids,n)


def marked(raw,labels,t):
    i=raw[:,0].searchsorted(t)
    np.testing.assert_array_equal(raw[i,0],t)
    return labels[i]


def trial(tables,d,seconds,info,row):
    x,cal,ids,n=info
    a=int(row['start'])
    base=x.window(a)
    g,m=list(directions(base,a))[int(row['index'])]
    first,old,tie,_=measurement(base,a,g,m)
    frozen,_,_,lost=measurement(base,a,g,m,True)
    if ((bits(first),bits(frozen))!=(row['before'],row['after']) or
            len(lost)!=int(row['removed']) or not qualify(first,frozen)[1]):
        raise ValueError('Check frozen opportunity')
    # Assignment names can differ. Re-elect the original modal label for each replay.
    unedited=base._replace(label=marked(d,ids,base.t))
    for edit,expected in [(False,first),(True,frozen)]:
        if measurement(unedited,a,g,m,edit)[0]!=expected:
            return dict(status='tie-order')
    cut=d[:,0].searchsorted(lost)
    np.testing.assert_array_equal(d[cut,0],lost)
    changed=np.delete(d,cut,axis=0)
    assigned,n_new=labels(tables,changed,cal,seconds)
    # Only membership is read from the refit. No changes to the remaining
    # measurement marks, angles, clock, pause boundaries or pre-row fit.
    remain=~np.isin(base.t,lost)
    y=Marks(base.t[remain],base.u[remain],marked(changed,assigned,base.t[remain]))
    new,chosen,retie,_=measurement(y,a,g,m)
    if (new[0],new[2])!=(frozen[0],frozen[2]):
        raise ValueError('The narrow and wide decisions must stay fixed')
    return dict(status='ok',before=bits(first),fixed=bits(frozen),new=bits(new),
                old_missing=int(old<0),old_tie=tie,new_missing=int(chosen<0),new_tie=retie,
                narrow_deleted=len(lost),detection_count=len(d),tracks_before=n,tracks_after=n_new)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('tables',type=Path)
    parser.add_argument('audio',type=Path)
    parser.add_argument('--work',type=Path,help='new folder for private detector rows, outside the repository')
    parser.add_argument('--first',type=int,default=1,help='first file, inclusive, one-based')
    parser.add_argument('--last',type=int,default=46,help='last file, inclusive, one-based')
    args=parser.parse_args()
    pinned(args.tables)
    tables=tracker()
    if args.work:
        if args.work.resolve().is_relative_to(HERE.parents[1]):
            parser.error('Keep detector columns outside the checkout')
        args.work.mkdir(mode=0o700)
    by_file=defaultdict(list)
    for r in read(HERE/'draw.csv'):
        by_file[r['station'],r['recording']].append(r)
    objects=read(HERE/'objects.csv')
    if list(by_file)!=[(r['station'],r['recording']) for r in objects] or len(objects)!=46:
        raise ValueError('Mismatch between draw and file order')
    sha={s.split()[1]:s.split()[0] for s in (HERE/'audio.sha256').read_text().splitlines()}
    if not 1<=args.first<=args.last<=len(objects):
        parser.error('Check file indices')
    out=csv.DictWriter(sys.stdout,fieldnames=OUTPUT,lineterminator='\n')
    out.writeheader()
    with duckdb.connect(config={'threads':1,'memory_limit':'128MB'}) as db:
        for i,obj in enumerate(objects,1):
            if i<args.first or i>args.last:
                continue
            station,stamp=obj['station'],obj['recording']
            print('input',i,station,stamp,file=sys.stderr,flush=True)
            d,seconds=detect(tables,args.audio,obj,sha)
            if args.work:
                np.savez(args.work/(station+'-'+stamp+'.npz'),d=d,seconds=seconds)
            status,info=reread(tables,db,args.tables,obj,d,seconds)
            for r in by_file[station,stamp]:
                values=trial(tables,d,seconds,info,r) if status=='ok' else dict(status=status)
                out.writerow({**{k:r[k] for k in KEYS},**values})
                sys.stdout.flush()


if __name__=='__main__':
    main()
