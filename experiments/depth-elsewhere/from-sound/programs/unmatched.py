"""after the second outside round: how many of my full whales without a strict partner have a table whale of the same recording within 6 degrees (that was given to another track, or lost on distance)?
run in output/. bearing b of extras-2.csv is already turned."""
import sys,numpy as np,pandas as pd
D=lambda a,b:np.abs((a-b+180)%360-180)
M=pd.read_csv('whales-2-match.csv'); E=pd.read_csv('extras-2.csv'); E=E[E.enter&E.file.isin(M.file)]
if sys.argv[1:]: E=E[E.group==sys.argv[1]]
from scipy.optimize import linear_sum_assignment as lsa
n=near=part=0
for (d,f),g in E.groupby(['deployment','file']):
    h=M[(M.deployment==d)&(M.file==f)]
    if not len(h): continue
    x=D(h.bearing.values[:,None],g.b.values); c=np.where(x<6,np.abs(np.log(g.range.values/h.range.values[:,None])),99.); i,j=lsa(c); t={b for a,b in zip(i,j) if c[a,b]<99}
    n+=len(g); part+=len(t); near+=sum(x[:,k].min()<6 for k in range(len(g)) if k not in t)
print(f'recordings of the table: {n} full whales of mine, {part} with a strict partner, {n-part} without; of these {near} have a table whale within 6 degrees, {n-part-near} have none')
s=E[E.group=='table']; print('scored groups:',E.group.value_counts().to_dict())
