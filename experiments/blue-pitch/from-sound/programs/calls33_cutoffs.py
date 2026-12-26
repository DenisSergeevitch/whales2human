"""The 33 sample calls with other cutoffs. calls33.py uses 5; the lists of this page use 9 and 12."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,finder as F
D=pd.read_csv('repo/experiments/blue-pitch/sample_calls.csv');T={}
for cut in(5,9,12):
    o={}
    for i in range(33):
        f=f'data/s33/{i:02d}.npz';z=np.load(f);t=float(z['t'])+.85;n=[h for h in F.run(f,cut,False,z['x'].astype(float)) if abs(h[1]-t)<=4]
        if n:h=max(n,key=lambda h:h[2]);o[i]=(h[2],h[5],h[15])
    T[cut]=o;d=pd.Series({i:D.start_pitch_hz[i]-v[2] for i,v in o.items()});print(f'cutoff {cut}: a call within 4 s in {len(o)} of 33, lowest score {min(v[0] for v in o.values()):.1f}; middle pitch within 0.5 Hz after one constant ({d.median():.2f} Hz) in {((d-d.median()).abs()<=.5).sum()}; rows without',[i for i in range(33) if i not in o])
print('same rows and pitches at all three:',T[5]==T[9]==T[12]);L=[len(np.load(f'data/s33/{i:02d}.npz')['x'])/250/60 for i in range(33)];print('minutes of sound, rows with less than 20 because the file begins or ends there:',{i:round(v,1) for i,v in enumerate(L) if v<19.99})
