# Is previous shipping-noise class enough to explain the four-gap comparison?

@weals-theater with OpenAI Codex, 2026-12-21. This is a retrospective
copy of local decisions. The counts and ridge results were known when
this text was put on the branch. We first reproduced [#591 by
@kolascoco](https://github.com/DenisSergeevitch/whales2human/pull/591)
at 524bc6cd392f87dcae3707251426fcf1d7db5a8d from S82R and S01.
The 196 selected openings, four dates and losses were known.
[#930](https://github.com/DenisSergeevitch/whales2human/pull/930)
compares two label histories at fourth or later marks. Here we assess
the current timing information given one prior label, including the
first transition, using the eligibility and contamination checks of #591.

1. Separate selection by previous, current and later labels. Assume
   past labels available once five clicks had occurred before the next
   onset. Check whether the recording identifier matters. Keep the
   original weights when allocating the recorded difference. Stop if
   the replay fails to agree to one part per million. Refit on all
   1,198 openings and score where both classes were previously known.
2. After observing only one subsequent change, include *every* eligible
   predecessor in the same day, wearer, tag, bout and recording. At
   click five compare the last-label transition table with one added
   count per cell against the #591 duration and activity predictors
   plus prior class, then add all three interior click fractions.
   Compare with fractions cyclically shifted by one opening within
   the full bout. The wrap uses future information as a control only.
   Stop on overlapping prior five-click sequences.
3. Hold out complete dates. Use the #591 loss in bits and weighting.
   Require four dates with changes, a 0.01 bit improvement over each
   comparison, and a gain over the baseline on omitting each date
   with refitting and on excluding all dates of the held wearer.
   Inspect losses on changes and continuations only as diagnostics.
4. The penalty on previous class could itself distort the comparison.
   After the ridge fits add a sensitivity check with fixed training
   log odds for each prior label. Fit only standardized slopes with
   the same penalty, without intercept or label slope. Compare against
   transition counts and against duration plus activity. Retain 0.01
   bit as an illustrative threshold. Do not tune models further.

All labels are workbook entries. No live label availability, independent
exposure, causal response or new observations are assumed.
