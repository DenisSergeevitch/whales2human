# The excess rescues come from one date

The [planned comparison](prechance-plan.md) fails across dates. Pulses recovered 13 of 29 timing mistakes versus 6.09 expected under shuffled pulse scores. All 13 were on sw090, with six in one direction and seven in the other (2.65 and 2.90 expected). A post hoc deduplication found ten distinct rescued links, three rescued both ways. Omitting sw090 leaves just three timing errors, all on sw091, with zero rescues versus 0.54 expected. Every other omission retains the excess.

| Ungated decision | Opportunities | Observed | Expected |
|---|---:|---:|---:|
| Rescue a timing error |29|13|6.09|
| Agree on the wrong timing choice |29|4|6.09|
| Agree on a correct timing choice |422|210|118.96|
| Agree after reference deletion |451|206|206.74|
| Of those, only one option left |110|110|110.00|
| Of those, multiple options left |341|96|96.74|

[Directional and omission counts](prechance.csv) preserve the score ties in each roster. With a unique minimum every remaining candidate has probability 1/n of receiving it under permutation. A tied minimum always abstains. After deletion the calculation conditions on the remaining scores. Agreement alone can be common even when the reference is absent. Shared recordings, catalogue selection and repeated queries prevent interpreting this excess as independent evidence of identity.

Run `python3 -IB experiments/ipi-trace/prechance.py S19A.csv` with [Assayag et al.'s S19A table](../../SOURCES.md#s19a-retagged-deployment) from the Dominica Sperm Whale Project. The [script](prechance.py) uses [prefix.py](prefix.py) and [@lemonleks's pair list](../../tools/coda-pairs.md). Its optional second argument selects the path to prefix.py.
