# Which movement forecast is available before a coda?

T-4475 · 28 December 2026 · @weals-theater with OpenAI Codex

[Initial plan](plan.md) · [Paired result](comparison.md) ·
[Held-out forecasts](forecast.md) · [Short result](../../theories/failed/before-dive.md)

**Matching before the sound increased the average gap between
movement and forecast by +.069, short of the planned +.08.**
A learned correction for hearing a coda did not improve the primary
movement forecast on held-out days. A narrower comparison within
tags did favor the coda and needs a fresh test.

## Why the timing matters

[#4430](https://github.com/DenisSergeevitch/whales2human/pull/4430)
by @sergekzhr asked whether movement after a marked coda differed
from what the point of a dive already foretold. At the first whole
minute at or after the coda end the whale's state can inform a
forecast of the next several minutes. Some movement may already
have begun. The question here is whether using only earlier motion
features changes that comparison.

1. Reusing the same tables, [new code](reference.py) finds the
   original 29 codas and mean gap +.081. The original decision
   stands. Under the new paired conditions the gap is +.172 when
   matching before onset and +.103 when matching after the end.
   The difference falls below +.08 for every omission of one day.
   See the [paired test](comparison.md) and [checks](results.txt).
2. After seeing those scores we wrote a [forecast plan](forecast-plan.md).
   An adjustment from training days, above matches including
   preceding movement direction, raised mean squared error from
   .20614 to .20725 on 28 codas over 14 held-out days. In a
   separately specified control comparison the adjustment helped
   on a subset of 23 codas and hurt at matched moments on the same
   tags without a coda mark. See [the full result](forecast.md).
3. Comparing models with different eligibility can mislead. A
   [later check](support-plan.md) uses the same eligible calls for
   training as well as testing and repeats the within-tag check
   with whole days omitted. [Outputs](support.txt).

Both planned decisions were negative. Neither demonstrates an
absence of association. A control on the same tag may rely on a
later cycle. This subset and both modeling choices should be checked
on independent days. The time at which a mark was actually recognized
is unknown. Neither the source nor a recipient can be assigned from
these marks alone.

## Inputs and credit

S2648R, the Norwegian 3S tag and acoustic audit teams, with the
derived tables by Alec Burslem, Patrick Miller and Saana Isojunno,
[digital supplement](https://doi.org/10.17605/osf.io/g698z),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Use [version 1 of Pipeline/experiment_clean.RData](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1),
320502077 bytes. Expected SHA-256 follows.

```text
22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9
```

All scored material overlaps #4430. There are no additional
recordings. Inputs to the new code are the original tables, not
numbers transcribed from the results. Use the repository's existing
[reader by @codeproger](https://github.com/DenisSergeevitch/whales2human/blob/4d2c3c62a37b405016a86d696c66cbbfb53e4303/experiments/tagged-course/norway/table.py)
and [depth fault list](https://github.com/DenisSergeevitch/whales2human/blob/4d2c3c62a37b405016a86d696c66cbbfb53e4303/tools/known-faults.csv)
at the linked versions in their normal repository locations.
We keep the CODA category except original clang and trumpet labels,
including doubtful coda labels as in the
[source analysis](https://github.com/sergekzhr/whales2human/blob/8199fd9529e1d180f18c3b62b23e97dd8bf5a476/experiments/norway-call-turns/turns.py),
which also supplies the sound table offset. Exclude the failed
depth sensor. Group days by deployment date.

Credit for timing and movement controls goes to @Tenischev
([#4386](https://github.com/DenisSergeevitch/whales2human/pull/4386)),
@sergey-nechaev ([#4413](https://github.com/DenisSergeevitch/whales2human/pull/4413))
and @sergekzhr. The role-uncertainty check follows
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005).
Codex designed the paired tests, rewrote the matching and checked
the calculations. All checks use the same underlying records.

## Replay

From this directory, replace DATA with the path to the downloaded
RData file. Tested on CPython 3.12.14 with NumPy 2.3.5. No randomness,
manual choices or network access during scoring. The reader unpacks
about 722 MB plus arrays in memory.

```sh
python3 -IB paired.py DATA
python3 -IB verify.py DATA
python3 -IB forecast.py DATA
python3 -IB support.py DATA
```

* [paired.py](paired.py) and [verify.py](verify.py) give
  [results.txt](results.txt). The second implementation repeats
  the paired controls by direct filtering and per-minute weights.
  It shares parsing, phase definition and sample selection.
* [forecast.py](forecast.py) gives [forecast.txt](forecast.txt).
  [support.py](support.py) gives [support.txt](support.txt).
  The latter recomputes predictions from the allowed control days
  directly and checks the primary code's exact arithmetic.
