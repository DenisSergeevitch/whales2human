# Does one a/i scale work on both recordings of a coda?

27 December 2026 · @ormeilu with Codex · exploratory follow-up to T-293

Closest is [#293](../../theories/current/paired-turns.md) on the same
Dominica 119 and 090 pairs. If the two tags merely have different fixed
spectral offsets, they should still rank two nearby, similarly oriented
calls in the same order along an a/i axis learned elsewhere, while a
changing path or mixed source can reverse that order.

I have seen #293's category conflicts (including 7002/7288), centroid
results and S10 attribution, [#487](../individual-followup.md) on changes
within calls, [#1312](../vowel-pairs/README.md) on single-view templates,
[#2648](../click-imprint/illustration.md) on disputed credits and the
[posture audit](../posture-audit/decisions.csv) row 0397. Open
[#3608](https://github.com/DenisSergeevitch/whales2human/pull/3608)
separates balance and detail on one tag. We predict an ordering on the
other instrument. [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
and open PRs supplied no fresh calibrated version of these pairs. No
reserved groups. No new scores seen. No labels from a presumed response.

## Inputs and split

Use base 5a37700371 and verify SHA-256 before scoring. Read the
[overlap rules](../README.md#which-recordings-count). All views, excerpts
and date aliases stay together, keyed by REC characters 3–6. Use only
these [S1821W](../../SOURCES.md#s1821w-wear-estimates) intervals in local
seconds, inclusive through last click. End 090b before the late suspect
posture stretch. These estimates cannot certify attachment or placement.

| Date | Tags and bounds | Use |
| --- | --- | --- |
| 2015-03-02 | 061b 0–26738 | Fit only, both labels abundant in #1312 |
| 2014-04-29 | 119a 697–33363, b 0–31572 | Test, development |
| 2015-03-31 | 090a 0–36851, b 0–26886 | Test, development |
| 2015-04-01 | 091a 0–31504, b 5373–29500 | Extension only, spent F04, Sam's six printed examples 7564–7569 / 7655–7660 per #2648 |

TBB recurs on 119 and 091. Treat 090/091 as adjacent campaign dates.
Ignore partial dates and all other tags. These are retrospective sound
comparisons, even the training day can be later than a test day.

- [S19A](../../SOURCES.md#s19a-retagged-deployment) dswp-2014-2016-retagged-maor-2025.csv
  `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
- [S58B](../../SOURCES.md#s58b-spectral-labels) codasp.csv
  `770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b`.
- [S293P](../../SOURCES.md#s293p-paired-click-spectra) = S182C clickspec.csv
  `f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60`.
- [S06](../../SOURCES.md#s06-depth-and-posture) six test prh10.mat files,
  [digests](../inputs.sha256). [S3092L](../../tools/coda-pairs.md) use the
  merged table at 8d7cda092e (`61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`).

## Rebuild the cases

1. Join S19A codaNUM2018 to both spectral tables by codanum. On 119
   and 090 take rows with both tables even if incomplete. Follow
   [#293](../paired_turns.py). Require TsTo on a minus b strictly
   within 0.5 s of 1870 and 1450 s respectively and just one candidate
   each way before checking gaps. Count decoys repeating this search at
   every nonzero integer shift from −10 to +10 s. Require equal nClicks
   ≥5, ICI1 through n−1 within 2 ms each. Compare to S3092L line links
   (S19A header line 1, either order), require listed. On 091 start
   with the six fixed pairs in order and require both spectra and labels
   tables, same gap and link checks. Use native TsTo on S06, no inter-tag
   time comparison on 091 where the sensor and coda clock both skip
   11.23 s. Exclude 091a series touching 6414–6450 s. No drift bound.
2. On every tag require all gaps ≥15 ms, a complete spectrum index
   1..n, finite positive power at each used bin, and no competing mark
   within 2 ms inclusive of any click. Check against every other S19A
   row on the tag using TsTo plus cumulative gaps including onset.
   Also report removal of any overlap between closed first-to-last
   mark intervals, on either test view. Missing rows cannot rule out
   overlap, echoes or masking. Count both focal credits without accepting
   either as identity. No use of exported histories, roles or IPI.
3. For fitting only, require 061b, five clicks, S19A Focal 1, S58B focal
   True, codatype 1+1+3 and handv = autovbycoda in {a,i}. Use all
   such rows passing step 2 and wear limits. Per [#1312](../vowel-pairs/transfer-plan.md)
   use clicks 1–3, natural log power from 1000 inclusive to 10000 Hz
   exclusive, subtract each click's bin mean, stack in order, average
   by class. Score each test view x as
   (x − (a+i)/2) dot (i−a) / squared norm(i−a) with a,i the prototypes.
   Positive predicts i, negative a, zero abstains. No target fitting.
   Compare predicted classes across views and to each available manual
   and automated label separately. These are sound-derived checks.
4. Predict which of two calls scores higher on tag b by choosing the
   higher score on a. Both complete series must be available. Consider
   all distinct event pairs within 120 s on both tags, same REC within
   each tag, same nonempty non-NOISE S58B timing type and equal count
   across all four views, corresponding gaps changing ≤20 ms on each
   tag per #293. Match depth within 5 m and **each tag's full frame**
   within 15° (extend [#1312](../../theories/current/minimal-vowels.md)
   pitch limit to include heading and roll). Use [tools/s06.py](../../tools/s06.md)
   with all four repairs, acc first, also mag on 119. As in #293 use
   five 10 Hz ticks immediately before local onset (ceil(10 TsTo)−5
   through ceil(10 TsTo)−1), mean depth and mean rotation projected by
   SVD to nearest proper rotation. Rows are north, east, up from unit Aw
   as up, unit(up cross Mw) as east and east cross up as north. Angle
   from acos((trace(R1 transpose R2)−1)/2). Reject missing ticks or
   comparisons spanning a posture repair jump. Also require matching
   throughout independent shifts −2 to +2 s by 0.1 s per tag, fixed
   within tag, as a separate stress. Body axes cannot give source
   bearing, range, beam direction or direct arrivals.
5. Tabulate concordance by date before and after pose matching, list
   losses and misses. Swapping the two b recordings gives the opposite
   forecast, a random assignment averages 50% excluding exact ties.
   Report the subset crossing zero on a, how often b also crosses in
   that direction, and drop candidate S10 (a 8516–8532 with b=a+94).
   Show deletion of each event in turn, retaining all remaining edges.
   Comparisons overlap. No click or pair based confidence interval.

## What could this study detect?

A useful ordering lead needs ≥2/3 concordance (twice as many right as
wrong) on each primary date with at least two disjoint comparisons
each, still above half after any single event deletion. Equal or worse
than swaps contradicts the ordering on that sample. Sparse support is
inconclusive. A category claim additionally needs both signs on each
tag and ≥2/3 correct directional crossings among a crossings on each
date, also with stricter overlap, clock and compass checks. Even two
independent date wins have one-sided probability 1/4 under fair signs,
1/2 without one. A single reversal can disprove exact preservation.
This audit resolves measurement ambiguity only.

All 45 published matches give double credit. Without independent source
and path evidence there are zero verified listener opportunities even
with perfect agreement. Withhold [B's next rhythm](../../theories/current/coda-choice-summary.md):
a later test would need a transferable class, A localized independently,
arrival before B moves, continuous coverage and B's prior rhythm, activity,
movement and shared setting. No absence of response can be inferred.

Replay with `python -IB experiments/vowel-views/score.py D` using one
subfolder per source ID above. Independently recount predictions and
matches from the pinned files.

### 27 December, before the first score

Parsing stopped at S19A line 396 on 061b. It has 54 clicks and the
table only supplies 40 interval fields. As in [#58](../spectral_entry.py)
read at most 40 gaps. Reject an overlength series and exclude training
calls with intervals touching its entire TsTo through TsTo + Duration
span expanded by 2 ms at each end. This is the only overlength or
missing-gap row on these tags. No scores printed or calculated.

### 27 December, after the primary score

119 gave 2/5 concordant at matched posture (3/5 swapped), no comparison
on 090 or the 091 extension. None of the five crossed zero on a. The
largest movement toward i on both tags was 8474→8475 and 8569→8570,
+1.377 and +1.098. Only b crossed. The two highest scores on 119a
also picked out the only two i scores on 119b, both in this run.

Is this one apparent success confined to the first three clicks?
Keep exactly the same fit rows and test pairs. Compute a separate
projection by the same rule for positions 4 and 5 together in every
series (even longer calls), requiring finite positive power there.
Report the signs and shifts on all five contrasts, the number concordant
on both sets of positions and whether the same two events still lead
on both tags (ties fail). A change in the opposite direction on either
tag contradicts continuation of the selected rise. This is post hoc
within the same calls, with correlated clicks and whole-call training
labels. It cannot repair the primary outcome.
