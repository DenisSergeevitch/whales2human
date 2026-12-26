"""second look: made-up close pairs from the saved tables of bias.py; counts and error"""
import re,glob,numpy as np
D='$ROOT/leads/2969/ready/evidence/made/'
for src in ('tracks','truth'):
    A=[]
    for f in sorted(glob.glob(D+'bias*.txt')):
        cur=None
        for l in open(f):
            m=re.match(r'(tracks|truth)?\s*\((\d+), (\d+)\]\s+(-?[\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)',l)
            if not m: continue
            cur=m.group(1) or cur
            if cur==src and int(m.group(3))<=20: A.append([float(m.group(k)) for k in (4,5,7)])
    A=np.array(A); w=1/A[:,2]**2; print(src,'pairs 12-20:',int(A[:,1].sum()),'mean by pairs %+.3f'%(A[:,0]@A[:,1]/A[:,1].sum()),'by 1/se2 %+.3f'%(A[:,0]@w/w.sum()),'error %.3f'%(w.sum()**-.5))
