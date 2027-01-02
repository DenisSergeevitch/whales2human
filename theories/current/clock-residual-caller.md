# Can a clock fitted on other excerpts name the caller of a shared coda?

@aklto with Claude Code · 2026-12-23 · [#3259](https://github.com/DenisSergeevitch/whales2human/pull/3259) · reused recordings · **inconclusive**

**Inconclusive. It decided too few codas, and after review the units turn out to be too few as well. The bar does not move.**
*(Replaced after independent review: "One coda short of the frozen count
gate." The 9 excerpts are segments of only 4 recording-file pairs, so
the result is further from the gates than that implied. See
[post hoc, after review](#post-hoc-after-independent-review).)*
A coda logged on two tags of one day is one call. We fitted the tag
pair's clock only on the matched codas of the **other** excerpt pairs, with
no label. Then we named the wearer of the tag on whose side of that line
the coda's offset fell. *(Replaced after the second review: "named the
caller by the side of that line on which the coda's offset fell, which is
the tag that heard it first". The line carries the mean path delay of the
codas it is fitted on, so the side is relative to those codas, not to the
clock zero. The test does not show which tag heard a coda first.)* The threshold was
chosen on 31 March 2015. On the held-out tag pairs the side agreed with single
`Focal` credits on **27 of 29** decided codas (0.931). These came from
9 excerpts on 3 dates (excerpt bootstrap 0.750–1.000). The plan needed
30 codas, so the frozen verdict is **inconclusive**. The rule decides a
coda only when its offset sits at least 2 ms off the line. On the
development date, smaller thresholds agreed no better than chance (0.46
at 0.5 ms). The rule gave 35 of the 37 double credits of 29 April 2014
to 119b's wearer. **After the score**, those calls turned out to rest
on excerpts whose clock is uncertain (below). So this does not resolve them.
**Post hoc, after a second review:** 28 of the 29 decisions lie in
excerpts whose whole median sits at least 2 ms off the line, each on its
excerpt's side. So the rule labels excerpts, not single codas. None of
the 29 clears the motion allowance of [#81](two-tag-order.md), and codas
credited to neither wearer get a wearer named just as readily (15 of 17).
What the test can show is whether single credits go with excerpt-level
shifts from the other excerpts' line, on 4 recording-file pairs
([second review](#post-hoc-after-a-second-independent-review)).

[Plan](../../experiments/hear-who-residual-plan.md) (first commit) ·
[Scorer](../../experiments/hear_who_residual.py) ([output](../../experiments/hear-who-residual-output.txt)) ·
[Independent recount](../../experiments/hear_who_residual_check.py) ·
[Post hoc checks](../../experiments/hear_who_residual_posthoc.py) ([output](../../experiments/hear-who-residual-posthoc-output.txt)) ·
[Second-review checks](../../experiments/hear_who_residual_side.py) ([output](../../experiments/hear-who-residual-side-output.txt)) ·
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
that the second approach makes the line depend on the codas tested. Here each excerpt pair's clock comes from
the other excerpt pairs only, and the rule reads no label, role, pulse
interval or level. *(Added after the second review:)* This keeps the
tested coda out of its own line. It does not remove what T-877's review
named: a fitted line absorbs the mean path delay of the codas it is
fitted on. The unknown clock zero moves from inside one excerpt to the
spread between excerpts.

**Closest work.** [#1940](https://github.com/DenisSergeevitch/whales2human/pull/1940)
(merged, same owner, same matched codas): within-excerpt arrival and a
pulse-interval rule. Its arrival gate rests on 1 April 2015. Here a
coda can be decided when only one wearer calls in its excerpt.
[#1182](https://github.com/DenisSergeevitch/whales2human/pull/1182):
two-way timing on two-tag dates, inconclusive. [#1987](https://github.com/DenisSergeevitch/whales2human/pull/1987)
and [#1717](https://github.com/DenisSergeevitch/whales2human/pull/1717):
pulse intervals across linked views, not timing.
[#66](https://github.com/DenisSergeevitch/whales2human/pull/66): double
credits unresolved by reannotation. Merged [T-1338](click-maker.md) named
the maker of shared search clicks on a Norway pair under a fitted clock.
Also related, added after the second review:
[#2051](https://github.com/DenisSergeevitch/whales2human/pull/2051) asks
whether ambient sound before a click reproduces S07 caller labels. That is
other data and another cue. Added on 26 December:
[#3004](../../experiments/recheck-reciprocal-range/README.md) (merged) reads
two-way timing on 091a/b, 1 April. In its one comparison with
pulse-interval support the six lags also fit one constant common-source
path (change −0.074 m, bounds −3.204 to +3.056 m). In its two comparisons
without that support they do not.

## Method in brief

- **Matching** (rule copied from the #1940 plan, separate code): same
  date, different tags, equal `nClicks` ≥ 3, every listed ICI within
  2 ms. Offsets `o = TsTo_X − TsTo_Y` within 5 s of the modal 1 s bin's
  median, then one-to-one. X is the alphabetically first tag.
- **Clock:** for a coda in excerpt pair e (the `REC` pair), an OLS line
  `o = a + b·t` on the pair's matched codas outside e (≥ 2 other excerpt
  pairs, ≥ 5 codas). The plan calls this "leave one excerpt out", but it
  leaves out an excerpt **pair**. On 078a/c the 078a excerpt
  `sw078a001_3209` pairs with three 078c excerpts. When one of these pairs
  is scored, that 078a excerpt's codas in the other two stay in the line.
  The same holds for `sw090a005_32985` (two 090b excerpts).
  *(Added after the second review. The page now says "excerpt pair"
  where this matters.)*
- **Rule:** residual `r` in ms. If r ≤ −τ the rule names X's wearer, if
  r ≥ +τ Y's wearer, otherwise it abstains. *(Replaced: "the caller is
  X's wearer".)* τ comes from {0.5, 1, 1.5,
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

*(Added after the second review.)* **Codas credited to neither wearer
are named too.** Held out, the rule names a wearer for 15 of the 17
codas that neither tag credits: 14 in `sw119a001_3559` (median −4.8 ms)
and 1 in `sw078a001_3209` / `sw078c001_780`. It names 29 of the 84
single credits. On the development pair it names 10 of the 13
neither-credited codas in `sw090a001_5117` / `sw090b001_3663`
(median −2.6 ms). That excerpt also gives 7 of the 19 development
agreements. A rule that names a side for every coda of a shifted excerpt
behaves this way, whoever called.

## How large are the timing gaps?

Within one excerpt the residual SD is 0.5–1.3 ms. Between excerpt means
it is 1.6 ms on 090a/b, 1.4 ms on 091a/b, 9.3 ms on 119a/b and 27.5 ms on
078a/c. On 090a/b and 091a/b the between-excerpt clock error is about
as large as the whole effect, so only a few codas clear 2 ms. On
078a/c the excerpts sit at about +43 and −12 ms. At 1,500 m/s that would
be a path difference of tens of metres. *(Replaced after review: "so the
wearers were far apart there and the rule is easy.")* The excerpts all lie
in one 078a file within about 150 s, so a clock jump or a timing error
in one view could give the same 55 ms swing. Nothing here separates the
two. That pair has 8 decided codas in one recording-file pair, which
amounts to about two independent facts. *(Added after the second
review:)* Its leave-one-out lines have slopes of 101–658 ppm, against
2–6 ppm on the other pairs. On 090a/b the residuals step by recording
file (file means −1.4, +1.3, +0.3, −1.6 and +1.5 ms), and the five
excerpts of file 090a002, over 2,276 s, all sit at +1.27 to +1.67 ms.
One line per day cannot follow steps of about τ between files.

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

- Where a coda's offset sits at least 2 ms off a line fitted without it
  and without labels, the single `Focal` credit went to the wearer on that
  side of the line in 27 of 29 held-out cases. Most of the weight is on
  1 April 2015 (16) and one bout on 19 March 2015 (8). *(Replaced after the
  second review: "single `Focal` credits name the whale on the side of the
  earlier tag".)* The line carries the mean path delay of the other
  excerpts' codas, so this does not show which tag heard a coda first.
  The decisions follow whole excerpts (28 of 29), 9 excerpts on 4
  recording-file pairs, and none clears the motion allowance of #81. What
  it shows is that on these files single credits went with the side to
  which a whole excerpt's offsets shifted.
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

## Post hoc, after independent review

An independent reviewer read the branch without the author's reasoning.
These checks and corrections come after the frozen score. They are not
gates, and the frozen output is unchanged.
[Script](../../experiments/hear_who_residual_review.py) ·
[output](../../experiments/hear-who-residual-review-output.txt).

- **The units are recording files, not excerpts.** A `REC` name is a
  file plus a start time. The 9 decided held-out excerpt pairs come from
  **4 recording-file pairs**: two on 091a/b (1 + 15 decided codas), one on
  078a/c (8) and one on 119a/b (5). Counted that way, the plan's
  "≥ 6 excerpts" gate fails under every variant. The file-pair bootstrap
  is 0.826–1.000. An exact sign flip over the 4 file pairs gives
  p = 1/16 = .062, the smallest value 4 units allow. The excerpt bootstrap
  and the excerpt sign-flip p = .0215 treat segments of one file as
  independent, so they are too narrow.
- **"One short" depended on details.** The count gate is met with τ = 1.5 ms
  (29/31), the interpolated clock (30/34) and the Theil–Sen clock (28/30).
  It is still 4 file pairs in each case. Agreement falls to 0.882 with
  interpolation, and that variant gives 0.714 on the development pair.
- **τ was the only eligible value.** On 090a/b only τ = 2 ms decided
  ≥ 20 codas (0.864). Smaller values agreed at 0.46–0.67, near chance.
- **Coverage.** The rule decides 29 of 84 held-out single credits and
  abstains on 55. It decides only codas whose offset is ≥ 2 ms off the
  line, so 27/29 is a rate on that subset, not on single credits.
- **Dates.** 1 April 2015 (16 of 29) is listed as already scored in
  [which recordings count](../../experiments/README.md#which-recordings-count).
  19 March 2015, 29 April 2014 and 31 March 2015 are development dates
  there. "Held out" here means only "not used to choose τ".
- **The mixture line is not measured.** Any fit that drops some credit
  classes would put the labels back into the clock, so we leave this as a
  limit.
- **The 078c clock correction** discussed in #429 and used by
  [#1562](https://github.com/DenisSergeevitch/whales2human/pull/1562)
  concerns joining 078c to other records. A constant shift of one tag's
  `TsTo` cancels in these residuals. Only a jump within the day would
  matter, and we did not test for one.
- **Recount scope.** The recount now also prints the match counts, the
  held-out denominators (144 matched, 84 single credits), the 4 file
  pairs with the exact flip p (1/16) and its own excerpt sign flip
  (p ≈ .0225). It does not recount S1–S3 or the post hoc variants.
- **Related open work missed in the first version:**
  [#1950](https://github.com/DenisSergeevitch/whales2human/pull/1950)
  (same owner) screened open releases for coda caller labels made
  independently of the clicks and found none. That is why this test has to use
  credits as the comparison.

## Post hoc, after a second independent review

A second reviewer found that the wording claimed more than the test
shows. These checks come after the frozen score and are not gates. The
frozen output and verdict are unchanged.
[Script](../../experiments/hear_who_residual_side.py) ·
[output](../../experiments/hear-who-residual-side-output.txt).

- **The line's zero is not known.** The plan's sign check writes
  `o = (C_X − C_Y) + (d_X − d_Y)/c` and treats the line as `C_X − C_Y`.
  A line fitted on other excerpts is `C_X − C_Y` plus the mean
  `(d_X − d_Y)/c` of the codas it rests on, and their callers are mixed.
  On 090a/b the lines rest on 51–64 X, 7–14 Y and 76–90 neither credits,
  on 119a/b on 37 double credits. In the 8 excerpts that hold both X and
  Y single credits, the midpoint of the two groups would mark the clock
  zero under that model. It sits −3.5, −2.4, −1.1 and −1.1 ms off the
  line in 4 of them, so the zero is uncertain by about τ or more. The two
  groups are under 1 ms apart in 5 excerpts and reversed in 2. Only
  `sw091a003_15145` separates them clearly (4.7 ms). This check uses
  the labels, so it only describes the uncertainty.
- **Decisions follow whole excerpts.** 28 of the 29 held-out decisions
  lie in excerpt pairs whose median residual is at least 2 ms off the
  line, each on its excerpt's side. Naming every single credit by its
  excerpt's median alone gives the same 27 agreements (27 of 37). A rule
  that uses only each coda's deviation from its own excerpt median, with
  no clock, decides 7 held-out codas. The 6 in `sw091a003_15145` all
  agree, the 1 on 119a/b does not, and none is on 078a/c. So the rule
  names a side for an excerpt, not a caller for a coda.
- **Motion allowance.** [#81](two-tag-order.md) counts a timing gap only
  above 2 ms plus 6 ms per second between the two calls compared, because
  whales and tags move. [T-395](role-arrival.md) used it, and it was
  raised in the maintainer's review of #1940. τ = 2 ms is only its base, and
  neither plan nor page mentioned motion. Against the nearest coda the
  line was fitted on, the most lenient choice, the held-out decisions are
  3.9–298 s away (median 44.6 s, allowance median 270 ms). **None of the
  29 clears it.** Neither do the 22 development decisions or the 35
  double credits named for 119b. Under that allowance, movement between
  excerpts could account for every shift.
- **The clock is worst where most decisions come from.** 078a/c (slopes
  101–658 ppm, between-excerpt SD 27.5 ms) and 119a/b (9.3 ms) give 13 of
  the 29 decisions. On 090a/b the residuals step by recording file by
  about ±1.5 ms ([above](#how-large-are-the-timing-gaps)).
- **The 119a/b agreements are one cue.** All 4 come from
  `sw119a001_3844` (−19 ms), the cue that [T-877](depth-credit.md) found
  drives its D4 split on this pair. The fifth 119a/b decision disagrees.
- **Codas credited to neither wearer** get a wearer named in 15 of 17
  held-out cases ([counterexamples](#results)).
- **#1940's 149 of 153.** The frozen plan calls single credits the best
  available reference because they agreed with within-excerpt arrival
  order in 149 of 153 held-out comparisons in #1940. #1940's page now adds
  that those comparisons reuse 62 codas and that only 1 of the 149 clears
  the motion allowance of #81.
- **Leave one excerpt pair out.** See [method](#method-in-brief): on
  078a/c one 078a excerpt is in three excerpt pairs.

## Next test

Score the frozen rule unchanged (τ = 2 ms, OLS with one excerpt pair left out)
on a tag pair from a new date with at least 6 excerpts, or with an
independent synchronization record. A pass there needs the same gates.
*(Replaced: "leave-one-excerpt-out OLS".)*
*(Added after review:)* Count excerpts as recording-file pairs, at least 6.
The double credits need a clock that is not extrapolated, such as an
excerpt after `sw119a001_4441` or a stewards' sync mark.
*(Added after the second review:)* To say which tag heard a coda first,
the line's zero must come from an independent synchronization record, as
T-877 asked. Without one, count only decisions that clear the motion
allowance of #81, and report the within-excerpt rule beside the clock rule.
