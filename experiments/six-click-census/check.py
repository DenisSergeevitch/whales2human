"""Open the count key only after the prediction file has been frozen."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys


def report(label, keys, pred, truth, details=True):
    s = Counter()
    for i in keys:
        a,b = pred[i]
        y = truth[i]['truth']
        s['full'] += a==y
        s['mean'] += b==y
        s['wins'] += a==y!=b
        s['losses'] += b==y!=a
    print(label,'n',len(keys),'full mean wins losses',s['full'],s['mean'],s['wins'],s['losses'])
    if details:
        for m in [0,1]:
            conf = [[0]*3 for _ in range(3)]
            for i in keys:
                conf[truth[i]['truth']-1][pred[i][m]-1]+=1
            print(['full','mean'][m],conf)
            print('errors',*[i for i in keys if pred[i][m]!=truth[i]['truth']])


def main(pred_path,key_path):
    for p in [pred_path,key_path]:
        print(sha256(p.read_bytes()).hexdigest())
    pred,truth = [json.loads(p.read_bytes()) for p in [pred_path,key_path]]
    assert set(truth)==set(pred) and len(pred)==420
    panels = {v['panel'] for v in truth.values()}
    main_ids = [i for i,v in truth.items() if v['panel'] in ('one','two','three')]
    report('balanced',main_ids,pred,truth)
    for panel in sorted(panels):
        report(panel,[i for i,v in truth.items() if v['panel']==panel],pred,truth)
    for name in sorted({x for v in truth.values() for x in v['files']}):
        ids = [i for i in main_ids if name not in truth[i]['files']]
        report('omit '+name,ids,pred,truth,False)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
