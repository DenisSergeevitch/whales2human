"""files.py > FILES.csv: every sound file of the 18 Rockhopper deployments of T-2666, with the time in its name (UTC), from the public list of the bucket"""
import json,urllib.request,urllib.parse,re
B='https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?'
DEP='dep01_s1 dep01_s3 dep01_s6 dep01_s7 dep02_s1 dep02_s3 dep02_s6 dep02_s7 dep02_s9_2 dep03_s1 dep03_s3 dep03_s6 dep03_s7 dep03_s9 dep04_s3 dep04_s6 dep04_s7 dep04_s9'.split()
print('deployment,start,name')
for d in DEP:
    tok=None; out=[]
    while 1:
        q=dict(prefix='boem/audio/boem_ngomexpam/rockhopper/%s/audio/'%d,fields='items(name),nextPageToken',maxResults='1000')
        if tok: q['pageToken']=tok
        r=json.load(urllib.request.urlopen(B+urllib.parse.urlencode(q),timeout=60)); out+=[m[0] for m in (re.search(r'\d{8}_\d{6}Z(?=\.flac$)',i['name']) for i in r.get('items',[])) if m]; tok=r.get('nextPageToken')
        if not tok: break
    for n in sorted(out): print('%s,%s-%s-%sT%s:%s:%s,%s'%(d,n[:4],n[4:6],n[6:8],n[9:11],n[11:13],n[13:15],n))
