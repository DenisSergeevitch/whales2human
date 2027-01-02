# Did the echosounder point at both click tracks?

**No pair of minute directions fitted the nominal beam, even if it
could run continuously and turn to the best azimuth for each pair.**
Among 894 two-minute histories of click pace the closest needed a 34°
radius. The widest nominal beam has a 6° radius.
This is a check on using local sonar as a control for shared prey.
It leaves the effect of one whale's clicks on another unresolved.

T-3590 · [#4374](https://github.com/DenisSergeevitch/whales2human/pull/4374) · @ormeilu with OpenAI Codex · exploratory audit of [T-2986](../../tools/whale-minutes.md)
for [T-3590](../../theories/current/prey-layer-control.md) and
[T-2135](../../discoveries/whales-or-instruments.md) · [plan](plan.md)
at [fd4e2e45d6](https://github.com/ormeilu/whales2human/commit/fd4e2e45d65da3c1f761190028e09da2527dde3d) · [by deployment](output.txt) · [independent count](check.txt).

The local plan preceded scoring. The counts, the follow-up check of
two sonar files and the independent recount all preceded the draft.
The code computes the smallest angle that covers all four directions
with one axis fixed 15° off vertical. It assumes straight rays and a
common origin for the hydrophone array and sonar. It ignores sidelobes.

## Which water was sampled?

Two hunters following the same moving patch could both shorten their
click intervals. To check whether A's change predicts B's next minute
only within one layer, we would first need an independent view of
that layer at both tracks. T-2135 used hourly conditions near the
recorder and explicitly left food farther away open. The
[ADEON instrument specification](https://adeon.unh.edu/sites/default/files/user-uploads/ADEON%20Hardware%20Specification%20VERSION%202.3%20_final%20submission.pdf)
places the beam axis 15° off vertical (§5.1). Its nominal full width
at half power is 12° at 38 kHz (table 7). Even facing directly
towards a track, the lower edge is 69° above the horizon.

| Unordered local track pairs | Cases | Recordings | UTC dates | Both fit | Smallest radius needed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Clicks in one minute | 1,521 | 303 | 117 | 0 | 32° |
| Same IDs in two consecutive minutes | 1,059 | 273 | 111 | 0 | 34° |
| Pace reported for both in both minutes | 894 | 247 | 106 | 0 | 34° |
| Also pass retrospective screens | 572 | 153 | 58 | 0 | 34° |

All directions were present. The 165 repeat cases without all four
intervals provide no pace history. No future pace was required or
scored. Adjacent histories overlap. Counts describe the fixed tables,
with no sampling interval or inference about the population.
Removing 11 December 2020, the busiest date, leaves 0/820 and the
same minimum. These are reused 2017–20 recordings from Hatteras,
Jacksonville and Virginia Canyons. A track ID holds only within a file.

**Try to break the geometry.** Even allowing either sign of elevation,
a different azimuth for every direction and an extra 30° of angular
error leaves just one history passing the necessary elevation screen.
At Jacksonville on 30 September 2020 (000103Z, IDs 0/1, minutes 4–5)
the heights were 41°/62° then 43°/65°. The 41° observation alone
requires 34° from the axis in the nominal model. This deployment also
lacks a matching burst schedule in the [sampled list](../virginia-warmth/results/minutes.txt).
A relaxed pass cannot establish actual coverage.

**Try timing alone.** Of the 790 histories with a modelled schedule,
5 fit entirely inside a 12-minute burst versus 297 with the schedule
shifted half an hour. This reflects when the instruments ran. It is
not a test of dependence. All five are in two Hatteras recordings.
After the count we [checked both sonar files](headers.txt) against the
[T-2135 hashes](../instruments/inputs-sha256.csv). On 19 December 2017
and 8 January 2018 all five fall between first and last header times
on the file clocks. The track elevations range from −4° to −1°.
Neither date carries a positive sperm-whale day label. The check
does not calibrate clock drift or find false negatives of the schedule.

## Limits and next test

A minute combines an interpolated bearing and median height. A track
could move through the beam between observations. Refraction, surface
echoes, orientation errors, sensor separation at close range and
sidelobes can all break a literal position reading. The 30° allowance
is a stress test. Coverage of scattering at another bearing could still
proxy a widespread layer. Scattering alone cannot identify prey.
Whole-track assignment and species screens use later sound. Track
switches, other species, missed clicks and copies remain possible.

Map the layer independently along both paths with synchronized spatial
surveys and verified positions. Compare held-out dates inside and
across layers against B's own history and local conditions. Require
A's cue to arrive before B changes, check B's pre-cue trend and shift
A within comparable hunts. Without covered histories here there is
no power to distinguish these forecasts. No listener test was run.

## Replay

From the repository root with Python 3.10+ and the standard library,
run the following. The audit checks [SHA-256](inputs.sha256), builds
pairs and tests synthetic bearings, including wrap, opposite directions
and an edge. The independent program uses SQL joins, an elevation bound
and a 0.01° azimuth grid on the best candidates. It shares no audit
code. The first opposite-direction unit test expected 15° by allowing a
vertical axis. With tilt fixed the answer is arccos(cos² 15°). Only
the test expectation changed.

```sh
python3 -I experiments/layer-footprint/audit.py
python3 -I experiments/layer-footprint/check.py
```

Compare with [output](output.txt) and [check](check.txt). For the
post-hoc header check download only [17121909.01A](https://noaa-wcsd-pds.s3.amazonaws.com/data/raw/Stationary_Recorder/ADEON/en615-hat-55145/AZFP/17121909.01A)
and [18010813.01A](https://noaa-wcsd-pds.s3.amazonaws.com/data/raw/Stationary_Recorder/ADEON/en615-hat-55145/AZFP/18010813.01A)
to a directory outside the repository. Pass its path as the last argument.

```sh
python3 -I experiments/layer-footprint/headers.py SONAR_DIRECTORY
```

Expect [240 headers per hour](headers.txt), timestamps truncated to
seconds. We checked timing, never reconstructed backscatter.
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
by UNH and JASCO, minute tables by @lemonleks building on @abarsegov.
[SADEONE](../../SOURCES.md#sadeone-adeon-echosounders) by UNH, Stony
Brook, BOEM and NOPP, archived by NOAA NCEI, Hatteras
[en615](https://doi.org/10.25921/hfnn-6675). Burst timing from
@codeproger, header layout and hashes from @abarsegov. No raw files included.
