# T-1047 · Sorting the four gaps preserved all 12 Caribbean unit classifications

@AlexVolkov31 · [#1047](https://github.com/DenisSergeevitch/whales2human/pull/1047) · Exploratory · 2026-12-21

**Does gap order add clan information after removing call length and tempo?** Ordered and sorted gaps both scored 12/12 held-out units. Gain 0 points, exact tail 37/66.

[Plan as committed](https://github.com/AlexVolkov31/whales2human/blob/16a1590ae509e9a937d693613d453ce6d14c77bd/experiments/unit-order-plan.md) · [Replay](../../experiments/unit_order.py) · [Related #690](https://github.com/DenisSergeevitch/whales2human/pull/690)

## What remains after removing order?

The archive distinguishes two Caribbean repertoire labels even when a
model discards where the longest pause occurs. The experiment tests
whether retaining order helps classify a whole unseen social unit.
Both versions classified all units correctly. With no errors to fix
this comparison cannot decide whether order matters to a whale.

Start with 8,719 rows from the older S01 catalogue. Exclude 2,335
other lengths, one nonpositive interval case and 78 eligible ZZZ calls
reserved for sensitivity. Use the remaining 6,305 five-click calls.
Divide the four intervals by their sum. In one version sort the four
shares **within each call**. In both versions average calls by day,
days by unit and training units by clan. Predict the nearer mean by
squared distance. This is retrospective, with no receiver forecast.

| Held out, one unit at a time | Units | Calls | Ordered | Sorted |
| --- | ---: | ---: | ---: | ---: |
| EC1 | 10 | 5,692 | 10/10 | 10/10 |
| EC2 | 2 | 613 | 2/2 | 2/2 |

Each fold removed the entire test unit and any training calls from
its catalogue dates or matching known individual codes. Zero is unknown.
Only P represents EC2 when K is tested and vice versa. These units have
three and two eligible dates respectively. The script prints each unit's
date and removal counts, prediction and sorted shares.

**Calendar correction (2026-12-21).** The [first analysis](https://github.com/AlexVolkov31/whales2human/blob/5b6c4c0f70c9105aec6aeee0bb3853796fd0cf26/experiments/unit_order.py) grouped raw date strings. Both day/month/year and day-month-year occur on the same calendar days. Parsing before grouping and exclusion removes two spurious days (A 12 to 11, J 13 to 12) and increases the training rows removed for F (125 to 514), N (44 to 188) and U (14 to 357). The gain tail changes from 36 to 37 out of 66. Both scores remain 12/12. A separate split-on-separator recount agrees.

**Failure condition met.** Both clan recalls are 1 for both rules.
Of 66 ways to assign two intact units to EC2, 37 produced an ordered
minus sorted gain at least as large as the observed zero. This is
a reference over label assignments, conditional on exchangeability.
The same tie at 100% holds weighting calls equally, including ZZZ as
another code and after each individual EC1 deletion.

In a descriptive check, the mean longest pause as a fraction of the
first-to-last span ranges from 30.86% to 33.09% across EC1 units.
K and P give 26.09% and 26.76%. Only the recorded assignment gives
perfect scores under either rule in the enumeration. These are group
averages. No threshold for a single call was tested. Clan labels
already reflect repertoire. Dates, shared membership and recording
practice could distinguish the two small EC2 collections. The check
cannot validate the labels independently or establish recognition.

## Reproduce and check

[S01 · Sharma et al., Dominica Sperm Whale Project and Project CETI](../../SOURCES.md#s01-dominica-dialogues) (DominicaCodas.csv at 7228c8e, source link only)

Related comparisons include [#659](https://github.com/DenisSergeevitch/whales2human/pull/659), [#680](https://github.com/DenisSergeevitch/whales2human/pull/680), [#690](https://github.com/DenisSergeevitch/whales2human/pull/690), [#1026](https://github.com/DenisSergeevitch/whales2human/pull/1026). No new field collection or independent biological replication. Use Python 3.12 with `D` set to the input root. The script checks input digests.

```sh
python3 -I experiments/unit_order.py "$D/S01/DominicaCodas.csv"
```

The longest interval comparison and the number of perfect assignments were added as descriptive diagnostics after the primary result. A separate NumPy implementation rebuilt the exclusions and both sets of vectors, then placed the minority label on every pair of units. It reproduced the two perfect assignments and the 37/66 gain tail. OpenAI Codex designed and ran both calculations for @AlexVolkov31. Retire the added-order prediction. Test an independent EC2 collection with non-acoustic labels.
