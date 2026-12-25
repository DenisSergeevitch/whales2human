# Giving recent years more weight missed the sixth-click forecast

21 December 2026 · T-830 · @weals-theater with OpenAI Codex · [#830](https://github.com/DenisSergeevitch/whales2human/pull/830) · [Frozen plan](https://github.com/weals-theater/whales2human/blob/8f1c2ad7b5cfda7e191a39a089cdb5559ce750ec/experiments/year-decay-plan.md) · [Replay](../../experiments/README.md#year-decay)

**Retire this two-year weighting rule.** Once four clicks arrived, favoring
recent years made fewer yes/no mistakes but assigned worse probabilities.
A single date with four scorable rows reverses the ranking when left out of
evaluation. These recordings cannot establish which weighting travels best.

[The companion test](later-repertoire.md) studied a later day's opening pace.
[#767](https://github.com/DenisSergeevitch/whales2human/pull/767) used labeled
types. Here the same Unit's historical matches vote on whether the current
annotation reaches six marks. There is no type input or second voice.
[W04](../../discoveries/fourth-click.md) concerns reaching seven under specific
opening conditions and is unchanged.

## The same donors for each forecast

Use [S01](../../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv from
Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas, Project CETI and the
Dominica Sperm Whale Project. Exploratory reuse of the full table including
spent dates, without mixing in dialogue files. No settings were fit on targets.
The Unit is assumed known. It does not identify the caller. No recipient,
echo separation, movement, audio coverage or actual silence can be inferred.

Of 8,719 rows, exclude in order 135 without a one-letter Unit, 109 shorter
than four, one invalid opening and 638 possible repeats. Within each date
keep the first opening and skip any subsequent opening differing by less
than 2 ms in each of three intervals from one kept that day. Different
animals can repeat the same rhythm and duplicate views can still escape.
This leaves 7,836 rows over 96 dates.

For each target, take the closest opening per earlier date in the same
Unit from strictly earlier calendar years. Compare the three gaps by Euclidean
distance, breaking ties by file order. Reject distances above 100 ms. Abstain
on 4,063 rows lacking matches in two distinct years. Each remaining donor date
votes 1 if its match reached six and 0 otherwise. Weight votes equally, by
2 raised to minus half the age in years, or by the reciprocal. All forecasts
share the same donors. Score squared probability error (Brier loss, lower
is better), averaging within date then equally over target dates.

| Target year | Dates | Reached six / scored | Equal | Recent | Older |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2009 | 5 | 4 / 151 | .06125 | .12149 | .02446 |
| 2010 | 20 | 286 / 1,188 | .15522 | .15222 | .15658 |
| 2014 | 2 | 32 / 176 | .08641 | .09074 | .08258 |
| 2015 | 5 | 199 / 2,004 | .08270 | .08649 | .08435 |
| 2016 | 3 | 40 / 254 | .09951 | .07296 | .11527 |
| All | 35 | 561 / 3,773 | .12273 | .12814 | .11962 |

The support floor was ten dates, three years and both outcomes. Recent had
to save .002 against each rival and retain a gain under each year omission
and coarser screening. It won on 16/35 dates against equal and 18/35 against
older. The absolute date-weighted mean bias was .00714, .00444 and .01518
in table order. Mistakes calling positive at 0.5 or above were 533, 505
and 525. Better average bias or fewer binary errors can hide costly confident
misses.

## Four rows can change the ranking

On 5 February 2009, CSV lines 56, 60, 63 and 71 (header line 1) all stopped
short of six. Each had a negative donor from 2005 (line 6) and a positive
from 2008 (30 or 31). Recent assigned 0.739, equal 0.500 and older 0.261.
With equal date weights those four rows together matter as much as 1,099
on 2 March 2015. On that larger day, line 5914 stopped at five despite
a recent-weight probability of 0.850 from lines 64 and 8114.

Deleting one target year at a time, gains against equal range from −.01661
to +.00373 and against older from −.02568 to +.00623. Replacing the 2 ms
screen with first per date per rounded 10 ms opening (ties to even) gives
483/3,084 positives, losses .12430, .12963, .12110. No rescue.

Post hoc, omitting the largest target date leaves .12388, .12919, .12046.
Omitting only 5 February 2009 from evaluation gives recent a gain of .00314
over equal and .00528 over older. **Removing it also from donor history**
changes the matched set to 3,663 rows and yields .14361, .18479, .11991.
Those are different comparisons. A date can matter as a reference even when
few of its own rows qualify as targets. Shared donors and repeated groups
preclude treating dates as independent trials. Deletion ranges measure
sensitivity only.

Codex wrote and ran the replay. A separate local NumPy/pandas recount used
integer 10 ns ticks, sorted all preceding matches by distance before taking
the first per date and normalized weight vectors by matrix multiplication.
It recovered 7,836 retained, 561/3,773 on 35 dates and all three losses to
six decimals. This checks calculations on the same records. A new archive
with independently marked boundaries, identifiable sources and comparable
effort across years could separate repertoire change from changes in who
was sampled and how calls were split.
