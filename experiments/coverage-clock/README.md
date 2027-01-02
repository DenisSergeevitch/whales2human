# Must clocks agree across files to trust a gap correction?

T-4234 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**One permanent step in the relative clock cannot overturn this
particular correction. Two opposite steps can.** In the main
model their absolute sizes must sum to more than 8.124188240 s.
The prediction of robustness to *arbitrary* jumps failed. We have
no local search-click check of the target file's timing.

[Question for readers](../../theories/current/coverage-clock.md) ·
[First plan](plan.md) · [Later jump test](jump-plan.md) ·
[Proof and examples](proof.md) · [All results](results.txt)

## What is at stake?

In [#4224](https://github.com/DenisSergeevitch/whales2human/pull/4224)
one mark on a second recorder B fell within ten seconds of both
ends of a gap on A, throughout its permitted time range. If the
mark represents an eligible new start, it would join two blocks
that had been separated by a pause over ten seconds. Restricting
the comparison to single files on B discarded the case. Can an
unnoticed clock step account for it?

We keep the same reference mark. The outcome is whether **this
mark alone** must bridge the gap. A failure means a feasible time
outside the closing interval. Other marks might still link the
blocks. The calculation does not establish that the mark is a
genuine coda, assign it to a caller, infer hearing or change the
fixed-list score in [#4142](https://github.com/DenisSergeevitch/whales2human/pull/4142).

### Bound the clock, then try to break the conclusion

Reconstruction from [S19A](../../SOURCES.md#s19a-retagged-deployment)
gives the same 14 dates, 221 blocks and 2,888 retained rows. The
first registered view is A. We select one B by most paired links
on each of eight dates offering another view. Four dates give
362 screened anchors. There are 32 cross-block brackets containing
152 B records. Four A gaps qualify as breaks due solely to time.
Exactly one B mark passes the original direct-join criterion.

An anchor is a pair of rows assumed to reflect the same start.
Model A time as B time plus the current relative clock offset and
a signed error bounded by p. Allow drift of 20 parts per million
and an optional jump whenever B's REC field changes, with positions
defined by the complete sorted B list. We condition on A's time
scale, the ordering and the links. A file boundary within B is
only a possible jump site. These assumptions can fail for bad
links, large propagation delays or steps within a file.

All four anchored pairs admit a continuous clock at p = 0.2 s.
The least sufficient p ranges from about 0.99 to 43.00 ms across
pairs. The target pair has 16 anchors and needs 29.62 ms without
steps or 5.66 ms with unrestricted steps. **None** of its anchors
is in the target B file run. With unrestricted jumps the mark's
projected time is unbounded. The first prediction failed.

| Error bound p | Width of time interval with no steps | Margin to losing the join | Largest safe allowance for each step |
| ---: | ---: | ---: | ---: |
| 0.2 s | 0.742865976 s | 4.089915882 s | 4.038746552 s |
| 0.4 s | 1.542865976 s | 3.689915882 s | 3.638746552 s |

The margin is the distance from the continuous-clock interval to
the nearer closing endpoint. Multiple file changes allow several
steps. This explains why the safe per-step allowance can be smaller
than the margin. Dropping each of the 16 anchors in turn preserves
the join with no jumps and permits failure with unrestricted jumps
at both p values.

### The follow-up after the failed prediction

We then [specified](jump-plan.md) a separate test of the **number**
of jumps, their **signs** and their **total** absolute size. We
predicted two jumps would be necessary and sufficient. The earlier
and later anchors each suffice to keep the projected time inside
the closing interval when approached from that side without a jump.
An arbitrarily large one-time step cannot defeat both constraints.
Nor can any number of steps with the same sign. The [proof](proof.md#the-number-direction-and-total-size-of-steps)
gives sharp bounds for this unanchored file.

| Error bound p | Minimum count | Total size for early failure must exceed | Total size for late failure must exceed |
| ---: | ---: | ---: | ---: |
| 0.2 s | 2 | 8.124188240 s | 9.518782034 s |
| 0.4 s | 2 | 7.324188240 s | 8.718782034 s |

Equality still protects the join. At p = 0.2 a step of −4.089916882 s
followed by +4.034273358 s permits an early failure by one
microsecond. A step of +4.760319142 s followed by −4.758464892 s
permits a late failure by the same amount. These are **constructed
offsets**, with no evidence that either happened. Each deletion of
one anchor still requires two opposite steps. The early threshold
ranges from 8.122638278 to 8.124188240 s after deletion at p = 0.2.

## Can separate click lists check the clock?

The [S429C search-click list](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
may contain related detections on both tags. We looked for pairs
of eight consecutive marks whose seven gaps were all 0.25–2 s.
Require the range of paired time differences within a train to
be at most 4 ms. This search uses **no offset from codas**. Require
each train to have exactly one partner and discard overlaps greedily
in B time order. Reversing the seven B gaps gives a comparison with
the same start, duration and set of spacings.

| Across selected pairs | Original order | Reversed B gaps |
| --- | ---: | ---: |
| Candidate pairs | 3,104 | 2,186 |
| Reciprocally unique | 2,106 | 1,229 |
| Disjoint hits | 816 | 711 |
| On pairs with usable coda clocks | 514 | 408 |
| First detection compatible with coda clock | 117 | 8 |
| Eligible local trains before and after the target bracket | 0 and 0 | 0 and 0 |

Seven pairs supply both streams. In all three dates with hits and
coda clocks, adding **every** paired time of every accepted train
contradicts the continuous model, in both orders. The high reversed
count makes accidental resemblance a serious alternative. One
cannot label every hit as the same sound. A wrong path bound,
different clock conventions, echoes or false anchors could also
cause disagreement. Reversal can preserve very regular trains.
No error rate follows from these two counts.

On the target pair, 108 disjoint hits in original order and 84 in
reverse order fail to yield even one local train on either flank.
A local train must be wholly within an hour before the earlier or
after the later anchor on both clocks. **Local timing confirmation
failed.** None of the patterns repairs the unsupported file. We
cannot infer an empty recording from the lack of local hits.

## What lies outside the shared span?

For each tag define its span as the interval from first to last
retained search click, requiring at least two distinct times.
These are bounds on **listed marks**. They do not measure how long
recorders were active or whether a social call could have been
detected. We count valid B starts without any published link to A.
A start is unrepresented when its entire permitted time interval
contains no raw A start, including those discarded in the fixed
panel. All 544 valid unlinked starts enter the accounting. Of
these 338 lack usable anchors on their pair.

| Usable projections at p = 0.2 | No jumps | Of these unrepresented | Unrestricted jumps | Of these unrepresented |
| --- | ---: | ---: | ---: | ---: |
| Inside both spans | 40 | 39 | 12 | 11 |
| Clearly outside at least one | 19 | 19 | 2 | 2 |
| Partial intersection | 0 | 0 | 0 | 0 |
| Lacking two spans | 147 | 147 | 0 | 0 |
| Total usable | 206 | 205 | 14 | 13 |

When jumps are unrestricted, 192 more projections become unbounded.
A single date supplies all 19 outside cases under the continuous
clock, so removing one encounter leaves 0–19. The second prediction
held on the reused panel and disappears without that date. These
are annotation differences. An unrepresented B mark can come from
a split, a reflection or a source too distant to appear on A.
Conversely both tables can omit an arbitrary number of other starts.

## Replay

From a clone containing the [plan's base commit](https://github.com/DenisSergeevitch/whales2human/tree/8a6462053c893fe3c08c12a0df9985b96a492feb)
run this at the repository root with Git, a POSIX shell and Python
3.12.14 (standard library). Set `a` and `b` to the unmodified S19A
and S429C file paths respectively. Use the original `clall.txt` for S429C. If the commit is absent from a
shallow clone, fetch that revision from the upstream repository first.

Use all three project files **at that revision**. Newer versions of
`tools/known-faults.csv` can fail the planned checksum even after
line-ending normalization. This command writes the committed bytes
into a temporary directory, passes it as the existing third argument
and leaves the working tree alone. The program still verifies all
[five SHA-256 values](plan.md#pinned-sources-and-split).

```sh
python3 -I -B - "$a" "$b" <<'PY'
from pathlib import Path
from subprocess import check_output, run
from sys import argv, executable
from tempfile import TemporaryDirectory

base = "8a6462053c893fe3c08c12a0df9985b96a492feb"
with TemporaryDirectory() as folder:
    for name in ("coda-pairs.csv", "encounters.csv", "known-faults.csv"):
        data = check_output(["git", "show", f"{base}:tools/{name}"])
        (Path(folder) / name).write_bytes(data)
    run([executable, "-I", "-B", "experiments/coverage-clock",
         argv[1], argv[2], folder], check=True)
PY
```

Compare [results.txt](results.txt), including the deletion ranges
over all 14 calendar dates. Six single-view dates contribute zeros.
[read_clocks.py](read_clocks.py) checks versions, reconstructs the
case, applies both documented clock cutoffs and resolves the
Dominica alias. [clockmath.py](clockmath.py) checks all-pairs
bounds against interval propagation. [clock_synthetic.py](clock_synthetic.py)
checks 2,592 clock settings and explicit edge cases. [jumps.py](jumps.py)
checks one-step locations, both direction restrictions, 27 small
synthetic configurations and the failure constructions.
[patterns.py](patterns.py) independently indexes two different
sets of durations and compares their complete lists of candidate
pairs. [clock_study.py](clock_study.py) aggregates the tests.
A separate local calculation using decimal times and a sorted
duration search confirmed the jump limits, span counts and pattern
matches. These independent computations share the observations.

## Credit and limits

Use the original tables linked by the source ledger. Assayag,
Gero, Paradise and Diamant provided [S19A](../../SOURCES.md#s19a-retagged-deployment).
Tiago A. Marques provided the [analysis supplement for S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
The Dominica Sperm Whale Project collected these recordings. The
separate table terms are unclear. Only aggregate outputs and
original code are included. See @lemonleks's [pair list](../../tools/coda-pairs.md),
the [encounter register](../../tools/encounter-register.md) and
[known faults](../../tools/known-faults.md).

[#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
and the [coda-clock correction](../../theories/current/coda-clock.md)
explain why we truncate before documented breaks. The
[shared-click study](../../theories/current/click-maker.md)
and [#3278](https://github.com/DenisSergeevitch/whales2human/pull/3278)
consider who made clicks. Here the concern is timing uncertainty
when apparent coverage crosses recording files. All dates are
reused. The clock law gives no evidence that any whale responded.
