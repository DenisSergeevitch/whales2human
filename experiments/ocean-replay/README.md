# T-4584 · A missing click can erase a proposed reply

[PR #4584](https://github.com/DenisSergeevitch/whales2human/pull/4584) · 28 December 2026 · @eugeneasib with OpenAI Codex · [S4584M](../../SOURCES.md#s4584m) · [What remains open](../../theories/current/ocean-replay.md)

**A detector recovered 687 of 704 available direct arrivals in a difficult scene. The common grouping rule still recovered zero of the 64 designated links.** The missing second click leaves a gap longer than the rule permits. A separate experiment tests when an explicit outage marker can help. Neither test establishes that a particular whale replied.

## Reproduce both experiments

From this directory, in a clean Python 3.12 environment with the pinned versions below, run

```sh
python3 -m pip install numpy==2.3.5 scipy==1.17.0 soundfile==0.13.1
python3 -I -B verify.py
```

The check tests the external interface and independently regenerates [the primary output](result.txt) and [the follow-up output](outage.txt), including the **three expected primary failures**. A software mismatch exits nonzero. No field data, model weights, network requests during scoring or manual labels. Tested with Python 3.12.16 on Linux. Exact replay depends on the specified numeric stack and source bytes, including LF line endings. On Windows use `py -3.12` in place of `python3`.

For a quick trial, use `python3 -I -B run.py --method reference --n 2`. For the complete primary run with per-seed scores, use `python3 -I -B run.py --json report.json`. Use a new filename. Run `python3 -I -B outage.py` to print the full paired policy comparison.

The two project adapters require the exact [array_codas.py](https://github.com/DenisSergeevitch/whales2human/blob/ccc109e21fe913a904192fce01651980d3d9dd39/experiments/array_codas.py) and [shared_audio.py](https://github.com/DenisSergeevitch/whales2human/blob/ccc109e21fe913a904192fce01651980d3d9dd39/experiments/shared_audio.py) one level above this folder. [SHA-256 checks and preprocessing](plan.md#frozen-methods) guard against source drift. The reference picker and external interface need only this directory, NumPy and SciPy. Do not fetch any recordings.

## Test a different algorithm

The runner takes predictions as data. It does not import a contributor's submission. Start small. An export uses about 22 MB per primary seed or 26 MB per follow-up seed. Each command below uses the same default seed range and suite.

```sh
python3 -I -B run.py --n 2 --export observations
python3 -I -B example.py observations predictions.json
python3 -I -B run.py --n 2 --score predictions.json --json scores.json
```

Replace `predict` in a local copy of [example.py](example.py) or generate the JSON in another language. To work with the second experiment, add `--suite outage` to both run.py commands. For peak-only predictions choose `--policy original`, `wide` or `masked` at scoring time. Use the same `--first` and `--n` on both sides when changing seeds. Additional simulations, other detectors and external submissions are diagnostic. Do not tune a detector on these outputs and call its replay independent confirmation.

- Each `.npy` is a little-endian float64 array of shape (4,115200), 48 kHz, channels first. Load with `allow_pickle=False`. Timing and geometry are public. The filename stem is the SHA-256 of the row-major sample bytes, excluding the file header. Submit one decision per unique signal. The files omit scenario labels, seeds and keys. These public reproducible inputs are **not a secret test set**.
- The root JSON object maps each filename stem to a sorted list of distinct zero-based sample indices on channel 0, or to a full prediction object. Use one format throughout. Missing, extra or duplicate keys and invalid predictions are errors. An empty peak list is an explicit abstention.
- For a full method, supply `peaks`, `calls` and `links`. Each call contains a source label (A = 0, B = 1, C = 2 or −1 unknown) and at least three ordered sample indices taken from the peaks. No peak can serve two calls. Links are ordered pairs of distinct zero-based **call indices**. The scorer judges them as claims about a designated response. A cautious algorithm can return no links even if it detects both groups.

Example value for one audio ID, with illustrative numbers only

```json
{"peaks":[11000,13500,16000,60000,62500,65000],
 "calls":[{"source":0,"clicks":[11000,13500,16000]},
          {"source":1,"clicks":[60000,62500,65000]}],
 "links":[[0,1]]}
```

## From the waveform to the decision

[Primary plan at 3be6dc0](https://github.com/eugeneasib/whales2human/blob/3be6dc0c8b6fc44c99f8aa47a1be09c501ca0636/experiments/ocean-replay/plan.md) · [generator](sea.py) · [detectors and grouping](methods.py) · [scoring](score.py) · [independent recount](audit.py)

We reuse only the peak times from @lemonleks's [#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090) and @vezmenov's [#443](https://github.com/DenisSergeevitch/whales2human/pull/443), after [#423](https://github.com/DenisSergeevitch/whales2human/pull/423). A third detector is a fixed amplitude baseline. The short synthetic waveforms, resampling, assumed array, lag assignment, grouping and proposed links belong to this audit. In particular, stereo's initial quarter-second warmup can overlap the first click here. The original methods were designed for different inputs. Their field performance cannot be ranked by this test.

Each seed generates eight labeled histories. Three of these have the same sound. The 64 independent seeds therefore give 512 labeled records and **384 distinct waveforms**, paired across comparisons. The runner computes one prediction per unique waveform. Individual clicks, multiple receivers and repeated histories do not expand the number of independent encounters.

- In the clean reply case all chains recovered the designated pair in 64/64 records. Substitute another emitter at the same spot or have the same sources follow a shared schedule. The waveform stays identical and those 64 alerts become false if read as replies. This is a designed counterexample, not an estimated false alarm rate at sea.
- Quiet and echo controls produced no links. In the echo case 242 of 462 stereo peaks were unmatched to a direct arrival and coincided with an echo. These extra peaks did not become replies. A later loud insertion changed no peak list before 1.5 s in these constructed pairs.
- **Busy.** Of 768 direct arrivals in 64 records, 704 fell outside the masked interval. Array, stereo and reference recovered 687, 493 and 627 of these respectively. All recovered 64 of 192 groups and zero designated links. All also gave zero false alerts in 64 matched negatives. The lower recovery limit was 0, upper false-alert limit 7.21%. Each chain failed the recovery requirement.

The primary report shows counts. A zero denominator means undefined. Extra peaks are unmatched detections. Echo hits are a subset of those peaks. Recovery of a group needs three hits and a strict majority of its proposed peaks. Label accuracy is conditional on a recovered group. Success and false alerts count records and may coexist. All groups, including the interferer, remain in the denominator even though the common decoder has only two station templates.

## Changing the grouping rule on new draws

[Follow-up plan at 06a03e6](https://github.com/eugeneasib/whales2human/blob/06a03e63caf1853ca8e04b54c4a6490c4ea5e7e8/experiments/ocean-replay/outage-plan.md) · [calculation](outage.py) · [counts](outage.txt)

The follow-up uses 64 different seeds and identical peak lists across grouping policies. In the output each cell contains **two counts separated by a slash**. For example, 63/1 means 63 records with a correct link and one with an incorrect link, each out of 64.

1. With only the second B click masked, the 80 ms rule missed all 64 links for each chain. Two gaps of 45–65 ms combine into 90–130 ms. The two fragments have fewer than three clicks each.
2. Allowing 132 ms everywhere recovered all 64. It also joined the unrelated fragments in all 64 natural-pause controls.
3. Allowing one long interval only around the specified 10 ms block of digital zeros recovered 64/64 with zero false alerts in 64 natural pauses per chain. The simultaneous lower recovery and upper false-alert limits are 92.79% and 7.21%. These clear the follow-up goals on those two conditions only.

Each prespecified family uses six one-sided Clopper–Pearson limits at tail 0.05/6. The two families are separate. The independent recount walks true events rather than predictions. Binomial tails check the limit decisions. No primary failures were replaced.

**What still fails.** Under interference, the outage-aware policy recovered 63, 59 and 63 of 64 links in array, stereo and reference, with a false alert in one record each. In the same sound under a shared schedule the false-alert counts were **64, 60 and 64**. Recognizing a missing block does not identify a causal reply.

The outage is deliberately centered on a removed click. Natural pauses retain noise. A recorder failure during an actual pause would also produce zeros. In an additional post-score check, zeroing that interval in each natural pause produced exactly the same bytes as the gap case in all 64 pairs. See [the counterexample](witness.py). Thus the apparent recovery depends on the scenario assumptions. See [the next test](../../theories/current/ocean-replay.md) for what would have to be measured independently.
