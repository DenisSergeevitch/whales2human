import json,sys,urllib.request,urllib.parse
def ls(prefix,delim=None):
    tok=None
    while True:
        q={'prefix':prefix,'maxResults':'1000'}
        if delim: q['delimiter']=delim
        if tok: q['pageToken']=tok
        d=json.load(urllib.request.urlopen('https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?'+urllib.parse.urlencode(q),timeout=120))
        yield from d.get('prefixes',[]); yield from ((o['name'],int(o['size'])) for o in d.get('items',[]))
        tok=d.get('nextPageToken')
        if not tok: return
if __name__=='__main__':
    for x in ls(sys.argv[1], '/'): print(x)
