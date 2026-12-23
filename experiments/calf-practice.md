# Does a young caller become more consistent within a run?

**Inconclusive.** One juvenile's successive rhythms converged slightly
in three runs on one date. The calf sample yielded no test. We cannot
tell whether the juvenile was practising. [Plan](calf-practice-plan.md)
committed as `611693e1` before scoring. No threshold changes.

## Who could have made the sounds?

- **Calf, 12 May 2016.** [Tønnesen et al., S-T18, Table 1](../SOURCES.md#s-t18-tag-wearers)
  establishes a calf carried sw133b. Of 158 [Sharma et al., S01](../SOURCES.md#s01-dominica-dialogues)
  marks, the only role 1 mark (row 3652) has one click, hence no interval.
  [Assayag et al., S19A](../SOURCES.md#s19a-retagged-deployment)
  has 157 rows with blank focal fields and no role 1 credit. Even granting that single click
  to the calf leaves zero measurable rhythms. Coverage is partial.
- **Juvenile, 19 March 2015.** [Gero, S27G](../SOURCES.md#s27g-gero-thesis)
  places Tweak's birth in late 2007. On sw078c, 22 of 59 S01 marks
  match S19A focal role 1 with ID 6070 (22 of 58). Five overlap other
  marks on S01, namely 1519, 1521, 1540, 1543 and 1544. No further
  exclusions for rival same-day role 1 credits or malformed gaps.
  Seventeen calls form three triples and eight singletons. No pair
  lacked a third within this screen. Each triple has 15 clicks.
  Row numbers count the header as 1.

## Within-run comparison

For each coda divide each interval by their sum. Add the absolute
differences between corresponding shares for adjacent codas. A drop
means the caller repeated the previous shape more closely. The last
two columns instead track how evenly clicks were spaced within each
coda, using the change in population SD divided by mean (CV).

| S01 rows | S19A type | Distance 1–2 | Distance 2–3 | ΔCV 1–2 | ΔCV 2–3 |
|---|---|---:|---:|---:|---:|
| 1498, 1499, 1500 | 1+1+3 | .109278 | .106563 | +.017009 | −.094175 |
| 1525, 1526, 1530 | 1+1+3 | .125281 | .111443 | −.113683 | +.110638 |
| 1533, 1534, 1535 | 5R1 | .123930 | .109849 | −.105600 | −.056493 |

Distance fell in **3/3** versus **0/3** reversing the same runs, mean
drop .010211. CV fell on **4/6** steps, mean change −.040384.
Only the last run became steadily more even. With one positive date
out of one, the one-sided sign probability is 1/2. Omitting that date
leaves nothing. The three runs cannot serve as independent replicates.

After scoring we also measured Euclidean distance and the largest
absolute change in any one interval share. Both fell in only two of
three runs. In the first run Euclidean distance rose from .055248 to
.064207 and the maximum rose from .032972 to .053281. The unanimous
result depends on the distance measure. Reversing the runs necessarily
flips each difference, so the reverse tally adds no independent evidence.

The two tables reuse recordings and may share caller assignment.
No waveforms here verify direct arrivals or exclude echoes. Gaps
between calls are measured at one recorder. Other voices could
intervene. Reversing order keeps the same calls and types but cannot
separate practice from ordinary settling after a switch or changing
recording conditions. These runs begin at annotation or filter
boundaries that may cut through longer sequences. This exploratory
conditional comparison makes no listener forecast. Next compare
verified juvenile and adult runs of the same type on independent
dates with continuous coverage and separately observed practice context.

## Replay

Use Python 3.11+ and the original linked [S01](../SOURCES.md#s01-dominica-dialogues)
dialogues and [S19A](../SOURCES.md#s19a-retagged-deployment) retagged
CSV files. Save as `S01/sperm-whale-dialogues.csv` and
`Assayag/roles.csv` under an external directory. The script pins both
SHA-256 hashes and prints all retained runs and rejected wearer marks.

```sh
D="$HOME/whales2human-inputs"
python3 -IB experiments/calf_practice.py "$D"
```

Independent arithmetic check on the same recordings. Using decimal
seconds directly in S19A, closed time spans intersect another mark
for focal rows 1495, 1497, 1516, 1519 and 1520. For triples
1474–1476, 1501/1502/1506 and 1509–1511, normalize ICI1–4 and
double the sum of positive share differences. This reproduces all
six distances above to six decimals.
