"""after the critic: whales that my tracker makes out of nothing (echo sought 4.3 or 6.9 s too late, critic/ghost.py), and my score with and without the recordings that hold them; by place. usage: falsecheck.py folder-with-gh-files"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sys,glob,numpy as np,pandas as pd,score2 as S
G=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(sys.argv[1]+'/gh-*.csv'))],ignore_index=True); smp=pd.read_csv('sample.csv'); P=set(zip(*smp[smp.group=='pairs'][['deployment','file']].values.T)); G=G[[k in P for k in zip(G.deployment,G.file)]]
print('full whales by delay added (s)',G[G.enter].groupby('off').size().to_dict()); print(G[G.enter].groupby(['deployment','off']).size().unstack(fill_value=0).to_string())
bad=set(zip(*G[(G.off>0)&G.enter][['deployment','file']].values.T)); E=pd.read_csv('extras-2.csv'); E['bearing']=E.b; c=['deployment','file','depth','range','bearing']; e=set(zip(E.deployment,E.file))&P; print('recordings with false whales',len(bad),'of',len(e),'; whales in them',sum(k in bad for k in zip(E.deployment,E.file) if k in P))
S.show(E[c],'my whales, all',only=P); S.show(E[c],'my whales, recordings without false ones',only=P-bad); S.show(E[c],'my whales, recordings with false ones',only=P&bad)
T=pd.read_csv('../../repo/experiments/depth-elsewhere/elsewhere.csv')[c]; S.show(T,'table, recordings without false ones',only=P-bad); S.show(T,'table, recordings with false ones',only=P&bad)
for s in ('sav','wil'): q={k for k in P if k[0].startswith(s)}; S.show(E[c],'my whales '+s,only=q); S.show(T,'table '+s,only=q)
