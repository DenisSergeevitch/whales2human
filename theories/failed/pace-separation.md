# T-741 · After two paces approach, does the other voice move away?

On seven development dates, when the preceding voice's opening interval
moved toward role 1's last opening, role 1's next opening moved farther
away on its own side in **37/76** cases. The equal-date rate was 61.4%
against 55.8% when the preceding voice's pairs were rotated within the
recording (one-sided p = 0.21). The excess changes sign without one date.
This does not support a separation rule on these annotations.

The prespecified close subset (approach ending within a factor of 1.10)
gave **24/39**, 74.6% against 61.9% (p = 0.079), positive after dropping
any one date. It missed the p ≤ 0.05 criterion and had only five dates
with variable controls. Treat it as a lead for independent encounters,
not as evidence of separation or intent.

## What was measured

Pace is the first inter-click interval of a series. An approach means the
preceding voice A's new opening is closer to role 1's (B's) last opening
than A's previous opening was, by absolute log ratio. Exact ties are
excluded. A hit means B's next opening moves farther from A on B's
original side. For example, if B was slower, it slows further. No minimum
change size was required.

Example, S01 rows 95–98 (header is row 1): B had 313.99 ms. A moved from
276.50 to 296.53 ms. B then returned at 350.87 ms.

Independent voices also drift apart after a chance approach. The control
therefore keeps B's history and return fixed and rotates whole (previous A,
current A) pairs within one recording and A label, then reselects
approaches. This preserves B's own tendency to revert but cannot guarantee
an identical shared situation.

## Results

Hits, then the expected rate under rotation. Equal-date means give each
date the same weight; pooled fractions weight cases.

| Date (tag) | All | Control | Within 1.10 | Control |
|---|---:|---:|---:|---:|
| 2014-04-16 (sw106a) | 1/3 | 40.0% | — | — |
| 2014-04-24 (sw114b) | 3/3 | 55.6% | 3/3 | 59.3% |
| 2014-04-29 (sw119a) | 1/1 | 100% | 1/1 | 100% |
| 2015-03-02 (sw061b) | 14/31 | 47.5% | 6/8 | 50.2% |
| 2015-03-19 (sw078a) | 4/7 | 48.9% | 3/4 | 62.2% |
| 2015-03-26 (sw085a) | 11/25 | 50.4% | 9/19 | 53.5% |
| 2015-03-31 (sw090a) | 3/6 | 48.4% | 2/4 | 46.1% |
| Equal-date mean | 61.38% | 55.83% | 74.56% | 61.87% |
| Pooled | 37/76 | — | 24/39 | — |

- **All approaches:** excess +5.55 points, p = 0.2115. Dropping 2014-04-24
  gives −0.93 points.
- **Within 1.10:** excess +12.69 points, p = 0.0788. Leave-one-date-out
  excess ranges from +7.08 to +16.45 points.
- **Counting overshoot** (any increase in distance): 40/76 and 27/39;
  equal-date 64.79% vs 59.72% and 81.69% vs 70.55%.
- **Post hoc sensitivity:** dropping dates with three or fewer cases leaves
  +0.27 and +8.85 points.

The largest close date, 2015-03-26, holds 19 of 39 close cases and shows
no excess. Four of six close hits on 2015-03-02 come from one recording,
sw061b002_13901. Cases are not independent.

## Sample and exclusions

[Sharma et al. 2024, Project CETI and the Dominica Sperm Whale
Project](../../SOURCES.md#s01-dominica-dialogues), S01, one recorder label
per date. B = role 1, A = the immediately preceding other label. These are
annotation labels; identity and hearing were not independently checked.
Of 966 B onsets, 198 come from records with tied onsets, 353 have no A,
147 have an unfinished A, 42 lack history, 52 overlap or have a previous
start over 10 s earlier, and 2 lack a measurable interval. Of 172
opportunities, 161 can be rotated. Before that restriction there were 81
approaches, 43 close; after it, 76 and 39.

For each date with an observed approach, the code enumerates exact outcome
frequencies over all rotation combinations with at least one approach,
then draws 9999 date combinations with seed 422. p counts control results
at or above the observed value, plus one. Controls varied on 6 of 7 dates
and 5 of 6. An independent recount on log intervals reproduced the case
counts, and direct simulation gave 55.75% and 61.78% control rates.

## Reproduce

[Plan](../../experiments/separation-plan.md), committed before the
results. [Code](../../experiments/separation.py), standard library only:

    python3 -I experiments/separation.py "$D/S01/sperm-whale-dialogues.csv"

The script checks the S01 SHA-256 and prints exclusions, per-date rows
(date, cases, hits, overshoot hits, control rates, distinct control rates),
pooled counts, p and leave-one-date-out excess. Each `case` line lists the
recording, S01 rows of previous and current A and B, their four intervals
and both outcome flags. No manual steps.

## What would move this forward

On independent pairs, preregister the close-pace subset, account for call
type and ignore changes within annotation precision. Related:
[T02 length](return-length.md) ([#422](https://github.com/DenisSergeevitch/whales2human/pull/422)),
[#451](https://github.com/DenisSergeevitch/whales2human/pull/451).
