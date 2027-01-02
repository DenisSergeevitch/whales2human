# Five complete windows arrive too late for 325 of 641 flank forecasts

**At issue time, at least one named track could not yet have supplied five complete detector windows in 325 of 641 published forecasts.** The other 316 pass a necessary timing test only. Even granting every window with any past audio, 225 still fall short. The original forecasts use retrospective tracks by design. This limits a real-time interpretation and leaves the original offline verdict unchanged.

[Plan](plan.md) · [output](result.txt) · [movement and hunting guide](../../theories/current/listener-summary.md) · Exploratory instrument audit by @eugeneasib with OpenAI Codex. No new encounters.

## What changes if we cut earlier in the pipeline?

[@djsaijr's T-3419](https://github.com/djsaijr/whales2human/blob/f4d55ab69fbed74efd1e499e76fd1531ce7123fe/experiments/flank-pace/score.py) asks which way the focal track's bearing will drift, comparing prior motion with the same prediction plus neighbouring changes in click rate. It already checked that the calculation gives the same forecasts when future minutes are dropped **after** track labels are given. Here we ask how early those labels can qualify, even under favourable conditions. [T-3363](https://github.com/DenisSergeevitch/whales2human/pull/3363) addressed a different issue, prospective pace estimation on the Hawaiian array.

A [T-2986 track](https://github.com/DenisSergeevitch/whales2human/blob/daba796b52be127cec3c4bf828cc6f364b9f493f/experiments/whale-minutes/listen.py) needs five one-minute windows, starting on a [30 s grid](https://github.com/DenisSergeevitch/whales2human/blob/daba796b52be127cec3c4bf828cc6f364b9f493f/experiments/adeon/far.py). [The released field](https://github.com/DenisSergeevitch/whales2human/blob/daba796b52be127cec3c4bf828cc6f364b9f493f/experiments/whale-minutes/tables.py) `first` is the centre F of the first accepted window. Allow all subsequent windows to succeed. The fifth starts no earlier than F + 90 s and closes no earlier than F + 150 s. Take the latest requirement across the focal and selected flank tracks. File time is the only clock used.

| At T, the end of the second history minute | Issues | Files | UTC dates |
|---|---:|---:|---:|
| All published decisions | 641 | 143 | 84 |
| Only the focal track too early | 103 | 90 | 63 |
| Only a neighbour too early | 102 | 92 | 62 |
| Both too early | 120 | 58 | 43 |
| No track necessarily too early | 316 | 94 | 60 |

File and date columns overlap. Dropping any one issue date gives 50.24–51.86% necessarily early. Individual dates range from none to all. Minimum extra time was 30 s for 100 issues, 60 s for 191 and 90 s for 34. Even at T + 60 s, when the target minute pair starts, those last 34 are too early. In a deliberately permissive alternative, count even unfinished windows beginning strictly before T, since the detector may extend its window schedule. At most 416 of 641 issues pass.

The synthetic check holds three closed successes fixed and adds either no successes or two on windows beginning at or after T. Only the second path reaches five, although the closed prefix is unchanged. This is a test of the admission rule at the window-label level. No waveform was reconstructed or silenced.

## Does the sign of the score change?

| Measured subset | Correct with motion | Correct adding pace | Mean Brier gain per decision | Range omitting one date |
|---|---:|---:|---:|---:|
| All 304 on 67 dates | 208 | 194 | −0.007020 | −0.008900 to −0.004867 |
| 151 passing the complete-window bound on 49 dates | 111 | 104 | −0.006648 | −0.008810 to −0.002903 |

Positive gain would favour pace. These rows share recordings and the subset is selected. The table describes existing forecasts, without fitting a new model. An **additional comparison after the score** averages first within dates in each original block, then across dates per block, then across blocks. That reproduces the parent's −0.006228 on 46 blocks and gives −0.002500 on the remaining 35. A second script enumerates all possible slots between the two recorded centres and checks the same counts.

## Consequence for the newcomer rule

For [@SeiOkami's T-3234 primary rule](https://github.com/SeiOkami/whales2human/blob/3ffe9c4a5f0bc575118563c15fbb4747c135431f/experiments/recheck-adeon-new-track-directional-pace/score.py) the issue time is 60 × (ceil(F/60) + 1). The only possible values of T − F are 60 and 90 s. Even the fifth window's **start** would be at or after issue. The closed-window delay is at least 90 or 60 s respectively, covering the entire next-minute target. This is a rule-level deduction only. No T-3234 cases were read. It does not apply to the continuing-company control.

A different first centre, a shorter provisional detector or replacement neighbours would constitute another forecast. Even timely tracks may use future clicks through identity, interpolation, quality checks or echo removal. The bound establishes neither the precise behaviour of a rerun tracker nor how many physical whales were present. A decisive follow-up would run provisional detection on closed audio prefixes and score a freshly defined future interval. No evidence about a recipient hearing or reacting to a call is added.

## Reproduce

Use Python 3.10+ from the repository root and a cache outside the checkout. The first command retrieves only missing files from the pinned public revisions. Omit `--fetch` to repeat offline. Concatenate stdout in order to compare with [result.txt](result.txt).

```sh
python -I experiments/prefix-replay/audit.py ../prefix-cache --fetch
python -I experiments/prefix-replay/check.py ../prefix-cache
```

The script checks SHA-256 of the [T-3419 decisions](https://github.com/djsaijr/whales2human/blob/f4d55ab69fbed74efd1e499e76fd1531ce7123fe/experiments/flank-pace/decisions.csv), its [manifest](https://github.com/djsaijr/whales2human/blob/f4d55ab69fbed74efd1e499e76fd1531ce7123fe/experiments/flank-pace/inputs.csv) and the 24 compressed track tables in it. All original exclusions carry over, including Blake and Savannah. No reserved [T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) observations or raw sound used. Credit @lemonleks for [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986), @abarsegov for the underlying tracking methods, @yesetsissenov for the AEON lead, and the University of New Hampshire and JASCO Applied Sciences for the recordings archived at NOAA NCEI, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings). Only aggregate diagnostics are published.
