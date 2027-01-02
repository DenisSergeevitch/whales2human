"""Reproduce the fixed score and independent reimplementation in a private temp dir.

No data, date-level results, feature vectors or visual bins are emitted into this checkout.
Usage: python replay.py DOM.csv ETP.xlsx times.csv [--emit]
Default compares to the included summary-level result.json. --emit emits the fresh summary.
"""
import argparse,json,os,shutil,subprocess,sys,tempfile,hashlib
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
PINS={
    'dom':'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45',
    'etp':'c60e9712dd09a44ac912d4591f672cabc3ffea0241392fcb053ae20cfc16114e',
    'map':'8a3c75b2b22ca31cbd407d175183861f3b52398fb1b7198bf5cf2c0f97ddce01',
}
QC_KEYS=('excluded','small_dates','n','days','exact_with_training',
         'rev_exact_with_training','shared_calendar_days','palindrome_count','palindrome_1ms')
SC_KEYS=('full','base','gain','scramble','support','tie_full','tie_base','n','days','n_up',
         'gain_ci','full_ci','LODO_gain','LOYO_full','LOYO_gain','transfer_rule','gain_rule',
         'delta_log','delta_band_9833','delta_log_LOYO')
AF_KEYS=('first_longer','opposite_rule','model_log','globally_reversed_model',
         'round1ms','round5ms','round10ms','jitter_1p5ms_24_draws_range')
PLAN_HASH='4f00f6638538d2d9e87736c0f3c17abb429a05da0795c2aaf116841ee73be30f'
PREV_HASH='cbed8aa55d1103aafed96e69ea2b19e803a0d3021ae4d1dd1e5bcb825bcbf707'
FROZEN_HASH='a1de77683a7683248a9296ac1e709d5ce81bc91530a7b328c5cb5b9e184f83ef'

def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def close(a,b,tol=1e-12):
    assert np.allclose(a,b,rtol=0,atol=tol),(a,b)

def compare(a,b):
    # Independent scorer transposes heatmap layout. We check even the discarded
    # intermediates, but only report summary concordance; no bins are emitted.
    assert a['QC']['n']==b['external_obs']==4190
    assert a['QC']['days']==b['external_dates']==48
    assert b['train_n']==2723 and b['dom_n']==2993
    assert len(a['panels'])==len(b['panels'])==216
    for k,p in a['panels'].items():
        q=b['panels'][k]
        assert p['n']==q['n'] and p['hidden']==q['hidden']
        assert np.array_equal(np.array(p['cells']).T,np.array(q['cells']))
    for k,v in a['summary'].items():
        source,kind=k.split('/')
        ss='dom' if source=='caribbean_later' else 'pac'
        w=b['results'][kind][ss]
        for x,y in [('full','full'),('base','masked'),('gain','gain'),('scramble','scramble'),
                    ('support','coverage_date_mean'),('gain_ci','gain_ci'),('full_ci','full_ci'),
                    ('n_up','positive_dates')]:
            close(v[x],w[y])
        close([v['tie_full'],v['tie_base']],w['ties_date_mean'])
        assert v['transfer_rule']==w['passed']['full']
        assert v['gain_rule']==w['passed']['interior']
        for row in a['day_details'][k]:
            close([row['full'],row['base'],row['scramble']],w['date_means'][row['date']])
    return {'scored_panels_verified':8,'full_model_and_masked_gates_agree':True,
            'daywise_concordance':True}

def minimise(a,b,after):
    review=compare(a,b)
    return {
        'input_sha256':PINS,
        'plan_sha256':PLAN_HASH,'prior_plan_sha256':PREV_HASH,'scorer_sha256':FROZEN_HASH,
        'training':{'n':2723,'dates':65,'before_cap':3311},
        'later_caribbean':{'n':2993,'dates':14},
        'external_pacific':{k:a['QC'][k] for k in QC_KEYS if k in a['QC']},
        'scores':{name:{k:s[k] for k in SC_KEYS if k in s} for name,s in a['summary'].items()},
        'exploratory_after_score':{name:{k:s[k] for k in AF_KEYS} for name,s in after.items()},
        'independent_replay':review,
    }

def rec(a,b):
    if isinstance(a,dict):
        assert isinstance(b,dict) and set(a)==set(b)
        for k in a:rec(a[k],b[k])
    elif isinstance(a,list):
        assert isinstance(b,list) and len(a)==len(b)
        for x,y in zip(a,b):rec(x,y)
    elif isinstance(a,bool) or isinstance(a,int) or isinstance(a,str) or a is None:
        assert a==b
    else:close(a,b)

def run(dom,etp,mp):
    assert digest(HERE/'protocol/SCALE-TRANSFER.md')==PLAN_HASH
    assert digest(HERE/'protocol/PREVIOUS-MIRROR.md')==PREV_HASH
    assert digest(HERE/'scales.py')==FROZEN_HASH
    paths=[Path(p).resolve() for p in (dom,etp,mp)]
    for p,want in zip(paths,PINS.values()):
        assert digest(p)==want,('Unexpected input hash',p.name)
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'}
    # Explicit temp root outside repository (not user-overridable via TMPDIR).
    with tempfile.TemporaryDirectory(prefix='coda-mirror-replay-',dir='/tmp') as tmp:
        tmp=Path(tmp);(tmp/'data').mkdir();(tmp/'outputs').mkdir()
        domp=tmp/'data'/'DominicaCodas.csv';etpp=tmp/'data'/'ETP.xlsx';mapp=tmp/'data'/'times.csv'
        for a,b in zip(paths,[domp,etpp,mapp]):shutil.copyfile(a,b)
        def work(script,args):
            r=subprocess.run([sys.executable,'-B',str(HERE/script),*map(str,args)],
                             cwd=tmp,env=env,capture_output=True,check=True)
            return r.stdout
        work('scales.py',[domp])
        a=json.loads((tmp/'outputs'/'scale-aggregate.json').read_text())
        b=json.loads(work('verify_scales.py',[domp,etpp,mapp]))
        work('after_score.py',[domp])
        post=json.loads((tmp/'outputs'/'after-score.json').read_text())
        return minimise(a,b,post)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dom');p.add_argument('etp');p.add_argument('mapping')
    p.add_argument('--emit',action='store_true',help='emit summary only (no per-date or event output)')
    o=p.parse_args()
    summary=run(o.dom,o.etp,o.mapping)
    if o.emit:print(json.dumps(summary,indent=2,sort_keys=True))
    else:
        rec(summary,json.loads((HERE/'result.json').read_text()))
        print('PASS: frozen-source replay, all 8 scores, two independent implementations; aggregate result matches.')
