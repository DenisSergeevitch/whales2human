"""Check selected metadata both from independent complete listing and exact direct provider object lookup."""
import os,json,urllib.parse,urllib.request
from pathlib import Path
import independent as I
P=Path(os.environ['WHALE_TRANSFER_REVIEW_DIR']).resolve(); W=Path(os.environ['WHALE_TRANSFER_WORK']).resolve()
pins=json.loads((W/'pins/selected.json').read_text()); found=I.selected()
for rec,units in found.items():
 allrows=json.loads((P/(rec+'.metadata.json')).read_text()); chosen=[]
 for unit in units:
  a=next(x for x in allrows if x['key']==unit); b=next(x for x in pins if x['unit']==unit)
  for k in ('name','size','md5Hash','generation','crc32c'): assert str(a[k])==str(b[k]),(unit,k)
  url='https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o/'+urllib.parse.quote(a['name'],safe='')+'?fields=name,size,md5Hash,generation,crc32c'
  with urllib.request.urlopen(url,timeout=60) as f:d=json.load(f)
  assert all(str(a[k])==str(d[k]) for k in ('name','size','md5Hash','generation','crc32c'))
  chosen.append(d|{'key':unit})
 (P/(rec+'.selected-metadata.json')).write_text(json.dumps(chosen,indent=2,sort_keys=True)+'\n')
 print(rec, units, 'verified')
