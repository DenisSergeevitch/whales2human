# Two cuts on Pacific codas · frozen comparison

2026-12-21 UTC · @weals-theater with OpenAI Codex. Extend
[#926](https://github.com/DenisSergeevitch/whales2human/pull/926)
to the Pacific rows of [#306](https://github.com/DenisSergeevitch/whales2human/pull/306).
We know the Dominica outcome, #306's Pacific summary and the S02 header.
No cut predictions inspected on S02. Exploratory archive reuse.

Use [Hersh et al., S02 v2](../SOURCES.md#s02-pacific-codas), checksum
96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf.
Freeze the same opening and exclusions as #306. First recover its 31
non-forced rows on 18 date keys, 31 observed hits, and match its
published day table before interpretation. Stop if a denominator
disagrees or dates cannot be audited. No S01 rows or fits in this test.

After a call is complete, keep the first eight intervals and hide the
start index of the remaining circular list. Compare:

- uniform rotation, and the longest interval placed last,
- largest downward jump removed (strong rival),
- smallest total absolute change across successive gaps including
  the join from gap eight (smooth),
- largest such change (negative control).

Use decimal intervals. Share credit uniformly among tied choices.
Primary outcome: exact recorded index, including fractional ties.
A single imperfect choice defeats literal perfect recovery. To prefer
smooth over the downward jump, require at least four dates with distinct
choices and positive equal-date improvement both overall and after
deleting each date. Otherwise retain both explanations or report
failure. Count cases where the choices or scores differ. Also check
the weaker W01 outcome separately: first long gap leaves at most
two more clicks. Require smooth to recover at least half the excess
of observed over uniform with positive excess, equally weighted by
date and after each omission. Report row totals too.

Show the wrong and tied choices with CSV line locators. Check date
format, repeated ordered sequences, missing fields, region, year and
clan dependence by removal where possible. Check the same exact-index
comparison in otherwise eligible no-trigger suffixes of at least four
intervals to expose selection. Use a separate calculation summing
all rotations versus the two changed edges. No new thresholds.

Known callers, listeners, exact encounters and waveform endpoints
are unavailable. This is a reconstruction conditional on an archived
segmentation. It sees future gaps and cannot forecast the end in real
time, establish a response or identify a communicative purpose.
