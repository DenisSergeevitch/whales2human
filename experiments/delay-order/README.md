# Uncertain arrival order and wrong role labels

T-4283 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**At 0.2 s, timing alone leaves at least 1,185 changes against 1,015.85
expected. The number of wrong labels sufficient for erasure drops from
104 to 63, even if ties are forbidden.** This concerns a fixed annotated
list. Travel times and real errors were never measured here.

[Question](../../theories/current/delay-order.md) · [Plan](plan.md) ·
[Strict-order check planned after the first results](strict-plan.md) ·
[Proof and verification](proof.md) · [Full output](results.txt)

## How much can order alone change?

Subtract delays between 0 and D from the listed starts. Minimize
changes S within each fixed block. U sums 2ab/(a+b) for counts of
a ones and b zeros within each block. This is the ordinary shuffled
mean in [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974).
Its observed counts are 1,278 changes in 2,667 adjacent pairs,
U=1,015.8532. Without the largest date, S=717, U=572.7046.

A allows any delays per row. P fixes ones at zero and lets zeros
have independent delays, as if from different callers. M also fixes
ones but requires delays for zeros to change by at most 2/149 s
per second between their recorded starts. C fixes ones and shares
a constant delay across zeros per block. See [the assumptions](plan.md#four-order-models).
The 0.2 s test scale is borrowed from
[paired alignment](../../tools/coda-pairs.md), where it concerns a
difference in travel times to two tags. Here it is a hypothetical
bound on within-block corrections. A also represents independent
picking errors within ±0.1 s, up to translation.

| Model | Minimum S at 0.2 s | At 1 s | First D with S ≤ U | S just before → at D | First D without largest date |
| --- | ---: | ---: | ---: | ---: | ---: |
| A · all shifts free | 1,185 | 897 | 0.5580 s | 1,016 → 1,014 | 0.5393 s |
| P · only zeros move | 1,231 | 1,108 | 2.9126 s | 1,016 → 1,014 | 2.9920 s |
| M · limited motion | 1,235 | 1,162 | 7.5610 s | 1,016 → 1,014 | 5.2590 s |
| C · constant shift | 1,242 | 1,186 | 10.0904 s | 1,016 → 1,015 | 7.8876 s |

At 0.2 s A leaves +169.15 excess changes, +80.30 without the
largest date. The primary prediction held on both reused panels.
The minimum after dropping any date or maximal consecutive run of
dates lies between +80.30 and +174.95. Four individual dates have
a negative minimum, including one originally below U. See
[all date ranks](results.txt). The date with most rows supplies
1,266 of the 2,888 starts.

The first failures in the table allow ties in either order. The
additional [strict check](strict-plan.md) shows that in all eight
cases S still exceeds U **exactly at** the tabulated D if times
must be distinct. Any positive increase then permits erasure.
With D=0.2 s all counts in the planned comparison are unchanged.

For example, consider arrivals of labels 1,0,1 at 0,1,1.2 s.
At D=0.2 s in A the last start can tie the second and be placed
first among that pair. The minimum falls from two changes to one.
Strict times require D above 0.2 s for that reversal. In P the last
start cannot move earlier at all. The other route to one change
needs a full second to bring the zero back to the first one.

## Timing and label errors together

In A the final labels can also differ from the original ones.
Count one error per changed label. Recompute U after every proposed
correction. Keep every onset and its block. Here is the minimum
S−U on either side of the first budget permitting erasure.

| Delay cap | Errors needed | One fewer | At budget | Errors without largest date |
| --- | ---: | ---: | ---: | ---: |
| 0 | 104 | +0.1796 | −2.0101 | 60 |
| 0.02 s | 101 | +1.3986 | −0.7919 | 57 |
| 0.2 s | 63 | +2.3043 | −0.0528 | 32 |

The last row stays the same under strict ordering. In particular
the sign of the narrow −0.0528 case was checked with exact fractions.
At 62 errors an independent bound gives at least +2.2582. At 63
we verify an attaining order with 1,059 changes against 1,059.0528.

## Disputes and boundaries

The first views contain 2,896 rows. Eight ties and no nonbinary
rows drop out, leaving 221 blocks from 14 date groups. Our main
analysis keeps even suspect annotations to test that fixed list.
The [screen](plan.md#errors-selection-and-boundaries) from
[#4275](https://github.com/DenisSergeevitch/whales2human/pull/4275)
flags 48 entries for unusable clicks, 298 for possible shared marks, four for
copies, 51 for double assignments, four for split links and 119 at or after
clock breaks. The union removes 495 rows. In the 335 remaining
pieces, A at 0.2 s lowers S from 954 to 888 against U=759.68.
Without the largest date, 503 falls to 461 against 409.06.

Separately, set one common delay for zeros within each of the 150
permanent runs and rebuild breaks at corrected gaps over ten seconds,
following the concern of [#4238](https://github.com/DenisSergeevitch/whales2human/pull/4238).
At 0.2 s the fixed and rebuilt minima of S−U are both +228.15.
At 1 s the fixed minimum is +182.15, the rebuilt one +180.76,
attained with a join and a split. These results concern a common
delay per run. Neither extends the fixed-block guarantees to arbitrary
resegmentation. At very large D the blockwise optima might put
events of adjacent blocks in conflicting orders.

## Replay and credit

Use Python 3.12 from the repository root, no packages. Set `source`
to the external [retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
[roster.py](roster.py) checks all [pinned hashes](plan.md#inputs-and-preparation).
If the project tables have changed, supply the tools directory from
the plan revision as the optional final argument.

```sh
python3 -I -B experiments/delay-order "$source"
```

Expect [results.txt](results.txt), including 1,728 permutation and
difference-constraint comparisons and 48 independent reblocking tests.
Separate algorithms check the four weak minima at both boundary
candidates and 0.2 s, and give [lower bounds](proof.md) for all
mixed thresholds. No manual judgments. Codex developed the tests,
code and computational checks. Both plans were committed locally
before their respective calculations. The strict check was proposed
after the first answers and published after its local replay.

[S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale
Project via Assayag, Gero, Paradise and Diamant
([2026 paper](https://doi.org/10.1080/09524622.2026.2684665)).
Separate data terms unclear, link only. The 3,933 entries cover
23 views. Reuse @ormeilu's [register](../../tools/encounter-register.md),
@lemonleks's [pairs](../../tools/coda-pairs.md) and @sergey-nechaev's
[fault list](../../tools/known-faults.md) with credit to contributors.

These are mathematical limits for the given list. There is no
independent dating of emissions, identification of senders, receipt,
coverage test or behavior prediction. Echoes, shared marks, missing
calls, unlabeled sources, ordinary pauses and selection on shared
activity all remain possible.
