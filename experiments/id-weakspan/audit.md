# What survives the isolated-side check?

All 18 windows restored by recent direction and all seven restored by level selection survived. Restricting additions to the evaluated side recovered the two windows interrupted by recent direction, both in mixture 2 on side A. Its clean count returned from 133 to 135. **No clip gained or lost a disjoint history** relative to the corresponding full selection.

| Method | Full additions | Supported on exactly one side | Full clean | Filtered clean | Full packed | Filtered packed |
|---|---:|---:|---:|---:|---:|---:|
| Standard | 0 | 0 | 466 | 466 | 105 | 105 |
| Recent direction | 92 | 77 | 482 | 484 | 109 | 109 |
| Level | 92 | 83 | 473 | 473 | 107 | 107 |

The [raw replay](audit.py) rebuilt all six later mixtures and reproduced the [published counts](../weaker-arrivals/held-results.csv) for 749 eligible windows, including restorations and interruptions separately. Full packing matched the [earlier count](pack.txt). All four extra disjoint histories from recent direction still occurred on side B in mixtures 1 and 4.

No selected addition matched both isolated lists within 16 samples and 3°. Each side retained all standard mixture detections plus only its own exclusively supported additions, without replacement. This oracle uses two different lists for the same mixture. It does not distinguish an unsupported addition from a detection of the opposite clip as the cause of an interruption. Neither acoustic identity nor field performance follows.

[Plan](audit-plan.md) · [Per-clip and mixture counts](audit.txt) · [Inputs and dependencies](../weaker-arrivals/README.md). From the repository root run `python3 -B experiments/id-weakspan/audit.py "$TABLES" "$AUDIO"` with the held inputs and single-thread settings used for the parent replay.
