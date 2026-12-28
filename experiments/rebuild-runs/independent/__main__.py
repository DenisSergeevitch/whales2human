"""Independent check of rebuilt boundaries from the project root."""
import sys
import independent
import examples
import flips


if len(sys.argv)!=3 or not __debug__:
    raise SystemExit('Supply S19A.csv tools/encounters.csv and keep assertions enabled')
examples.pure()
flips.synthetic()
for data,E,M,stop in zip(independent.panel(*sys.argv[1:]),(28,16),(135,77),(211,120)):
    print('Original blocks',len(data))
    independent.check(data,stop,E)
    if not flips.report(data,E,M):
        assert flips.report(data,E,stop)
