"""Brute-force candidate interval endpoints on 500 small synthetic panels."""
from itertools import product
from random import Random
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from id_sourceprecision import bounds

rng=Random(172)
for i in range(500):
 groups=[]
 for j in range(5):
  k=rng.randrange(1,5)
  yes=rng.randrange(k+1)
  groups.append([(rng.randrange(10),int(a==yes)) for a in range(k)])
 low,high=0,0
 for radius in range(11):
  choices=[]
  for group in groups:
   outcomes=set()
   for v in product(*[(max(0,d-1),d+1) for d,c in group]):
    hits=[c for (_,c),x in zip(group,v) if x<=radius]
    outcomes.add(hits[0] if len(hits)==1 else -1)
   choices.append(outcomes)
  if all(0 not in q for q in choices):low=max(low,sum(q=={1} for q in choices))
  if all(q!={0} for q in choices):high=max(high,sum(1 in q for q in choices))
 assert bounds(groups,1)==(low,high)
print('500 synthetic panels matched independent endpoint enumeration')
