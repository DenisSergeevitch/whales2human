"""Smoke tests on a made-up four-click coda, with no field records used."""
from pathlib import Path
from decimal import Decimal as D
from importlib.util import spec_from_file_location, module_from_spec
spec=spec_from_file_location("independent", Path(__file__).with_name("independent.py"))
m=module_from_spec(spec)
spec.loader.exec_module(m)
score, fits, Record = m.score, m.fits, m.Record
r=Record('made',1,'x',D(150),D(151),[D('.1'),D('.2'),D('.3')])
m.wear={'other':(D(145),D(156))}
assert fits(r,'other',0,5) and not fits(r,'other',1,5)
tag='other'
m.clicks=clicks={tag:[]}
tol=D('0.003')
assert score([r],tag,0,tol) is None
clicks[tag]=list(map(D,['145','145.103','145.300','145.6']))
assert score([r],tag,0,tol)==(1,1,1)
assert score([r],tag,0,D('.0029999'))==(0,0,0)
assert score([r],tag,1,tol)==(0,0,0)
clicks[tag]+=list(map(D,['155','155.1','155.3','155.6']))
assert score([r],tag,0,tol)==(1,0,0)
assert score([r],tag,10,tol)==(1,1,1)
clicks[tag]=list(map(D,['145','145.103','145.2','145.300','145.6']))
assert score([r],tag,0,tol)==(0,0,0)
print("Artificial boundary, no-stream, shift, ambiguity, and interleaving checks passed.")
