"""PLAN2.md on the full Hawaii meetings, with the locked functions of dirs.py, score.py, read.py, unchanged. python -P run2.py used|new WORKERS
used: only minutes the rule has already seen, to check this program and the files. new: all the others, once."""
import sys,json,pickle,hashlib,collections; from pathlib import Path; H=Path(__file__).resolve().parent; R=H.parents[1]; sys.path[:0]=[str(H)]
LOCK={'dirs.py':'4fcc8baf','score.py':'0a94651b','read.py':'3957f1b0'}
def split():
    U={}
    for r in json.load(open(H/'split.json')): U[r['cruise'],r['utc'][:19]]=r
    J=[]
    for f in json.load(open(H/'fetch_list.json')): J.append(dict(key=Path(f['name']).stem,file='cache/array/sound/'+Path(f['name']).stem+'.flac',utc=f['t'],cruise=f['cruise'],day=f['day'],kind=f['kind'],names=f['names'],sperm_seen=False,used=U.get((f['cruise'],f['t'][:19]))))
    return J
def one(r):
    import dirs
    try: return dirs.job(r)
    except Exception as e: return dict(r,error=repr(e)[:120])
if __name__=='__main__':
    from multiprocessing import Pool; import dirs; half,n=sys.argv[1],int(sys.argv[2]); assert all(hashlib.sha256((H/f).read_bytes()).hexdigest().startswith(s) for f,s in LOCK.items())
    J=[r for r in split() if bool(r['used'])==(half=='used')]; assert half=='used' or (H/'PLAN2.sha256').exists(),'lock first'; print(len(J),'minutes',flush=True)
    D=R/f'cache/array/full_{half}'; D.mkdir(exist_ok=True)   # saved in parts of 60 minutes, so that memory stays small; a finished part is not run again
    with Pool(n,dirs.init) as q:
        for i in range(0,len(J),60):
            f=D/f'{i:05d}.pkl'
            if f.exists(): continue
            O=q.map(one,J[i:i+60],chunksize=2); t=f.with_suffix('.tmp'); pickle.dump(O,open(t,'wb')); t.rename(f); print(i+len(O),[o['key']+' '+o['error'] for o in O if 'error' in o],flush=True); del O
    print('DONE',flush=True)
