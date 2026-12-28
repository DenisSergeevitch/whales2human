"""Change the list or the waveform. Reuse identical pre-row observations."""
from argparse import ArgumentParser
from pathlib import Path
import csv
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from sound import FS, COS, B, checked, calibration, reference, read, detect, envelope, combine, match
import duckdb

KEYS = 'pair recorder recording a r marks solo status pre_n pre host_n late_n'.split()
FIELDS = 'post_n post list_n listed new_n changed shared base_shared new_shared entered assigned'.split()
HEADER = KEYS+[f'{mode}_{k}' for mode in ('up','down') for k in FIELDS]


def select(peaks, g, left, right, shift=0.):
    """Use only marks in the window. Apply a list shift before thinning."""
    ok = ((peaks.t>=left*FS) & (peaks.t<right*FS) & (peaks.u@g > COS+1e-9))
    if shift<0:
        ok &= peaks.db+shift >= peaks.db.min()
    i = np.flatnonzero(ok)
    if len(i):
        i = i[np.r_[True,np.diff(peaks.t[i]) > 120*FS/1000]]
    out = peaks.subset(i)
    return out._replace(db=out.db+shift)


def steady(t, a):
    if len(t)<9:
        return False
    d = np.diff(t)/FS
    pace = np.array([np.median(d[max(i-5,0):i+6]) for i in range(len(d))])
    regular = (.3<pace) & (pace<2.) & (abs(d/pace-1)<.25)
    if regular.sum()<8:
        return False
    m = np.median(d[regular])
    return (max(d.max(),(t[0]-(a-15)*FS)/FS) < max(4.,3*m)
            and (a*FS-t[-1])/FS <= 2*m)


def level(db):
    return float(np.median(db)) if len(db)>=4 else None


def contrast(post, listed, changed, marks):
    i,j = match(changed,post)
    new = np.ones(len(changed.t),bool)
    new[i] = False
    matched,_ = match(changed.subset(new),marks)
    return [len(post.t),level(post.db),len(listed.t),level(listed.db),
            len(changed.t),level(changed.db),len(i),level(post.db[j]),level(changed.db[i]),
            int(new.sum()),len(matched)]


def measure(row, marks, solo_count, a, r, same, up, down, host, late):
    fixed = dict(pair=row['pair'],recorder=row['recorder'],recording=row['recording'],
                 a=a,r=r,marks=len(marks.t),solo=solo_count)
    prior = marks.u[(marks.t>=(a-15)*FS)&(marks.t<a*FS)]
    if len(prior)<9:
        return dict(fixed,status='catalogue')
    g = np.median(prior,axis=0)
    if not 0<np.linalg.norm(g)<np.inf:
        return dict(fixed,status='centre')
    g /= np.linalg.norm(g)
    if not steady(select(same,g,a-15,a).t,a):
        return dict(fixed,status='train')
    pre = select(same,g,a-10,a)
    if len(pre.t)<4:
        return dict(fixed,status='baseline')
    def later(peaks, shift=0.):
        return select(peaks,g,a+2,a+12,shift)
    post = later(same)
    x = dict(fixed,status='admit',pre_n=len(pre.t),pre=level(pre.db),
             host_n=len(later(host).t),late_n=len(later(late).t) if late is not None else None)
    for name,db,wave in [('up',10.,up),('down',-10.,down)]:
        values = contrast(post,later(same,db),later(wave),marks)
        x.update((name+'_'+k,v) for k,v in zip(FIELDS,values))
    return x


def store(out, folder, name, peaks):
    # Optional private counts and detection lists for a second analysis. No audio.
    if folder is not None:
        out[name] = np.column_stack((peaks.t,peaks.u,peaks.db))


def cases(lander, panel, tables, db, private=None):
    for ix in range(0,len(panel),2):
        pair = panel[ix:ix+2]
        if pair[0]['pair']!=pair[1]['pair'] or pair[0]['recorder']!=pair[1]['recorder']:
            raise ValueError('Pair mismatch')
        print('pair',pair[0]['pair'],pair[0]['recorder'],file=sys.stderr,flush=True)
        cal = calibration(lander,pair[0]['recorder'])
        def observe(w):
            return detect(lander,cal,w)
        original = [read(r) for r in pair]
        peaks = [observe(w) for w in original]
        for i,row in enumerate(pair):
            marks = reference(db,tables,row)
            x,y = original[i],original[1-i]
            solo,host = peaks[i],peaks[1-i]
            found,_ = match(marks,solo,1)
            q = np.sqrt(host.noise/solo.noise)
            pieces = x*envelope(marks.t)
            out = {}
            for label,p in [('source',marks),('original',solo),('host',host)]:
                store(out,private,label,p)
            for r in (.5,1.):
                same,up,down = (observe(combine(y,pieces,q,r,c)) for c in (1.,B,1/B))
                late = None
                if r==.5:
                    late = observe(combine(y,x*envelope(marks.t,1280),q,r,B))
                    store(out,private,'late',late)
                for label,p in [('same',same),('up',up),('down',down)]:
                    store(out,private,label+str(int(2*r)),p)
                for a in [15,45,75,105]:
                    yield measure(row,marks,len(found),a,r,same,up,down,host,late)
            if private is not None:
                with (private/(row['recorder']+'-'+row['recording']+'.npz')).open('xb') as f:
                    np.savez(f,**out)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('audio',type=Path)
    parser.add_argument('tables',type=Path)
    parser.add_argument('--private',type=Path,help='new directory outside the checkout for local peak lists')
    args = parser.parse_args()
    lander,panel = checked(args.audio,args.tables)
    if args.private:
        if args.private.resolve().is_relative_to(Path(__file__).resolve().parents[2]):
            parser.error('Keep the peak lists outside the repository')
        args.private.mkdir(mode=0o700)
    writer = csv.DictWriter(sys.stdout,fieldnames=HEADER,lineterminator='\n')
    writer.writeheader()
    with duckdb.connect(config={'threads':1}) as db:
        for case in cases(lander,panel,args.tables,db,args.private):
            writer.writerow({k:f'{v:.8f}' if isinstance(v,float) else v for k,v in case.items()})
            sys.stdout.flush()


if __name__ == '__main__':
    main()
