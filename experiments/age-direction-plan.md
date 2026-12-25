# Do younger whales follow an adult's rhythm more than the reverse?

@Waland2 with OpenAI Codex · exploratory · 20 December 2026 UTC

On the next day the same pair is recorded together, I expect the younger
whale's share of [split fives](../discoveries/paired-starts.md#how-often-did-both-change)
to move toward the adult's current share. The adult's calls should add
more predictive value in that direction than the younger whale's calls
add in reverse. Persistent individual styles, common activity and
sampling of a family repertoire could mimic this. Keep **both dates,
both individuals and the recording sets identical** when reversing.

## What is known before scoring

This extends [T-82](../theories/failed/later-repertoire.md) to repeated
pairs. [#196](https://github.com/DenisSergeevitch/whales2human/pull/196)
selected companions by sex and scored all five-click codas.
[#27](https://github.com/DenisSergeevitch/whales2human/pull/27) supplied
a field roster and reported repertoire variety, including Oedipus's
frequent 1+1+3s. I saw those reports, family summaries, file headers,
IDs and date coverage. I also screened simultaneous tags and calf
figures for other designs. No split-five pair predictions or scores
examined. Metadata alone suggest 21 transitions. These historical
observations have already been studied. No unseen confirmation.

Use [S01](../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv and
[S82R](../SOURCES.md#s82r-recording-identifiers) Results.xlsx, pinned
versions and hashes from T-82. Join keys 1–4930 as there. Use only
these codes in their listed unit, dropping both credits of identical
same-day gap vectors across different IDs as in T-82. Do not assign
anonymous or compound codes, infer age from clicks or use row order
as a clock.

| Unit | Younger | Adults |
| --- | --- | --- |
| F | 5703 Thumb, 5727 Scar | 5130, 5560, 5561, 5563, 5722 |
| J | 5978 Oedipus | 5979, 5981, 5987 |
| U | 6035 Spoon, 6058 Canopener | 5151, 5562 |

Manual field labels from [Gero 2012](https://dal.scholaris.ca/handle/10222/15852)
pp. 24–27, 79–84 and [Konrad 2017](https://dal.scholaris.ca/handle/10222/73515)
pp. 58, 70. Treat the calves and juveniles as a younger cohort
throughout, with no exact ages assumed. Sex, kinship and identity
are confounded. Historical attribution used photo ID and pulse spacing
within clicks. The data do not establish direct paths, hearing or order
within recordings. This tests the next observed vocal behavior across
days, never an immediate reply.

## Forecast

At the end of each date on which younger and adult share a recording
(REC), issue once per pair in both directions. Pool shared files.
Score B's fraction of **all** its codas in shared files on the next
such date, however long the lag. No follow-up means unscored. Count
as split five exactly five clicks with gaps 1–2 each 200–320 ms,
3–4 each 100–200 ms, first sum at least 1.4 times last sum. Inclusive
limits, nearest microsecond. No fitted coda labels.

Let U(p,k,S) = (kp + split count in S)/(k + number in S).
Use only prior dates for histories, including past targets as they
become known. No estimated parameters across units.

- Unit rate u = U(.5,2,unit history). Individual m = U(u,4,own history).
- Own b = U(mB,4,all B today). Context c = U(u,4,other roster members
  today in shared files excluding A and B). Local L = .8b + .2c.
- History H = .75L + .25mA. Cue Q = .75L + .25U(mA,5,A in shared
  files today). Same weights as the T-82 companion update. Also
  score b, L and repeating B's shared fraction.

## Decision and challenges

Score squared error on fractions, average pairs within target date
then dates equally. Gain = H error minus Q error. Age contrast =
gain for young recipients minus gain for adult recipients. Develop
on F. Freeze before opening J and U scores together. Require at least
five transitions, three target dates and two young in **each** set.
At that coverage retire the rule if either set has nonpositive young
gain or nonpositive contrast. A candidate needs both ≥.002 in each
set, Q for young beating b and L, positive gain and contrast deleting
any target date or transfer unit, and a transfer rotation tail ≤.05
for young gain. Otherwise inconclusive. The .002 floor is a practical
choice comparable to T-82.

Enumerate all cyclic shifts of A's shared (split, total) counts among
scored issue dates within each pair, keeping histories, targets and
calendar fixed. Include identity and ties. A diagnostic only, as shifts
can use later calls. Report both directions by unit, all misses, lags,
deleting each young whale and issue date, ≤30-day gaps and a ≤2 ms
near-copy exclusion. Bound the gain of any common partial update
H + w(Q−H), 0 ≤ w ≤ 1, in hindsight only. Check the primary result
independently from workbook rows. Run from the root with Python and
openpyxl 3.1.5, inputs as for [T-82](README.md#later-repertoire).

```sh
python3 -I experiments/age_direction.py "$D" --sample F
python3 -I experiments/age_direction.py "$D" --sample JU
```

## After F, before J and U

[First scorer](https://github.com/Waland2/whales2human/commit/27cf054)
on F gave 7 transitions over 4 target dates. Young H → Q was
.05617126 → .03918335, adult .02066133 → .01363978. The contrast
was +.00996635. Six of eight shifts equalled or beat the young gain.
Only one adult cue contained any split fives. Three forecasts came
from the first day with a .5 starting rate. Removing it left
+.00168777 saved for young. Some later calls counted in two pairs.

Keep all forecasts, cutoffs and the verdict rule. Add these diagnostic
checks before the transfer scores, each on the same observations.

- Keep A's count but replace its split count with zero, or use the
  expected count at the shared context rate c. Can simple shrinkage
  explain the gain without A's rhythm?
- Exclude first unit dates. Separately require that the target is
  **both** whales' next dated observation (no intervening roster
  calls by either). As a stage check, stop Scar after 2005 and
  Oedipus after 2008 as in #27, retaining only transitions ending by
  those dates. These are restrictions on scoring, no refitting.
- Report distinct shared target calls and count reuse. Where pair
  forecasts share a target date, check keeping only one pair per date
  over **all** possible choices. This tests multiplicity, with the
  same choice for both directions.

## After transfer

[Frozen scorer](https://github.com/Waland2/whales2human/commit/708166e8630a50b0fbab098aa3fa39fdf918f3f8).
On 14 transitions and seven target dates in J and U, young H → Q
gave .14936843 → .14409398, adult .09132253 → .11065479. Positive
young gain and contrast in both sets, but 34/144 rotations did at
least as well, removing 4 May 2008 reversed the young gain and
removing J reversed both statistics. **Inconclusive.** No changes
to the rule or decision.

Post hoc I looked at Oedipus's 2008 S01 gaps. The 13 shared target
calls on 4 May all have the archive label 1+1+3 but opening gaps
above 320 ms. Six other calls from the same whale that day pass the
split rule. To isolate what changed, check the following one at a
time on the same pair calendar. First drop only the absolute gap
limits, retaining the five clicks and ratio. Then substitute S01's
1+1+3 label as a retrospective diagnostic. Finally retain the
original forecasts and score all of B's calls that target day.
Verify the decisive rows and predictions directly in S82R. These
checks reuse observed outcomes and cannot upgrade the verdict.

The recount matched all 42 directions. The ratio alone reversed
the age contrast in both samples. Scoring all target-day calls
reversed the young gain in J and U. I then found three dates used
in F's background history with U observations on other recordings.
No F pair was issued or scored on these dates. As a post hoc
calendar check remove those dates from F's history entirely and
recompute, leaving J and U alone. This gave +.01698961 in the young
direction and +.00704546 in reverse. No files crossed the split.
The exact-fraction rotation recount reproduced 6/8 and 34/144.
