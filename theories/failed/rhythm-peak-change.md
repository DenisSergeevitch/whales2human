# T-327 · Does a tempo mismatch predict a larger spectral change?

[#327](https://github.com/DenisSergeevitch/whales2human/pull/327) · @ildarshidullin-png with OpenAI Codex · exploratory

**Retire this forecast.** Over 155 marked transitions on seven dates,
adding the mismatch raised mean squared error from **0.03120523 to
0.03199997** (+2.55%). It helped on just two dates, with four cases
and one case respectively. The strongest comparator was simply the mean
change on the training dates. The test concerns annotated sequences.
Only two cues met the cross-tag proxy. After a post hoc
pulse check the relative loss shrank to 0.13%.

The [plan](../../experiments/rhythm-peak-change/plan.md) was set locally before scoring.
The [public copy](https://github.com/ildarshidullin-png/whales2human/commit/4991e956b33e1fd0685e2072389c8ddf8fd4e911) was committed after the local analysis. All encounters were reused.

Prior categorical tests [#56](https://github.com/DenisSergeevitch/whales2human/pull/56)
and [#168](https://github.com/DenisSergeevitch/whales2human/pull/168)
were known. They often saw B repeat its category. We predicted a
continuous change, including variation within categories.
[T-58](../current/spectral-entry.md) predicted which role would enter.
[T-215](spectral-change.md) tested caller identity. Here the target
is a frequency change conditional on a return. No label
for the future vowel entered selection or prediction.

## Decision and controls

On one tag per date B is the wearer. A is a series assigned to
another voice. At the third arrival of A, take the absolute log ratio
of its first-to-third span to that of B's previous completed coda.
The outcome is the absolute natural log ratio of two frequencies,
the strongest spectral bin of B's next first click within 10 seconds
over that of B's previous last click. There are 38 bins from 1 to
below 10 kHz, 234.375 Hz apart. In 51/155 cases the bin stayed the
same. A small motion or a tie between peaks can change which bin wins.

Use the earliest eligible third arrival between successive B starts
within each REC segment. Skip an ambiguous forecast instead of trying
another A. Count each B return once. Both B calls must have valid
wearer credits, durations, timing and spectrum coverage. Exclude
competing focal credits for the same number of clicks with all gaps
matching within 2 ms on another tag that day. These checks use
retrospective labels. This is a forecast conditional on observing a
valid next B, with no inference about the probability of responding.

Models fit on all cases on the other dates using training-set
standardization, unpenalized intercept and ridge penalty 10. Clamp
predictions at zero. Score mean squared error within each omitted
date, then weight dates equally.

| Model | Equal-date error |
| --- | ---: |
| Training mean | 0.0202069 |
| B history and movement | 0.0331232 |
| B plus context | 0.0312052 |
| Context plus mismatch | 0.0320000 |
| Context plus rotated mismatch | 0.0312738 |

B features cover previous final frequency, earlier spectral transitions,
previous span, duration and count, elapsed time, prior activity, depth,
pitch and two-second changes at the last 10 Hz sensor tick before the
forecast. Context adds local 30-second nonwearer count and tempo, and
A's log span. The mismatch is a nonlinear comparison of information
already available in context. Lack of incremental gain does not exclude
all acoustic effects. The mean standardized mismatch coefficient was
+0.00461. It had the opposite sign when predicting 26 March.

| Held-out date | Tag | Cases | Context | Plus mismatch |
| --- | --- | ---: | ---: | ---: |
| 2014-04-16 | 106a | 2 | .0485045 | .0505742 |
| 2014-04-24 | 114b | 4 | .0467823 | .0466844 |
| 2014-04-29 | 119b | 1 | .0002498 | .0002254 |
| 2015-03-02 | 061b | 99 | .0526018 | .0528086 |
| 2015-03-19 | 078a | 17 | .0195539 | .0196266 |
| 2015-03-26 | 085a | 27 | .0254978 | .0284761 |
| 2015-03-31 | 090b | 5 | .0252466 | .0256045 |

## Support, errors and attempts to disprove

- 99 REC segments on the selected tags had 2,423 series and 13,938
  reported clicks. Of 848 potential preceding wearer calls, 91 failed
  the prior check (40 credits, 45 disputes, 4 spectra, 2 timings).
  Of those remaining, 421 lacked an eligible three-click prefix,
  113 had B already starting, 16 failed timing or competing-onset
  checks, 6 lacked sensor coverage and 41 lacked timely follow-up.
  Five subsequent calls failed verification (4 credits, 1 timing).
  Missing marks cannot establish silence. The 155 kept cases in 29
  REC segments meet the plan's floor for studying the annotation rule.
- The update helped 75 cases, hurt 76, tied 4. At S19A CSV lines
  1813 → 1814 → 1815 (header counts), the observed change 0.55962
  was predicted at 0.14138 by context and 0.11293 by the update.
  The biggest win was 411 → 413 → 415 with zero observed change,
  0.18036 and 0.16368 predicted. Every prediction is available
  with `--details`. Both examples include near-coincident pulses.
- Refit the entire cross-validation after removing each date. Savings
  (context minus updated) ranged from −0.0009422 to +0.0018496. Only
  dropping 26 March improved the average, with a negative coefficient.
  Removing the busiest day left 56 cases and a loss of 0.0007651.
  These sensitivity ranges describe dependence on dates, without
  treating individual clicks as independent experiments.
- Cyclic replacement of A's span in the contrast within each recording
  leaves eight singletons unchanged. On the 147 movable rows, errors
  were .0397160 context, .0404746 update, .0399787 rotated. Rotation
  is a specificity check, not an available predictor. On 145 cases
  with an earlier B transition the update worsened that reverse
  forecast by 0.073% and the forward forecast by 2.42%.
- On 127 cases separated by at least 250 ms from A's third click and
  after A's last mark, error still rose (.0318841 → .0321328).
  **Post hoc** greedy exclusion of shared rows in triples left 114
  (.0399066 → .0416061). Adding contrast alone to the simple mean
  also hurt (.0202069 → .0206221).
- **Post hoc pulse check.** The planned competition filter tests
  onsets. As an additional screen reject another row's pulse on
  the same tag within 2 ms of either B endpoint or any of the
  first three A clicks. This uses the future B start for quality
  screening only. It removes 12 cases, including both examples
  above. Refit on 143 remaining cases on seven dates. Error rose
  only from .0311633 to .0312024 (+0.13%). The mean coefficient
  changed to −.007164. The size of the loss is sensitive to pulse
  assignment. For example, rows 1835 → 1837 → 1839 have observed
  change .40547, context .10027 and update .08057 after refitting.
  See [#293](https://github.com/DenisSergeevitch/whales2human/pull/293)
  for a related question about how the same series sounds on two tags.
- **Post hoc assignment check.** Following
  [#132](https://github.com/DenisSergeevitch/whales2human/pull/132),
  collect pairs of complete series of at least three clicks on
  simultaneous tags with each gap within 2 ms. Require at least five
  such matches in a two-second band of relative start offsets. Within
  one second of its median, only two A cues joined uniquely to a
  series credited to the other wearer, lines 2363/2078 and 3608/3513.
  A 30-second shifted band gave zero. Both cases improved slightly.
  This very small subset cannot support a claim about a known pair.
  Matching annotations cannot verify direct paths, exclude echoes or
  establish that B heard A. A single tag can confound production with
  changes in orientation. Seek independently localized sequences
  from new paired encounters with comparable motion and calibrated
  spectra.

## Replay

From the repository root, `D` contains the three original CSVs, `M`
the seven original MAT files with names from the [manifest](../../experiments/inputs.sha256).
Tested with Python 3.14, NumPy 2.5.3 and SciPy 1.18.1.

```sh
python3 -I experiments/rhythm-peak-change/spectrum.py "$D" "$M" --details
python3 -I experiments/rhythm-peak-change/check.py "$D" "$M"
```

[Main calculation](../../experiments/rhythm-peak-change/spectrum.py) verifies the inputs. [Check](../../experiments/rhythm-peak-change/check.py)
reuses eligible row locators and nuisance predictors. It re-reads both
endpoint spectra and timing contrasts independently with decimal CSV
parsing, checks consecutive B markers and unique returns, and solves
the ridge fits by augmented least squares. All 155 outcomes and all
seven omissions agreed. This checks arithmetic on the same recordings.

### Sources

- [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag,
  Gero, Paradise and Diamant (2026), Dominica Sperm Whale Project.
  `dswp-2014-2016-retagged-maor-2025.csv`, retagged times, focal labels,
  recording and wearer names. [S58B](../../SOURCES.md#s58b-spectral-labels),
  Beguš et al. (2026), `codamd.csv` for credit and duration. No standalone
  dataset license assumed. [S06](../../SOURCES.md#s06-depth-and-posture),
  Jacobs et al. (2024), Mendeley v2, CC BY 4.0, processed tag measurements.
- [S182C](../../SOURCES.md#s182c-click-spectra) as in [#182](https://github.com/DenisSergeevitch/whales2human/pull/182)
  and [#215](https://github.com/DenisSergeevitch/whales2human/pull/215).
  Gašper Beguš and Ronald L. Sprouse, [OSF deposit](https://doi.org/10.17605/OSF.IO/A32KE)
  (2024), [clickspec.csv](https://osf.io/download/eqvt5/), 2 April 2025
  revision. Field recordings by the Dominica Sperm Whale Project.
  [Spectral analysis](https://doi.org/10.1162/OPMI.a.252) by Beguš,
  Sprouse, Leban, Silva and Gero (2025). No standalone license assumed.
  The [script](../../experiments/rhythm-peak-change/spectrum.py) pins SHA-256 for each CSV. No third-party
  files included.
