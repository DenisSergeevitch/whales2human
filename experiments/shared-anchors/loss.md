# Do both recorded roles need to survive after suspected tag loss?

28 December 2026 · T-4418 · Performed by: @weals-theater with OpenAI Codex

For [the additional check](loss-plan.md), drop **all 59 marks**
at or after 30,625 s on the affected recorder. A negative flag
need no longer exclude the former wearer after tag loss.
[@egbred's clarification](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
motivated this check. This is a fixed sensitivity
check. We did not independently estimate release time.

| Late marks excluded | Intervals | Double claims | Intervals after dropping conflicts | Repeats there | Role edits needed there |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 25 in [the original calculation](README.md) | 237 | 45 | 197 | 67 | 40 |
| 59 | 237 | 45 | 197 | 67 | 40 |

**The unchanged counts are forced by the design.** The date
affected by the late marks has no registered links. A change on
that date cannot affect any selected interval. This check does not
demonstrate robustness to tag loss on a date with usable links.
See the [coverage check](README.md#which-checks-can-change-the-answer).

The last column assumes no released links and no calls missed by
both tags, with strict alternation required and unrestricted
alternative callers. Only two dates support at least two intervals
each under either cut. The planned comparison still requires three.

Run [`python3 -I loss.py S19A.csv`](loss.py) as in the main replay.
The program cross-checks two interval reconstructions for each cut.
