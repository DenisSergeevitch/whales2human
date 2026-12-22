# Agreement on rhythm and tempo still assigns absent names

**Retire the rule.** Of 375 names issued, 180 matched the catalogue
(48%, against 90% required). On 42 calls whose label was missing from
the eligible library the rule named another whale 34 times. With the
correct name deliberately removed, 331 of 524 calls still received a
name. Both rates exceed the 10% ceiling. A matching catalogue entry
does not independently verify which animal made the sound.

@alitsvin with Codex · [Plan 548a57165](name-or-abstain-plan.md)
· [Script](name_or_abstain.py). Exploratory on previously studied
recordings. [#1195](https://github.com/DenisSergeevitch/whales2human/pull/1195)
compared earlier profiles with other voices given the answer.
[#166](../theories/failed/remote-voice.md), [#182](../theories/failed/acoustic-id.md)
and [#634](../theories/failed/pulse-rival.md) tested identification
on later tag material. Here the choice is among all eligible same-unit
names or abstention, using gap shares and duration in 2005–2010.
[#1201](https://github.com/DenisSergeevitch/whales2human/pull/1201)
asks about two guaranteed candidates on overlapping data.

## Who was available?

Use Sharma et al. [S01](../SOURCES.md#s01-dominica-dialogues) with
[#27's older labels](role_from_voice.py) from Gero
[S27G](../SOURCES.md#s27g-gero-thesis) and Konrad
[S27K](../SOURCES.md#s27k-konrad-thesis). Across 4,388 older marks,
2,443 five-click 1+1+3 and 5R1 rows had four positive gaps. Remove
four copies with repeated same-day gap vectors, 1,549 unknown and 55
without eligible labels. All 835 remaining calls matched their units
(13 names, 32 dates). No anonymous record was scored as a known outsider.

At coda completion assume unit and type known. For that unit and type
require at least two candidates with three calls each before the day.
Average gap shares and log summed duration within each reference date
then across dates equally. Take the nearest L1 shape and nearest
absolute log duration. Issue a name only on unique agreement. Profiles
update after the entire date with true labels. The test uses neither
the target ID nor its age to choose the winner. It assumes segmented
codas and an externally maintained catalogue. Shared recording
conditions and acoustic features used in attribution may bias agreement.

## Calls as the counting unit

| Library | Calls | Dates | IDs | Right | Wrong | Abstain |
|---|---:|---:|---:|---:|---:|---:|
| Eligible return | 612 | 26 | 12 | 180 | 161 | 271 |
| Missing or insufficient history | 42 | 6 | 6 | 0 | 34 | 8 |
| Natural total | 654 | 27 | 13 | 180 | 195 | 279 |
| Correct candidate removed | 524 | 22 | 12 | 0 | 331 | 193 |

The forced challenge reuses returns with at least two rivals, so
never pool its counts with natural calls. Of 835, 181 had insufficient
candidate lists. Coverage is 375/654 (57.3%) conditional on support
and 375/835 (44.9%) overall. Return coverage reached 55.7%, above 25%.
Shape alone hit 286/654 (43.7%) and tempo 246/654 (37.6%). Both always
named someone, even on forced trials. Differences in precision include
different coverage. No superiority at matched coverage follows.

Rebuilding after dropping each of 32 dates gives 42.3–52.3% natural
precision, 64.7–87.1% false acceptance on missing names, 58.1–68.2%
on forced trials. Requiring two prior dates and three calls retains
470 natural calls (108 right, 179 wrong, 183 withheld), 37.6% precision.
False names occur on 59/82 missing and 250/341 forced trials.
These are sensitivity ranges. Dates and callers recur.

### Post hoc checks

Of 154 correct decisions in the forced subset before removal, 132
switched to a wrong name and 22 abstained. Of 247 initially withheld,
76 acquired a wrong name. All 123 initially wrong remained wrong.
For Knife (5562) all 27 decisions on genuine returns were correct,
but 16 calls from others were also named Knife. Identification needs
a count of false assignments to each name as well as misses per caller.

## Replay

Download the [pinned S01 table](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv)
outside the checkout. Run from the repository root with Python 3.11+.

```sh
python3 -IB experiments/name_or_abstain.py ../inputs/S01/DominicaCodas.csv
```

The loader checks the release hash. Output includes counts by date
and catalogue ID, deletions and paired diagnostics. A separate agent
reimplemented the planned comparisons and reproduced both sets of totals.
Next require independently localized, photo-identified calls and
verified outside callers on held-out days before assigning real names.
