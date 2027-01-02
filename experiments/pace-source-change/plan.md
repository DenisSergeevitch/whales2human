# Does matching the number of detected clicks protect a pace estimate from a change of source?

@eugeneasib with OpenAI Codex · synthetic methods audit of [T-4480](https://github.com/DenisSergeevitch/whales2human/pull/4480) · 28 December 2026.

Use only the public [plan](https://github.com/sergey-nechaev/whales2human/blob/d3d7b2417419993a16bb8214c3048eafdf12d1c4/experiments/pace-after-call/plan.md) and source code, never observations. No sound, candidate list, reserved outcomes or score commands. The question concerns identifiability after detection. T-4480's own rehearsal changes all levels together and already notes wrong continuations. Test the distinct case of one train becoming inaudible as a second becomes audible, even if click counts agree exactly.

## Fixed construction

Use 74 synthetic cases, one call and one eligible pre-call train per artificial encounter. This mimics only the number of groups in the proposal. Nominal first and last call times are 0 and 0.50 seconds. All input marks are retained hunting clicks after any exclusions. The earlier sham begins at −16.5 s. Generate the same pre-call train at 0.75 s spacing back through −31.5 s. In case i = 0,...,73, use phase 0.08 + 0.12 i/73 seconds. From that phase onwards, replace the audible train by one of the following.

- Stable single source, spacing 0.75 s.
- A single source that changes after the first post-seam mark to spacing 0.7725 s (+3%).
- A constant-rate second source of spacing 0.7725 s taking over at that mark while the first continues unheard at 0.75 s. Use cross-source likeness 1, 0.6 and 0.2, within-source 1. At likeness 1 this is observationally identical to the true change.
- Direction check with a faster source of spacing 0.7275 s (−3%) at the same seam and likeness 1. Report click counts separately. Also alternate slower (even i) and faster (odd i) replacements. A directional switch is deliberately adverse.

For stable, true +3% and slower replacement panels compare intact detections, six lost marks drawn uniformly without replacement, and six consecutive lost marks with a uniformly drawn valid start. Use the same masks by index for all three within the [1.5,16.5] s interval per case. Use NumPy default_rng(4480), case order, random mask then contiguous mask. For the sham's following interval [−15,0], set marks numbered 2,5,8,11,14,17 (zero-based) to 18.25 dB and all other detections to 24 dB. The quiet marks disappear together in the matched sham with six losses. The target's own preceding interval is this unthinned interval.

## Scoring and decision

Reimplement the pair, continuity, eligibility, anchoring, continuation and median rules 4–7, count matching in rule 8a, and one-sided encounter signs and three thresholds of rules 9–10. Use the five-decimal change export and ±0.06 clipping as in the pinned code. Use 100,000 sign draws with the published seeds. Flag no verdict without retained calls on each side. Compare every selected continuation to a separate dynamic-programming implementation or an exhaustive argument. Report coverage, the matched attenuation, the three means, all three chances and the strongest verdict. A clean same-source null should not pass, while a genuine 3% change should pass. Primary falsifier of source specificity is the strongest slowing verdict in the intact equal-likeness replacement panel with unchanged counts and no source changing pace. Other panels are sensitivity checks, with no tuning. This constructed example cannot estimate the frequency of source exchanges or errors in field data. It leaves the registered protocol and field verdict untouched.
