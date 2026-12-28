"""List every object of a public bucket under a prefix (metadata only, no sound)."""
import sys,urllib.request,urllib.parse,xml.etree.ElementTree as ET,csv
base,prefix,out=sys.argv[1:4]
ns={'s':'http://s3.amazonaws.com/doc/2006-03-01/'}
tok=None;rows=[]
while True:
    q={'list-type':'2','prefix':prefix,'max-keys':'1000'}
    if tok:q['continuation-token']=tok
    r=ET.fromstring(urllib.request.urlopen(base+'/?'+urllib.parse.urlencode(q),timeout=60).read())
    for c in r.findall('s:Contents',ns):
        rows.append([c.find('s:'+k,ns).text for k in('Key','Size','ETag','LastModified')])
    t=r.find('s:NextContinuationToken',ns)
    if t is None:break
    tok=t.text
w=csv.writer(open(out,'w'));w.writerow(['key','size','etag','modified']);w.writerows(rows);print(len(rows))
