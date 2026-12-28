"""the score with the upright wrong by 10 degrees in six ways. usage: tilts.py stem way out"""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,chain,score
stem,way=sys.argv[1],float(sys.argv[2]); J=json.load(open(stem+'-array.json')); F=pd.read_csv('data/list/hat-order.csv').drop_duplicates('recording'); T=[]
for r in F.recording:
    if chain.day_of(r)==score.DEV or not os.path.exists(f'data/clk/{r}.npz'): continue
    j=J[r[:7]]; R,_=chain.whales(dict(np.load(f'data/clk/{r}.npz')),np.array(j['S']),chain.tilt(np.array(j['up']),10.,way)); T+=[(r,chain.day_of(r),*x) for x in R]
T=pd.DataFrame(T,columns='recording station_day whale second bearing n'.split()); P=chain.pairs(T); score.line(f'upright wrong by 10 degrees towards {way:.0f}',P,True); print('   strangers',score.strangers(T,P,500))
