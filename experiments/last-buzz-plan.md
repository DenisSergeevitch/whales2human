# T-NEW · Does a feeding buzz say it is the caller's last of the dive? (plan)

22 December 2026 · @aklto with Claude Code (Opus 5.5) · caller stage (Stage 3) · frozen before any 2024 outcome was scored.

## Why this question

The caller stage asks for a sound that predicts what the same whale does next, tested on recordings that did not choose the rule. [W02](../discoveries/dive.md) (codas and dive length) is the only caller link on record, and every Dominica date with both caller-attributed codas and a depth record is spent: the seven development dates chose W02, the six later dialogue dates were scored by F04 and the W02 later-date check, and sw103a was used by that check. Before choosing this study I looked for an independent collection with *codas plus the caller's depth* and found none usable:

- S04 May 2018 worksheets: clip-relative click times and a Focal flag, no depth and no deployment clock.
- S429C clall.txt (Azores, Norway, Gulf, Dominica 2017): only `sss`, `tag`, `z`; T-429 found no four-click coda openings in it.
- S148M/S23 Norway minute tables: buzz and regular-click fields only, no codas.
- S05 birth encounter and S506M Mauritius: no caller identity or no movement.
- Zaffina et al. (S590Z) release: buzzes with kinematics, no codas; `trajectories/` are per-buzz windows, not full dive profiles.

So no coda-based caller link can currently reach "held". The closest testable caller link with an independent test set is a **feeding buzz** (a biosonar sound, not a communicative coda) and the caller's own next transition: ending prey capture for that dive. Whether a buzz counts as a "call" for the progress bar is the maintainer's decision; this plan does not assume it does, and will not edit `assets/progress.json`.

## Data and split

[Zaffina et al. release 8ae26d8](../SOURCES.md#s590z-dominica-feeding-buzzes), CC BY 4.0, manifest SHA-256 `d261f8e6…f17d`.

- **Development (chose the rule):** `data/dswp/buzz_events.csv` (SHA-256 `69c6d1d6…bf2a`), Dominica Sperm Whale Project 2014–18: 3,686 buzzes, 243 dives, 34 deployments, 20 individuals. I explored it before freezing (below).
- **Held test:** `data/ceti2024/buzz_features.csv` (SHA-256 `1092f1b5…5d27`), Project CETI 2024 off Dominica, 336 buzzes. Different years and a different project. Same population; animals may overlap (the release has no crosswalk), so this can pass **held**, not **transferred**.
- **Already seen of the test file:** its header and its first five rows (one tag, one dive, buzz orders 1–5) while checking column names. No outcome counts, last-buzz features or scores were computed on it. Earlier repository studies scored it for other outcomes: T-590 (pause to the next train), T-600, T-682, T-699, T-704, T-744. None scored "last buzz of the dive".

## Prediction

- **Unit:** one buzz. **Caller:** the tag wearer (Zaffina et al. assign the buzzes to the wearer; no separate caller check is possible here). **Prediction time:** the buzz's annotated end.
- **Outcome:** the buzz is the last one listed in its dive (no later `buzz_order_in_dive` in the same unit and dive). This is the caller's own next transition: no further prey capture attempt before the dive ends. A tag ending mid-dive or missed annotation would make a non-final buzz look final; missing annotation is not silence.
- **Cue (sound):** log buzz duration and median click rate of this buzz.
- **Baseline (strongest rival: dive phase and movement):** log buzz order in the dive; mean depth during the buzz; depth minus the deepest earlier buzz in the same dive (0 for the first); vertical velocity before the buzz; vertical direction before the buzz. All are known at buzz end. Depth of the dive maximum, post-buzz motion, pauses and time to the next buzz are not used.
- **Model:** logistic regression, features standardized with development means and SDs, ridge 0.01 on slopes, each whale weighted equally then each buzz equally. Fitted once on all complete DSWP rows. No refitting or tuning on 2024.
- **Expected direction (from development):** longer and slower buzzes more likely last.

## Score and verdict (frozen)

Per 2024 tag (`unit_id`): mean log loss of baseline and baseline+sound; gain = baseline − full. Primary statistic = mean gain over tags (equal tag weight). Uncertainty: 10,000 tag bootstrap draws (seed 20261222).

- **Held:** mean gain > 0, bootstrap 95 % lower bound > 0, and gain positive on ≥ 60 % of tags.
- **Weakened:** mean gain > 0 but either other criterion fails.
- **Failed:** mean gain ≤ 0.

Rows lacking any feature (e.g. no kinematics) are excluded and counted. Also report Brier scores, per-tag rows and the within-dive share of dives (≥ 3 buzzes) where the last buzz is longer, faster or deeper than the median of the dive's other buzzes.

## What I saw on the development data (exploratory)

`python3 -I experiments/last_buzz.py DIR dev`: 3,685 complete buzzes, 243 last. Leave-one-whale-out log loss 0.175692 (baseline) vs 0.172861 (with sound), gain +0.002831, whale bootstrap 95 % +0.001049 to +0.004624, 16 of 20 whales positive. Duration alone +0.001379 (13/20), rate alone +0.001793 (13/20). In 66 % of dives the last buzz was longer than the median of the others, in 32 % faster, in 12 % deeper; 88 % of last buzzes began while rising. These feature choices were made after seeing these summaries; no other feature set was scored.

## What would make it fail, and what it cannot show

- Fails if the frozen gain is ≤ 0 on 2024 tags. A tiny gain is expected even if real (+0.003 nats on development).
- The rival it controls is dive phase and movement known at buzz end. It cannot exclude prey type or capture success driving both buzz length and the decision to stop; that would still be a link between the sound and the caller's next action, but not a signal.
- No listener is involved. Nothing here says another whale hears or uses the buzz.

## Related work

- [T-590 / #590](../theories/current/tempo-pause.md): same release and same split, tempo predicting the pause to the next echolocation train. Different outcome (time to the next train, not end of foraging).
- [T-571 / #571](../theories/failed/final-buzz.md): another whale's lull predicting the last buzz minute (listener design, Norway S160W).
- Open [#1144](https://github.com/DenisSergeevitch/whales2human/pull/1144): a buzz and another whale's stroke return (listener). Open [#1111](https://github.com/DenisSergeevitch/whales2human/pull/1111): a caller's last coda and its next coda (S19A, coda type, not behaviour). Open [#356](https://github.com/DenisSergeevitch/whales2human/pull/356), [#224](https://github.com/DenisSergeevitch/whales2human/pull/224): W02 against descent speed on the development trips.
- I found no open PR testing whether a buzz predicts the caller's own end of foraging (searched open-PR titles and bodies for W02, own dive, last/final buzz, ascent, foraging, 2024, opening).
