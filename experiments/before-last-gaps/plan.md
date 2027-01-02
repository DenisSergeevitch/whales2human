# Do long calls start slowing before a hunting buzz does?

Performed by: @weals-theater with OpenAI Codex · 27 December 2026

Exploratory analysis on reused, selected endings. This version precedes
all scores in this study. Codex designed the question and will write
the tests. No new listening, identity or listener claim.

## Question and competing accounts

[The ending guide](../../theories/current/ending-guide.md) asks what
can warn of the end. [T-2436](../../theories/current/ending-without-listener.md)
reports that some rules transfer between calls and buzzes.
[T-3287](../../theories/current/buzz-ends-in-sound.md) by @maksim201242
compares four successive increases at the end. Among 44 finished
buzzes 14 were steady, and the two final steps rose together far
more often than the preceding two. [T-3801](https://github.com/DenisSergeevitch/whales2human/pull/3801)
by the same author reports that marked steps in tagged sequences
also differ. Late marks of 8 to 12 ms remain a rival on those lists.
These results, the known 13 finished cases in the second sea-floor
test and the suggested later click at A099 motivate this question.

**Does a call already spread out more by the time two gaps still
remain?** A single late mark can lengthen a gap and shorten the next,
even when there is an orderly overall slowing. The final gap also
enters the original inclusion rule. Compare **three-gap elapsed
times** excluding the final two gaps. Internal errors within a block
cancel if the membership is correct. If only individual steps wobble,
or only the final two gaps differ, the larger-scale contrast need not
persist. A slower onset is one possible account of a positive result.
Different source sets, selection, habitat and placement errors remain.

## Inputs and limits

Use only public derived tables from the
[second T-3287 experiment](../buzz-ends-in-sound/second/) at
`cc158db40ca39b5b370ccde51789c3f6468dbe1b`.
Check SHA-256 values before analysis. No audio, restricted click lists
or source time series copied into this study.

| File relative to that experiment | SHA-256 |
| --- | --- |
| last-clicks.csv | d2b3e8e7aa62f0d73446f4322871b35256d34906901356372bd7ff49413bb8cf |
| read.csv | d134d1c4ac7c220dc20fb2308d53b897ae10fa30c90bcac412c6e1c4ef5e8b49 |
| again.csv | 251f8e239af2681c3cedbd11785a9d0920f7a29adec63574fe1786931cefb4e7 |
| series.csv | 4626ea2b807172c7448e1fa94f148b58f2531c85940e8e51f7844e32ce1f1481 |
| ../series.csv | 35b6fe5192b18c61ad1dea47d2992fad635d236d6db772c35b4681992169295c |
| ../../whale-minutes/days.csv | 9a61e5c85bd87e064be5030c5e51b713e939624bb27d5ac643f7237a7854d308 |

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO via NOAA, 2018–20, Blake
Escarpment and Savannah Deep. Timing controls in these same scenes
use long calls from [S01](../../SOURCES.md#s01-dominica-dialogues),
Sharma, Gero and colleagues, and hunting rhythms from
[S744C](../../SOURCES.md#s744c-buzz-counts), Zaffina and colleagues.
The [sheets code](../buzz-ends-in-sound/second/sheets.py) chooses
a rhythm at random in each assigned condition. These 28 planted
streams have both known and read onsets. Do not use the illustration
sample selected for the right share of steady endings. No new source
claim. No connection by identity to the tag lists of T-3801.

Checked `python3 -I tools/known_faults.py` for SADEON, S01 and S744C.
Exclude days marked other in @lemonleks's [T-2986 table](../../tools/whale-minutes.md)
using the recorder mapping in T-3287. Count uncertain or missing
flags separately, and repeat on sperm days alone. No direction,
location, duration of silence or individual identity inference.
The source detector, clipping, multipath, related recordings and
its training selection can affect which marks are available. Both
original tests and the illustrative rows have already been viewed.
Station-day clustering cannot recover the number of individuals or
the effective number of call donors.

## Primary contrast

Use all finished second-test IDs in read.csv after the day rule.
Compare the **program** times of the planted call, planted buzz and
real buzz in the same scene regardless of how well the plants were
read. Require all three streams with at least 12 ascending marks.
Label the last mark 0, its predecessor −1, and so on. Let

* U = time from −11 through −8
* V = time from −8 through −5
* W = time from −5 through −2
* R = log(W/V), and earlier comparison P = log(V/U).

Average the paired difference R(call) − R(real) within each
station-day then across station-days, equally weighted. The effect
is exp(mean difference), a ratio of growth factors. This retrospective
contrast uses the end to choose the origin. It cannot forecast from
a live prefix. Report raw differences, all day omissions and every
one of the 2^n station-day sign combinations. The fraction at least
as high as observed is a one-sided reference under independent
symmetric day contrasts. Unobserved donor dependence, unequal
selection and recording differences can violate this reference.

Predict a ratio of at least 1.20, a positive difference after every
day omission and sign fraction ≤0.05. Require at least eight days,
a positive difference also replacing the call by its known planted
times and a smaller absolute mean difference for R(planted buzz)
minus R(real). Twenty percent is a practical hurdle for a change
averaged across three gaps. If a condition fails, retire the prediction.
No tuning or rescue by secondary comparisons.

Report P and R−P to ask whether a contrast was already present
earlier. Repeat R with true planted times, adding unfinished C048,
omitting A099 and B002 (known disagreements), adding 267 ms after
A099's last real mark then re-indexing, and removing A050, A099 and
N033 near earlier scenes. Keep other rules fixed. No independent
holdout or conclusion from silence. A new test needs paired calls
and buzzes from the same independently identified source.

## Measurement challenges and calibration

1. At each known plant compare the last 12 program and true marks
   by ordinal position. Report the fraction within 1.2 ms (reader
   training tolerance) and 2.1 ms (T-3287 after-check), the number
   of ends with all three R anchors inside each tolerance, and R
   error. Also allow each true time to match a program mark within
   2.1 ms in order, one-to-one, to distinguish displacement from
   ordinal disagreement. These selected controls cannot calibrate a
   different detector or tags. Test if a true call vs buzz contrast
   survives their own reading.
2. Suppose every observed time is independently late by 0 to D ms.
   Then W/V is bounded by (W−D)/(V+D) and (W+D)/(V−D) for positive
   denominators and W>D. Adjacent blocks share a middle mark, so
   both extremes use compatible shifts. Linear interpolation within
   a block preserves onset order. Report the adverse bounds when
   **both** members of the primary contrast can be affected at
   D = 1.2, 2.1, 8 and 12 ms. Also calculate the first D that
   admits a zero day-balanced mean difference, or zero if already
   nonpositive. These are worst cases, not typical errors.
3. On all finished real endings in both tests and the 28 known plants,
   calculate the smallest lateness budget that permits nondecreasing
   final five gaps. A convex sequence of true onset times vs mark
   index is equivalent to these inequalities. The lower convex
   envelope of observed times is the greatest such sequence below
   them. Its greatest distance below a mark is the required budget.
   Handle equal gaps as weakly ordered and show the original strict
   score separately. Compare a single-step lower bound (half the
   largest fall) with the full shared-mark bound.
4. As sensitivity allow one additional internal missing mark or one
   spurious mark, keeping the final time indexed to the same click.
   For a missing mark index the last five observed marks on six
   slots, leaving one of slots 1 through 4 unknown. For a spurious
   mark drop one of the six pre-final marks among the last seven.
   Minimize the envelope budget over these choices and no change.
   These are adversarial corrections, with no estimate of how often
   each actually happens.
5. Check recovery on artificial increasing gap lists with known
   injected lateness, including 40% of marks late by 8 to 12 ms
   as in the T-3801 rival. Use 200 seeded examples (seed 3287),
   first gap uniformly 20–45 ms, successive increments 1–8 ms
   in integer milliseconds, 13 marks and independent integer delays.
   The true R must lie in the 12 ms bounds and the unedited
   budget must never exceed the largest imposed delay. Verify the
   envelope and the R contrast with an independent implementation.
   Any calibration failure blocks interpretation pending correction.

All challenges are diagnostics. A lost mark can shift the entire
index. Smoothness compatibility cannot identify an actual mistake.
The data permit an operational comparison of measured time courses
and an exact test of which timing errors could erase it.
