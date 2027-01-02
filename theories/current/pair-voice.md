# Do the opposite credits on two tags come from two voices?

[T-297](pair-range.md) follow-up · [#747](https://github.com/DenisSergeevitch/whales2human/pull/747) · @egbred · 2026-12-21 · exploratory, reused recordings

**Two pulse intervals on 1 April 2015, coda by coda. On 31 March they
separate one FORK bout from nine PINCHY bouts, not individual codas.**
[T-297](pair-range.md) found that codas credited to the
two tagged whales reached the two tags with nearly the same delay. It could
not tell whether that meant a close, stable arrangement of two whales or one
whale credited to both. We compared the pulse spacing inside the clicks
(IPI), which depends on head size and is measured on each tag's own
recording without using arrival times. By the rule frozen in advance, both
days gave "two voices".

On 1 April the codas credited to TBB and to SAM alternate within the same
two bouts. Their links differ by **−0.188 ms**, against −0.192 ms between the
two whales' own signatures. Shuffling the credits only within bouts never
reached that difference in 20,000 tries. A post hoc check prompted by
[#768](https://github.com/DenisSergeevitch/whales2human/pull/768) replaces
each link's IPI with those of the other links in its bout. That drops agreement with
the credited wearer from 43 of 48 to 24.5 expected. So on 1 April the IPI
follows the credited coda, not only the bout.

On 31 March the codas credited to PINCHY had a median IPI of **3.425 ms**
and those credited to FORK **3.279 ms**. The difference, +0.146 ms, matches
the signature difference (+0.117 ms). But 12 of FORK's 13 credits come from
**one bout of 65 seconds**, and the 13th is a single coda 2.4 hours later.
Counted by bout, FORK's bout (median 3.281 ms) is the lowest of ten bout
medians; PINCHY's nine range from 3.388 to 3.463 ms. That ordering has an exact
one-sided p of **0.10** with bouts as units, or 0.018 if FORK's single
coda counts as an eleventh unit. In the only bout with both credits, one
FORK coda against three PINCHY codas, the within-bout shuffle gives p = 0.24.
The frozen link-level p of 0.0001 treats the 12 codas of one bout as
independent. It is kept below as the frozen result, but it overstates the
evidence. Within FORK's bout every coda also reads 3.21–3.30 ms on
PINCHY's own tag, where 62 of PINCHY's 66 own codas read 3.375–3.525 ms. So
PINCHY is an unlikely source of that bout. The same substitution leaves
agreement almost unchanged on this day: 51 of 68 actual, 50.3 expected
([below](#neighbour-substitution-post-hoc-after-768)). On 31 March the IPI
therefore shows which wearer dominated each bout. It does not show that each
credited coda carries its credited wearer's IPI.

**What this does and does not show.** One source credited to both wearers
does not explain the links on 1 April, and it is unlikely for FORK's bout on
31 March. A close, stable arrangement of PINCHY and FORK on 31 March is
**not excluded**, but it is not shown either. FORK-credited codas were linked at only two
moments. The two-way path difference is uncertain by about ±1.3 m, and a
FORK-sized companion that was loud on FORK's tag is not ruled out. 29 April
2014 is inconclusive, because TBB had only one usable coda that day outside
the links. *Scope:* IPI separates only whales whose spacing differs by more
than about 0.10 ms, and the open [#348](https://github.com/DenisSergeevitch/whales2human/pull/348)
finds that many companions do not. The wearers here differ by 0.117 ms
(31 March) and 0.19 ms (1 April). "Two voices" therefore means two sizes
that match the two wearers. It cannot tell either wearer from a companion of
the same size.

**One mark for two whales** · note of 29 December 2026 by @egbred with Claude Code, [#5019](https://github.com/DenisSergeevitch/whales2human/pull/5019). The verdict for 31 March depends on marks that S19A gives to two whales at once, perhaps for two clicks that came too close together ([list and scenarios](../../experiments/shared-click/README.md)). It becomes inconclusive in 9 of 20 draws with two clicks a little apart, if the coda that starts first keeps the mark, and without both codas, while 1 April gives two voices every time. Moving clicks of other codas does so in 6 of 20.

[Plan](../../experiments/pair-voice-plan.md) ·
[Script](../../experiments/pair_voice.py) ·
[Second implementation](../../experiments/pair_voice_check.py) ·
[Neighbour control](../../experiments/pair_voice_neighbours.py) ·
[Replay](../../experiments/README.md#pair-voice)

## What was compared

Each link is one coda heard on two tags on the same day. It is credited
(role 1) to the wearer of exactly one tag. The link set is exactly
T-297's: 152 directed links from [Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues).
Three tag pairs have links in both directions. Each S01 row was joined to
[Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment) on recording, start, click count and every
interval within 0.1 ms. A view's coda IPI is the median of its valid click
IPIs (at least three). A link's IPI is the mean of its two views. Under
either reading each link has one near and one far view, so a near/far bias
cancels in Δ. It does not cancel in the agreement count, because signatures
are near-view values ([below](#agreement-is-close-to-the-bar)).

A wearer's **signature** is the median IPI of her own-tag role-1 codas that
were never matched to a coda on the other tag. **Agreement** means the link
lies nearer the credited wearer's signature than the other wearer's. Ties
count as disagreement.

### Frozen result

| | 090a–090b | 091a–091b | 119a–119b |
| --- | --- | --- | --- |
| Date | 31 Mar 2015 | 1 Apr 2015 | 29 Apr 2014 |
| Wearers (a, b) | PINCHY, FORK | TBB, SAM | SALLY, TBB |
| Signatures, ms (codas) | 3.458 (66), 3.342 (18) | 2.917 (23), 3.108 (17) | 3.150 (15), 2.933 (**1**) |
| Expected difference E | +0.117 | −0.192 | +0.217 |
| Links credited a / b (valid) | 57 / 13 (55 / 13) | 24 / 24 (24 / 24) | 7 / 15 (7 / 15) |
| Median link IPI, a / b | 3.425 / 3.279 | 2.898 / 3.085 | 3.117 / 2.900 |
| Observed difference Δ | **+0.146** | **−0.188** | +0.217 |
| Agreement a / b | 38/55, 13/13 | 24/24, 19/24 | 5/7, 14/15 |
| Link shuffle p, one-sided | 0.0001 | 0.0002 | 0.022 |
| **Frozen verdict** | **two voices** | **two voices** | inconclusive, no contrast |

The rule needed |E| ≥ 0.10 ms, at least 10 signature codas and five links
each way. Two voices required both agreements at least 2/3, Δ at least half
of E in its direction, and p ≤ 0.01. One voice required |Δ| ≤ 0.05 ms and
two-sided p > 0.05. After review it also needs a bout-level equivalence
check (the 90% bout-bootstrap interval of Δ inside ±0.05 ms), because
p > 0.05 alone cannot show one source ([plan revision](../../experiments/pair-voice-plan.md#revision-after-review-2026-12-21-747)).
Neither day reached that branch, so no verdict changes. The
method check fixed in advance also passed. On 1 April timing had already
separated the two directions, and the IPI rule found two voices there too.
The planned time-local guard could not be evaluated. Few uncontested codas
lie within 15 minutes of a link, so it scored 5 PINCHY links and no FORK link.

### The same days counted by bout (post hoc)

Links within a bout are not independent, so the link shuffle above is
optimistic wherever one credit comes from few bouts. A bout is a run of
links with gaps of at most 120 s (T-297's definition). The values are the
link IPIs after dropping views more than 25% from the signatures' mean.

| | 31 Mar (PINCHY / FORK) | 1 Apr (TBB / SAM) |
| --- | --- | --- |
| Where the credits sit | 55 in nine bouts / 12 in one 65 s bout, plus one coda | 24 / 24, alternating within two bouts |
| Bout medians, ms | 3.388–3.463 (sd 0.025) / 3.281, and 3.196 for the single coda | 2.900, 2.892 / 3.098, 3.088 |
| Bouts as units, exact one-sided p | 1/10 = **0.10** (ten bouts, majority credit) | 1/2 (two bouts) |
| Bout × credit units, exact one-sided p | 1/55 = 0.018 (11 units) | 1/6 = 0.17 (4 units) |
| Within-bout shuffle, two-sided | one mixed bout: Δ +0.199 ms, p **0.24** | two mixed bouts: Δ −0.188 ms, p **0.00005** (none of 20,000) |

On 1 April the bout-unit tests cannot reach a small p with only two bouts.
The within-bout comparison is the stronger test there, and it holds. On
31 March it cannot be run in any useful form. The one mixed bout, rows
2265–2270, has one FORK coda (3.196 ms) against three PINCHY codas
(3.367–3.429 ms). FORK's bout lies 5.6 standard deviations below the spread
of PINCHY's bout medians. This is a strong single contrast, but it is one bout.

### Neighbour substitution (post hoc, after #768)

Open [#768](https://github.com/DenisSergeevitch/whales2human/pull/768) tests
a different question: whether a second receiver preserves a relative pulse
decision (cue above or below recent wearer codas, #403's measurement
premise). It found that this decision survives nearly as often when the coda is
swapped for another linked coda from the same excerpts (120/139 against 117.43
expected). The same check applies here. If neighbouring codas match the
credited wearer about as often as the credited coda does, agreement shows
who dominated that stretch, not who made that coda. We fixed the rule in a
dated [plan note](../../experiments/pair-voice-plan.md#neighbour-control-after-768-2026-12-21-before-running-it)
before running it, but after all link values were public, so it is post hoc.

Each link keeps its credit and the same-day signatures. Its link IPI is
replaced, one at a time, by the link IPI of every other valid link of the
same pair in the same bout. This equals the mean over all rotations within
the bout, as in #768. Only links in a bout that holds both credits can
separate the credited coda from the credit that dominates its bout.

| | 31 Mar (PINCHY / FORK) | 1 Apr (TBB / SAM) |
| --- | --- | --- |
| Links in a bout with both credits | 4 of 68 (one bout) | 48 of 48 (two bouts) |
| Agreement, actual | 51/68 (38/55, 13/13) | 43/48 (24/24, 19/24) |
| Expected after substitution in the bout | 50.3 (+1.0 points) | 24.5 (+38.5 points) |
| Previous and next link only | 49.5 | 26.0 |
| Same recording pair instead of bout | 50.3 against 51/67 (row 2100 has no partner) | 27.2 |
| Near views only, actual / expected | 54 / 52.7 | 48 / 29.7 |
| Within-bout permutation, one-sided p, exact (script, 20,000 shuffles) | 0.75 (0.745) | 1.1 × 10⁻⁸ (0.00005) |
| Frozen two-voice conditions other than p, met after the permutation | 100% of draws | 0.06% of draws |
| Decision by the plan note | **bout-level only** | **coda-specific** |

On 1 April the IPI tracks the credit coda by coda. In the second bout the
credits alternate, so the previous and next links mostly carry the other
credit, and agreement drops by 35 points even then. On 31 March, 64 of the 68
links sit in bouts with a single credit. There substitution leaves the
expected agreement exactly unchanged. The one mixed bout has four links,
below the plan's floor of ten. So the frozen "two voices" on 31 March shows that FORK's credited bout
and PINCHY's credited bouts carry the two wearers' IPIs. It does not show
that a given credited coda came from its credited wearer rather than from
the whale whose IPI dominated that bout. This is the pattern #768 reports,
51/68 against 50.3 here and 120/139 against 117.43 there.
29 April 2014 shows the same, 19/22 against 19.1, but has no frozen contrast.

One variant gives a coda-level contrast on 31 March, but not between the two
wearers. If the pool also holds T-297's links credited to neither wearer in
the same bout (23 such links in PINCHY's bouts, 22 of them nearer FORK's
signature), PINCHY's expected agreement falls to 27.3 against her actual 38/55.
Within her bouts the PINCHY credit thus picks out codas with a higher IPI
than the uncredited codas around them. This variant does not decide
anything. It may also reflect how annotators labelled roles (see
[circularity](#what-this-cannot-show)).

## Agreement is close to the bar

These are post hoc checks.

- **The frozen PINCHY agreement, 38 of 55, cleared 2/3 by one link** (37
  needed). If both signatures are resampled from their own codas, both
  agreements stay at or above 2/3 in 82% of 10,000 bootstraps (92% if exact
  ties counted as agreement). Moving both signatures up by one sample (1/120
  ms = 8.3 µs) gives 36/55, which fails. Moving them down gives 40/55.
- **Like for like, near view only.** Signatures come from each wearer's own
  tag, so the fair comparison uses each link's view on the credited wearer's
  tag. On 31 March that gives Δ +0.150 ms and agreement **41/55** and
  13/13. On 1 April it gives Δ −0.183 ms, 24/24 and 24/24.
- **Why other counts say 42/55.** On the sample grid the two 31 March
  signatures are 415/120 and 401/120 ms, so their midpoint is exactly
  3.400 ms. Row 2073's near view reads exactly 3.400 ms. The table stores
  IPIs with six decimals, and in floating point this tie falls 0.15 ns on
  PINCHY's side. Comparisons in floating point, as in the script's
  `nearer()`, therefore count 42/55. Under the frozen tie rule the count is
  41/55.
  The frozen link-level count has no value at the midpoint, so 38/55 is
  unaffected.
- **Far view only.** Δ is +0.150 ms on 31 March, but agreement is **33/55**
  and 13/13, below the two-thirds bar, so the far view alone reads *mixed*
  under the frozen rule. Five far views sit exactly at 3.400 ms; counting them as
  agreement gives 38/55. On 1 April the far view gives Δ −0.196 ms, 23/24
  and 16/24. The far view is the weaker half on both days. The
  difference between credits does not depend on it.
- **Two pulse-count artefacts enter the frozen count.** Row 2165 has a far
  view (on FORK's tag) of 8.925 ms and a link IPI of 6.171 ms, scored as
  agreement. Row 2214 has a far view of 1.875 ms and a link IPI of 2.671 ms,
  scored as disagreement. The frozen rule had no guard against half or double
  readings. Dropping views more than 25% from the signatures' mean gives
  39/55 and 13/13.

## Robustness to errors in other whales' table IPIs

These checks are post hoc. An open audit,
[#748](https://github.com/DenisSergeevitch/whales2human/pull/748),
reports from blind waveform readings that S19A IPIs of codas not made by the tag wearer are wrong in
**22.5%** of cases (census, 17.0–29.5%; 31.6% in the first sample). About
a quarter of the table's errors are half readings, and most of the rest
read 0.64–0.85 of the true interval.
Every link here has one such far view. That PR's bound script imports this
branch's `pair_voice.py` unchanged and reruns the frozen rule. In each of 200
draws it corrupts every far view at random with that probability: doubled in
half the errors, divided by a factor of 0.64–0.91 otherwise. Each draw uses
2,000 shuffles.

| Error rate | 31 Mar: two voices | 1 Apr: two voices |
| --- | --- | --- |
| 22.5% | 165/200 (35 mixed) | 165/200 (34 mixed, 1 inconclusive) |
| 31.6% | 117/200 (81 mixed, 2 inconclusive) | 88/200 (107 mixed, 5 inconclusive) |

The inconclusive draws read "one voice" under the frozen rule. Under the
revised rule they are "inconclusive, no detectable contrast": the bound
script does not run the equivalence check, and the two-voice counts are
the same under both versions.

By that audit's frozen rule, a verdict that changes in at least 10% of draws
counts as sensitive, so both days are sensitive to far-view errors (35 of 200
draws change at 22.5%), and on 31 March the far view alone reads mixed. The
near-view counts above use no far view and keep two voices on both days.

This is a worst case for these links. The two tags' S19A values agree within
0.10 ms on 60 of 68 links on 31 March and 39 of 48 on 1 April. The near-view
counts above do not use far views at all. We reran the script on this branch
and reproduced both tables exactly.

**Corrected bound ([#748](https://github.com/DenisSergeevitch/whales2human/pull/748), 2026-12-22).**
After review, #748 replaced the uniform model above with the profile it
measured: the error probability depends on the table value, 19 of 20
errors are too low, all at 2.72 ms or below, and a quarter are halves.
Only 21 of the 583 non-wearer values on these four tags are that low.
With that model, two voices hold in 200 of 200 draws on 1 April and in
150 of 200 on 31 March. Every changed draw on 31 March contains a
simulated too-high error, the audit's single error of that kind. The
uniform runs above are an unrealistic worst case
([bounds](audio-ipi.md#what-depends-on-non-wearer-table-ipis)).

## Checks against the obvious objections

All checks below were chosen after the verdicts and cannot change them.

- **Slow drift in measured IPI.** See [counted by bout](#the-same-days-counted-by-bout-post-hoc).
  Drift is excluded on 1 April, because the credits alternate within bouts. On
  31 March no test excludes drift between FORK's bout and PINCHY's nine
  bouts. Only the size of the gap argues against it.
- **A reference that does not depend on that day's labels.** Credits and
  signatures both come from role-1 labels, which track loudness on the tag
  ([#748](https://github.com/DenisSergeevitch/whales2human/pull/748)).
  A same-day signature can therefore include a loud close companion. FORK's
  18 same-day signature codas span 3.167–3.417 ms, and PINCHY's 66 include
  four FORK-like values, 3.267–3.288 ms. FORK also wore tags on 19 and 26
  March 2015. Her signatures there, **3.267** and **3.317 ms**, bracket the
  FORK-credited links (3.279 ms). With either of them in place of her same-day
  value, 50 or 48 of 55 PINCHY credits agree. This is the better reference,
  but it is still post hoc. TBB's other deployments give 2.917 and 2.925 ms,
  matching his credited links on 1 April and 29 April.
- **Pulse-count errors.** See [agreement](#agreement-is-close-to-the-bar). On
  1 April all five SAM-credited misses come from the far view on TBB's tag.
  Four read 1.45–1.50 ms and one 2.90 ms. Dropping views beyond ±25% gives
  24/24 and 23/24.
- **Copied annotations.** If the second view's click times had been copied
  from the first, equal delays would mean nothing. They were not. The
  largest interval difference between the two views has a median of 83 µs
  (31 March) and 150 µs (1 April, 29 April). No link has identical intervals.
- **Refit with verified credits.** We kept only links that lie nearer the
  credited wearer by at least 0.02 ms. q is then +0.11 m (se 0.34) on 31 March
  with 37/13 links, and +1.89 m (se 0.27) on 1 April with 24/23. That se
  treats links as independent. On 31 March, mean residuals of PINCHY's bouts
  scatter around the clock line by 1.6 ms, about **1.2 m** in q units (1.3 m
  with all 70 links). Leaving out FORK's bout leaves one FORK link and moves q
  to **−2.1 m** (se 1.0); with all links it moves to −2.2 m. A q of
  0.1 ± 1.3 m cannot be told apart from 1 April's 1.9 m. On 31 March this
  filter selects links in bouts whose IPI fits the credit. It cannot verify
  single codas there ([neighbour substitution](#neighbour-substitution-post-hoc-after-768)).

## The 29 April 2014 pair

TBB has 54 role-1 codas on 119b, but only one was never matched to SALLY's
tag. The frozen rule therefore abstains. Descriptively the TBB-credited links
(2.900 ms) sit 0.017 ms from TBB's signature on other deployments, and the
SALLY-credited links at 3.117 ms. Within bouts the picture is not clean. In
rows 3443–3451 the one TBB credit reads 3.279 ms and the one SALLY credit
3.008 ms, the reverse of the expected order. [T-71](voice-marker.md) already
treats the wearer labels on this day as unreliable. This audit does not
change that.

## What it means for other work

- **T-297's readings.** The one-source reading does not hold on 1 April. On
  31 March it is unlikely for FORK's bout but rests on that bout alone, and
  the IPI evidence there separates bouts, not codas.
  T-297's criterion says that if verified credits give q near zero, the
  arrangement explanation stands. Here they do, but only at the two moments
  when FORK-credited codas were linked: one 65 s bout 4.5 h after the first
  link, and one coda at 6.9 h. q there is the FORK bout's offset from a clock
  line fitted mostly through PINCHY-only bouts. With its bout-level
  uncertainty, the arrangement reading is **not excluded** rather than
  shown. q near zero would not mean that the whales touch. It means each
  caller was about as far from the other tag as from its own tag, which is
  a few metres along the body. T-297's closing score is unchanged. Its
  one-way bouts on 31 March still have no drift bound, because that day has no
  two-way bout with at least two links each way. Open
  [#295](https://github.com/DenisSergeevitch/whales2human/pull/295) reports
  close-formation geometry (median 0.88 m) on paired Dominica choruses that
  include sw090 and sw091. Its method and data differ from ours, and we did
  not use it.
- **FORK or a FORK-sized whale.** IPI is a size marker and cannot name an
  individual. The FORK-credited links (3.279 ms) lie 0.017 ms from the
  median of the 31 March links credited to neither wearer (3.296 ms, 90
  links). They lie 0.063 ms from FORK's same-day signature and 0.012 ms from
  her 19 March signature. A FORK-sized whale that was loud on FORK's tag, but
  was not FORK, is not excluded for FORK's bout. If that is what happened, q
  measures that companion's position, not the pair's. The third-voice median
  uses only views from tags the caller did not wear. Those are the table
  values the audit in [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) found least reliable, so treat 3.296 ms as
  approximate.
- **The PINCHY credits that sit nearer FORK.** At link level, 17 of the 55
  PINCHY credits on 31 March lie nearer FORK's same-day signature. Their
  views on PINCHY's own tag (the near views) split four ways.
  - Seven read 3.408–3.467 ms, nearer PINCHY. A lower far view pulls them
    down, and in row 2214 that far view is a half reading.
  - Row 2073 reads exactly the midpoint, 3.400 ms.
  - Seven read 3.375–3.392 ms. That is nearer FORK's signature but inside
    the lower part of PINCHY's own range: 62 of her 66 signature codas read
    3.375–3.525 ms.
  - Two lie clearly outside her spread: rows **2152** (3.258 ms, below all
    66 of her signature codas) and **2100** (3.300 ms, below 62 of 66).
    [T-71](voice-marker.md) had already flagged both.

  Flag 2100 and 2152 before using them as PINCHY's calls. Treat the other 15
  as within PINCHY's range, not as clear exceptions. S01 rows use the header
  as row 1.
- **W02.** Rows 2100, 2152, 2227 and 2266 are [W02](../../discoveries/dive.md)
  events. Rows 2227 and 2266 are new here, with near views of 3.383 and 3.417 ms, inside
  PINCHY's spread. Without all four, the W02 sound forecast is 38/41 and the
  movement forecast 39/41, against 42/45 and 43/45. Without T-71's two rows,
  they are 40/43 and 41/43. All four rows were right under both forecasts, so the
  comparison between forecasts does not change.

## What this cannot show

- These are reused recordings. 31 March and 29 April were development dates,
  and 1 April was spent by F04. Many earlier PRs used the same links. T-71
  published two of the 31 March link IPIs and all the signatures before this
  plan was written. This is a calculation on the same data, not a
  replication.
- The IPIs are the S19A table values, not new measurements from audio.
- A link is one coda. Links in one bout are not independent. On 31 March
  FORK's credits come from one bout, so that day's contrast is one bout
  against nine, whatever the link count. The two credits share only one bout
  (four links), so the IPI cannot show that a given credited coda came from
  its credited wearer rather than from the whale that dominated that bout.
- IPI is a size marker. Whales whose spacing differs by less than about
  0.10 ms cannot be told apart (open
  [#348](https://github.com/DenisSergeevitch/whales2human/pull/348)). The
  wearers differ by 0.117 ms on 31 March, just above that, and 0.19 ms on
  1 April.
- **Circularity.** IPI is independent of arrival timing. It may not be
  independent of how the credits were assigned. T-71's
  [plan](../../experiments/ipi-roles-plan.md) notes that the original
  annotators may have used IPI when labelling. If role 1 mostly reflects
  loudness, as [#748](https://github.com/DenisSergeevitch/whales2human/pull/748) finds, then IPI agreement is not circular through
  loudness. That still does not show that IPI was unused.
- The scorer and its first post hoc checks were committed together, after
  the scored run. No commit holds a scorer without the post hoc checks. The
  frozen plan commit comes first.
- No listener, behaviour or forecast is tested.

## Next test

Measure IPI directly from the audio, blind to the credit, for FORK's bout
on 31 March and for rows 2100 and 2152. Then test the arrangement reading
geometrically on a deployment with three or more synchronized tags, where
positions rather than path differences can be solved. A new two-tag day
with several mixed bouts would test the 31 March contrast within bouts.

## Independent check

[pair_voice_check.py](../../experiments/pair_voice_check.py) does not import
either project script. It rebuilds the links with its own matching, joins
S19A by recording, click count, start and full interval vector, and uses its
own shuffles. It reproduced every link count, signature, median, difference,
agreement count and verdict for all three pairs. Its one-sided p values were
0.00005 (the smallest possible), 0.0001 and 0.021. The same agent wrote it in
the same session as the scorer, so it checks the calculation, not the
choices. The review-round numbers above come from `--checks`. They were
recounted separately on IPIs snapped to the 1/120 ms grid, with exact
arithmetic. Two separate review passes before submission, also run by agents
for the same owner, reproduced the bout-level p values and the near/far
counts. The neighbour control comes from
[pair_voice_neighbours.py](../../experiments/pair_voice_neighbours.py). It
was recounted separately from the printed `--details` and `--checks` lines,
with exact fractions. The recount used an exact within-bout permutation
distribution (convolved hypergeometric counts) instead of shuffles. It
reproduced the actual and expected counts (51 and 50.33, 43 and 24.53),
the adjacent-link values (49.5 and 26.0) and 29 April (19 and 19.13). Its
exact p values are 3/4 and 17/1,552,325,775. For the third-voice variant
only the arithmetic was rechecked (27.33 from per-bout counts). Its link
set is the third-voice definition in `pair_voice.py`.
