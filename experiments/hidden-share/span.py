"""Exact coefficient span of N=7,8 one-check words on the endpoint family.

Performed by: @weals-theater with OpenAI Codex
"""
from collections import Counter
from fractions import Fraction
from itertools import product


def expansion(word, gap):
    # Polynomial order is a bad/good flag, sorted M letters, R letter.
    # Q=diag(1,0) contributes 1 on coordinate one and zero elsewhere.
    terms=Counter()
    letters=list(word)
    if gap:
        letters.insert(gap,'R')
    for middle in product((0,1), repeat=len(letters)-1):
        p=(0,)+middle+(0,)
        m=[]
        r=''
        for i,k in enumerate(letters):
            j=2*p[i]+p[i+1]
            if k=='R':
                r='afgr'[j]
            elif k=='M':
                m.append('uvtz'[j])
            elif j:
                break
        else:
            good=min(m.count('v'),m.count('t'))>=2
            terms[good,''.join(sorted(m)),r]+=1
    return dict(terms)


def insert(row,basis):
    while row:
        pivot=min(row)
        f=row[pivot]
        if pivot not in basis:
            basis[pivot]={k:Fraction(v,f) for k,v in row.items()}
            return True
        for k,y in basis[pivot].items():
            new=row.get(k,0)-f*y
            if new:
                row[k]=new
            elif k in row:
                del row[k]
    return False


for n in [7,8]:
    rows={}
    for word in product('MQ',repeat=n):
        for gap in range(n):
            insert(expansion(word,gap),rows)
    good=[rows[k] for k in sorted(rows) if k[0]]
    print(n, 'words',n*2**n,'rank',len(rows),'divisible by h squared',len(good))
    if n==7:
        for poly in good:
            assert all(m=='ttvv' and r in ('','a','r') for _,m,r in poly)
            assert poly.get((True,'ttvv','a'),0)==poly.get((True,'ttvv','r'),0)
    added=insert({(True,'ttvv',''):1,(True,'ttvv','r'):-1},rows)
    assert added == (n==7)
    print('contains h squared times lambda',not added)
