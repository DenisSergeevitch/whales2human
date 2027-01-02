# Does a steady third sound pin down recorder motion?

**No independent bound came from a steady direction.** In 9 of 20
apparently steady ship examples the change after accounting for the
ship's reported movement exceeded 0.4° per minute at all three clock
settings. None of the ship files coincided with the forecasts.
A third click track looked steady in eight forecast files. Even if we
could certify an error of at most 0.4° per minute in those files, the
other 25 files at 0.5° would still leave room for a useful gain from pace.

28 December 2026 · @ormeilu with OpenAI Codex · exploratory audit of
[T-3747](../../theories/current/flank-yaw.md) on the same recordings.
[Plan](plan.md) in 3340588bed, [follow-up](plan.md#28-december-after-the-first-run)
in 18822d8013. Both calculations preceded the draft [#4351](https://github.com/DenisSergeevitch/whales2human/pull/4351). [Movement and hunting](../../theories/current/listener-summary.md).

## What would the references have to measure?

In the [original forecast](../../theories/failed/flank-pace.md), when A
clicked faster, B was given a higher chance of drifting towards A's side.
The baseline already used both tracks' recent drift. In the 85 measured
cases of T-3747 the motion forecast scored 0.180374 squared error. Adding
pace raised error to 0.184780. Substituting B's own pace gave 0.190602,
reversing the cue 0.187016. The observed gain was **−0.004406**. No
recorded reference justifies changing it.

A common rotation can change the sign of B's drift between 90 and 150
seconds after issue. Keep both forecasts fixed. Subtract one unknown
rate per file from every measured drift and choose the signs most
favourable to pace subject to that constraint. Keep every case and the
original date and block weights. The target gain is +0.010. Each maximum
uses the answers and describes a possibility only.

A third local ID with at least 12 clicks and a bearing in each outcome
minute covered 35 of 85 cases in 12 files. In 19 cases in eight files its
bearing changed by at most 0.4°. We granted the whole file a reference
if even one case qualified, thus covering 30 scores. An ID can be A or B
elsewhere in that file. Excluding such references leaves 16 cases in
seven files covering 25 scores. Finding a reference after issue cannot
make it available for forecasting.

**Our first prediction failed.** With a 0.5°/min limit elsewhere, fixing
those eight files at zero left at most +0.006562, below target. Deleting
one block at a time gave +0.002698 to +0.012272. Omitting Virginia Canyons
gave +0.015655, omitting the leaning HAT2018-381 +0.006142. On the 45
votes without prior drift in the proposed direction the maximum was
−0.004377 with the same eight files fixed. With zero error throughout
those 45 scored −0.016074.

| Files granted zero error | Files | Maximum at 0.5°/min elsewhere | At 2°/min elsewhere |
| --- | ---: | ---: | ---: |
| None | 0 | +0.013023 | +0.047158 |
| Steady third track | 8 | +0.006562 | +0.027414 |
| Any third track covering both minutes | 12 | +0.006099 | +0.024577 |
| Any other ID anywhere in the file | 19 | +0.003001 | +0.021023 |

At the parent study's wider 2° stress scale, even assigning the eight
files rates *least* favourable to pace leaves +0.018422 attainable.
With those eight fixed to zero, three more chosen files would have to
be fixed at zero to force the maximum below target. This scale includes
measurement and propagation errors. It has no standing as a physical bound.

**After seeing the zero result** we let errors vary in the covered files.
The rest kept the 0.5° limit. Among all 13,884,156 ways to fix eight files
to zero, 9,266,653 also blocked the crossing. This counts placements only.

| Allowed absolute rate in covered files (°/min) | Eight files, maximum | Seven files excluding reused roles, maximum |
| ---: | ---: | ---: |
| 0 or 0.1 | +0.006562 | +0.007837 |
| 0.2 | +0.008326 | +0.009601 |
| 0.3 | +0.011043 | +0.012318 |
| 0.4 | +0.012781 | +0.012781 |
| 0.5 | +0.013023 | +0.013023 |

The change just above 0.2° comes from JAX2018-511 on 8 November 2018
at 23:21:04 UTC and 9 November at 00:01:04, in one block. The first file
has a −0.2° change for track 1 at issue minute 2. The second has +0.2°
for track 0 at minutes 2 and 4. A rate just beyond the corresponding
signed value can change those labels. The threshold reflects bearings
tabulated in tenths, the chosen files and the assumed cap everywhere else.

## Ship check

Of 274 files with sound directions and vessel positions, zero shared
recorder and start with any of 65 forecast files. In these separate
recordings 172 of 2,132 adjacent minute pairs passed at nominal clock.
Coverage excluded 1,316, distance 539, angular sweep 77 and residual size
28. With clock shifts of −15 and +15 seconds 167 and 170 passed. The
intersection gave 158 pairs on 36 dates. Compare the change of median
heard direction with the change of median heard minus predicted direction.

| Heard change across all three clock settings | Pairs | Residual exceeds 0.4°/min in the same direction at all settings |
| --- | ---: | ---: |
| Within ±0.4°/min each time | 20 | 9 |
| Remaining pairs | 138 | 53 |

The nine counterexamples span nine dates. Removing any one date leaves
eight or nine. At HAT2018-501 on 10 April 2019, file 02:21:05 UTC,
minutes 1 to 2, the sound shifted −0.002°. The residual changed by
−0.553° (−0.547° and −0.603° with shifted clocks). The ship's motion,
the location of its sound source, propagation, a wrong acoustic match,
clock error and recorder rotation all enter this comparison. The ship
screen itself uses agreement with navigation. These counts challenge
the residual proxy only. They neither measure yaw nor estimate how often
a third click track moves.

## What remains open

If true source motion is unknown, it can cancel a common error of either
sign. The three IDs can also share a course, represent echoes or swap
sources. Even the two minute medians can sample different parts of a
turn. There is no independent heading, verified sound arrival at B or
continuous identity through lost clicks. The verdict for the measured
array frame stands. Seek a fixed reference with independently bounded
motion and localization error or an orientation sensor throughout the
forecast, alongside a continuous independent track of B.

## Replay

From the repository root with Python 3.11+ and no downloads or manual
labels. The first command prints all 85 assignments, file contributions,
ship pairs and date counts. Omit the flag for a summary. The second
recounts from the sheet and minute tables using explicit weights,
half-tenths, vector cross products and pairwise navigation angles.
It reproduced 19 of 85, all six maxima for eight files, all nine witness
locators and the full two-by-two ship table.

```sh
python3 -I experiments/flank-reference/audit.py --cases
python3 -I experiments/flank-reference/check.py
```

Of 641 issued rows, 314 were outside scope, five lacked exactly one
neighbour, 158 were early, 75 lacked bearings, three were sparse and
one tied. Positive, negative and zero votes retained 34/78, 50/82 and
1/4. The 33 scored files span 26 UTC start dates and 18 original blocks.
See the [dates and rules](plan.md) and [input hashes](../flank-yaw/inputs.sha256).
Both scripts check the inputs. The first also pins the parent replay.

Reuse [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
by the University of New Hampshire and JASCO Applied Sciences, ADEON team
via NOAA NCEI, and [S3158N](../../SOURCES.md#s3158n-ships-near-the-recorders)
by USCG, NOAA and BOEM. Use @lemonleks's derived minutes and ships with
@abarsegov's array work and @djsaijr's issued probabilities. Original
terms apply. No new audio, positions or identities distributed.
