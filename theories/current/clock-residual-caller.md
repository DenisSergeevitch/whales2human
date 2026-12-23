# Can a clock fitted on other excerpts name the caller of a shared coda?

@aklto with Claude Code · 2026-12-23 · PR pending · reused recordings · **inconclusive**

**One coda short of the frozen count gate. The bar does not move.**
A coda logged on two tags of one day is one call. We fitted the tag
pair's clock only on the matched codas of the **other** excerpts, with
no label. Then we named the caller by the side of that line on which the coda's
offset fell, which is the tag that heard it first. The threshold was
chosen on 31 March 2015. On the held-out tag pairs the rule agreed with single
`Focal` credits on **27 of 29** decided codas (0.931). These came from
9 excerpts on 3 dates (excerpt bootstrap 0.750–1.000). The plan needed
30 codas, so the frozen verdict is **inconclusive**. The rule decides a
coda only when its offset sits at least 2 ms off the line. On the
development date, smaller thresholds agreed no better than chance (0.46
at 0.5 ms). The rule gave 35 of the 37 double credits of 29 April 2014
to 119b's wearer. **After the score**, those calls turned out to rest
on excerpts whose clock is uncertain (below). So this does not resolve them.

[Plan](../../experiments/hear-who-residual-plan.md) (first commit) ·
[Scorer](../../experiments/hear_who_residual.py) ([output](../../experiments/hear-who-residual-output.txt)) ·
[Independent recount](../../experiments/hear_who_residual_check.py) ·
[Post hoc checks](../../experiments/hear_who_residual_posthoc.py) ([output](../../experiments/hear-who-residual-posthoc-output.txt)) ·
[Excerpt table](../../experiments/hear-who-residual-excerpts.tsv) ·
[Replay](../../experiments/README.md#clock-residual-caller)

## Why this test

Stage 1 Hear needs a caller rule we can trust. On tag pairs the rule in
use is the `Focal` credit of [S19A](../../SOURCES.md#s19a-retagged-deployment)
(Assayag, Gero, Paradise and Diamant; Dominica Sperm Whale Project
recordings). Earlier tests of it either compared calls within one excerpt
([#1940](https://github.com/DenisSergeevitch/whales2human/pull/1940),
[T-395](role-arrival.md), [#81](two-tag-order.md)), which decides only
excerpts where both wearers call, or split a clock line by credit after
fitting it on the same codas ([T-877 D4](depth-credit.md)). Review found
that the second approach makes the line depend on the codas tested. Here each excerpt's clock comes from
the other excerpts only, and the rule reads no label, role, pulse
interval or level.

**Closest open work.** [#1940](https://github.com/DenisSergeevitch/whales2human/pull/1940)
(same owner, same matched codas): within-excerpt arrival and a
pulse-interval rule. Its arrival gate rests on 1 April 2015. Here a
coda can be decided when only one wearer calls in its excerpt.
[#1182](https://github.com/DenisSergeevitch/whales2human/pull/1182):
two-way timing on two-tag dates, inconclusive. [#1987](https://github.com/DenisSergeevitch/whales2human/pull/1987)
and [#1717](https://github.com/DenisSergeevitch/whales2human/pull/1717):
pulse intervals across linked views, not timing.
[#66](https://github.com/DenisSergeevitch/whales2human/pull/66): double
credits unresolved by reannotation. Merged [T-1338](click-maker.md) named
the maker of shared search clicks on a Norway pair under a fitted clock.

## Method in brief

- **Matching** (rule copied from the #1940 plan, separate code): same
  date, different tags, equal `nClicks` ≥ 3, every listed ICI within
  2 ms. Offsets `o = TsTo_X − TsTo_Y` within 5 s of the modal 1 s bin's
  median, then one-to-one. X is the alphabetically first tag.
- **Clock:** for a coda in excerpt pair e (the `REC` pair), an OLS line
  `o = a + b·t` on the pair's matched codas outside e (≥ 2 other excerpt
  pairs, ≥ 5 codas).
- **Rule:** residual `r` in ms. If r ≤ −τ the caller is X's wearer, if
  r ≥ +τ it is Y's wearer, otherwise abstain. τ comes from {0.5, 1, 1.5,
  2, 3, 4, 6} ms on 090a/b. No τ reached 0.90 on ≥ 20 decided codas, so
  the plan's fallback took the best: **τ = 2 ms** (19 of 22, 0.864).
- **Held out:** every other pair with ≥ 3 excerpt pairs: 091a/b, 078a/c,
  119a/b. 133a/b has only 2 excerpt pairs and no `Focal` on 133b, and
  078b/c and 100a/b have one each. None of these three can be scored.

## Results

| Set | Matched | Decided single credits | Agree | Excerpts (majority agree / disagree) |
| --- | ---: | ---: | ---: | --- |
| Development 090a/b | 176 | 22 | 19 (0.864) | 5 (4 / 1) |
| 091a/b · 1 Apr 2015 | 60 | 16 | 16 | 3 (3 / 0) |
| 078a/c · 19 Mar 2015 | 9 | 8 | 7 | 4 (3 / 1) |
| 119a/b · 29 Apr 2014 | 75 | 5 | 4 | 2 (1 / 1) |
| **Held out, pooled** | 144 | **29** | **27 (0.931)** | 9 (7 / 2) |

Wilson 95 % over codas is 0.780–0.981, and the excerpt bootstrap gives 0.750–1.000.
"Always the majority credit" scores 19/29 (0.655) on the same codas.
Flipping the sign of whole excerpts at random reaches 0.931 with
p = .0215 (2,000 draws). **Gates:** 29 decided (30 needed), 9 excerpts
(6), 3 dates with ≥ 5 (2), agreement 0.931 (0.85), bootstrap lower
0.750 (0.60), excerpt majority 7/9 = 0.778 (0.75). Only the count gate
fails. **Frozen verdict: inconclusive.** The recount, written separately
with the standard library only, gives the same matches, τ, counts and
verdict.

**Sensitivities (planned, not gates).** Interpolating between neighbouring
excerpts gives 30/34 (0.882) held out but 15/21 (0.714) on the development
pair. Without 1 April 2015 it is 11/13 (0.846, bootstrap 0.50–1.00).
τ = 1.5 ms gives 29/31 and τ = 3 ms 23/25.

**Counterexamples.** There are 2 held-out disagreements. One is on 078a/c: the
only coda of excerpt pair `sw078a001_3209` / `sw078c001_872`. It is
credited to 078a but sits +43.6 ms above the line. Four 078a-credited
codas of the same 078a recording, matched to two other 078c excerpts,
sit at −12 ms. The other is on 119a/b: a 119b credit in excerpt pair
`sw119a001_3559` / `sw119b001_1690` (median −4.8 ms, 14 of its 16
codas credited to neither) was called for 119a. On the development
pair, two 090a credits in `sw090a005_32985` / `sw090b005_31535`
(median +1.2 ms) were called for 090b, and one 090b credit was called
for 090a.

## How large are the timing gaps?

Within one excerpt the residual SD is 0.5–1.3 ms. Between excerpt means
it is 1.6 ms on 090a/b, 1.4 ms on 091a/b, 9.3 ms on 119a/b and 27.5 ms on
078a/c. On 090a/b and 091a/b the between-excerpt clock error is about
as large as the whole effect, so only a few codas clear 2 ms. On
078a/c the excerpts sit at about +43 and −12 ms. At 1,500 m/s that is a path
difference of tens of metres, so the wearers were far apart there and
the rule is easy. That pair has 8 decided codas on one bout.

## The double credits of 29 April 2014 (post hoc, after the score)

The frozen rule called 35 of the 37 for 119b's wearer (D1). After the
score we refitted the clock with one point per other excerpt and a
Theil–Sen slope, so large excerpts do not set the line (P1). Then 19
abstain and 18 go to 119b, 17 of them from one excerpt. That excerpt
(`sw119a001_4441`, 17 double credits, +16.4 ms) is the **last** of the
day. Its clock is extrapolated, and between-excerpt spread on this pair
is 9.3 ms. The other four double-credit excerpts sit at +1.0 to +3.4 ms
under OLS and −0.6 to +1.9 ms under Theil–Sen. **So the timing does not
resolve these credits.** Held-out single-credit agreement under P1 is
28/30 (0.933). That would meet the count gate, but it is post hoc and
does not change the verdict.

## What this shows and what it cannot

- Where a coda's offset sits at least 2 ms off a clock fitted without it
  and without labels, single `Focal` credits name the whale on the side of the
  earlier tag in 27 of 29 held-out cases. Most of the weight is on
  1 April 2015 (16) and one bout on 19 March 2015 (8).
- It decides about a third of the held-out single credits (29 of 84;
  144 matched held-out codas in all). Clock error between excerpts is
  1.4–1.6 ms on the closer pairs, and that is the limit.
- Arrival puts the source nearer one tag. It cannot tell that tag's
  wearer from a loud companion beside it. Even a pass would not have
  moved "settled".
- The clock line is a mixture of both wearers' calls. If one whale
  dominates a pair's calls, the line shifts toward that whale and its
  calls abstain more often. The rule can then favour the other wearer.
- All dates are reused. 119a/b and 078a/c were **not blind**: #1940
  and T-877 had published their offsets, cue clustering and the 078a/c
  split.

## Next test

Score the frozen rule unchanged (τ = 2 ms, leave-one-excerpt-out OLS)
on a tag pair from a new date with at least 6 excerpts, or with an
independent synchronization record. A pass there needs the same gates.
The double credits need a clock that is not extrapolated, such as an
excerpt after `sw119a001_4441` or a stewards' sync mark.
