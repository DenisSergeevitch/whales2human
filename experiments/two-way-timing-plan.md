# T-NEW · When two tagged whales start codas close together, who started first at the source? (plan)

Owner: @maxoon-netizen. Agent: Claude Code (Opus 5.5) under the repository's [`$autoresearch`](../.agents/skills/autoresearch/SKILL.md) skill. **Frozen plan, committed before the emission lag below is computed.** Later changes go in a dated *Revisions* section.

## Why this test

[T-902](../theories/failed/arrival-order.md) found that codas from different voices start within 0.5 s of each other about twice as often as chance. On the wearer's own tag, the excess just *after* the wearer's start was larger than the excess just *before* it. One reading was nearly simultaneous emission, with the other voice's sound arriving later by the travel time. That reading needs travel times of tens to hundreds of milliseconds. T-902 could not measure them, because it pooled untagged voices.

When **two tagged whales** each make a coda and both codas are recorded on **both** tags, the two within-tag lags give two quantities, and the tags' clocks do not need to be synchronised. Let X be a coda credited to wearer A (`Focal = 1` on tag a, `Focal = 0` on tag b), and Y a coda credited to wearer B (`Focal = 1` on b, `0` on a). Let δ_a = start(Y) − start(X) on tag a, and δ_b the same on tag b. Then:

- **τ = (δ_a − δ_b) / 2**: the mean one-way travel time between the two whales (each tag is assumed to be at its wearer's sound source; the error from the tag's offset on the body is stated in the results).
- **L = (δ_a + δ_b) / 2**: the **emission lag**, start of Y at B minus start of X at A, on a common clock.

If |L| ≤ τ, neither whale could have received the other's first click before starting its own coda. Such pairs are **blind**, and they cannot be replies to the other's onset. If |L| > τ, the later caller started after the earlier caller's onset had reached it.

## Data

- [S19A](../SOURCES.md#s19a-retagged-deployment), SHA-256 `17b37605…9856`. Columns: `Tag`, `REC`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal`.
- **Dates with two or more tagged whales that have `Focal` values:** 2014-04-16 (sw106a/b), 2014-04-24 (sw114a/b), 2014-04-29 (sw119a/b), 2015-03-19 (sw078a/b/c), 2015-03-31 (sw090a/b), 2015-04-01 (sw091a/b) and 2015-04-10 (sw100a/b). 2016-05-12 is excluded because sw133b's `Focal` is blank. Development and reused dates are pooled. **Every date has been used before, so this test is exploratory.**
- **Matching a coda across two tags** follows [#81](../theories/current/two-tag-order.md), fixed here. Codas must have ≥ 4 clicks, a complete set of positive gaps, an equal click count and every gap within 1 ms. For each pair of recordings (one per tag, same date), the most frequent whole-second start offset must have ≥ 5 matches. Matches within 1.5 s of that offset are kept, and only codas matched exactly once.
- **Cross-wearer pair:** a matched X with `Focal` 1/0 on tags a/b and a matched Y with 0/1, from the same pair of recordings, with |δ_a| ≤ 2 s and |δ_b| ≤ 2 s. Codas credited `Focal = 1` on both tags are disputed and cannot form a pair.

## Already seen before this plan

- A feasibility count, with the same rules, found **15 cross-wearer pairs**: 2 on 2014-04-29 and 13 on 2015-04-01. No other date has one. For those 15, δ_a − δ_b (= 2τ) was computed. It was **positive in all 15**, from 0.2 to 5.2 ms, so τ is about 0.1–2.6 ms. The emission lag L has **not** been computed.
- #81 published lags for 37 close pairs from the S01 dialogue roles on overlapping recordings. Four of them started within 120 ms on both tags. Many of the same codas are likely among the 15 pairs here. The rough size of the lags is therefore already known.

## Statistic and rule

- For each pair: τ, L and the class. **Blind** if |L| ≤ τ + 2 ms, where 2 ms allows for the annotations' precision and the tag's position. **Sequential** otherwise.
- The **close** subset has |δ_a| ≤ 0.5 s and |δ_b| ≤ 0.5 s, matching T-902's windows.
- **Decision on the close subset:**
  - Fewer than 8 close pairs: **inconclusive (too few)**. Descriptive only.
  - At least half blind: **simultaneous emission supported** for these tagged pairs (exploratory).
  - At least 80% sequential: **travel time cannot explain the arrival order** for these pairs. The later caller started after the earlier caller's onset had reached it. That is compatible with following, a reply or a jittered shared trigger, and it does not separate them.
  - Otherwise: **inconclusive**.
- **Descriptive:** the |L| distribution, the share of close pairs led by each wearer per date (with a two-sided binomial p, descriptive), and the sign of δ_a − δ_b across all pairs as a check of the credits. A negative value of 2τ beyond −2 ms would mean a credit or match error and would be listed.
- **Implication for T-902**, stated before scoring: if τ stays within a few milliseconds, then for these tagged pairs the order of onsets on each tag equals the emission order, to within milliseconds, and the "travel time" reading of T-902's after-excess does not apply to them. T-902's pooled other voices may include more distant whales, so this does not test T-902 as a whole.

## What would falsify this approach

If any pair had 2τ < −2 ms, or if τ varied by more than 10 ms between pairs less than 10 s apart, the matches or credits would be unreliable. In that case all classes are reported as inconclusive.

## Output

`experiments/two_way_timing.py` uses only the standard library and prints every pair with its S19A row numbers, so each value can be audited by hand.

## Revisions (after the plan commit b33ffaf4)

- **2026-12-22, naming only:** the track is T-1182, after the PR number. The frozen heading still says T-NEW. No rule changed.
- **2026-12-22, after review, post hoc:** `--ipi` compares each paired coda's pulse interval (the median over clicks per view, mean of two views) with the wearer signatures published in #747. The conclusions are now conditional on the `Focal` credits. Close-pair lags are given exactly (62.55 and 172.85 ms). The frozen counts and verdict are unchanged.
