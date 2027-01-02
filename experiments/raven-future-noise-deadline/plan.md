# T-4598 · How long can later audio change a click selection?

Can a streaming caller reproduce the Python detector's offline click decision within 1.20 s of a known burst ending? A first-block noise estimate can include audio arriving later than that deadline. If the threshold is effectively fixed by the prefix, changing only a later background level will leave the selection unchanged. If the later samples move the threshold across the burst power, only one completion will contain the target selection. An identical prefix followed by different valid outputs provides a lower bound for exact, irrevocable streaming decisions on this pair.

## Source and settings

Use @lemonleks's [T-4598](https://github.com/DenisSergeevitch/whales2human/pull/4598) [Python detector](https://github.com/DenisSergeevitch/whales2human/blob/4033bfba6c847cfc287581e8d2bbcbb09cbef33b/tools/raven-detector/raven_detector.py), MIT, SHA-256 `384dfa2e8338be10763549ef4884b75fa45c5055b5aa212efb8d5938e9c5981c`. #4598 measured agreement on completed files. It describes the noise blocks but does not measure when those decisions become available. Use only generated samples. There are zero recording encounters, no caller or listener inference, and no new or reused whale observations.

Apply the published sperm-click example settings at 16 kHz. Use 1,400–4,000 Hz, 512 samples per Hann window, 26 samples per step, 2 s block, 0.496 s noise hop, 20th noise percentile, 5 dB above noise, 70% occupancy, 0.008125–0.0325 s selection duration and 0.0325 s minimum separation.

## Fixed comparison

Each mono file has 64,000 signed 16-bit samples. At sample index n use `round(A * sin(2*pi*2500*n/16000))`, ties to even. Set A to 10,000 except on [4000, 4208), where A is 16,000. Preserve the absolute carrier phase throughout. The steady branch keeps this signal. The quiet branch changes A to 7,000 from sample 24,000 onwards. Verify byte equality of samples [0, 24000). The burst ends at 0.263 s and the first possible differing input is at or after 1.50 s.

The target is a returned interval containing sample time 4104/16000 s, with the end excluded. Compare target presence in one pair, recording every target interval and occupancy. The predicted failure of early commitment requires exactly one target for quiet and none for steady. Require neither target in two controls, the quiet continuation with the burst omitted and the burst with the quiet step delayed to sample 33,600, beyond the first noise block's last waveform sample. Repeat only the quiet branch with split samples 22,400 and 27,200 and report both comparisons without changing the decision.

## Check and decision

From the repository root run `python -I experiments/raven-future-noise-deadline/score.py` and `python -I experiments/raven-future-noise-deadline/check.py` with NumPy, SciPy and the pinned Git object. Independently compute first-block power by direct Hann-weighted bin sums, linearly interpolate the sorted 20th percentile, and apply the run, gap, duration and occupancy rules. Verify at least 20 consecutive below-threshold frames separating any target group from the block end. Require matching counts, intervals and occupancies (absolute tolerance 1e-12). If the primary pair agrees after valid controls, report no witness at this deadline. Stop as inconclusive if a control or recount fails. A verified disagreement bounds this pair and configuration only.
