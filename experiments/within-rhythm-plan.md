# Do two voices share the fine timing of a Caribbean rhythm?

@Waland2 with OpenAI Codex · exploratory · [T02](../theories/current/shared-rhythm.md)
after [W03](../discoveries/paired-starts.md), [#204](https://github.com/DenisSergeevitch/whales2human/pull/204)
and [#272](https://github.com/DenisSergeevitch/whales2human/pull/272).
I read the published examples, counts, prior failures, competing PRs and
input headers before this plan. No fine-timing scores yet. These dates
have been studied. The later set is reserved here for one frozen replay.

**Bet.** Given that both voices already use the distinctive long-long-short-short
opening, does the next wearer coda follow the other voice's small variations
within that form? A shared dialect and the wearer's own habits could
produce apparent copying. [Gero, Whitehead and Rendell](../SOURCES.md#s82r-recording-identifiers)
report highly stereotyped 1+1+3 codas. We test a timing proxy, with no
inference about clan membership. [#329](https://github.com/DenisSergeevitch/whales2human/pull/329)
tests physical turning on overlapping recordings.

## Forecast

- For gaps a,b,c,d use [#204](https://github.com/DenisSergeevitch/whales2human/pull/204)'s
  proxy min(a,b) > max(c,d) and a+b ≥ 1.4(c+d). x is the positions of
  clicks 2, 3 and 4 as percentages of the first-to-fifth span. Predict
  the three positions **at the first mark of wearer B**. Future span
  normalizes the outcome only. Score every measurable opening including
  changes of type. No claim about initiation or unmarked calls.
- Learn the usual shape M only on exact five-click examples of this form
  in [S01](../SOURCES.md#s01-dominica-dialogues) DominicaCodas 2005–12.
  Average x within date then across dates. Check prevalence and shape
  against exact fives in [S02](../SOURCES.md#s02-pacific-codas) v2,
  including by clan. Require higher date-average prevalence in Dominica
  for the regional interpretation. Pacific data supply no response labels.
- At each B onset use its last marked coda P within 16 s, finished before B.
  A is the last nonwearer start in the preceding 8 s. Its fifth mark must
  fall after P starts and ≥100 ms before B. Same REC or sheet. Require
  both P and A to have the proxy among their first five, extra clicks
  allowed. No skipping ineligible calls. Require five increasing marks
  within 2 s, gaps ≥15 ms, for each opening. Missing B follow-up is
  unscored. Record every exclusion and print every score with locators.
- Compare **copy** (xP+xA)/2 with **local** (xP+M)/2, repeating P and M
  alone. The same weight in the first two separates the particular
  example from knowing the shared form. Score mean squared error over
  positions, then cases within date, then dates equally. Report local
  minus copy, wins, date deletions and the maximum possible saving on
  the segment from local to copy, an in-sample bound only.

## Evidence and attacks

Use [seven development dates](README.md#which-recordings-count) with
the [T-37](entry_motion.py) tags and release buffers only. S01 dialogues,
role 1 as B, pool others as A. Check against [S19A](../SOURCES.md#s19a-retagged-deployment)
focal credits. Transfer separately to S19A sw103a then the two
[S04](../SOURCES.md#s04-may-recordings) May dates with [#62](paired_opening.py)'s
sheet and role screen. No spent dates. Use published SHA-256s. Block
disputed wearer credits on all views of that date (equal length, all
gaps within 2 ms), competing marks within 2 ms on any first five, and
possible copies (all four gaps within 2 ms between A and either B).
Later marks used for quality audits only. Roles are provisional.
Check prior/target pulse spacing against A where available and inspect
May waveform consistency. Direct paths and hearing remain uncertain.

Rotate entire A shapes cyclically within recording, keeping roles,
activity, target sequence and local form fixed. Enumerate up to 100,000
combinations, else 9,999 random rotations (seed 763, include observed).
Check the subset with P finished before A starts and disjoint triples.
Compare to regular openings (both P and A meet W03 regular, own historic
template) as a specificity check. Challenge any gain with local history,
pace and earlier [S06](../SOURCES.md#s06-depth-and-posture) motion on
development. Independently reconstruct eligibility and scores.

Retire the fixed copy rule for a nonpositive development saving with
≥20 cases on ≥2 dates. Require ≥0.25 squared percentage points saved
(a half-point error squared), beating both simpler alternatives,
positive deletion gains and ≤5% rotations tying or beating copy on
**both** sets for a candidate, with ≥8 later cases on ≥2 dates.
A supported later loss defeats transfer. Sparse or mixed evidence
is inconclusive. Require convincing source and control checks before
attributing a signal to a second whale. No biological replication here.

Planned replay from root on external files under D, Python 3.11+,
`python3 -I experiments/within_rhythm.py "$D" --details`, then add
`--transfer`. Record implementation choices, errors and further attacks
before scoring them. Seek new simultaneous tags from distinct dialects
with independent attribution for confirmation.

## T-338 implementation decisions before scoring

[First commit](https://github.com/Waland2/whales2human/commit/7bc3bf5c16d1c837008b5e4073381d71854c34cd).
I checked the file hashes, formats and marginal counts, including missing
S19A intervals. Use nanoseconds rounded per interval. Require a unique
S19A match to each S01 opening on tag, onset and four gaps within 1 ms
each, with agreeing focal status. Do not use incomplete vectors to infer
absent clicks. Keep missing pulse measurements explicit. Flag support if
each has ≥3 positive IPIs among clicks 1–5, P and B medians agree within
0.10 ms and A differs from each by >0.10 ms. Also compare A with P and B
on the May recordings using [#108](early_entry.py)'s two-click check.
Keep its additional disputed sheet (143a_8) visible in the #62 sample
but flag if used. Apply the release buffer through B5 and count missing
and ambiguous targets separately. Break onset ties by row for sorting,
reject competing marks. Take disjoint triples greedily by B onset.

On development, fit the residual B minus local by ridge regression on
the other scored dates only. Use P positions, P and A spans, time since
P1 and A5, number of starts in the preceding 10 s, B depth, pitch and
their 2 s changes just before A1. Standardize on training rows, unpenalized
intercept, penalty 5 on summed squares. Add the same predicted residual to
both forecasts. This checks movement and shared pace without choosing a
new copying weight. Do not transfer this diagnostic. Directly check the
labels and timing behind the largest errors.

## After development, before later scoring

The first input audit hit a missing ICI41 column on S19A row 396
(54 reported clicks). Development needs only the first four S19A
intervals. Read that prefix for matching and use full S01 marks.
[Scorer](https://github.com/Waland2/whales2human/commit/d8c0ca5)
gave 138 split cases, local 7.615660, copy 5.558362, repeat 5.990541.
The rotation tail .1275 misses .05. The same context correction
gives 7.928624 vs 16.836862. That correction was trained for local
and could overcorrect copy. Omitting sw061b002_14375 reverses the
edge over repeat. Rows 391/397/398 contain the only non-split target.
The historical proxy includes 289 labelled 5R1 and 52 noise cases.
I checked available fields, label frequencies and key uniqueness.

Keep the original verdict gates. Additional **diagnostics**, no new
prediction selected on these outcomes, before running transfer once:

- Both samples. Compare equal-date mean absolute errors and deletion
  of individual cases and whole recordings versus repeat. Show the
  influence of selecting only split targets as a hindsight diagnostic.
  Replace M by the historical mean of the 25 split fives closest to
  A in span (absolute time difference, break ties by file order).
  Also use the date-balanced mean of historical splits labelled
  1+1+3. These check the tempo mix and the broad proxy.
- Development only. Match S19A coda numbers to S01 catalogue labels
  with count and four gaps checked. Show results where **both prior**
  labels are 1+1+3. Compare to the nearest earlier accepted A from
  the same recording within 60 s that finished before this A started.
  Check whether local or copy wins if each receives its own separately
  trained ridge correction with identical features, penalty and folds.
- Audit the 391/397/398 switch and any later pivotal case at source.
  A changed error after deleting a surprise is influence, never a
  reason to discard the observed target.

## Last freeze before transfer

[Development checks](https://github.com/Waland2/whales2human/commit/c4e2a35).
Matching only A's span cost 4.940681, beating copy. On the 95 labelled
pairs, repeat cost 2.755295 vs copy 4.314771. Independently adjusted
local/copy cost 7.928624/9.112893. Absolute errors also favor repeat.
Without 391/397/398 the squared saving over repeat becomes −0.100488.
Keep all targets. [#98](https://github.com/DenisSergeevitch/whales2human/pull/98)'s
3514 discrepancy is after click five. Retain it, report its influence.
One development call has IPI 65535 among four ordinary values. Treat
65535 as unavailable in the pulse diagnostic (previously 89 supported).

One final rival on both sets: use exactly the same 25-neighbor procedure
but match P's span instead of A's. If this beats matching A, the timing
of the recipient alone can supply that improvement. Compare on the same
cases and check date sensitivity. No further model changes or selection.

## After transfer, source audit only

[Frozen replay](https://github.com/Waland2/whales2human/commit/e642e0b).
P-span control 4.707170 on development. On 24 later cases (23+1)
local 12.768157, copy 5.699384, repeat 6.099933. Rotations 8/900.
Removing 140b_25 rows 63/64/65 reverses the lead over repeat.
Only 140a_15 rows 16/17/18 pass the waveform screen.

I screened the 27 launch sheets, including those omitted by #62,
but [T-202](../theories/failed/sensor-shape.md) documents three more
simultaneous b views, including a link to row 18. Check 19, 21 and 26
before reporting any wearer result. Apply the same duplicate rule to
all 30 views, with no new targets. Inspect the links for every a-tag
triple at four-gap and full length. Report any changes alongside the
original. These are the same events and the same forecast.

**Worksheet check.** Of the 15 slots on a-tag May triples, only
a15 row 18 (B) links by the 2 ms rule, to nonfocal b19 row 14.
No score changes. A17/b13 have similar first three gaps but differ
on the fourth. P16 has no corresponding marked row. For this one
audio pass, compare the #108 within-recorder P and B pulses too.
Using the 15/19 pair from T-202, check for pulse energy on b19
at all 15 expected times by the median offset of the independent
full-length links (exclude these three rows). Search ±10 ms, compare
±50 ms decoys with the same search, same #108 peak strength criterion.
Show all candidate deviations from this offset and competing marks.
A peak supports coverage, not a unique source. This retrospective
audit cannot change the forecast or certify a direct path.

## Development source check after the scores

The [two-tag correction](../theories/current/return-clock.md#two-tag-correction)
and [gap check](../theories/failed/gap-change.md#can-two-tags-corroborate-the-pair)
suggest a stricter question than avoiding double credit. Can *any*
scored S01 triple be followed on another tag with A marked as that
tag's wearer and both P and B as nonwearers? List all candidate links
by the same 2 ms rule for the four opening gaps. Check full sequences,
unique matches in the same recording and order on that tag. Report the
offsets if all three link. Count conflicting wearer credits at prefix
length even if the complete calls differ. Same rows and forecasts, no
new encounters or threshold search.

**Outcome.** Just one of 31 triples with other tags that day linked at
all. Its three openings linked once each with reciprocal roles. The
extra sixth mark in S01 3514 prevents a full match. The [report](../theories/current/within-rhythm.md#can-we-separate-the-voices)
keeps this case, with the independent recount and limitations.

## Planning inputs outside the scores

I also inspected column layouts for a second region with a timed
recipient history. Neither [S03](../SOURCES.md#s03-galapagos-codas)
nor [S28V](https://github.com/vsem-azamat/whales2human/blob/5f894f8cf2c8c41caa0830cf8cb80f3ec1f83967/SOURCES.md#s28v-eastern-caribbean-codas)
provided that pairing. No rows from them entered a score. S28V is the
[supplement](https://doi.org/10.6084/m9.figshare.19732274) to Felicia
Vachon, Taylor A. Hersh, Luke Rendell, Shane Gero and Hal Whitehead
(2022), [Ocean nomads or island specialists?](https://doi.org/10.1098/rsos.211737),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Workbook `rsos211737_si_002.xlsx`, SHA-256
`0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8`.
