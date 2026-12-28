import sys,os,glob; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pandas as pd,overlay,score
s=sys.argv[1]; O=pd.concat([pd.read_csv(f).assign(rep=lambda x,i=i:x.rep+1000*i) for i,f in enumerate(sorted(glob.glob(s+'-overlay-?.csv')))]); P=pd.read_csv(s+'-pairs.csv'); a,o=P.apart.abs(),O.apart.abs()
overlay.tell(O,score.value(P),'all'); overlay.tell(O[o<20],score.value(P[a<20]),'12 to 20 degrees'); overlay.tell(O[o>=20],score.value(P[a>=20]),'20 or more'); O.groupby('rep').v.agg(lambda v:v.sum()/v.abs().sum()).round(4).to_csv(s+'-overlay.csv')
