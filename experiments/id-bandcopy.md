# Copying one donor can turn an M1 issue into a refusal

On the [1360/1381 two-input grid](https://github.com/alitsvin/whales2human/blob/7d4964786648d37429a5428e6c65afe9fa775fc4/experiments/id-bandnull-mix.md),
replace the second waveform with a shifted copy of the first.
**All 30 lost solo issues came from O click 10.** All were distance
refusals. W never changed. No decision switched directly between W
and O. A refusal therefore cannot by itself establish two distinct
input waveforms.

| Input | Trials | Solo holds | Holds after addition | Lost issues | New issues |
|---|---:|---:|---:|---:|---:|
| W plus own copy |1,125|0|0|0|0|
| O plus own copy |1,125|375|345|30|60|
| W copy, both original solos correct |750|0|0|0|0|
| O copy, both original solos correct |750|0|30|30|0|
| Two different donors, both solos correct |750|0|163|163|0|

For the last row, loss means neither label was issued. Fifteen of
those 163 holds coincide with the 30 O-copy holds at the same
nominal gain and offset. The two-donor grid scales O relative to W,
whereas either copy control scales the copy relative to its own
unshifted donor. Each contains recorded background.

## Dependence on a single pulse

The 45 folds reuse five W and nine O donors and only six distinct
template-median pairs. The 30 folds with both solos correct include
five W and six O donors. Dropping O click 10 removes every primary
loss. O clicks 3 and 4 account for all 60 new issues. The [post-score
recount](id-bandcopy-reuse.csv) collapses the unused opposite donor.
Each of those three O clicks changes on six of its 25 settings, with
no variation across opposite folds. Reversing the offset and gain
signs gives the same decisions for these exact copies. Thus the six
settings describe three mirrored comparisons per affected click.

All losses occur at ±60 samples (0.5 ms). For the later copy alone
they occur at 0, +6 and +12 dB. A strictly later, weaker copy caused
no change of any kind at the tested shifts. Zero offset
preserved all primary decisions. See [levels and shifts](id-bandcopy-grid.csv)
and [single-donor omissions](id-bandcopy-omissions.csv).

Changing only the copied right channel by an additional −1 or +1
sample gave 426 or 402 W holds and 390 or 505 O holds among the 750
both-correct trials per side. These are imposed changes in stereo
delay. Neither arm switched W directly to O or vice versa. All
refusals in all arms came from the distance rule.

## Replay and limits

The [plan](id-bandcopy-plan.md) fixes the original T-914 decision.
[Code](id_bandcopy.py) verifies the 220 inputs, reconstructs the
original solo and mixture tables byte for byte in temporary storage
and checks every primary decision against the original function
with identical donor arguments. Use Python with NumPy 2.3.5,
SciPy 1.17.1 and soundfile 0.13.1. Supply the [T-914 files](stereo-caller-label.sha256)
under `../inputs/` and point the second argument at the experiments
directory containing the pinned mix code, double-event table, M1 code
and manifest from commit `7d4964786`. In a combined checkout run

```sh
python3 -IB experiments/id_bandcopy.py ../inputs experiments
```

This tests a constructed waveform sum on March 2, 2015. The noise
floor convention remains fixed despite copied noise. The clips
could already contain returns. Nothing here measures real echo
prevalence, counts emitters or identifies a whale. Independent
measured paths would be needed. Credit to @egbred for M1, DSWP,
Paradise et al. for [S07](../SOURCES.md#s07-wham-clips) and Assayag
et al. for [S19A](../SOURCES.md#s19a-retagged-deployment). Exploratory
T-2538 control by @alitsvin with Codex.
