"""shacheck.py : the SHA-256 of every recording I read, beside those the project publishes"""
import csv,glob,re,os
mine={}
for f in ('sha-384.csv','sha-705.csv','sha-384-one.csv','sha-705-one.csv','sha-384-empty.csv','sha-705-empty.csv','dev-sha.csv','dev-sha2.csv'):
    for r in csv.reader(open(f)):
        n=[x for x in r if '.flac' in x]; h=[x for x in r if re.fullmatch('[0-9a-f]{64}',x)]
        if n and h: mine[os.path.basename(n[0])[:-5]]=h[0]
pub={}
for f in glob.glob('../../repo/experiments/**/*sha256*',recursive=True):
    for l in open(f,errors='ignore'):
        h=re.search('[0-9a-f]{64}',l); n=re.search(r'(AMAR\d+\.\d{8}T\d{6}Z)',l)
        if h and n: pub.setdefault(n[1],set()).add(h[0])
both=[n for n in mine if n in pub]; print(len(mine),'recordings read,',len(both),'with a published SHA-256, equal in',sum(mine[n] in pub[n] for n in both))
for n in both:
    if mine[n] not in pub[n]:
        print(n,mine[n][:12]);
        for f in glob.glob('../../repo/experiments/**/*sha256*',recursive=True):
            for l in open(f,errors='ignore'):
                if n in l: print('   ',os.path.basename(f),l.strip()[:220])
