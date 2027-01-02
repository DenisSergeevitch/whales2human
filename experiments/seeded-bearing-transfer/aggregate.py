"""Minimized disclosure: aggregate fixture counts, host gates, and a single scratch-output digest.
Run in replay scratch after summarize.py. Detailed outputs remain local.
"""
import hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
S=json.loads((D/'output/summary.json').read_text());G=S['gates']
paths=sorted(p.relative_to(D).as_posix() for p in (D/'output').rglob('*') if p.is_file())
manifest=''.join(f'{hashlib.sha256((D/p).read_bytes()).hexdigest()}  {p}\n' for p in paths).encode()
(D/'scratch-results.sha256').write_bytes(manifest)
aggregate={'gates':{k:v for k,v in G.items() if k!='near_sham_alarm_hosts'},'near_sham_alarm_host_count':len(G['near_sham_alarm_hosts']),'trial_classifications':S['counts'],'untouched_phantom_association_max_count':max(h['data']['untouched-None']['full']['target_count'] for h in S['hosts'].values()),'untouched_phantom_association_denominator':150,'complete_private_output_manifest_sha256':hashlib.sha256(manifest).hexdigest(),'complete_private_output_file_count':len(paths)}
(D/'aggregate.json').write_text(json.dumps(aggregate,indent=2,sort_keys=True)+'\n')
