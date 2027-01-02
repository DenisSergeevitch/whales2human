# T-4291 · When pursuits come closer together on A, does B's next one come sooner?

**Knowing which of A's last two intervals was shorter saved 0.24%
of squared forecast error.** Three of seven groups improved. The
rule required 1% and four groups. Even choosing the best adjustment
on the scored observations saved only 0.45%. Retire this rule.

@weals-theater with OpenAI Codex · 2 January 2027 · Exploratory
· [#5798](https://github.com/DenisSergeevitch/whales2human/pull/5798)
· [Plan](../../experiments/pursuit-order/plan.md)
· [Commit before scoring](https://github.com/weals-theater/whales2human/commit/063d726d9364d1876ce8840eca726eed22912fba)
· [Movement and hunting](../current/listener-summary.md)

## Compare positive cues

A buzz is a burst of rapid clicks often associated with a pursuit.
[T-4291](../current/buzz-wait.md) compared the wait on B after a
buzz ended on A with earlier windows. [#4606](buzz-opportunity.md)
showed that a start in some controls could have disqualified
the match. Here **A has started a buzz in every comparison**. B
has at least five seconds of marked regular clicking and no buzz
in its last ten seconds. All eligibility conditions on recent
hunting use marks through the issue time, three seconds into A's
latest burst. Each window runs forward 30 s. A window with no new
B start before the deadline scores a 30 s wait.

Use four consecutive A starts. Call the intervals g1, g2 and g3.
The shared comparison has g1, the shorter and longer of g2 and g3,
both tags' regular clicking and B's pursuit history. If the latest
gap is shorter than its predecessor, the rule predicts less waiting
for B. It subtracts two seconds times the difference between the
observed compression flag and its frequency among 25 similar
histories on other deployments. It therefore lengthens the forecast
after a widening. Total regular clicking can still contain information
about the order. This tests the **additional** value of the order.

| Norwegian group | Shorter / all | B starts before 30 s | Mean wait, shorter / longer (s) | Joint error (s²) | Using order (s²) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 199 | 41/76 | 10 | 27.85 / 27.81 | 50.916 | 52.813 |
| 182 | 3/7 | 0 | 30.00 / 30.00 | 26.540 | 22.589 |
| 186 | 15/34 | 6 | 24.39 / 28.21 | 92.358 | 87.266 |
| 241 | 105/199 | 94 | 22.03 / 23.37 | 90.913 | 90.424 |
| 244/245 | 27/53 | 11 | 27.27 / 26.39 | 62.775 | 64.485 |
| 255 | 48/85 | 44 | 21.07 / 20.84 | 111.907 | 114.077 |
| 259 | 48/87 | 50 | 20.16 / 19.04 | 132.179 | 134.566 |
| **Equal groups** | **287/541** | **215** | | **81.084** | **80.889** |

[Full results, dates and examples](../../experiments/pursuit-order/results.txt).
B's own history scored 81.506. Reversing the update gave 83.306,
using the earlier g1 and g2 order gave 80.933. The proposed rule
narrowly beat those alternatives. It helped even in 182 where no B
start was recorded, because a longer predicted wait approached
the cap. In one 241b to 241a widening it raised the forecast from
20.91 to 22.27 s. B started after just 1.13 s.

Of 4,206 A starts in the directed comparisons, 695 lacked the
initial history or three seconds of marking, 1,145 failed the gap
conditions, 1,793 lacked the B search and history conditions and
32 had a possible duplicate start across tags. All 541 remaining
decisions had a later mark or one continuing to the end of follow-up.
That verifies span only. No silent interval or successful capture
can be inferred. The waits refer to listed starts.

## What changes the sign?

- Eleven issue dates in seven groups, with 445 distinct B searches.
  Keeping the first decision per B search saved 0.60%. Refit after
  removing each group in turn and savings range from −0.81% without
  186 to +1.24% without 244/245. Removing 182 also changes the sign.
  Six groups met the support minimum. The small seventh still
  counted in the average as planned. Giving every row equal weight
  after scoring raised error from 91.73 to 92.34.
- Moving only the caller side of each comparison by −15, −5, +5
  and +15 s cost 1.83%, 0.44%, 0.07% and 0.07% respectively.
  This challenges ordering within each direction. A single physical
  correction on one device affects the two directions oppositely.
- Only [241](norway-pair-separation.md) has strong field evidence
  for sustained proximity. Its 0.54% gain reversed to a 0.29% cost
  on moving just **241a one second earlier** in both directions.
  The [post hoc check](../../experiments/pursuit-order/size.txt)
  moved that clock between −15 and +15 s in whole seconds, rebuilding
  all 241 opportunities each time. The training groups stayed fixed.
  Savings ranged from −4.06% to +1.02%. There is no reason to select
  the most favourable clock.
- Also after scoring, we varied the common update continuously from
  0 to 30 s, keeping the neighbour sets fixed. Between each two
  clipping thresholds the loss is quadratic. Checking every boundary
  and interior minimum gave 1.192 s as the best step, saving 0.446%
  on the very outcomes used to choose it. This rules out an easy fix
  by changing that coefficient within this range.

These sensitivity checks span overlapping cases and shared training.
They do not bound a whale response. The annotation rules can differ
across years. The label may be recognizable only later. Clocks and
travel times are uncertain, and the one-second veto cannot remove
every shared signal. Sonar, changing depth and prey could influence
both tags. No hearing or progress claim. Test measured arrivals on
synchronized close pairs with depth and prey observations on new dates.

## Reproduce

From the repository root with Python 3 and NumPy. No manual choices.

```sh
python3 -I experiments/pursuit-order/wait.py
python3 -I experiments/pursuit-order/check.py
python3 -I experiments/pursuit-order/size.py
```

Codex checked the input digest, wrote the scorer and separately
rebuilt intervals from changes in the number of open marks. That
[standard-library recount](../../experiments/pursuit-order/check.txt)
agrees on the decision and outcome digest and all five errors by
group to six decimals. No independent human check.

[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) · Alec
Burslem, Patrick Miller and Saana Isojunno, [OSF v1](https://doi.org/10.17605/osf.io/g698z),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Andenes and 3S field and acoustic audit teams.
Reused [@rskvazh's extract](../../experiments/dc-blackfish-audit/extract/README.md)
of RC and BUZZ intervals. Dropped 237 invalid or zero millisecond
marks on included tags before merging.
