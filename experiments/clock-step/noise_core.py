"""Look for a reversal of a coherent copy within a single noisy signal."""
import numpy as np

LOW, HIGH = 1080, 12000


def events(x):
    for second in range(len(x)//60000):
        block = x[second*60000:(second+1)*60000]
        energy = np.var(block.reshape(1000,60),axis=1)
        k = 201+int(energy[201:799].argmax())
        if energy[k] <= 0 or energy[k] < 9*np.median(energy):
            continue
        start = (k-1)*60
        frame = block[start-HIGH:start+180+HIGH].astype(np.float64)
        template = frame[HIGH:HIGH+180].copy()
        template -= template.mean()
        yield second,frame,template


def train(frame, template):
    # np.correlate computes only positions containing the complete template.
    p = np.correlate(frame, template, mode='valid')/np.sum(template**2)
    np.clip(p,-1,1,out=p)
    return p[HIGH+LOW:]+p[HIGH-LOW::-1]


def vote(frame, template, lag, sign):
    energy = np.sum(template**2)
    scores = []
    for offset in (-lag,lag):
        z = frame[HIGH+offset:HIGH+offset+180]
        z = z-z.mean()
        dot = sign*np.sum(z*template)
        den = np.sqrt(energy*np.sum(z**2))
        scores.append((dot/energy,dot/den if den else 0))
    i = int(scores[1][0]>scores[0][0])
    p,r = scores[i]
    if .06 <= p <= .85 and p-scores[1-i][0] >= .04 and r>=.25:
        return 2*i-1
    return 0


def decide(votes, checked):
    if len(votes)<max(6,checked/2):
        return dict(state='insufficient')
    n = len(votes)
    prefix = np.cumsum([v for t,v in votes])
    best = None
    for i in range(3,n-2):
        a,b = int(prefix[i-1]),int(prefix[-1]-prefix[i-1])
        if a*b>=0 or abs(a)*5<i*3 or abs(b)*5<(n-i)*3:
            continue
        correct = (n+abs(a)+abs(b))//2
        if correct*10>=9*n and (best is None or correct>best[0]):
            best = (correct,i,1 if a>0 else -1)
    if best:
        correct,i,direction = best
        return dict(state='switch',direction=direction,correct=correct,
                    last_pre_s=votes[i-1][0],first_post_end_s=votes[i][0]+1)
    return dict(state='stable' if 5*abs(int(prefix[-1]))>=4*n else 'inconclusive')


def scan(x):
    total = np.zeros(HIGH-LOW+1)
    checks = []
    count = 0
    for i,(second,frame,template) in enumerate(events(x)):
        if i%2:
            checks.append((second,frame,template))
        else:
            total += train(frame,template)
            count += 1
    out = dict(state='insufficient',train=count,checked=len(checks),votes=0)
    if count<4 or len(checks)<6:
        return out
    k = int(np.abs(total).argmax())
    score = float(total[k]/count)
    lag = k+LOW
    out.update(candidate_samples=lag,score=round(score,7))
    if abs(score) < .05:
        return out
    sign = 1 if score>=0 else -1
    votes = [(t,v) for t,f,h in checks if (v:=vote(f,h,lag,sign))]
    out.update(decide(votes,len(checks)),votes=len(votes))
    if out['state']=='switch':
        out['effect_ms'] = out['direction']*lag/60
    return out


def crosscheck(x):
    first = scan(x)
    if first['state']=='switch':
        return dict(first,method='first')
    if first['checked']<6 or abs(first.get('score',0))<.05:
        return dict(first,method='unsupported')
    samples = list(events(x))
    total = sum(train(f,h) for t,f,h in samples[1::2])
    k = int(np.abs(total).argmax())
    score = float(total[k]/first['checked'])
    if k+LOW != first['candidate_samples'] or abs(score)<.05 or np.sign(first['score'])!=np.sign(score):
        return dict(first,method='disagree')
    lag = k+LOW
    sign = 1 if score>0 else -1
    # The two folds have exactly the same lag and polarity.
    votes = [(t,v) for t,f,h in samples if (v:=vote(f,h,lag,sign))]
    result = decide(votes,len(samples))
    if result['state']!='switch':
        return dict(first,method='unresolved')
    return dict(result,train=first['train'],checked=len(samples),votes=len(votes),
                candidate_samples=lag,score=first['score'],reverse_score=round(score,7),
                effect_ms=result['direction']*lag/60,method='crossfit')
