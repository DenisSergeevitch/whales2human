# T02 · Can sound travel time identify a reply?

**Decision.** Retire a +2.5 percentage point warning on the expanded risk
set. The original test was too sparse. A separate time-of-flight check
excludes a complete chain of acoustic replies to the specified onsets
in 187 of 298 located sequences under explicit assumptions.
It cannot establish communication in the remainder.

[Shared rhythm](../current/shared-rhythm.md) ·
[Original plan](../../experiments/sound-travel-plan.md) ·
[Later checks](../../experiments/sound-travel-checks.md) ·
[Replay](../../experiments/README.md#sound-travel)

## Recordings and question

Can estimated arrival of A's first regular search click help predict a
**new search train** on B's tag? [#385](https://github.com/DenisSergeevitch/whales2human/pull/385)
predicted endings after feeding buzzes. Here both marks are regular
echolocation trains. This does not test social codas, a message or intent.

We reuse the 3S teams' separate wearers, acoustic annotations and estimated
tracks from [Isojunno et al., S299R](../../SOURCES.md#s299r-regular-search-trains).
Movement and visual/GPS fixes support the locations independently of
the proposed response delay. Offline smoothing may use future fixes.
We have no direct arrival measurement at the ear. Horizontal steps passed
the generous [#385 screen](https://github.com/9yocat-rgb/whales2human/blob/865dd196a9e7988838f724badaa30f42023c1da3/experiments/buzz-arrival/README.md#positions-and-clocks).
That cannot validate absolute positions. See also the
[separation audit](https://github.com/DenisSergeevitch/whales2human/pull/401).

July 1–2 and 5–6, 2017 are two reused overnight deployments off Norway
(182 and 186). Use [S101T](../../SOURCES.md#s101t-paired-tag-times)
and elapsed origins from [S101C](../../SOURCES.md#s101c-clock-comparison)
via [S148M](../../SOURCES.md#s148m-norwegian-minute-records). All starts
match their printed GMT second. That does not calibrate clock drift.
Of 2,930 marks on four tags discard 43 empty and 11 repeated intervals.
Of 2,182 regular (RC) and 694 feeding (BUZZ) trains, keep 1,724 RC and
573 BUZZ starts in joint coverage after 30 s edge trims. No within-tag
overlap or tied RC starts between tags. Use the team's assignments to
wearers irrespective of the vessel's focal flag. No new waveform, echo
separation or source verification. Missing marks cannot establish silence.

## Two-way constraint

Order all RC starts, including both directions. Take consecutive A₁–B–A₂
triples with each gap positive and at most 90 s. Get two 3D chords between
estimated locations at the three actual starts. This retrospective audit
uses endpoints unavailable to the forecast. Let lengths be u,v metres
and gaps f,g seconds. For B to respond to A₁ and A₂ to respond to B,
even instantaneous reactions at maximum speed c with error e at *each*
position require

    f + g >= (max(0, u − 2e) + max(0, v − 2e)) / c.

A constant clock offset adds to f and subtracts from g. It cancels in the
sum. This applies to a fixed triple. A change of alignment could select
different neighbours. For bounded offsets intersect [-2,2] with
[max(0,u−2e)/c − f, g − max(0,v−2e)/c]. An empty interval excludes the
joint story even if the total fits. The animals may move between marks.
The test assumes the speed ceiling and position limits hold and the times
accurately represent the proposed emissions apart from a constant offset.

| Selection and exclusions | 182 | 186 |
| --- | ---: | ---: |
| RC starts | 596 | 1,128 |
| Nonalternating triples / gap failures | 462 / 40 | 861 / 5 |
| Eligible / incomplete positions | 92 / 5 | 260 / 49 |
| Located | 87 | 211 |
| Either leg too short, 1,500 m/s, no corrections | 45 | 207 |
| Cannot fit any offset within ±2 s, 1,600 m/s and e = 1 km | 39 | 200 |
| **Total too short at 1,600 m/s and e = 1 km** | **21** | **166** |
| Total too short at e = 3 km / 5 km | 20 / 18 | 154 / 132 |
| Give each total a further 2 s at e = 1 km | 20 | 163 |
| Greedy disjoint totals, e = 1 km | 14/56 | 94/121 |
| All three pass the detection screen, e = 1 km | 16/70 | 140/179 |

The speeds and error budgets are illustrative assumptions, not measured
confidence limits. Among the total failures the median shortfalls were
17.42 s and 21.48 s. Removing either deployment leaves 21/87 or 166/211.
The second contributes 166/187 exclusions. Even disjoint triples share
dives and wearers. Under ±2 s and 1 km, 48 and 11 individually fit. At
most 46 and 9 fit one common correction per deployment. For incomplete
positions, using the lower chord bound for radii ≥6,368 km adds 2/5 and
43/49 exclusions conditional on depths between 0 and 3 km.

**Examples.** For S299R keys 67132 → 61072 → 67142 the two onsets of
the same wearer are 13.3 s apart. Even with 2 km removed per leg, the sum
requires 77.53 s. Keys 46632 → 41542 → 46642 pass both nominal legs.
They establish only physical compatibility.

**Challenge after seeing the counts.** Move tag b's timeline by ±20
to ±120 s in 1 s steps, carrying positions, and rebuild neighbours.
With an extra 120 s edge trim the real sum passes are 66/87 and 45/210
(75.9% and 21.4%). Shift medians are 78.3% and 21.2%, with 172/202 and
99/202 as high. Bounded passes are 48/87 and 11/210, with 126/202 and
134/202 shifts as high. Ordinary pacing and geometry readily yield
apparent feasibility. These are dependent controls with artificial tracks.

## Prediction on the same five-second windows

At each UTC grid boundary t, predict any **marked** new B RC onset in
(t,t+5]. Use only onsets through t, assuming current state known.
At each A RC start s take A's position then and B's latest mark at or
before s (age ≤120 s). B may have moved. Of 596 and 1,128 A starts,
283 and 455 lacked such history and 14 and 70 lacked geometry.
The remaining 299 and 603 distances ranged from 5.3 to 63.5 and 40.3
to 68.1 km. Raise the contextual probability by .025, capped at one,
at the first grid time on or after modeled arrival. Multiple triggers
count once. This forecasts five seconds, 0–10 s after estimated arrival.

Fit own-history and contextual logistic regressions on the other
deployment, keeping both directions together. Context adds A history,
depth and scheduled approach/sonar flags. B's own pacing, search stage,
prey or vessel activity could explain adjacency. The outcome never
enters the path calculation. Compare Brier loss, the mean squared error
of predicted probabilities. Smaller is better.

**Original screen.** Of 18,252 and 18,108 grid points remove 8,638 and
9,436 outside B regular clicking, 199 and 385 with RC age below two
seconds, and 4,855 and 3,211 with no recent A mark. Only 2/4,560 and
16/5,076 outcomes remained. Warnings hit 0/243 and 3/428, below five
on each deployment. Loss rose from .00043932 to .00047544 and .00315104
to .00318039. Inconclusive. The screen often excluded the pause before a
restart. Median gaps between consecutive RC trains without an intervening
buzz were 10.90 and 8.05 s, longer than our horizon.

**Expanded screen after that loss.** Require a mark of either kind from
each tag in the past 120 s. Include intervening gaps. Exclude 8,825 and
6,758 without recent B, then 4,679 and 4,464 without recent A. Add B
state and gap features to both baselines. There were 221/4,748 and
616/6,886 new starts. All clocks share these windows.

| Forecast | 182 Brier | 186 Brier |
| --- | ---: | ---: |
| B history | .02845537 | .05207402 |
| Both histories and context | .02788844 | .04999619 |
| Same plus .025 at modeled arrival | .02790865 | .05007651 |
| Emission only, zero delay | .02788670 | .05013107 |
| Fixed 30 / 38 s | .02787128 | .05010615 |
| Sham 750 m/s | .02788367 | .05012773 |
| Sham 3,000 m/s | .02791643 | .05009152 |

On 271 and 568 flagged windows the context expected 8.53 and 52.96
starts. There were 10 and 49. The update made 261 and 519 misses more
costly. At 105595 and 108525 UTC seconds since the respective first
midnight on b, the forecasts rose from .401 and .803 without a new
marked start. On the second deployment the physical clock beat both
shams, the fixed clock and emission. It still lost to context alone.

Omitting any UTC hour left physical gains negative (−31.71 to −1.68
and −105.11 to −50.33 millionths). Both directions lost on each deployment.
The signs held at 1,400/1,600 m/s, ±2 s shifts, excluding current approach
and sonar periods, zero edge trim, and on the retrospective A detection
screen (≥5 clicks, ≤5 Hz). Of 999 within-recipient, within-hour rotations,
612 and 189 did at least as well. Simulations on the observed grid with
independent binary outcomes and an imposed .025 rise beat context and all
four competing clocks in 406/500 and 404/500 draws. With a .10 rise both
were 500/500. This checks sensitivity under an ideal model only.

## Scope

This is an exploratory reuse of two deployments. The broader rule failed.
A smaller or differently timed response remains possible. Failure of a
complete two-turn path allows one-way reactions or a response to an earlier
sound. For a direct test use new pairs exchanging social codas at changing
separations, simultaneous receiver audio and calibrated clocks. Verify the
arriving click on the other tag before testing whether time from that
arrival predicts a departure from the receiver's prior rhythm.
