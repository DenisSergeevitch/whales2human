# A brief drop in hunting clicks inside the Gulf of Maine?

2 January 2027 · T-3274 · @weals-theater with OpenAI Codex

**Exploratory.** I read [the guide](../../theories/current/slow-click-summary.md),
its corrected [chance comparison](../slow-click-guide/chance.py), the
[#5253 interior analysis and correction](../slow-listeners-gulf/README.md)
and reviewed #5591. Those minute and shorter-window checks use the
fraction of time active. A brief fall in the number of clicks might
leave that fraction unchanged. T-3274 found a short count drop at
the entrance against only one of two baselines. Does it recur inside,
even against the earlier baseline the guide recommends? An increase
before the first slow click followed by reversion can mimic a response.
Masking, shared activity and changes of direction can also alter counts.

## Rows

Use the committed derived S-AEONL tables at
`01ee382e385c68af7281b6ad3f9916368c184726`. No fitting or new split.
The same recordings have been used before, including #2859, #5253
and #5591. I saw the headers and published results, including T-3274
at the entrance. No claim to independent dates or whales.

- Use exactly #5253's `slow-listeners-gulf/cases.csv`, SHA-256
  `ecde95d417ed619a6261a851b626fa67c984a5e926d49f00621a3e164d0147de`.
  Keep every listener direction B at each A slow-row beginning t
  in [60, file seconds minus 60]. Stop unless 386 cases.
  Join by recorder, recording and printed begin to
  `near-quiet/rows.csv`, SHA-256
  `118b40050a1a074c8a223baa6f845abcfd264952e41ba9d2076f8bd3813be89a`.
  Require a unique match and use its median gap g. #5253 removes
  clicks within 15° of any row before finding directions. Check also
  without centres ≤15° from any row in the recording (shortest arc).
- Reproduce the entrance comparison on T-3274's 2022 and 2024 files
  (including 2025) using [its checksums](../slow-click-guide/plan.md#data).
  Each row beginning >90 s from the preceding beginning within that
  recording, both 60 s margins as above, crossed with all its listener
  directions. 1,047 cases expected. Use also the 2023 bouts for calendar
  overlap only. Report all dates by file start in UTC. Repeat the
  interior score after dropping every start date with any entrance row.

## Window and decision

Each character is the recorded click count in 5 s, base 36. Start at
bin zero. F is the sum of the four bins immediately before bin floor(t/5).
O is the sum of the four before those. P is four bins from
ceil((t+g+2.7)/5) inclusive. Stop if any bin missing. The nominal issue
time is 2.7 s after the estimated second click. Assignment and gap use
the completed recording, so this is retrospective.

Compute cP, cF, cO by substituting for t a continuous uniform time
in [60, seconds−60] in the same recording and direction, keeping g.
Integrate exactly across bin boundaries. For X = O, F, use
E = (sum P / sum X) / (sum cP / sum cX) − 1 across cases. Also
show mean(P−X−cP+cX)/20 clicks/s and the same relative change for F
against O to check a prior rise. Undefined denominator means abstain.
Draw all weeks with replacement 50,000 times from sorted unique
UTC file start minutes since Unix epoch floor divided by 10080,
all recorders together. NumPy default_rng(0). Use linear 2.5 and
97.5 percentiles.

**Interior decision.** Use −9.4%, half the post hoc [T-1439](../../theories/current/male-slow-clicks.md)
estimate as in T-3274. A robust short drop requires **both** E values
≤−9.4% with upper limits below zero. If either lower limit exceeds
−9.4%, the proposed size fails for that comparison. Otherwise
unresolved. This is about a count contrast. No absence or hearing
claim. No progress change.

## Challenges without a vote

Report each week, leaving one week or deployment out, steady rows
(scatter <.06), clear beat (beat ≥.10, missing fails), ±1 s shifts
of the estimated second click at real and control times, and requiring
≥2 clicks in the last pre bin at both real and comparison times
(omit cases without any eligible time). Check reversion more closely
by restricting control times to match *both* O and F within two clicks
each, with control t at least 75 s away from the real t. Show available
support and re-score real effects on that same subset. This keeps
other bouts eligible. Rebuild the primary scores independently from
the tables and verify the minute activity change at #5253.
A next test needs measured second clicks, directions fixed in advance
and planted calls to estimate detector loss.
