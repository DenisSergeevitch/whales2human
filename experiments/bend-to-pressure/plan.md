# Does the time between bending and submerging vary systematically between the two tags?

T-1428 · [#1428](https://github.com/DenisSergeevitch/whales2human/pull/1428) · [Related work](../../theories/current/dive-intention.md) · @weals-theater with OpenAI Codex · 2027-01-02

## Design

Exploratory audit. Use [the published table](../who-bends-first/departures-061.csv) as printed at SHA-256 `7a4e130d016edc4d53db522ae11ea9b70c35d5c4ff822539f76a9f427b9d408f`. The earlier results and example rows are known. This uses only spent records, with all views and uncertain overlaps kept in the same development pool. There is no training, new test set, independent replication or translation milestone here.

[T-1428](../../theories/current/who-bends-first.md) reports that 061b/c take different times from bending to going below two metres. A stable offset between the two *movements* could change inferred order even if tag clocks were perfect. Does the first departure's difference forecast the next two better than assuming no offset, and does this depend on how pitch is measured? This is a landmark reproducibility audit on one already read date (2 March 2015), with no call, recipient identification, movement forecast in real time or re-estimated clock.

For each of the three printed departures and each tag take local seconds_from_gone = 0 as reference. Compute surface pitch centre as the median of printed pitch_deg at −120 through −30 s inclusive. Bend is the last sample in [−20,0] with pitch at least centre minus 10 degrees (positive up). Require at least one centre and one qualifying sample and pitch below threshold at zero, else withhold that tag and its pair. No interpolation. Delay is minus the bend time. Pair difference is c minus b. Predict this difference for departures 2 and 3 by the difference on departure 1. Score absolute error in seconds against zero. Require strict gains on both. Repeat with 5 and 20 degrees and with centre fixed at 0 degrees for 10 degrees. Require both gains on every reading, else retire the stable-offset rule. A missing comparison leaves that reading unsupported. Show each case, which gives the single-case deletion checks for the two tests.

A tag-specific constant time shift cancels within tag. The different local zeroes do not by themselves give joint onset times. Slippage and uncertain calibration on 061b/c (#2647) can also create stable offsets. Use neither phase labels nor a surface inference from silence. No claim that pitch recovers an anatomical action.

## Provenance and scope

Measure delay to the local pressure landmark in @Danikanik’s experiments/who-bends-first/departures-061.csv, derived from Jacobs et al. S06 v2 and the Dominica Sperm Whale Project. See [S06](../../SOURCES.md#s06-depth-and-posture) for original credit and terms. The source revision is [`83d5a51041`](https://github.com/DenisSergeevitch/whales2human/commit/83d5a51041ea7833dcaa172b656c794e1a9f8be0). This is an exploratory audit of derived results. All overlapping views stay in development. No new encounters are reserved and no absence of listener response will be inferred.

Run from the repository root with `python3 -I experiments/bend-to-pressure/run.py`.
