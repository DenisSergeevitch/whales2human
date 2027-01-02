import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import json,collections,numpy as np
W=collections.defaultdict(list)
for l in open('worlds.jsonl'):d=json.loads(l);W[d['kind']].append(d)
for w in('all','pair'):
    T=max(np.quantile([d[w]['gain'] for d in W[k]],.975) for k in W if k!='listens');R=max(np.quantile([d[w]['whale_minus_recorders'] for d in W[k]],.975) for k in W if k!='listens')
    print(w,'gain needed',round(T,1),' whale over recorders needed',round(R,1))
    for k in W:
        q=lambda n:np.quantile([d[w][n] for d in W[k]],[.025,.5,.975]).round(1);print(f"  {k:16s} n {len(W[k])} ratio {np.mean([d['ratio'] for d in W[k]]):.2f} s {np.quantile([d[w]['s'] for d in W[k]],[.025,.5,.975]).round(2)} gain {q('gain')} whale-recorders {q('whale_minus_recorders')} pass {np.mean([d[w]['gain']>T for d in W[k]]):.2f} both {np.mean([d[w]['gain']>T and d[w]['whale_minus_recorders']>R for d in W[k]]):.2f}")
