# Can additional pulse losses be independently verified?

28 December 2026 · [T-4516](https://github.com/DenisSergeevitch/whales2human/pull/4516)
· @weals-theater with OpenAI Codex · [Plan](../../experiments/pulse-loss/plan.md)
· [Proof](../../experiments/pulse-loss/proof.md)
· [Results](../../experiments/pulse-loss/README.md)

**Equal counts need not mean complete overlap.** In 59 of 433
equally long linked lists, one moving source, two moving receivers
and direct paths require a missing pulse mark on each side. Across
441 linked pairs the minimum count of absent counterparts is
153 against nine from the difference in list lengths alone.
This uses 1500 m/s propagation, motion up to 4.5 m/s and
0.5 ms error per arrival. At 2.5 ms the minimum falls to 45.
Tied timestamps can invalidate the test and are excluded.
All material was used in earlier comparisons of
[linked trains](../../tools/coda-pairs.md) and their
[openings](alternation-cost.md).

The test tries every order-preserving partial matching and proves
attainability with unrestricted range, separately by link. The
post hoc boundary check finds that reaching the optimum requires
an internal loss in 37 links at 0.5 ms. Echoes, a misidentified
direct peak, incorrect links or multiple sources can mimic a miss.

On independently localized single-source trains, can a third
recorder account for the pulses absent on either side? Freeze
timing tolerance, record false detections and verify which pulses
the third recorder misses. This is a within-train question.
It cannot establish complete coda registration or a listener's
response.
