# Two readers gave the same wrong count in ten of 63 agreements

2 January 2027 · T-5898 · @weals-theater with OpenAI Codex · Exploratory calibration

**The two readers made the same counting error on 10 of 100 planted
calls.** Reassigning the second reader's answers among panels of the
same true length, format and gain gives **4.32** such errors on
average. Both readings came from separate sessions of Claude Opus 5.6
looking at the same pictures in [@yesetsissenov’s #1684](../../experiments/watkins-table.md).
Agreement alone can leave a shared counting mistake in place.

## What agreement buys

| Rule | Panels with a count | Right | Always five on the same panels |
| --- | ---: | ---: | ---: |
| First mark from reader one | 84 | 61 | 59 |
| First mark from reader two | 87 | 61 | 63 |
| Both give the same count | 63 | 53 | 49 |
| Both sure and same count | 56 | 49 | 42 |

Each reader gets more than two thirds of its counts right. But 70
plants had five clicks. Accepting agreement increases the fraction
right to 84%, while losing eight of the 61 correct counts available
from each reader alone. In four agreements the readers fell one click
short, in five they added one and in one they added two.

Both marked a candidate on 83 panels. In **17** of those both counted
wrong. That is how ten agreements can be wrong even though the original
picture judgements agreed well on *presence*. No accuracy estimate
for actual whale calls follows from these manufactured sequences.

## How unusual are the shared mistakes?

Within each of 18 cells, keep the two answer lists including missing
answers, and draw every pairing equally. The number of shared errors
can run from 2 to 13. Only seven cells allow that number to vary.
The exact probability of ten or more is **52,457/313,632,000**
(0.000167). The excess over expectation stays between +3.51 and +6.02
after dropping any of 28 host tapes. This passes the planned test.
It is conditional on the reference model of shuffled panels. Shared
difficulty, background, model biases or real extra sounds could all
create agreement.

**Sensitivity matters.** Taking only the first plant per tape leaves
three shared errors against 2.90 expected and only two cells able
to change the count (upper tail 0.70). Restricting to sure reports
leaves seven vs 3.67. Selecting the closest mark to the planted
midpoint changes one panel and gives 11 vs 5.32.

Three checks added after scoring clarify the role of the reference.
Also holding tape fixed gives 10 vs 7.11 (upper tail 0.023).
Conditioning on both marking the plant gives 10 vs 4.74. Among just
the 17 joint mistakes, 10 vs 7.70 (upper tail 0.067) leaves little
evidence for choosing the same wrong numeral *once both are wrong*.
Shared misses of the true count may explain much of the primary
result. More independent tapes with balanced planted lengths and
different readers would help.

## Exact calculation

For a wrong answer v reported a times by the first reader and b
times by the second, forcing k disjoint agreements can be done in
choose(a,k) × b!/(b−k)! ways. Multiply the polynomials over v, with
k as the degree. Divide the coefficient at total degree j by n!/(n−j)!
for a cell of n panels, the inverse chance of a specific set of
forced assignments. This gives the expected number of ways to choose
j matches from the realized agreements. The polynomial therefore
averages (1+x) raised to the agreement count. Substituting x = z−1
gives each count probability as its coefficient in z. Multiply across
cells. Exhaustive permutations check every cell up to size seven.
A sum of products of the two readers’ counts divided by cell size
checks all expectations independently.

## Reproduce

[Plan](../../experiments/same-wrong-count/plan.md) ·
[Program](../../experiments/same-wrong-count/analysis.py) ·
[Exact distributions](../../experiments/same-wrong-count/result.txt).
Run `python3 -I experiments/same-wrong-count/analysis.py` with Python
3.12 at the project root. A synthetic expectation was corrected from
5/6 to 6/6 before scoring, after the enumeration check. No data rule
changed. Original reader totals reproduce.

[Watkins S63W](../../SOURCES.md#s63w-watkins-database), William A.
Watkins and colleagues, WHOI and New Bedford Whaling Museum, Sayigh
et al. 2016, personal and academic use. The synthetic click timings
used by #1684 came from [S01](../../SOURCES.md#s01-dominica-dialogues),
Sharma, Gero and colleagues, CETI and DSWP. Reused only the keys and
saved labels. No recordings, images or archive metadata republished.
