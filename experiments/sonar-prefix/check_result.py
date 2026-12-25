"""Validate the public claim against disjoint code paths and the easy-to-overlook negative controls."""
import json,sys
from pathlib import Path
d=Path(sys.argv[1]);load=lambda n:json.loads((d/n).read_text());a=load('assay-primary.json');c=load('completion-primary.json');v=load('independent.json');h=load('adverse.json')['calibration_and_tests'];data=c['all_calibration_and_sonar_denominators']
assert a['inventory']['clicks']==157633 and a['inventory']['traces_present_dives']==24 and a['inventory']['clicks_with_unscored_echo']==5787
assert a['inventory']['explicit_prey_traces']==6381 and a['inventory']['also_explicit_prey_trace']==21877
for n in (3,4,5):
 s=v[str(n)];expected=(15206,11391,8262)[n-3];assert s['denominator']==expected
 if n<5:
  z=a['denominators_by_gate'][f'{n}/forward/regular_one_prey_track_all'];assert z['eligible']==expected
  assert [z[t]for t in ('unbounded','p95','p99')]==s['positive_open_p95_p99_by_prefix_length'][str(n)]
 else:
  for k,truth in (('3',[2958,2778,2877]),('4',[237,1,1]),('5',[563,0,0])):
   z=s['positive_open_p95_p99_by_prefix_length'][k];assert z==truth
   assert z==[data['sonar/forward/regular_one_trace/no_additional_pause/'+key]['positive_'+k] for key in ('open','p95','p99')]
assert data['sonar/forward/all/no_additional_pause/p95']['positive_5']==41
assert data['sonar/forward/regular_one_trace/both_pauses_ge_1s/p95']['eligible']==0
assert h['5/sorted']['sonar'][2]==0 and h['5/mean']['sonar'][2]==2752 and h['5/latest']['sonar'][2]==288
assert [h[f'{k}/nested_date']['true'][2]for k in(3,4,5)]==[751,1148,1207]
assert [h[f'{k}/nested_date']['other'][2]for k in(3,4,5)]==[33,26,16]
print('PASS: 27 dives, one animal; 8,262 common same-track windows; 2,778 / 1 / 0. No second whale outcome tested.')
