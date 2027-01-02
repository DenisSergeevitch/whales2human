# Does an overlapping reply predict the next two clicks?

[T02 · Shared rhythm](../current/shared-rhythm.md) · [#3848](https://github.com/DenisSergeevitch/whales2human/pull/3848)
· @dKosarevsky with Codex · 2026-12-27 · exploratory failure

At the third click of series A, two clicks from a different role B
are already on the recorder. Would their spacing help us fill in A4
and A5? Adding B's first interval to a forecast that knows when B
entered **raised** mean absolute error from 94.75 to 103.23 ms.
With quality checks restricted to the available prefix the cost was
only 0.76 ms. The failure to get a useful gain survived. The size of
the penalty depended on how we screened the recordings.

[Earlier work](sixth.md) asked about a sixth click.
[Timing uncertainty](fifth-uncertainty.md) and
[ongoing calls](../current/coda-in-progress.md) concerned a later
voice. Here the prediction runs back toward the unfinished first
series. See also the [choice](../current/coda-choice-summary.md)
and [ending](../current/ending-guide.md) guides, #3686 and #3844.
These encounters have been used repeatedly. The
[original plan](https://github.com/dKosarevsky/whales2human/blob/400a6221f2667cc66b5cc6152266595e2f9693a9/experiments/predictive-text/plan.md)
predates scoring this question. The [working plan](../../experiments/predictive-text/plan.md)
separates the later diagnostics and records the one-mark prefix fix.

## What was predictable at A3?

Within a recording block take the immediate next series by onset,
without skipping suspect rows. Require a role change and A1 < B1 < B2
< A3. This gives even the simpler models the fact that two B marks
fit. At A3 predict the offsets to A4 and A5 separately. Cap at 600 ms
and assign 600 to an unmarked endpoint. Average absolute errors across
the two coordinates, then within date group, then equally across
groups. The cap mixes timing and continuation. A missing mark cannot
establish silence.

Each forecast takes coordinate medians of the 15 closest training
examples by squared Euclidean distance, ties by A line. Own uses
log durations of the first two A gaps. Entry adds the fraction of
A1–A3 elapsed at B1. Reply adds log duration of B1–B2. Wrong swaps
that gap for the preceding eligible one in the same block and ordered
roles, rescaled to the available time from B1 to A3, with wraparound.
It is a diagnostic that can use later data. Broad uses Own with a
larger training pool of all clean A prefixes. Repeat projects the
last A gap twice. All errors below are in ms, lower is better.

| Evaluation | Pairs | Own | Entry | Reply | Wrong | Broad | Repeat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S19A, 12 groups | 241 | 96.49 | 94.75 | 103.23 | 102.50 | 56.03 | 162.19 |
| S04, two dates | 22 | 94.28 | 97.49 | 98.66 | 100.09 | 95.40 | 144.62 |

Each S19A group was held out in full. May used only S19A for training.
There were no abstentions. The plan required a 2 ms gain over Entry,
wins over all rivals including movable decoys, and consistent signs
across omissions, prefix screening, later entries and both May dates.
Eight groups had at least five cases, enough for the planned test.
Reply won 90 times, lost 125 and tied 26 in S19A. In May it won seven
and lost 15. Equal weighting of pairs instead gives Entry → Reply
72.66 → 82.59 and 47.29 → 48.33. Omitting any one scoring group
without refitting leaves a cost of 6.64–9.46 and 0.99–1.34.
These ranges measure sensitivity to groups, without assuming
independent pairs or estimating a population confidence interval.

| Held out tag group or May date | Pairs | Entry | Reply |
| --- | ---: | ---: | ---: |
| 061b | 109 | 89.83 | 102.60 |
| 078a | 13 | 24.57 | 29.99 |
| 085a | 45 | 23.83 | 30.68 |
| 090b + 091b | 26 | 44.89 | 42.53 |
| 097a | 1 | 71.33 | 71.33 |
| 100b | 11 | 22.07 | 42.02 |
| 103a | 14 | 194.82 | 209.80 |
| 106a | 7 | 212.85 | 213.78 |
| 114b | 4 | 17.27 | 19.19 |
| 115b | 1 | 393.03 | 393.03 |
| 119b | 3 | 32.41 | 44.97 |
| 133a + 134a | 7 | 10.13 | 38.86 |
| 2018-05-20 | 19 | 28.47 | 29.45 |
| 2018-05-23 | 3 | 166.52 | 167.86 |

Restricting to groups of at least five gives 77.87 → 88.78 on
232 S19A cases. Broad has 2,652 possible donors before splitting
versus 241. The singleton 115b scores 0 for Broad and 393 for Entry.
That comparison changes training support. Entry vs Reply isolates
the added feature on the same donors. On 162 cases with another
eligible gap, Reply scored 76.99 against Wrong's 75.14. In May
118.58 beat 120.28 on 18. The other 79 and four were singletons.

## Could a later mark have slipped in?

For [S19A](../../SOURCES.md#s19a-retagged-deployment) we reconstructed
the retagged table from Maor Assayag, Shane Gero, Orr Paradise and
Roee Diamant, fieldwork by the Dominica Sperm Whale Project. One tag
on each of 14 dates in 2014–16, grouping two pairs of adjacent dates.
Within tag, REC and bout we added positive intervals to the timestamp.
Of 3,041 rows, 2,469 lacked a next start strictly inside A1–A3.
Of 572 role changes, B2 was early in 334 and late in 238.
Quality checks removed 93 and 70 respectively, leaving 241 and 168.

For [S04](../../SOURCES.md#s04-may-recordings) we used the May 2018
worksheets of Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber
and Roee Diamant, with collection and annotation by Project CETI and
DSWP. Of 30 sheets, three were for duplicate screening only, eight
lacked complete binary roles and two had disputed assignments.
Within the 17 retained sheets, 345 of 399 rows had no such start,
two had the same role and 52 changed roles. B2 was early in 22 and
late in 30. Neither source had an absent or tied B2 in these counts.
The May dates may share an encounter and are a small transfer check.

The strict checks use whole annotations for quality control. They
exclude tied starts, invalid counts or gaps, shared marks under
1 ms across roles, known echo pairs in S19A, and possible echoes
and cross-tag duplicates in May. The plan gives thresholds, sheet
names, line exclusions and dates. The code checks that truncating
at A3 preserves every input feature. Refit with only prefix quality
information to address selection by future marks. Role assignments
and segmentation remain retrospective even there.

| Check | S19A pairs | Reply minus Entry | May pairs | Reply minus Entry |
| --- | ---: | ---: | ---: | ---: |
| Prefix screen and refit | 299 | +0.76 | 22 | +0.08 |
| Count, gap and onset checks only | 325 | −0.59 | 22 | −0.001 |
| Omit 061b and refit | 132 | +4.95 | 22 | +4.52 |
| Omit 119b, 090b and 091b and refit | 212 | +8.32 | 22 | +3.64 |
| Include disputed May sheets | — | — | 30 | −0.81 |
| B1 after A2 | 23 | +4.66 | 3 | −3.00 |
| B1 more than 150 ms after A1 | 126 | +4.31 | 15 | +1.67 |
| B2 at least 10 ms before A3 | 240 | +8.50 | 22 | +1.17 |
| Both targets marked inside 600 ms | 194 | +9.05 | 20 | +1.24 |
| Disjoint windows per block | 238 | +8.43 | 22 | +1.17 |

In S19A three fourth marks were missing, none capped by time.
For A5 the counts were 39 missing and eight at or beyond 600 ms.
May had two missing A5 and no other missing or capped targets.
Entry → Reply for A4 alone was 83.78 → 86.85 and 97.77 → 98.55,
for A5 105.72 → 119.61 and 97.22 → 98.77. Mean Brier loss for
marks strictly inside the window using training neighbour fractions
was 0.13571 → 0.13691 and 0.16261 → 0.17265.

On **all** clean changes, including late B2, refitting Own and
Entry yielded 61.57 → 68.80 on 409 and 114.57 → 115.09 on 52.
Allowing an invalid peek at B2 yielded 72.33 and 114.68.
That comparison cannot be used at A3.

## Why the apparent alternation is deceptive

After scoring we noticed that B had already started before A2 on
218/241 and 19/22 recordings of these pairs. The counts for B2
before A2, A2 between B1 and B2, and B1 after A2 were 24/194/23
and 3/16/3, with no ties. Requiring 10 ms clearance around A2
left 23/193/21 and 3/16/3. In the 21 later S19A starts Reply
gained 0.45 ms, ranging from −3.37 to +2.74 after one group
omission. The three later May starts came from a single date.

Hold both A intervals and B's interval fixed. Slide B1 uniformly
over the space that keeps B1 and B2 strictly inside A1–A3.
For A gaps u,v and B gap w, the fraction straddling A2 is
`1 − (max(0,u−w) + max(0,v−w))/(u+v−w)`. Thus **74 of 241**
must alternate for almost every possible placement. Summing
the fractions predicts 188.97 versus 194 observed, and in May
17.17 versus 16 with six forced. Prefix screening gives 238.55
versus 245 in S19A. On forced, optional observed and remaining
S19A rows Reply costs 4.77, 2.62 and 30.57 ms respectively.

An alternative control uses every other eligible fractional start
in the same block and ordered roles, rescaled to the free space.
Among movable cases, 135 straddled against 136.58 expected in S19A,
12 against 12.8 in May. With equal group weights the excess over
uniform sliding was +5.16 and +1.09 percentage points, versus
−2.63 and −2.50 for substitution on its smaller support. Neither
control reproduces detection or physiology. The alternating order
alone is weak evidence of coordination.

## Further checks after scoring

On the exact original 241 queries the prefix refit costs 0.52 ms.
The 58 additional cases gain 1.35 ms. The change in training
examples alone accounts for much of the reduced penalty. Giving
the squared B-gap term a hindsight weight from 0 to 1 in steps
of 0.01 picked 0.01 in each collection, saving just 0.19 and
0.29 ms. For a common convex blend of the predicted times, checking
all absolute-error breakpoints gave zero weight to Reply against
either Entry or Broad in each collection. These optimizations
reuse outcomes and do not bound other models.

At 061b lines 424–425 Entry's 194.782 ms fell to 19.343 with
Reply. B1 and B2 were −231.261 and +24.013 ms from A2.
At 134a lines 3920–3921 the error rose from 10.551 to 210.749 ms.
Both B marks preceded A2 by over 159 ms. Wrong equalled Reply
in both examples. In sw140b sheet 25 rows 62→61 gained 24.88 ms
and 13→14 lost 11.87 ms. Order here follows time.

## Replay and limits

From the repository root with Python 3.14.4, NumPy 2.3.5 and
xlrd 2.0.2 as tested. Use the original files outside the checkout.
The loaders verify SHA-256 against the two manifests. Separate
table reuse terms are unclear. No raw records are redistributed.

```sh
D=../finish22
python3 -I tools/originals.py get "$D" '^experiments/inputs[.]sha256: (S19A/.*[.]csv|S04/.*[.]xls)$'
python3 -I tools/originals.py get "$D/S04" '^experiments/sensor-shape[.]sha256: sw140b_Coda_(19|21|26)[.]xls$'
python3 -I experiments/predictive-text/run.py "$D"
python3 -I experiments/predictive-text/checks.py "$D"
```

No manual scoring. Read primary columns in the first table's order.
Lookahead omits Wrong. Omission ranges and per-case deltas in code
are Entry minus Reply, positive for improvement. Expect 241 and
22 strict pairs, then 194 and 16 straddles. Codex designed and ran
the comparison and separately rebuilt both lists from the CSV and
workbooks using a chronological click sweep, scalar sorting and
medians. Every line pair and Own, Entry and Reply case loss matched,
as did forced counts and slide expectations. Same annotations and
analyst, no independent relabelling or biological replication.

Local labels can pool animals, reflect loudness or track the same
source twice. No waveform adjudication, localization, verified tag
attachment or propagation correction establishes what reached a
listener. Similar onset times can reflect shared pace, and a fourth
distance dimension can spoil matches in a sparse library. This
rejects the specified forecasting rule only. A stronger test needs
new encounters with localized sources, verified arrivals and more
entries after a full first interval.
