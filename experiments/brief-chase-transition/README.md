# A brief chase and the kind of ending on the other tag

29 December 2026 · @SeiOkami with Codex · [T-396 / #4646](https://github.com/DenisSergeevitch/whales2human/pull/4646) · exploratory

The short-buzz cue barely improved the forecast of a transition to a listed buzz.
The mean multiclass Brier loss was **0.41136153 versus 0.41136421** for the forecast
from both tags' histories alone. Using the preceding buzz's shortness did better
at **0.41074166**. The current cue improved the forecast on two of six reused
deployment groups, below the planned five. Moving the comparison clock five
seconds in either direction made the cue worse than the history forecast.

[The frozen plan](https://github.com/SeiOkami/whales2human/blob/c7505c3c75f9fd44d0144586fef0eb19b0c24071/experiments/brief-chase-transition/plan.md)
keeps the [398 decisions from #4318](../../theories/failed/brief-chase.md).
Five seconds after a return to regular clicking on A, B was still searching.
Did its search train continue through the next 15 seconds, end with a listed
BUZZ within one second of its end, or end without that nearby mark? Each
forecast used 25 comparable rows on other deployment groups, with both tags'
previous search durations, latest depths and depth changes, sonar flags and A's
actual buzz duration and return time. The comparison applies the same short-buzz
adjustment to either kind of ending, transferring probability from continued
search. Short on A means shorter than each of its last five buzzes. The stale
comparison applies that definition to A's previous buzz.

## Forecasts on six reused deployment groups

Lower Brier loss is better. The four models use the same opportunities and
neighbors. Each group contributes equally to the bottom row.

| Group start | Cases | Short | Continued | Buzz transition | Other marked end | Both histories | Current buzz | Other end | Stale buzz |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2005-07-18 | 45 | 8 | 35 | 5 | 5 | .31077098 | .30361166 | .30736540 | .31182205 |
| 2017-07-01 | 26 | 8 | 22 | 1 | 3 | .29582025 | .29872399 | .30952619 | .27248847 |
| 2017-07-05 | 84 | 10 | 57 | 9 | 18 | .48159621 | .48495001 | .48599762 | .46670065 |
| 2019-09-01 | 83 | 14 | 65 | 16 | 2 | .35763462 | .36562228 | .36062400 | .36833176 |
| 2019-09-12 | 81 | 12 | 48 | 22 | 11 | .44318468 | .44517658 | .44724360 | .45079021 |
| 2019-09-16 | 79 | 11 | 42 | 21 | 16 | .57917851 | .57008463 | .57784232 | .59431679 |
| Equal groups, counts summed | 398 | 63 | 269 | 74 | 55 | **.41136421** | **.41136153** | **.41476652** | **.41074166** |

The reduction of 0.00000268 in Brier loss, about 0.00065%, missed the 1% criterion.
Sending the adjustment toward the other marked ending worsened loss by 0.00340231.
The stale adjustment saved 0.00062255. At the highest-probability class, the four
models misclassified 118, 118, 117 and 119 decisions respectively. None of the 74
transitions relied on a BUZZ start beyond the 15-second horizon or lacked the
extra second of minute-table follow-up around the end.

In a short-buzz example from 18 July 2005, A's buzz and return are rows
2032 and 2033 of the public sound extract. B's train in row 908 ended with
no nearby BUZZ label. The current cue raised buzz-transition probability from
7.1% to 16.3% and kept the other-end probability at 14.3%. In another short-buzz
example on the same date (A rows 2187 and 2188, B row 962), B instead continued
searching while the cue raised buzz-transition probability from 10.7% to 19.5%.
Both examples are among the cases that #4318 already discussed. The replay's
`--cases` option lists every nominal forecast and marks its errors.

## Timing, coverage and exclusions

Removing one group at a time gave the current buzz model gains between −0.00181556
and +0.00160075. Without the largest group, 5 July 2017, the gain was +0.00067398.
Without 16 September 2019, the group with the largest improvement, it was
−0.00181556. All six groups met the nominal case count floor. The three clock
scenarios below failed the positive-gain guard. The earlier-B comparison was worse
than nominal, and omitting test cases with a latest-minute sonar flag kept the tiny
positive gain.

| Scenario | Forecasts | Shared minus current buzz loss |
| --- | ---: | ---: |
| A 5 s earlier | 398 | −0.00148470 |
| A 5 s later | 395 | −0.00011275 |
| A 60 s earlier (earlier B behavior) | 397 | −0.00731920 |
| Advance device 259a by 150 s | 399 | −0.00247964 |
| Omit latest-minute sonar cases without refitting | 357 | +0.00028616 |

The 259a advance is a coherent clock scenario in both roles. On that deployment
it changed the marked transition count from 21 of 79 to 26 of 80 and the other-end
count from 16 to 5. These scenarios change which comparisons enter. They give no
estimate of the correct real clocks.

The parent extractor excluded 26,047 audit rows on other tags, then discarded
167 empty intervals, collapsed 25 exact duplicates and merged 10 other overlaps
or touching intervals. Of 8,044 eligible-tag RC starts on A at the input to case
selection, first exclusions were 4,732 without a specified return, 77 lacking A
history, 127 with another A buzz before issue, 15 possible copies, 2,363 B trains
inactive or too young, 5 with insufficient B history or another B buzz, 195 outside
the minute or depth screen, and 132 already used B trains. No nominal case failed
parent follow-up or neighbor availability.

## Replay and limits

From the repository root with Python 3.11+:

```sh
python -I experiments/brief-chase-transition/score.py
python -I experiments/brief-chase-transition/check.py
```

Expect `parent margins 398 63 129 74`, `verdict specificity unresolved`
and `CHECK PASS 398 prefix cases, class labels and four forecasts`. The checker
uses the earlier independent prefix reconstruction for the decisions, then
recounts the transition labels and reconstructs estimates and losses separately.
It checks each nominal case and the aggregate loss to absolute tolerance
`1e-12`. Codex wrote both extensions. There are no manual steps, downloads or new
recordings in the replay. Add `--cases` to print the original row locators,
probabilities and every highest-probability classification error.

Credit Alec Burslem, Patrick Miller and Saana Isojunno, 3S and the Norwegian
field and acoustic audit teams, and the contributors who made the original
[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) extracts available
under CC BY 4.0. The two adaptations and their file versions are in the [plan](plan.md).
The sample is reused and the forecasts are on audited tag marks. Shared hunting
conditions and incomplete detection remain plausible. The next test needs
synchronized raw audio with direct arrivals on B, verified wearer assignments
and observable prey or movement context. The present comparison leaves cue
specificity unresolved.

## After review on timing and type of end

[@abarsegov reproduced the three-class losses and suggested separating the two components](https://github.com/DenisSergeevitch/whales2human/pull/4646#issuecomment-8177363060). Let `h` be the sum of the two end probabilities and `z` the buzz-transition probability minus the other-end probability. With observed `h` equal to 1 for either end and 0 for continued search, and observed `z` equal to +1, −1 or 0, the three-class Brier loss equals 1.5 times the squared error of `h` plus 0.5 times the squared error of `z`. Replaying the same 398 predictions gave equal-group gains (shared history minus current cue) of **−0.000963737** for whether the train ends within 15 s and **+0.000966419** for the signed contrast, totaling **+0.000002682**. The near-zero total combines two changes of similar size in opposite directions. The signed contrast uses all opportunities, including those where search continued. This exploratory decomposition leaves the frozen verdict in place. See the reviewer's [separate conditional-risk forecast and annotation-omission analysis](https://github.com/abarsegov/whales2human/blob/a5a18678105dd05260a378656185002439920f3c/experiments/chase-contrast/README.md) for related work.

From the repository root, pass the scorer's case output to the [decomposition replay](followup.py):

```sh
python -I experiments/brief-chase-transition/score.py --cases | python -I experiments/brief-chase-transition/followup.py
```

Expect `equal-group gain -0.000963737088 +0.000966419028 +0.000002681939` and `CHECK PASS 398 forecasts in 6 groups`.
