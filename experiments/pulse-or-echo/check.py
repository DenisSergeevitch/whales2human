"""Offline checks for the CLI, pulse readout, abstentions and saved counts."""
from pathlib import Path
import csv
import json
import subprocess
import sys
import tempfile
import numpy as np
import soundfile as sf
from gate import FS, diff
from pulse import classify,curve,period,CONT,COPY,NONE
from packets import scan
from trials import make,T
from challenge import indistinguishable
from audit import aliases

HERE = Path(__file__).resolve().parent


def check_waveforms():
    for i in range(48):
        indistinguishable(i)
        for arm,expected in [('internal',CONT),('echo',COPY)]:
            raw,ds,p = make(i,arm)
            xs = [diff(x) for x in raw]
            verdict = classify(raw,xs,T,ds)
            assert verdict['state']==expected
            for z,t,d,x in zip(raw,T,ds,xs):
                scores = curve(z,x,t,d+966)
                assert period(scores)==p
                for pos in (p,2*p,d,d+p):
                    ref = abs(np.corrcoef(x[t-30:t+31],x[t+pos-30:t+pos+31])[0,1])
                    assert abs(float(scores[pos])-ref)<1e-8
        assert np.array_equal(make(i,'repeat')[0],make(i,'echo')[0])
    aliases()
    raw,ds,_ = make(1,'echo')
    assert scan([np.zeros(1),np.zeros(70)],0)['links']==[]
    for z in [raw[:,:T[0]+ds[0]+500],raw.copy()]:
        if z.shape==raw.shape:
            z[0,T[0]]=1.
        assert classify(z,[diff(x) for x in z],T,ds)['state']==NONE
    try:
        scan([np.array([np.nan]),np.zeros(20)],0)
    except ValueError:
        pass
    else:
        raise AssertionError('NaN accepted')
    print('768 independent Pearson comparisons, clipping, missing tail, silence and NaN OK')


def file_test():
    for arm,expected in [('internal',CONT),('echo',COPY),('missing',COPY)]:
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)/'data'
            subprocess.run([sys.executable,HERE/'trials.py',arm,folder],check=True)
            a,b = folder/'A.wav',folder/'B.wav'
            def run(tool):
                return subprocess.run([sys.executable,HERE/tool,a,b,'--offset-ms','0'],
                                      capture_output=True,check=True)
            result = json.loads(run('packets.py').stdout)
            assert len(result['links'])==1 and result['links'][0]['state']==expected
            assert result['links'][0]['contrast']['distinct']
            assert 'candidates' in json.loads(run('pulse.py').stdout)
            sf.write(a,np.zeros(500),44100)
            try:
                run('packets.py')
            except subprocess.CalledProcessError:
                pass
            else:
                raise AssertionError('wrong sample rate accepted')
    print('PCM command line and sample rate guards OK')


def recount():
    def read(stem):
        with (HERE/'results'/(stem+'.csv')).open() as f:
            return list(csv.DictReader(f))
    field = [r for r in read('field') if r['shift_ms']=='0']
    assert len(field)==5 and all(r['state']==NONE and r['a_reason']==r['b_reason']=='no_period' for r in field)
    early = read('trials')
    late = read('packet_trials')
    assert len(early)==624 and len(late)==816
    for arm,expected,old,new in [('internal',CONT,0,48),('different_index',CONT,0,48),
                                  ('echo',COPY,8,48),('off_grid',COPY,8,48),
                                  ('weak',COPY,0,42),('noisy',COPY,0,40),
                                  ('missing',COPY,6,48),('repeat',COPY,8,48)]:
        for rows,k,n in ((early,'blind',old),(late,'state',new)):
            sub = [r for r in rows if r['group']=='synthetic' and r['arm']==arm]
            assert len(sub)==48 and sum(r[k]==expected for r in sub)==n
    info = read('details')
    assert len(info)==6 and all(r['shared']==r['loose']=='0' and r['swap']=='1' for r in info)
    assert sum(r['result']==COPY for r in info)==4
    assert sum(r['distinct']=='True' for r in read('contrast'))==5
    shifts = read('shifts')
    assert len(shifts)==162
    for a,base,hits in [('15',1,2),('16',3,0)]:
        group = [r for r in shifts if r['a']==a]
        assert [int(r['restarts']) for r in group if r['shift_ms']=='0']==[base]
        assert sum(int(r['restarts'])>=base for r in group if r['shift_ms']!='0')==hits
    print('Saved five-link audit, separate packet set and shifts OK')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    check_waveforms()
    file_test()
    recount()
