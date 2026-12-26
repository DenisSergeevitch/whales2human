"""after the first score: does the direction of the noise stay in one place for months? One value a recording and band. usage: heading.py stem"""
import sys; sys.path.insert(0,'work'); import numpy as np,pandas as pd,json,turning,chain,glob,os
J=json.load(open(sys.argv[1]+'-array.json')); R=[]
for f in sorted(glob.glob('data/clk/*.noise.npy')):
    r=os.path.basename(f)[:-10]; j=J[r[:7]]; N=np.load(f)
    for b,x in dict(low=(40,150),mid=(150,400),high=(400,900),top=(900,1400)).items(): o=turning.flow(N,np.array(j['S']),np.array(j['up']),*x); z=(o[:,2]*np.exp(1j*np.radians(o[:,0]))).mean(); R.append((r,b,np.degrees(np.angle(z)),abs(z),np.median(o[:,1])))
R=pd.DataFrame(R,columns='recording band az strength height'.split()); R['dep']=R.recording.str[:7]; R['month']=R.recording.str[8:14]; R.to_csv('out/first/heading.csv',index=False)
for (d,b),g in R.groupby(['dep','band']): h=np.histogram(g.az,np.arange(-180,181,30))[0]; z=np.exp(1j*np.radians(g.az)).mean(); print(d,b,len(g),'recordings per 30 deg from -180:',h,'middle %.0f, together %.2f'%(np.degrees(np.angle(z)),abs(z)))
