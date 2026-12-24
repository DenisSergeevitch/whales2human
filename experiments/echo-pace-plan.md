# Does echo delay help time the next click after a prey track?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Longer round trips to a potential prey item may precede a longer
interval between search clicks. Alternatively the current rhythm,
depth or recent loss of the echo track could account for the timing.
[Tønnesen et al.](https://doi.org/10.1098/rsbl.2020.0134) studied
echo counts and median intervals over ten seconds. We test **delay
at a track end** for an individual interval beginning one click later,
on later dives. [#444](https://github.com/DenisSergeevitch/whales2human/pull/444)
tested resemblance to codas and [#503](https://github.com/DenisSergeevitch/whales2human/pull/503)
tested depth alignment. This is one animal's sonar, without an
identified listener or a second whale.

## Opportunity

Use the [Dryad v1 archive](https://doi.org/10.5061/dryad.tqjq2bvwg),
S-AZORES-ECHO, sw17_196a. SHA-256 pins for the two MATLAB structs

- `sw17_196a_echo.mat` · `e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf`
- `sw17_196a_dive.mat` · `64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6`

Previous analyses used these files. I saw schemas, per-dive counts
of clicks and tracks and the prior analyses. No scores for this
question. As in #503 require 25 Hz and depth length within 1.00001
samples of the specified duration, excluding dive 27.

Take each nonempty potential-prey track's last listed knot, with
positive finite delay. Require exactly one finite time in the
dive's sorted CLclean within 1 ms of the listed emission time.
Call this click i. Reject repeated times. If several tracks map to
i, use the shortest delay and count all matched tracks there.
At click j = i + 1 require the return (knot time plus delay) to
have arrived and all four intervals leading to j in [0.20, 2] s.
Linearly interpolate depth at j and five seconds earlier using
dive_start for the first sample, requiring both values. Predict
log seconds to the next listed click, conditional on an observed
gap in (0, 2] s. Report absent or longer follow-up separately.
The interval containing the echo is already over. Do not impose a
minimum regular interval on the target. Tracks are selected
retrospectively from multiple clicks. A tagged track ending can
depend on later observations. There is no online prey detector.

## Score and controls

Train on dives 1–13, test on 14–26. Give dives equal weight, then
events equal weight within dive. Use natural logs of the four
past gaps in order, depth at j, signed five-second depth change
and log number of matched tracks. Add log delay with expected
positive slope. Use training weighted means and population SDs,
dropping constant columns. Minimize weighted squared error plus
.01 times squared standardized slopes, free intercept. No clipping.
Compare squared log error against baseline and repeating the last
gap. Report every test dive, pooled scores, worst harm and greatest
help by weighted contribution and fixed-prediction dive deletions.

Rotate the log delay among test cases within each dive in time
order, model fixed. Use np.random.default_rng(621), draw 9999
offsets from 0 to n−1 by increasing dive and roll forward. Report
the add-one fraction equalling or beating observed gain within
1e−12. Repeat the full procedure on bottom tracks alone as a
descriptive specificity check. A bottom gain challenges prey
specificity, with different support. Repeat prey scoring on the
same fitted predictions with target intervals at least .20 s.

Require 100 training and 100 test cases across at least five dives
in each split, else inconclusive. Retire the update for nonpositive
slope or gain. Require at least 1% relative improvement, lower
error than repetition, positive gain on every test-dive deletion
and rotation tail ≤.05 to call it promising. Otherwise inconclusive.
No tuning. Verify independently on the same archive. Run
`python3 -I experiments/echo_pace.py DIR` with NumPy and SciPy.
