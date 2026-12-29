"""final_table.py: final table of all calls, neighbour check, places. -> all_calls_echo.csv (shareable), all_calls_echo_full.pkl"""
import pandas as pd,numpy as np,subprocess,os,re
EXE=os.environ['EF'];A=pd.read_pickle('../cache/count/all_echo.pkl')
found=A.echo|A.echo2;A['edge']=found&(A.delay<=45);A['has_echo']=found&~A.edge
W=pd.read_csv('own_click.csv');A['own_click']=A.has_echo&A.id.isin(W[W.own_click].id);A['has_echo']&=~A.own_click   # from own_click.py
q=A[A.has_echo&(A.col=='Dominica clips')&A.file.str.startswith('s07')].copy();q['n']=q.file.str[4:].astype(int);q=q.sort_values('n')
def near(n,d):
    i=np.flatnonzero(np.diff(n)<=3);return np.median(np.abs(np.diff(d)[i])),len(i)
r=near(q.n.values,q.delay.values);g=np.random.default_rng(0);S=np.array([near(q.n.values,g.permutation(q.delay.values))[0] for _ in range(20000)]);print('neighbouring clips: pairs',r[1],'median change of delay ms',r[0],'shuffled median',np.median(S),'p',(1+(S<=r[0]).sum())/20001)
t=subprocess.run([EXE,'tag','water=../cache/count/water_dominica.txt'],input='\n'.join(map(str,A.delay.fillna(0))),capture_output=True,text=True).stdout;A['m']=[float(l.split()[1]) for l in t.splitlines()]
def ans(r):
    if r.hold:return 'held back until the score of T-3198 is public',np.nan
    if not np.isfinite(r.p):return 'sound too short or cut off at the end',np.nan
    if r.click<6:return 'clicks not audible at the listed times',np.nan
    if r.edge:return 'only the tail of the click (40-45 ms)',np.nan
    if r.own_click:return "the call's own next click",np.nan
    if not r.has_echo:return 'undecided, no echo that stands out',np.nan
    return ('echo, depth if the caller carried the recorder',r.m) if re.search('Dominica|tag with',r.col) else ('echo, recorder fixed: no depth from the delay alone',np.nan)
B=[ans(r) for r in A.itertuples()];A['answer']=[b[0] for b in B];A['depth_if_wearer_m']=[b[1] for b in B];A['collection']=A.col
print(A.answer.value_counts().to_string());e=A[A.has_echo];print(e.groupby('col').size().to_dict());pd.set_option('display.width',200);print(e.sort_values(['file','start'])[['file','clicks','delay','depth_if_wearer_m','echo','label']].to_string(index=False))
d=pd.read_csv('../coda-language/dive-labels/all_calls.csv').set_index('id').depth_m;k=e[e.id.isin(d.dropna().index)];print('with depth meter',[(round(d[i]),m) for i,m in zip(k.id,k.depth_if_wearer_m)])
A=A.sort_values(['col','file','start']);A['order_in_file']=A.groupby('file').cumcount()+1;A.to_pickle('../cache/count/all_calls_echo_full.pkl')
O=A[['collection','file','order_in_file','clicks','answer']].copy();O['delay_ms']=A.delay.where(A.has_echo);O['p']=A.p.round(5);O['depth_if_wearer_m']=A.depth_if_wearer_m;O['rule']=np.where(A.has_echo,np.where(A.echo,'fixed','second'),'');O=O[~A.hold.values];O.to_csv('all_calls_echo.csv',index=False);print(len(O),'rows',os.path.getsize('all_calls_echo.csv')//1000,'kB')
s=pd.read_pickle('../cache/count/all_echo_sum.pkl');print(s[['collection','calls','tested','p01','share','control_share','counts']].round(3).to_string())
