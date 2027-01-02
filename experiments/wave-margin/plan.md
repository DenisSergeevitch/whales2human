# How far can a moving mirror bend a Gulf echo line?

28 December 2026 · @ormeilu with Codex · exploratory measurement audit

Closest are [T-2886](../../theories/failed/after-a-call.md) as [corrected in #3248](../gulf-mended/README.md) and [T-2891](../../discoveries/echo-and-waves.md) on the **same Gulf encounters**. A change of slope larger than the maximum from moving a reflecting plane through a specified vertical span would separate it from that mechanism, even allowing the worst phase at each endpoint. [#4255](https://github.com/DenisSergeevitch/whales2human/pull/4255) tested echo tails and range on different Atlantic arrays, with help choosing the echo in the main range test. Neither tail duration nor agreement with another echo-based range is independent depth.

No fresh split or translation check. Read the published results including the 301 corrected lines, the 190 older bouts in the [clock audit](../../theories/failed/gulf-gap-clock.md), [#4010](https://github.com/DenisSergeevitch/whales2human/pull/4010), the [movement guide](../../theories/current/listener-summary.md), the tag scale and direction pages, code and inventory including sample rows. No new scores yet. All dates spent. No inference from absence and no power to test identified listeners. Two separate checks, no pooling.

## Inputs and grouping

From main bb389526f1472ee168a20a29a484db9115d46713 under experiments, SHA-256:

```
178254c1d61d69d4d41c1f68177d9b000e1cf3f498e18c7939243d5e4e45c155  gulf-mended/after-a-call/listeners.csv
68866c6853e9b85477cc7efdb8eccceb203e593d2c7e9deb4146ab2e86badd10  after-a-call/looks.csv
7a120e5086423d723f0661387d528d13c02b79aa8f7a3d5dd9cb6a23c2c1b434  gulf-mended/gulf-fast-start/around.csv
2d9d12eaeb4e8c579fa24b2f25bb56cee0861df2160a035df477fc67d96386dc  gulf-mended/echo-and-waves/waves.csv
9b49e0877191507f38606297577ee0369475b290f67e258b85ee73481fd1bd87  gulf-mended/echo-and-waves/pieces.csv
476ec9cea19586cefd46587cc4afce34c50ebe57f537c23ba1861b29407aa7d7  echo-and-waves/weather.csv
```

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM, Cornell and WHOI via NOAA NCEI, derived tables by @Tenischev only. [SERA5G](../../SOURCES.md#sera5g-hourly-wind-and-waves-of-era5), modified Copernicus Climate Change Service information 2026, Hersbach et al., CC BY 4.0. Use all training=0 encounters in that file (2018–20), no fit. Group across deployments by UTC day of moment and bind all days touched by one encounter together transitively, even for discarded lines. Exclude dep04_s9 from 2020-04-02 (#2700), also omit dep02_s7 from weather scores (disputed longitude). No uncertain joins. No new audio or release of individual rows.

## Gulf test

Use the [published rows](../after-a-call/plan.md) as supplied, not a reconstruction of raw clicks. A is the first marked coda after at least 120 s without one or the first in the encounter. B is a candidate echo line supported for at least 36 five-second steps before the onset bin, ending in the last four. Anonymous, possibly A or another path. Compare the signed slope way across 23 intervals of 5 s starting in the onset bin with before over the preceding line's last 29 intervals ([after](../after-a-call/follow.py)). The recorder clock (197368 Hz, no offset or drift correction) cannot certify receipt, the first bin can precede onset by up to 5 s and coverage and caller screens use later sound. This is retrospective. No prediction issued.

Take what=bout, quiet (grid at least 900 s from marked calls) or "120 s before" (lead control). Drop calls with eye=not in looks, missing delay, nonempty own_ms (caller echo within 6 ms in first minute), or missing slopes. Count each failure separately. Join encounter and deployment to around, its exact call key and deployment to waves and that key to weather. No nearest substitution. H = height in metres, three-hour significant wave height around that encounter's reference call, a scale, **not** a bound on local waves. For each waves row use all its pieces (encounter = zero-based waves row) to compute W = max(begin) minus min(begin), ms, the spread of fitted echo front offsets relative to the line. This second stress includes differences between lines, fitting noise and truncation at the template grid (−8 to +3 ms). It is neither wave amplitude nor a calibrated error limit.

For a fixed source and recorder at mean depths z and d and horizontal separation r, a horizontal reflecting plane at elevation h gives reflected length sqrt(r²+(z+d+2h)²). Its change is at most twice the elevation change, equality at r=0. Allow h independently in [−H/2,H/2] at all four endpoints with unchanged underlying slope. More generally the same error bound holds relative to the moving geometry's flat-water delay. Direct arrival unchanged. At c=1500 m/s the largest spurious absolute change in slope is

    B = (2000 H / c) (1/115 + 1/145) ms/s.

Subtract .0001 ms/s from |way − before| (floor zero) for two rounded slopes. Count as outside if strictly greater than B. Report the minimum required vertical span by dividing this rounded-down change by B per metre. Expect **a majority outside** on average across UTC groups, averaging lines inside moment, moments inside group. Require >.5 even deleting any one group, reverse if all <.5, else undecided (also if fewer than two groups). Show line counts, group values, misses and a nearest boundary case. Repeat with 2H, and with an additional W ms of endpoint spread added to 2000 H/c. Constant elevation at fixed geometry gives zero. Check the original .4 ms/s planted alternative against each budget. No inference about path switching or changing range.

Within each encounter with all three classes, compare outside shares for bouts, leads and quiet, averaging moments then encounters then groups equally. Report lower/higher seas by the median H of distinct eligible bout encounters (ties lower). These diagnostics have no vote. Same weather is assigned to all moments there. A larger call share is not proof of movement. Independently recount the main counts with exact decimal or integer arithmetic, and verify the bound by evaluating all four-endpoint corners.

## Pressure check

[T-2753](../../theories/current/azores-depth-scale.md) and [T-2800](../../theories/current/echo-direction.md) share the single July 2017 sw17_196a deployment. [S-AZORES-ECHO](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure), Tønnesen, Oliveira, Johnson and Madsen, Zenodo 3981161 v1, CC0. Verify both files with [these hashes](../echo-clock.sha256). No simultaneous Gulf weather or verified pressure-blind labels. Use each finite positive-delay surface mark in native three-column 2D arrays after squeezing, first two columns t and delay u in seconds. As in T-2753, interpolate finite depth_data linearly at t and t+u using dive_start + sample/25 from zero with no extrapolation, average, require >20 m. No clock shift. Scale echo depth 750u by dividing by the median ratio 750u/depth from all other dives. Report unscaled and scaled median absolute errors.

Within each dive take each retained mark as start. Pair to the closest mark to t+115 s within ±2.5 s, ties earlier then first source order. No pair means abstain. Compare scaled depth change against pressure change and persistence (zero change). For artificial spans of 1 and 2 m add the worst vertical mirror error (span divided by scale) to the absolute discrepancy. Count pairs where this still beats persistence strictly. These are imposed surface conditions, not measurements in the Azores. Show by dive and pooled with largest dive omitted. Check pair count and errors independently. Sensitivity to shared scale and unknown timing precludes transfer to distant receivers.

Run python3 -I experiments/wave-margin/score.py INPUT_DIR and check.py with the same argument (NumPy and SciPy). Report every exclusion and failed check. No parameter tuning.
