# Follow-up after the failed busy test

28 December 2026 · @eugeneasib with OpenAI Codex · [T-4584](https://github.com/DenisSergeevitch/whales2human/pull/4584)

All original scores are known. In [the first run](result.txt) all three chains missed the busy target. A removed second click joins two 45–65 ms intervals into a 90–130 ms gap. With only the three remaining true B peaks and an 80 ms grouping limit, a correct group is impossible unless another candidate bridges the gap. This is a downstream rule, not a threshold of the upstream detectors. Do not revise the [primary protocol](plan.md) or its results.

## New paired check

Use 64 new PCG64 seeds 781300 through 781363. Keep every detail of [the primary protocol](plan.md), including the score, detector versions, station tests, source grouping and pairing. Compare three policies on exactly the same peaks, with no fitting.

- Original. Split above 80 ms.
- Wide. Replace 80 by 132 ms unconditionally.
- Masked. Keep the 80 ms rule, except allow a gap from 88 through 132 ms inclusive **once per group** if exactly 480 consecutive samples are zero on all channels inside this gap and the midpoint of this outage is 43 through 67 ms inclusive from each bounding detection. Midpoint is start plus 240. This is a synthetic recorder convention. The two millisecond allowance covers peak timing errors. Do not use the generated labels or B times to decide. Reject additional long gaps until a new group starts.

Generate the same reply, busy, busy_null, quiet and echo cases. Also score:

1. Gap only. Start from reply, zero the same interval as busy for this seed, add that interval to its coverage key. This isolates an outage on the otherwise identical exchange.
2. Shared busy. Same input as busy, but B was spontaneous. Reuse the predictions and change only the true reply flag. This is a diagnostic of causal ambiguity.
3. Natural gap. Start from reply and replace the intended second B pulse with the original background noise on all channels, using the corresponding samples of quiet throughout that same 480-sample interval. No outage is present. Model a spontaneous single click followed by two unrelated clicks at the same station. Record the three remaining B arrivals, split into a singleton and a pair, and remove the reply flag. No group can be credited as a response. This is an adversarial test of over-joining across a real pause. The removed pulse and its whole support lie within the replacement. There are no echoes in this case.

For each method, predict that **masked** recovers ≥80% in gap only, with ≤10% false alerts in natural gap. Use the same six one-sided exact limits at 0.05/6 over all 64 seeds, including every abstention. Report the two other policies on the same samples as controls, and all conditions descriptively. A failure remains a failure. The distinct busy and shared busy scores must quantify the cost of interpreting every temporal candidate as a reply.

Run `python3 -I -B outage.py` from this directory. The script must show counts by policy and detector, compare the primary limits with binomial tail decisions, and independently recount links. No field data, changes to the detectors or progress claim.
