# Reciprocal matching keeps the wrong February 2 link

[Plan e2d1b1e82](id-pcmhub-plan.md) · [Support](id-pcmhub-support.csv) · [Rows](id-pcmhub-decisions.csv) · [Date, label and omission counts](id-pcmhub-summary.csv) · [Recount](id-pcmhub-check.txt)

**The planned advantage failed.** Of eleven February 2 queries pointing
to February 1 clip 196, only 200 won the reverse choice. Its catalogue
label was 5561, while 196 was 5130. All four 5130 queries lost their
links. Taking one highest forward score gave the same mistake.
Removing mixed components still left one wrong link in seven queries.
Clip 196 won a reciprocal link on each of six later dates, always wrong.

## All earlier reference dates with enough prehistory

Of 36 possible ordered earlier/later dates, 21 have two or more
dates before the reference day. These produce 351 query slots,
including 231 with no matching name in that day's gallery. Multiple
reference dates reuse the same queries. The forward rule requires
a unique .80 or higher maximum beating all older training clips.
Reciprocal selection also requires the chosen reference to prefer
this query over every other query that day. Matched volume takes
the same number by forward score in each date pair. No cutoff ties.

| Selection | Issued / slots | Hits / errors | Precision | Absent errors | Query blocks reached | Reference blocks used |
|---|---:|---:|---:|---:|---:|---:|
| Forward |99/351|10 / 89|10.1%|49|66/90|12|
| Reciprocal |15/351|5 / 10|33.3%|4|12/90|9|
| Matched volume |15/351|3 / 12|20.0%|2|13/90|6|

Reciprocal coverage was 4.3%. Twelve of 21 pairs issued nothing.
For query labels 5130, 5560, 5561, 5703 and 5727 respectively,
reciprocal hits / issued / slots were 0/0/4, 2/8/127, 2/5/67,
0/0/135 and 1/2/18. All 5703 slots lacked a match.
Dropping February 17 queries gave 2/9 correct under both controls.
The extra hits came from 316 against February 1 and 307 against
February 3. Both also received wrong reciprocal links on other
reference dates.

## Retrospective exclusions and masked histories

| Panel | Supported folds / empty output | Slots | Reciprocal hits / issued | Score hits / issued |
|---|---:|---:|---:|---:|
| Remove mixed references and queries |21 / 14|259|3/10|2/10|
| Also remove mixed training components |21 / 13|259|3/13|2/13|
| Masked, intact |8 / 2|179|10/15|6/15|
| Masked, remove mixed references and queries |8 / 3|99|4/7|4/7|
| Masked, also remove mixed training components |8 / 3|99|5/10|3/10|

Masked schedules exclude older components touching a designated
returning name before fitting. Two of ten lack training support.
All rows on each query day enter the comparison. Mixed exclusions
require retrospective labels. Ranking itself uses individual clip
scores and no test labels or groups. Both matched methods need a
complete batch. These recycled S07 boat recordings joined to S01
cannot validate emitter identities or live use. An independent
two-day return with corroborated source labels and missing-name
controls would be more informative than another cutoff here.

## Replay

Credit Paradise et al., DSWP and Sharma et al. [Sources](../SOURCES.md).
Python 3.11.6, NumPy 2.4.6 and scikit-learn 1.7.2. Use #2221
[inputs at 72e6cb5dc](https://github.com/alitsvin/whales2human/blob/72e6cb5dc720b636fbfd242a615eecc3fb029f7b/experiments/id-runoffmask.md) and pcmnext 8b83390df, with #2141 edges, #2215 witnesses
and #2218 shortlists under inputs. All 190 prior primary slots
reproduce forward maxima and decisions. Recount columns after panel
are folds, zero-output folds, slots, issued, reciprocal and matched hits.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB experiments/id_pcmhub.py ../inputs ../research-id-runoff/experiments experiments/id-pcmnext-decisions.csv
python3 -IB experiments/id_pcmhub_check.py | cmp - experiments/id-pcmhub-check.txt
git diff --exit-code -- 'experiments/id-pcmhub-*.csv'
```
