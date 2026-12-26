"""Reviewer: whole recordings of 13 September 2016 from 02:15 on. Columns: recording, windows of 22 s with a steady row, windows, clicks. Downloads sound.
python3 -I review_day13.py finder.py names.json"""
import sys,importlib.util,json,re
from concurrent.futures import ThreadPoolExecutor
import numpy as np
spec=importlib.util.spec_from_file_location('finder',sys.argv[1]); F=importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
N={}
for n,s in json.load(open(sys.argv[2])):
    m=re.search(r'\.1\.(\d{8})T(\d{6})Z\.flac$',n)
    if m: N[m[1]+'T'+m[2]]=n
K=sorted(k for k in N if '20160913T02'<=k<'20160914T00')
def one(k):
    x=F.sound(N[k],None); t,a,noise,dur=F.clicks(x); w=[F.heard(t,a,b)[0] for b in np.arange(0,dur-22,22)]; return k,sum(w),len(w),len(t)
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one,K): print(*r,flush=True)
