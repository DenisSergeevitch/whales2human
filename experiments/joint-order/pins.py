"""Review of #4398. Pin the indicated mark, test every adverse order.

Python and NumPy. Reuse the original hash-checked roster, no record output.
"""
from fractions import Fraction as Q
from functools import lru_cache
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from roster import Roster

SCALE = 10**10
LIMIT = 60
WIDTH = 260


def ends(times, delay):
    # end[i] is exclusive, except that the first row itself is always eligible.
    n = len(times)
    return tuple(next((j for j in range(i+1,n) if times[j]-t >= delay),n)
                 for i,t in enumerate(times))


def costs(word, end, mode, limit):
    """Fewest changes by total flips, ones and endpoint labels."""
    assert mode in ('both','listed','corrected')
    n = len(word)
    assert 0 < n < 250
    shape = (2,2,limit+1,n+1)
    states = {(1<<n)-1:None}
    for step in range(n):
        after = {}
        for mask, old in states.items():
            i = (mask & -mask).bit_length()-1
            for j in range(i,end[i]):
                if not mask>>j & 1:
                    continue
                for x in (0,1):
                    if j>i and ((mode=='listed' and word[j]) or
                                (mode=='corrected' and x)):
                        continue
                    e = int(word[j]!=x)
                    if e>limit:
                        continue
                    key = mask ^ (1<<j)
                    if key not in after:
                        after[key] = np.full(shape,1000,np.int16)
                    dst = after[key]
                    if step==0:
                        dst[x,x,e,x] = 0
                    else:
                        src = old[:,:,:limit+1-e,:step+1]
                        view = dst[:,x,e:,x:x+step+1]
                        np.minimum(view,src[:,x],out=view)
                        np.minimum(view,src[:,1-x]+1,out=view)
        states = after
    return states[0]


@lru_cache(maxsize=3000)
def local(word,end,mode,limit):
    """Round each best S-U down. All integer comparisons precede rounding."""
    n = len(word)
    limit = min(limit,n)
    states = costs(word,end,mode,limit)
    i,j,e,b = np.nonzero(states < n)
    s = states[i,j,e,b].astype(np.int64)
    # Free slots for added ones and zeros respectively.
    a = b+(s-i-j)//2
    c = n-1-b+(s+i+j)//2
    assert np.all(a+c >= n-1)
    m = np.arange(n,dtype=np.int64)
    size = n+m
    y = np.maximum(0,m-c[:,None])
    z = np.minimum(m,a[:,None])
    assert np.all(y<=z)
    final = b[:,None]+np.clip(size//2-b[:,None],y,z)
    num = s[:,None]*size-2*final*(size-final)
    exact = np.full((limit+1,n),100000000,dtype=np.int64)
    np.minimum.at(exact,e,num)
    assert np.max(exact)<100000000
    return (SCALE*exact)//size


def extend(previous, options):
    # At most both budgets. Drop options no better than using less of either.
    running = np.minimum.accumulate(np.minimum.accumulate(options,0),1)
    keep = running==options
    keep[1:] &= options[1:]<running[:-1]
    keep[:,1:] &= options[:,1:]<running[:,:-1]
    result = previous+options[0,0]
    for i,j in zip(*np.nonzero(keep)):
        if i+j:
            part = result[i:,j:]
            np.minimum(part,previous[:part.shape[0],:part.shape[1]]+options[i,j],out=part)
    return result


def panel(parts, delay, mode, limit):
    values = np.zeros((limit+1,WIDTH+1),np.int64)
    for blocks in parts:
        for b in blocks:
            values = extend(values,local(b.word,ends(b.times,delay),mode,limit))
        yield values


def threshold(row,count):
    # Strict bracket on both sides, including possible exact-zero ambiguity.
    assert np.all(np.diff(row)<=0)
    first = int(np.argmax(row<=0))
    assert first>0 and row[first-1]>0 and row[first]+count<=0
    return first


def display(*nums):
    return ' '.join(f'{float(x/SCALE):+.5f}' for x in nums)


def raw(blocks):
    near = [(x,y) for b in blocks for x,y,t,u in zip(
        b.word,b.word[1:],b.times,b.times[1:]) if u-t<Q(1,5)]
    print('Adjacent <0.2 total, differing, old 0 then 1, old 1 then 0',
          len(near),sum(x!=y for x,y in near),near.count((0,1)),near.count((1,0)))
    for width in (1,5,10):
        value = Q(0)
        for b in blocks:
            breaks = [0]+[i for i in range(1,len(b))
                          if b.times[i]-b.times[i-1]>width]+[len(b)]
            for i,j in zip(breaks,breaks[1:]):
                seg = b.word[i:j]
                n,k = len(seg),sum(seg)
                value += sum(x!=y for x,y in zip(seg,seg[1:]))-Q(2*k*(n-k),n)
        print('Split at gaps greater than',width,'S-U',f'{float(value):+.6f}')


def compare(label, blocks, baseline, sym, listed, corrected):
    n = sum(map(len,blocks))
    e,m = n//100,n//20
    count = len(blocks)
    print(label,'n blocks E M',n,count,e,m)
    raw(blocks)
    both = sym
    assert min(both[0,m],both[e,0],baseline[e,m])>0
    print('Both labels movable 0.2 worst pair and all three',
          display(min(both[0,m],both[e,0],baseline[e,m]),both[e,m]))
    assert all(np.array_equal(u,v) for u,v in zip(listed,corrected))
    for name,all3,pair0,pair1 in (
            ('E',both[:,m],baseline[:,m],both[:,0]),
            ('M',both[e],baseline[e],both[0])):
        low = threshold(all3,count)
        pair = np.minimum(pair0,pair1)
        high = threshold(pair,count)
        print(name,'window',low,high-1,'all three below and at',
              display(all3[low-1],all3[low]),'limiting pair at and above',
              display(pair[high-1],pair[high]))
    for mode,tables in [('listed',listed),('corrected',corrected)]:
        p,r = tables
        assert np.all(p>=sym[:len(p)]) and np.all(p>=r)
        k = threshold(p[e],count)
        print(mode,'0.2 S-U',display(p[e,m]),'first M',k,'below and at',
              display(p[e,k-1],p[e,k]),'0.3 S-U',display(r[e,m]))
        assert min(abs(int(p[e,m])),abs(int(r[e,m])))>count


def main(source,tools='tools'):
    roster = Roster(source,tools)
    large = roster.days.index(roster.largest)+1
    for cut in (False,True):
        full = roster.panel(both=cut)
        partial = [b for b in full if b.rank!=large]
        parts = partial,[b for b in full if b.rank==large]
        rows = {(mode,d):list(panel(parts,Q(d,10),mode,limit))
                for mode,delays,limit in (('both',(0,2),LIMIT),('listed',(2,3),28),
                                           ('corrected',(2,3),28)) for d in delays}
        for i,blocks in enumerate((partial,full)):
            label = ('both cut' if cut else 'historical')+(' full' if i else ' omit largest')
            compare(label,blocks,rows['both',0][i],rows['both',2][i],
                    *(tuple(rows[mode,d][i] for d in (2,3)) for mode in ('listed','corrected')))
            sys.stdout.flush()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main(*sys.argv[1:])
