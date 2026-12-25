# T02 · Can the last two intervals explain the 7i match?

2026-12-22 · @Nafarion with OpenAI Codex. Follow up
[#1287](https://github.com/DenisSergeevitch/whales2human/pull/1287).
Exploratory. We already saw the 38.79% opening, 48.79% full and
72.73% closing scores for 7i and inspected the date and ID counts.
We selected this type because the difference was large. No fresh
replication or listener claim. The old catalogue lacks partner IDs.

Use the same [S01](../../SOURCES.md#s01-dominica-dialogues) catalogue,
[screen](../id-verification.md) through duplicate removal,
2005–10, 7i, IDs on two or more dates, no views from the test date
in any template. Equal-weight calls within ID-day, days within ID,
then IDs. Nearest mean log interval by position, ties within 1e-10
share credit. Match the old 37 calls and five names or stop.
Compare on identical opportunities. Print per-call credit and
source rows, plus omission results. Uncertainty is across dates.
The time of the classification is after the full type is known.

1. **Which intervals?** The first and last four gaps share positions
   3 and 4. Test the unmatched pairs 5–6 vs 1–2. Require a ten-point
   advantage and a positive difference on every supported date and
   ID deletion. Rebuild the roster after date removal. Require four
   names on five dates for a supported deletion. Describe all six
   single-gap scores and the loss after deleting each gap from 3–6.
   A single best gap is exploratory. Compare with a single scalar,
   the log geometric mean of the last four gaps. If it performs as
   well, special ordering is unnecessary for this classifier.

2. **Shared opening, personal ending?** Remove general pace by using
   the log ratio within each unmatched pair, comparing gap 6 to 5
   and gap 2 to 1. Require at least ten points for the ending over
   the opening and ten over guessing. Also subtract each four-gap
   window's own log mean and compare its shape. Require a positive
   closing advantage there and among same-unit, same-historical-age
   peers using [#27](../role_from_voice.py) era labels, with at
   least four IDs. For direct evidence of shared timing, use only ID
   pairs sharing at least two dates within unit. Compare the absolute
   difference of their mean log gaps on the same vs crossed dates,
   all date pairs, for gaps 1–2 and 5–6 separately. Require smaller
   same-day distances at the opening, more so than at the end, and
   three eligible ID pairs on at least four distinct dates. Mere
   poor caller classification cannot show a collective opening.

3. **Persistence.** Use only reference calls in earlier calendar
   years. At test time require two competing IDs with earlier 7i
   profiles from the fixed roster. Require 20 trials, three true
   IDs and three test dates, with closing accuracy ten points over
   both guessing and the opening. Check for eligible later calls on
   the five [#1275](https://github.com/DenisSergeevitch/whales2human/pull/1275)
   transfer dates separately. No spent dates. A change of partner
   would require independently linked partner observations.

Insufficient support leaves that part open. A failed numerical
condition retires its specific prediction. Do not promote a pattern
selected on these same data. Independently recheck the primary
classifications from the original rows.

## After seeing the first scores

Pair 5–6 scored 40.40% vs 46.29% for 1–2. Demeaning the
windows gave 26.97% vs 32.25%. Only one pair shared two dates.
Only seven calls had earlier-year references. Five changes of
correctness explain the 38.79% to 72.73% jump. No new replication.

Check whether the overlapping middle alone, or chronological order,
explains that jump. Repeat with gaps 3–4 alone, then sort each
four-gap window independently within each coda before building and
testing templates. Report matched calls gained and lost, and how
much the five changes contribute under equal weighting. This is
descriptive. Keep the original gates and scores.
