# S3549A · Figshare recordings and tag data

26 December 2026 · @loglapa with Codex

I searched DataCite for Figshare records and screened titles for
sperm whale acoustics, movement and tags. Of 417 records returned,
24 passed the two title filters below. Removing records ending in a
version suffix left 11 entries, including three collections. I followed
the collection links and checked article metadata and file lists.

* Wen, Chang and colleagues' Taiwan ASACTER [images](https://doi.org/10.6084/m9.figshare.24053322)
  and five sound examples from 9 July 2023
  ([1](https://doi.org/10.6084/m9.figshare.24053388),
  [2](https://doi.org/10.6084/m9.figshare.24153720),
  [3](https://doi.org/10.6084/m9.figshare.24153738),
  [4](https://doi.org/10.6084/m9.figshare.24153744),
  [5](https://doi.org/10.6084/m9.figshare.24154692))
  list WAV clips of 5–27 seconds with JPEG images. No synchronized depth
  identified. Five examples on one voyage cannot establish five encounters.
* [Pérez-Jorge et al.](https://doi.org/10.6084/m9.figshare.23435097)
  give supplementary tables and figures for a time-depth model in a
  DOCX summarizing 12 tagged whales. [Oliveira et al.](https://doi.org/10.6084/m9.figshare.21355338)
  describe multi-sensor data for 24 whales. The listed file is a
  10,865-byte CSV, with no raw sound listed.
* [Isojunno et al.](https://doi.org/10.6084/m9.figshare.3563916)
  provide model code and data for tag-boat responses.
  [Schmidt et al.](https://doi.org/10.6084/m9.figshare.7410545)
  provide an ossicle supplement in PDF. Neither listing established
  paired tag sound and depth.

No new deployment with continuous audio, synchronized depth and verified
caller and arrivals across dives identified. Metadata only. Title
filters can miss generic names and file lists can conceal embedded data.
No recordings copied. Repeat in an empty directory. Live counts can change.

```sh
set -e
curl -fsSL --max-time 45 -G https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "Physeter macrocephalus") AND publisher:*figshare*' --data-urlencode 'page[size]=500' >catalog
python3 - >list <<'PY'
import json,re
a=json.load(open('catalog'))
print(a['meta']['total'],len(a['data']))
for d in a['data']:
 t=d['attributes']['titles'][0]['title']
 if re.search('sperm whale|physeter|dtag',t,re.I) and re.search('tag|depth|movement|click|sound|acoustic|signal|dive|coda|biosonar|vocal',t,re.I):print(d['id'],t[:105])
PY
python3 - <<'PY'
import json,subprocess,re
for line in open('list'):
 doi=line.split()[0]
 if not doi.startswith('10.') or re.search(r'\.v\d+$',doi):continue
 endpoint='collections' if '.c.' in doi else 'articles'
 url='https://api.figshare.com/v2/'+endpoint+'/'+doi.split('.')[-1]
 if endpoint=='collections':url+='/articles'
 p=subprocess.run(['curl','-fsSL','--max-time','30',url],capture_output=True)
 if p.returncode:
  print(doi,'unresolved',p.stderr.decode()[:75]);continue
 a=json.loads(p.stdout)
 if endpoint=='collections':
  print(doi,[r['id'] for r in a]);continue
 print(doi,a['version'],[r['full_name'] for r in a['authors']][:2],len(a['files']),[f['name'] for f in a['files']][:3])
 print(re.sub('<[^>]*>',' ',a['description'])[:320])
PY
for id in 3563916 7410545 21355338
do
 curl -fsSL "https://api.figshare.com/v2/articles/$id" | python3 -c 'import json,sys
a=json.load(sys.stdin)
print(a["doi"],a["version"],a["authors"][0]["full_name"],[(f["name"],f["size"]) for f in a["files"]][:6],a["description"][:245])'
done
```
