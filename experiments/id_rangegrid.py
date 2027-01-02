"""Station-removal check on rounded arrivals, stopping at grid chains."""
import csv
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent
KEYS = 'ABCEF'


def inputs():
    source = HERE/'adeon/bahamas.py'
    raw = (HERE/'measured-whales/arrivals.csv').read_bytes()
    assert sha256(source.read_bytes()).hexdigest()=='0968c9f7f3a060f4d5313565aeaede642122193fe323d9a75e713d6f9aaf7126'
    assert sha256(raw).hexdigest()=='cda7bb64bab9e1803733be236fdae178766690b0aec417649d7e8c4f3623a72a'
    spec = spec_from_file_location('bahamas',source)
    engine = module_from_spec(spec)
    spec.loader.exec_module(engine)
    times = {key:[] for key in KEYS}
    for r in csv.DictReader(raw.decode().splitlines()):
        times[r['microphone']].append(float(r['s']))
    assert all(v and v==sorted(v) for v in times.values())
    return engine,times


def fold(omit):
    m, data = inputs()
    points, delays = m.grid()
    ids = [i for i,k in enumerate(KEYS) if k!=omit]
    if omit in data:
        del data[omit]
    times = [np.array(v) for v in data.values()]
    m.PLACE = m.PLACE[ids]
    m.PAIRS = list(combinations(range(len(times)),2))
    station_pairs = [(''.join(data)[i],''.join(data)[j]) for i,j in m.PAIRS]
    assert set(station_pairs)==set(combinations([k for k in KEYS if k!=omit],2))
    grid, delay = m.grid()
    np.testing.assert_array_equal(grid,points)
    np.testing.assert_allclose(delay,delays[:,ids],rtol=0,atol=1e-12)
    total = m.agreement(times,0,delay)
    pairs = m.PAIRS
    check = np.zeros(len(grid))
    m.PAIRS = [(0,1)]
    for i,j in pairs:
        check += m.agreement([times[i],times[j]],0,delay[:,[i,j]])
    np.testing.assert_array_equal(check,total)
    m.PAIRS = pairs

    rng = np.random.default_rng(0)
    runs = {}
    for trial in range(1,5):
        shifts = rng.uniform(30,1100,len(times))
        shifted = [np.sort((t+s)%1200) for t,s in zip(times,shifts)]
        runs[f'shift{trial}'] = m.chains(m.peaks(shifted,grid,delay),3)
    limit = 2*max(s for run in runs.values() for s,_ in run)
    runs['real'] = m.chains(m.peaks(times,grid,delay),8)
    kept = [p for s,p in runs['real'] if s>=limit]
    print(omit,len(pairs),sum(map(len,times)),f'{limit/2:.8f}',f'{limit:.8f}',len(kept),
          sum(map(len,kept)),[round(float(s),5) for s,p in runs['real']],flush=True)
    for name,run in runs.items():
        for rank,(score,path) in enumerate(run,1):
            yield [omit,len(data),len(pairs),sum(map(len,times)),name,rank,
                   f'{score:.9f}',len(path),f'{limit:.9f}',int(score>=limit) if name=='real' else '']


if __name__ == '__main__':
    rows = [r for key in [*KEYS,'none'] for r in fold(key)]
    with (HERE/'id-rangegrid.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('omit stations pairs arrivals run rank score windows cutoff passes'.split())
        out.writerows(rows)
