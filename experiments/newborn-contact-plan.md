# Can the opening of a call predict how many whales will touch a newborn?

@vezmenov · 20 December 2026 · exploratory

[W02](../discoveries/dive.md) inspired the five-click split. The
setting and outcome differ. [#64](https://github.com/DenisSergeevitch/whales2human/pull/64)
proposes tracking individual turns after bout starts. The key
bottlenecks there are inaccessible tracks and the acoustic clock.
Here use a published time series of group behavior and score a range
of clocks. [#118](https://github.com/DenisSergeevitch/whales2human/pull/118)
studied delivery specificity. [#226](https://github.com/DenisSergeevitch/whales2human/pull/226)
checked the same acoustic file and a timing-only label control.

## Observations

One birth on 8 July 2023. No training or claim of replication.
Use the [S05 CSV](../SOURCES.md#s05-birth-encounter) and Maalouf,
DelPreto and colleagues' [accepted paper](https://nul.repository.guildhe.ac.uk/id/eprint/2887/),
SHA-256 8362ef3aa5ee34d59798df95f318f57b873a36b1113f38ebe309c3f3eccd8df0.
Read Figure S8D on PDF page 30. The foreground markers give a
two-second smoothed count of other whales touching the newborn
by a mask distance rule. Gray is unavailable. Use the minute
ticks in each of the three panels, validate against vector lines
and check representative points independently. Include only the
foreground graphics. An older plot under the white background
uses a different scale. No tracks or guestbook responses needed.

I read the two studies and peer proposals, inspected the acoustic
rows and minute counts, chart shapes, marker geometry, example
values and time labels. No linked contact score seen. This checks
an aggregate under clock assumptions. One hydrophone cannot
localize the caller or rule out echoes. The projection of a whale
near the newborn can change through its own or the newborn's
motion. Even a gain could be due to the caller, visibility or
the phase of the birth. Actual perception is unknown.

## Clocks and test

Use seconds from completion. Anchor recordings 277–283 and 285
at −3070, −1758, −320, 485, 818, 1185, 1618 and 2332 s per the
outside readings reported in #118. Include 292 at 9800 s from
the first bar near x=1569 of Aluma et al. Figure 6. Other files
are beyond the panels even allowing a minute of error. Require
each tested acoustic window to fit between the first and last
marked starts of a single file. Drop ambiguous coverage. Vary
each origin by every integer second from −60 through +60,
without picking a lag for a better contact score. Show the common
shift curve and worst independent shifts by file. Show also the
first-bar-center minus half a minute reading used in #118.

On a fixed five-second grid since birth completion, read the
nearest colored point within 1 s at t−14, t−4 and t+15. Reject
missing, nearer unknown, and cross-panel triples. Condition on
visibility at all three times. The label is the smoothed count
at t+15. The last past point leaves a guard for smoothing.
Only the forecast under an assumed true clock is prospective.
An extra test widens the acoustic lead by 60 s, keeping the
visual clock fixed so even a +60 s error leaves a five-second
margin under the nominal clock.

Take the last fifth click in (t−25, t−5] of a row with at least
five clicks and positive first four intervals. Break ties by
later CSV row. No such mark means no score. Compare four forecasts
by mean absolute error in contacts, pooling eligible grid times.

- **Last** keeps the t−4 contact count.
- **History** moves it one quarter of the way back toward t−14.
- **Fast** adds 0.25 contacts to History if the first five clicks
  took less than half a second, otherwise keeps History. The
  conjecture is that fast openings signal gathering support.
- **All** adds the same amount after every eligible opening.

Check rising and non-rising histories, >1 contact increases and
time panels separately. Rotate fast flags among eligible times
within each file by a common fraction (1 to 99 hundredths, floor
the index) as a timing control. These are correlated observations.
Require ≥30 forecasts, ≥10 fast, ≥2 contributing files with fast
cases and a ≥0.02 contact MAE reduction over all three rivals on
the nominal clock. Require a gain over History in every fast file,
at most four rotations tying or beating Fast and positive gain
over History for all plausible clock combinations with support.
Missing support or unverifiable coordinates is inconclusive.
A supported loss defeats the rule. Even success would warrant a
new synchronized encounter and blind source assignment before
a claim about a different whale.
