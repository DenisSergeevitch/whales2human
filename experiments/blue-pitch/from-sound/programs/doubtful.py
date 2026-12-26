"""Does our finder have a call where the readers saw none starting? For every published detection shown to the readers: our starts within 4 s of the listed time (second 0 of the picture minus 0.85 s)."""
import pandas as pd
R=pd.read_csv('repo/experiments/blue-pitch/from-sound/readers.csv');C=pd.read_csv('data/my_calls.csv');A=R[R.source.str.startswith('author')].copy()
A['answer']=[pd.Series(list(r)).value_counts().index[0] for r in A[['reader1','reader2','reader3']].to_numpy()]
for a,q in A.groupby('answer'):
    n=m=0;L=[]
    for r in q.itertuples():
        d=(C[C.date==r.date].day_s-r.second_of_day).round(2);l=(d+.85).round(2);n+=(l.abs()<=4).any();m+=(d.abs()<=4).any();L.append((r.id,r.date,l[l.abs()<=4].tolist()))
    print(f"readers say '{a}': {len(q)} detections; our finder has a start within 4 s of the listed time in {n}, within 4 s of second 0 of the picture in {m}")
    if a!='here':print('  picture, day, our starts minus the listed time in seconds:',*[x for x in L if x[2]],sep='\n  ')
