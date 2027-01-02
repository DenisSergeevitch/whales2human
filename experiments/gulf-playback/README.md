# T-3922 · Can a duration identify the Gulf playback?

[Plan](plan.md) · [Scorer](score.py) · [Output](results.txt) · [Synthetic checks](test_score.py)

## One reported trial

The principal sources are the SWSS field teams' [Year 1 report](../../SOURCES.md#s174g-gulf-trio),
edited by Ann E. Jochens and Douglas C. Biggs (2003), and two accounts
by Patrick Miller, Peter Tyack and Mark Johnson of Woods Hole
Oceanographic Institution. The accounts describe the same SWSS 2002
trial. There is no basis here to count two trials.

- [Year 1 §3.2, p.29](https://espis.boem.gov/final%20reports/3041.pdf#page=40)
  distinguishes foreign codas played from two unsuccessful attempts
  at familiar codas, for which the whales could not be located
  confidently enough. Do not count those attempts as matched controls.
  [Page 34](https://espis.boem.gov/final%20reports/3041.pdf#page=45)
  describes recorded codas transmitted from the tagging boat.
  The term playback also occurs for seismic exposures.
- [Table 3.2.2, p.33](https://espis.boem.gov/final%20reports/3041.pdf#page=44)
  lists 19 deployments, 14 recording at least one complete deep dive.
  [Page 38](https://espis.boem.gov/final%20reports/3041.pdf#page=49)
  reports 65 dives. Keep the day codes. For day 240 the printed
  29 August conflicts with 28 August in the [catalogue and Ward](../../SOURCES.md#follow-up-on-the-seven-woods-hole-dates).
- [Pages 31](https://espis.boem.gov/final%20reports/3041.pdf#page=42)
  and [39](https://espis.boem.gov/final%20reports/3041.pdf#page=50)
  distinguish the September seismic trials on 253a and 254a/b/c.
  The 6 September tag 249a came off during preparation for a seismic
  test. Those facts do not supply times of coda playback.
- [§4.3.2, pp.69–70](https://espis.boem.gov/final%20reports/3041.pdf#page=79)
  describes a planned approximately two-hour baseline, then alternative
  conditions of no sound, coda or seismic sound. This does not verify a
  particular baseline duration or a paired control in the coda trial.
- [§5.4, pp.104–105](https://espis.boem.gov/final%20reports/3041.pdf#page=113)
  and [Miller, Tyack and Johnson, pp.213–214](https://espis.boem.gov/final%20reports/3053.pdf#page=220)
  report an unfamiliar Mediterranean coda recorded at the tag during
  ascent after a dive described as 40 minutes. The authors report
  subsequent coda production by the tagged whale and nearby whales
  at surfacing. Neither passage gives a deployment identifier, exact
  clock time, measured latency, or a matched ordinary surfacing.
  The meeting was in January 2003. The proceedings edited by Melanie
  McKay and Judith Nides were published in March 2004, OCS Study
  MMS 2003-073. Year 1 is OCS Study MMS 2003-069.
- [§4.3.4, pp.71–72](https://espis.boem.gov/final%20reports/3041.pdf#page=81)
  describes archives of tag audio and sensors and separate vessel
  logging. It does not show that a specific tagging-boat coda playback
  is marked in a public vessel log. [Pages 84–85](https://espis.boem.gov/final%20reports/3041.pdf#page=94)
  distinguish data-sharing and submission plans. The
  [NOAA D-tag cruise directory](https://www.ncei.noaa.gov/data/oceans/archive/arc0062/0045995/1.1/data/0-data/NOAA_PROJECT_0440/02_DTAG02/)
  of [S2744W](../../SOURCES.md#s2744w-swss-notes-made-from-the-ship)
  lists habitat data. Ship locations alone cannot establish an acoustic
  exposure. No researchers were contacted.

## Calculation

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
Tiago A. Marques and the original tagging teams. Obtain clall.txt from
Related Files in the [supplement at f35af43](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd).
Keep the source outside the checkout. No separate license for those
rows or permission to redistribute the reports is assumed. Use
standard-library Python 3 (tested with 3.12.16), from the checkout root.

```sh
python3 -I experiments/gulf-playback/test_score.py
python3 -I experiments/gulf-playback/score.py /path/to/clall.txt
```

The program checks the click file digest in S429C. To verify the printed
sources, compare the downloaded PDF SHA-256 values against these.

| File | SHA-256 |
| --- | --- |
| [3041.pdf](https://espis.boem.gov/final%20reports/3041.pdf) | `d63abe59950191c69c88b3d9500b35614ffcc755d3626155e0e7b362204ed8e3` |
| [3053.pdf](https://espis.boem.gov/final%20reports/3053.pdf) | `574f9e671173d3052a39c9584cfc8742b6d22cbbe2e1312d558589485dc8c85f` |

Sort finite time-depth pairs within tag and remove exact duplicates.
For each run deeper than h reaching more than 200 m, require the
absolute depth difference between every two consecutive marks to be
at most v times the elapsed time. If (t,z) is the first deep mark and
(u,y) the preceding shallow one, crossing time s satisfies

    v u + (h − y) ≤ v s ≤ v t − (z − h).

For the last deep mark (t,z) and following shallow one (u,y), end e
satisfies

    v t + (z − h) ≤ v e ≤ v u − (h − y).

Without a shallow neighbour the outer limit on that side is infinite.
Every allowed pair of crossings admits straight-line segments at the
edges and interpolation inside the run. The shortest possible duration
is earliest end minus latest start. The longest uses the opposite
limits. Compare the closed interval with each target in units scaled
by v, using decimal arithmetic on the supplied values. Missing
observations inside a run can hide surfacings. We neither interpolate
an event label nor assign a playback to any run.

The output counts runs, tags and date codes, then gives their ranges
when omitting one represented date code at a time. The four modes
are unrestricted outer edges, both shallow neighbours present, both
crossings inside the observed finite-pair span, and the latter check
including timestamps with missing depth when defining that span.
The last is a sensitivity to the single NA depth. None of the
restricted modes supplies a match, across any settings.

## What fails

The 280,254 selected rows contain one missing depth and 124 duplicates.
The 280,129 remaining observations yield only 14 runs at 10 m, compared
with 65 reported dives. No run is bracketed on both sides. With the
3 m/s cap three runs fail the interior speed check. Two date codes
admit a 40-minute construction only by extending outside the observed
span. The same two fit 39.5–40.5 minutes. Three fit 35–45 minutes.
These counts survive changing one threshold at a time, despite a
different number of speed failures. They do not narrow the possible
trial dates.

**Post hoc check against cruise chronology.** The wider interval admits
248a. Yet [p.39](https://espis.boem.gov/final%20reports/3041.pdf#page=50)
explicitly reports that this 5 September deployment ended before
experiments could be conducted. That passage concerns seismic operations. It does not specifically exclude coda playback. It illustrates why
compatibility on the click clock cannot assign a trial. The exposure
could instead be linked by a time-stamped playback record and aligned
on-tag audio. Attribution and a comparison against ordinary surfacing
would still be necessary to test a response.

## Independent check

From the repository root, set D to the private folder containing the
same click list, then run

```sh
python3 -IB experiments/gulf-playback/independent.py "$D/clall.txt"
```

The [second implementation](independent.py) tests the threshold and
duration inequalities jointly by looking for negative cycles of
difference constraints. It also runs synthetic checks. Its [output](independent.txt)
agrees on all five settings and all three duration ranges for open,
bracketed and observed finite-pair span checks. Tag codes in the
output label mathematical fits, without any assignment of exposure.
Both programs use the same archived measurements.
