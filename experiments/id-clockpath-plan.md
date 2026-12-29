# Can the copied marks themselves support three starts?

Exploratory [#3639](https://github.com/DenisSergeevitch/whales2human/pull/3639)
diagnostic by @alitsvin with Codex. The [first loss audit](id-clockloss.md)
and [eight-mark survival check](id-clockdrop-plan.md) on the same
S429C dates are known. With one interior omission and a bounded slope,
the intended timestamps alone might meet the [flex plan](id-clockflex-plan.md)
positive floor. Background and alternate starts might also generate
support. This component tests only the intended paths.

Use [load and pairs](id_clockloss.py) for all 28 first-tag combinations
in DAYS order. Use #3534 plant with seed 363900+i, minimum three
interior background marks, four trains and original independent
0.5 ms Gaussian jitter. Unsupported draws count as misses. Original
uses all copied marks. Joint adds 0.0005 times source elapsed seconds
from each train start to its copies and drops the fourth mark of
the first two trains. Keep the receiving background but never use
a background mark to complete a path.

Start both lists at the intended first mark. For each eligible
consecutive source eight (gaps 0.1–2 s inclusive, population gap SD
>0.025 s), drop exactly one ordinal 2 through 7. Try every ordered
seven-subset of its own surviving copies retaining the initial mark.
Allow intervening marks without limit and no receiving shape filter.
Test zero slope and, separately, any common slope per train within
±0.001. Intersect the six intervals [(v-u−.002)/u,(v-u+.002)/u]
for nonzero source and matched elapsed seconds u and v. Count passing
subset pairs, distinct trains and supported mixtures. Check whether
any pass needs mismatched ordinals. Check first lag within two seconds
of planted and all four lags within one two-second band with start
minutes separated by at least two.

Require ≥3 passing trains per mixture, summarize by surviving
copy count, mixture and date omissions, plus the four disjoint
adjacent pairs by date index. Expect ≥23/28 bounded on each arm
and more than zero slope on joint. No offsets searched, no negative
test or claim of full recovery, individual source or behavior.
