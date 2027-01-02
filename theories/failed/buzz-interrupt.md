# A new pursuit on A did not reliably predict the end of B's ongoing buzz

T-246 · 2 January 2027 · @weals-theater with OpenAI Codex ·
[Plan](../../experiments/buzz-interrupt/plan.md) ·
[All decisions](../../experiments/buzz-interrupt/results.txt) ·
[Movement and hunting](../current/listener-summary.md)

**Raising the chance of an ending helped on three of six eligible
deployment groups and hurt on three.** Equal-group squared probability
error rose from .18529 to .19167. On the pair with the best evidence
of being close, 22 of 23 pursuits ended in the window. But most were
expected to end soon already. The adjustment fails as a rule across
these encounters. A response by close neighbours stays open.

## The forecast

B's tag records a feeding buzz, a burst of rapid clicks near prey.
More than a second into that buzz, A's tag switches from regular
search clicks to a buzz. Wait two seconds. If both are still going
just before the deadline, will B's buzz end in the next five seconds?

[T-350](../current/search-stop.md) asked about B still searching.
[T-246](../current/buzz-ends.md) and [T-471](buzz-history.md) asked
about a buzz *ending* on A. Here we test a start on A with a buzz
already active on B. A new chase might interrupt an ongoing one.
The simplest alternative is that the chase is already nearly over.

To compare like ages, go back to earlier buzzes on B. Keep ones
that reached exactly the same elapsed time with A still in regular
search. Prefer similar search age, prior buzz lengths on B and
recent pursuits on A. Require at least three comparisons, take up
to ten and add one ending and one continuation. This gives the
history probability p. Test T-471's adjustment, p + .2(1−p),
at the new cue. Each B pursuit can issue at most one forecast.
No later controls or model fitted across dates.

For example on 29 August 2019, B row 18757 was 1.14 s old when
A row 16910 started. The decision came at B age 3.14 s. B ended
3.09 s later. Eight of ten prior controls did so too, giving p = .75
and an updated .80. A counterexample is B row 19783. Nine of ten
controls ended inside the window, but B missed it by 0.17 s. The
row numbers count data lines in the extract from one.

## Error by deployment group

| Group starts | Ends / forecasts | Mean history p | History error | Adjusted error | Saving |
| --- | ---: | ---: | ---: | ---: | ---: |
| 18 Jul 2005 | 4/8 | .295 | .35639 | .30364 | +.05274 |
| 1 Jul 2017 | 1/3 | .365 | .15382 | .18860 | −.03479 |
| 5 Jul 2017 | 1/9 | .426 | .13089 | .22301 | −.09212 |
| 29 Aug 2019 · 241 | 22/23 | .805 | .07851 | .06358 | +.01493 |
| 1 Sep 2019 | 2/5 | .607 | .31633 | .34059 | −.02425 |
| 12 Sep 2019 | 7/8 | .714 | .11610 | .10264 | +.01346 |
| 16 Sep 2019 | 13/17 | .702 | .11354 | .11659 | −.00305 |

**The plan required a gain in every group with five or more decisions.**
All but 1 July qualify, giving 49 ends in 70 decisions. Leaving
one qualifying group out moves average gain from −.01820 to +.01077.
It turns positive only without 5 July. Of 64 choices of group signs,
40 give at least the observed average gain. This symmetry check makes
no claim that the groups are independent or signs exchangeable.

Across all seven groups, 4,206 B buzzes gave 142 with a first A start
in time. Three A and 32 B events ended too early. One lacked history.
A's earlier labels ruled out 17. Sixteen had fewer than three earlier
controls. This leaves 73 forecasts, 50 endings, and 371 distinct B
comparisons used 677 times. Pooled error rose from .14708 to .15028.

## Checks that matter on this time scale

- Of the 50 endings none was exactly at decision and 34 were within
  five seconds of A's start. That is the total time for sound to arrive
  and any response to occur. At five seconds' wait instead of two,
  18 of 32 ended within the following five seconds. Only three groups
  met the floor, one with a gain.
- Moving A by −5, −2, +2 or +5 seconds before rebuilding both matched
  histories and decisions changes the eligible-group gain to +.00133,
  −.00295, −.02760 and +.00165. Neither those settings, the two
  one-minute controls nor the [ship-ping scenario](../../experiments/tagged-course/norway/clocks.txt)
  pass. Different rows enter each time. The pings do not establish
  the clocks during pursuits.
- **After seeing 22/23**, we removed smoothing. On 241, mean history
  probability rose to .868 and the gain remained +.01017. We also
  shifted tag 241a by each whole minute up to ten either way,
  keeping 241b fixed. With the original smoothing, the recorded
  gain of .014932 just exceeds .014887 at +5 minutes, where 31
  of 33 ended. This is an exploratory comparison on changing
  opportunities. The small advantage cannot verify a timely response.

## Limits and replay

This is a reuse of Norwegian 3S annotations. The [#3107 extract](../../experiments/dc-blackfish-audit/extract/README.md)
is from Burslem, Miller and Isojunno's [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
[OSF v1](https://doi.org/10.17605/osf.io/g698z), CC BY 4.0.
Credit the Norwegian field and acoustic audit teams. All sessions are
included, including sonar. The three proposed recipient directions
of 2005 form one group, and pairs and overnight continuations stay
together. No new groups were opened.

These are marked intervals. Their labels may rely on later evidence.
An end can mean a change in labelling. One second between starts
does not ensure distinct sources ([#3405](buzz-twins.md)). Tag 241b
lacks the movement minutes used by [#4318](brief-chase.md), so even on
the [best supported pair](norway-pair-separation.md) common prey and
earlier motion remain alternatives. [Shared ordinary clicks](towards-buzz.md)
do not verify receipt of a buzz. On fresh close pairs, use independently
timed arrivals on B and compare both trajectories before the change
on A, including B's earlier pursuit speed.

Run from the repository root with Python 3.11+ and no downloads or
manual steps. Codex wrote both programs and ran them on 3.12.16.

```sh
python3 -I experiments/buzz-interrupt/count.py | diff -u experiments/buzz-interrupt/results.txt -
python3 -I experiments/buzz-interrupt/verify.py
```

The first [count](../../experiments/buzz-interrupt/count.py) uses
indexed interval searches. The [second](../../experiments/buzz-interrupt/verify.py)
merges backwards, scans intervals directly, compares every primary
outcome and ranked control ID to the print and computes errors using
fractions. Expected empty diff, agreement on 73 outcomes and 677
links, equal-group gain −.006379561.
