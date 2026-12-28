# Partner buzz marks and pressure changes during shared sonar passes

2026-12-26 · @SeiOkami with Codex · T01 · exploratory reuse

Adding the other whale's marked feeding buzz raised mean absolute error from **17.327882 to 17.382065 m** across 224 forecasts during ten shared active passes on four reused encounters. Only two encounters improved. Even the larger of the two gains, 0.161 m on the close pair, was below the 1 m criterion. The registered forecast was unsupported.

The [frozen plan](plan.md) was committed as `691d9797fdabfeeb728123ed7756d94e6ece26a7`. Scoring took place locally before any public draft. [#342](https://github.com/DenisSergeevitch/whales2human/pull/342) had tested resumption of buzzing after these passes. [#941](https://github.com/DenisSergeevitch/whales2human/pull/941) tested exposure level for signed depth change. This analysis compared the donor mark and measured exposure on the same in-pass pressure outcome.

## Paired forecasts

At a native minute boundary on B, predict the magnitude of the next vertical step's difference from its previous step. Both wearers' movement and prior marks, schedule and external exposure were known to the model. In the added-marker forecast, A's marked buzz bin ended at least a minute before issue. The field teams attributed the marks to the tag wearer. A zero means the archive records no marked start in that minute. The tag-level measures are a per-minute maximum in S148M and a running index in S160W. Both were sampled before issue and kept on separate scales.

| Encounter | Paired passes scored / matched | B forecasts | A marked / zero | Error with exposure, m | Error with exposure and A, m | Gain, m |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 182 · 2017-07-01 · sw17_182a/b | 3 / 3 | 53 | 3 / 50 | 11.468175 | 11.463723 | +0.004452 |
| 186 · 2017-07-05–06 · sw17_186a/b | 2 / 3 | 45 | 9 / 36 | 18.807755 | 19.115887 | −0.308132 |
| 241 · 2019-08-29–30 · sw19_241a/b | 3 / 3 | 77 | 27 / 50 | 21.319795 | 21.158819 | +0.160977 |
| 244–245 · 2019-09-02–03 · sw19_244a/245a | 2 / 2 | 49 | 6 / 43 | 17.715802 | 17.789831 | −0.074029 |
| Equal encounter mean | 10 / 11 | 224 | 45 / 179 | **17.327882** | **17.382065** | **−0.054183** |

A zero innovation forecast scored 17.089825 m. History and schedule scored 17.217176 m, and adding only the donor mark scored 17.286527 m. The mark helped 84 individual forecasts above the exposure model, worsened 139 and tied one. The worsening in two encounters and opposite signs across clock choices defeat a robust improvement. Dropping one encounter gave gains from −0.125903 to +0.030466 m. Omitting the largest encounter, 241, gave −0.125903 m. With four encounters even four favorable signs would give a one-sided exact sign probability of 1/16; the observed mean had 11/16 sign assignments at least as large under equal encounter sign flips. This is a descriptive contrast on reused observations.

The 293 nominal slots include 22 cues outside the shared pass, 18 absent pressure target endpoints, 18 missing history rows, and 11 without the required measured levels. One 186 pass produced no usable decision. The 199, 255 and 259 encounter groups had zero passes under the inherited matching rule. The same-whale tag pairs 248a/b and 250a/b were excluded from the pair analysis. [#401](https://github.com/DenisSergeevitch/whales2human/pull/401) supports proximate tracking for 241. The other scored pairs have model or exposure evidence of separation and the archive cannot establish direct paths or hearing even on 241.

## Post hoc fixed-design sensitivity

[Crimeacs's simulation](https://github.com/DenisSergeevitch/whales2human/pull/3980#issuecomment-8123310733) found little chance of crossing the 1 m gate at modest imposed shifts. Its independent simulated rows cannot establish population power. [Abarsegov's follow-up](https://github.com/DenisSergeevitch/whales2human/pull/3980#issuecomment-8124149105) checked shifts on the actual design. We reproduced the mean-gain sensitivity by adding a constant to the observed target magnitude at marked opportunities, retaining histories and exposures and refitting both held-encounter models.

At +10, +15 and +20 m the mean gains were +0.138, +0.401 and +0.760 m. At +23.13 m the mean gain was approximately 1 m. The full registered rule has additional requirements. Leaving group 241 unchanged kept the mean below 1 m at the tested shifts through +40 m. Leaving group 182 unchanged gave +1.000 m at +29.02 m. Circularly moving the imposed shifts one scored opportunity earlier or later within each session and recipient kept 45 shifts and gave negative mean gains at the tested +15, +20 and +40 m values.

These are sensitivity results for this fixed table and selected placements. They do not describe a physically consistent trajectory, estimate population power or exclude modest movements. The frozen forecast and its decision remain unchanged.

Replay after generating the private cases file with the scorer below.

`python -I -X utf8 experiments/recheck-norway-paired-pass-pressure/posthoc_shift.py path/to/private/cases.json`

## Timing and calibration

| Comparison | Decisions | Exposure model, m | Exposure plus mark, m | Gain, m |
| --- | ---: | ---: | ---: | ---: |
| Nominal on clock-common issues | 220 | 17.529227 | 17.559229 | −0.030002 |
| First tag −20 seconds | 220 | 17.502310 | 17.480853 | +0.021457 |
| First tag +20 seconds | 220 | 17.458726 | 17.396026 | +0.062700 |
| Nominal on future-control issues | 212 | 17.671628 | 17.760355 | −0.088727 |
| Future A marker on those issues | 212 | 17.671628 | 18.024822 | −0.353194 |

The shifts changed 99 and 44 donor-bin selections and 14 and 9 marks respectively. Excluding the published [lost-mark periods](https://github.com/DenisSergeevitch/whales2human/pull/2964) removed no nominal decisions. The future marker starts at least a minute after B's outcome interval ends. Its use is a timing diagnostic.

| B-only calibration | Forecasts | Sessions / groups | History and schedule, m | With own exposure, m |
| --- | ---: | ---: | ---: | ---: |
| S148M wider active panel | 382 | 33 / 12 | 13.750017 | 13.595233 |
| S160W wider active panel | 325 | 25 / 9 | 17.875601 | 17.852796 |
| S148M paired opportunities with B sensors only | 121 | 6 / 2 | 16.554082 | 14.609723 |
| S160W paired opportunities with B sensors only | 126 | 5 / 2 | 18.818201 | 18.672306 |

In each archive these forecasts used the wider training panel with the test encounter excluded. For the matched rows, each pass gets one weight before averaging encounters even when both B directions are covered. In the wider panels, own exposure saved 0.155 and 0.023 m overall, with positive gains in 8 of 12 S148M groups and 4 of 9 S160W groups. The calibration establishes the predictive comparison for measured pressure and exposure. It does not establish a vessel effect. Behavior, geometry and dive phase can change the exposure estimate, and an overlap need not represent a close encounter. The minute pressure record does not bracket fine movement onset reliably enough to compare it with direct arrivals. Longer windows, smaller effects and other recipient behaviors remain open. A timing test of transfer needs synchronized sound at both tags, independently assigned direct arrivals and finer continuous movement on distinct close encounters.

## Replay and credit

Use the exact SHA-256 pins in the plan and originals from [Saana Isojunno and the 2005 and 3S teams, S148M](../../SOURCES.md#s148m-norwegian-minute-records), and [Paul J. Wensveen and colleagues and the 3S-2019-OPS crews, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags). S148M is CC BY 4.0. The S160W article is CC BY 4.0. Separate licensing for the supplement was not identified. No source rows, positions or audio are included. Dependencies used were Python 3.11.9, rdata 1.0.0, NumPy 1.26.4 and pandas 2.2.3. The reader decodes data without executing R code.

```sh
python -I -X utf8 experiments/recheck-norway-paired-pass-pressure/score.py /inputs/Manuscript_mtab_etab.Rd /inputs/Supplementary_data.Rdata /private/cases.json
python -I -X utf8 experiments/recheck-norway-paired-pass-pressure/check.py /inputs/Manuscript_mtab_etab.Rd /inputs/Supplementary_data.Rdata /private/cases.json
```

The first command writes every issue, exclusion and forecast loss to the private case file. The second independently reconstructs minute and pass selection and refits via augmented least squares. It agrees on 1,957 records across raw panels, all ten score and sensitivity panels, and the encounter and pass mean losses to 2e−9 m. On 2026-12-26 the first checker run exposed a Windows integer-width bug when casting decisecond UTC. Specifying a 64-bit integer corrected the check. The forecast code's clock width and scored predictions were unchanged.
