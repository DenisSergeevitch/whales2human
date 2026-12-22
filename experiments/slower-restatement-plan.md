# Does a brief intervening coda precede a slower rendition of the same rhythm?

@rtalyutin with OpenAI Codex · [T02](../theories/current/shared-rhythm.md) · exploratory, frozen before scoring

A short intervening sound could invite a more deliberate rendition. Ordinary
rubato, tempo matching, a shared activity or a persistent caller could give
similar runs. [#275](https://github.com/DenisSergeevitch/whales2human/pull/275)
tested repetition after a brief opening and showed that many openings
continued. Here use the **whole intervening annotation**, measure brevity
in seconds and separate a change of scale from a change of rhythm.
[#247](https://github.com/DenisSergeevitch/whales2human/pull/247)
motivates the backward control and
[#97](https://github.com/DenisSergeevitch/whales2human/pull/97) the disjoint one.
We have read earlier results and checked headers, tag and role inventories.
No claim of a blind corpus, a word, hearing or intent.

## Which opportunities

Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues), one view
per development date, sw106a, 114b, 119a, 061b, 078a, 085a, 090a.
Ignore the six spent later dates. Separately transfer unchanged to
Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment) sw103a,
12 April 2016 only. This extra date has been used by others. Never pool
it into the development score. Check pinned hashes. No fitted parameters.

1. Within each full REC order by TsTo, then CSV line (header is 1).
   Take adjacent A, B, C with A and C the same local Whale label and B
   different. P is the last earlier A-label start before A, if present.
   A is the potential recipient of B. Retain all roles, separately audit
   A = 1 (wearer proxy). These labels need not identify individuals.
2. Require three or more clicks per series, all first nClicks minus one
   gaps in [15,600] ms. Round starts and each gap to integer microseconds.
   Duration D is their sum. Exclude tied starts and disputed focal calls
   (role 1 with a same-day other-tag role 1 of equal length and all gap
   differences at most 2 ms). Do not stitch over invalid rows.
3. Require B and C to start 0.10 to 5.00 s after the preceding series'
   last click. Exclude any earlier row in that REC still sounding at A's
   start. Exclude B longer than 1.50 s. At **C onset**, given retrospective
   boundaries, compare brief B (D <= 0.50 s) to longer B. Half a second
   follows the timescale of W02 but applies to a whole series. This is
   conditional on an annotated return, never a forecast of whether C starts.
   Neither non-overlap at the recorder nor a local role proves reception.
4. A slower restatement requires C and A of equal length in clicks, every
   corresponding pair of gaps normalized by its own D within a factor
   of 1.15, and D(C) >= 1.10 D(A). Count all other valid C as misses.
   A faster one reverses the duration inequality by swapping A and C.
   Thresholds are operational choices, not perceptual estimates.

## Score and ways to lose

Primary score is the brief minus longer difference in slower-restatement
rates in percentage points, averaged equally over dates with both classes.
Report raw counts on every date, pooled contrast, range after dropping one
mixed date, and an exact one-sided whole-date sign-flip tail including ties
(descriptive symmetry benchmark, not random assignment). Give source lines
for hits and misses. With fewer than four mixed dates or fewer than 20
cases per arm across mixed dates call the comparison inconclusive. Otherwise
retire this prediction if the score is below +5 points or any date deletion
is nonpositive. Five points means one extra event per 20 opportunities.

Challenge any gain. Also report these checks for a negative result.

- Repeat for faster renditions. Require the slower contrast to beat it.
- On triples with usable P (same validity and dispute checks, starts
  within 15 s before A and ends at least 0.10 s before A), subtract the
  P-to-A slower indicator from the A-to-C slower indicator before taking
  the same contrast. This tests whether slowing already distinguished groups.
- Greedily keep the earliest triple per REC then skip any sharing a row
  with a kept triple. Separately restrict to A = 1.
- For a local comparison pair opposite-arm triples in the same REC with
  the same A label and click count, A durations within a factor 1.20,
  starts within 60 s and no shared row. Sort by absolute log A duration
  ratio, then time separation, then brief and longer A line numbers.
  Greedily use each underlying row at most once. Average paired brief
  minus longer scores within date, then across dates.
- A candidate needs positive backward-adjusted, disjoint, wearer and
  paired contrasts on at least two comparable dates per check and a
  positive contrast on sw103a. A missing check leaves a primary pass
  unresolved. A candidate still needs independently localized animals.

Replay with Python 3.11+ from the root using
`python3 -I experiments/slower_restatement.py S01.csv S19A.csv --cases`
where the paths point to the files in the source ledger. Recompute case
IDs and decisions independently from the inputs. No field intervention.
