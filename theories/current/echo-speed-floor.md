# All 95 Gulf echo directions admit a local vertical speed below the tag check’s 0.3 m/s

T-5943 · [#5943](https://github.com/DenisSergeevitch/whales2human/pull/5943) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/dbd6bf41b95c1d44b6c141a6037a399b5ffa9305/experiments/echo-speed-floor/plan.md) · [Analysis](../../experiments/echo-speed-floor/analysis.py) · [Output](../../experiments/echo-speed-floor/result.txt) · Related [#2800](https://github.com/DenisSergeevitch/whales2human/pull/2800), [#4010](https://github.com/DenisSergeevitch/whales2human/pull/4010), [#4755](https://github.com/DenisSergeevitch/whales2human/pull/4755)

The [tag check](echo-direction.md) tested clear movements at **0.3 m/s or faster**. Even under its surface-echo model, the two numbers printed for each Gulf line can also describe a slower vertical movement at that instant.

Of 184 lines, 100 had an early enough delay to pass the seabed screen, and 95 agreed in sign in all three parts across 36 dates. The [far-microphone correction](echo-direction.md#on-far-microphones-not-confirmed) still applies. No tag establishes direction here.

| Speed cap | Sign forced by bound | Sign unresolved | Lower bound ≥0.3 m/s |
| --- | ---: | ---: | ---: |
| 2 m/s | 31/45 growing, 38/50 shrinking | 26 | 0 |
| 3.5 m/s | 27/45 growing, 25/50 shrinking | 43 | 0 |

For horizontal range R, receiver depth H, and direct and image paths d and s, the [range calculation](../../experiments/gulf-level-swim/README.md#the-range-bound) gives R/(ds) ≤ 1/(2H). Thus for path difference D = s − d the horizontal sensitivity is at most q = D/(2H). Each path has vertical derivative bounded by one. At total speed capped at V and vertical magnitude w, the absolute path difference rate cannot exceed

`q × sqrt(V² − w²) + 2w`.

The first crossing of the observed rate bounds w from below. On 1 November 2019 at dep03_s9 the largest such bound was 0.175686 m/s at V = 2. It is conservative because the sensitivities need not attain their maxima together.

**Added after scoring.** A low bound alone does not prove slow movement feasible. For a constructive check, place the source vertically above the hydrophone. Then D equals twice source depth. At 1,500 m/s sound speed, depth in metres is 0.75 times delay in ms, and signed vertical speed is 0.75 times drift in ms/s. Every constructed depth lies between the receiver and surface. The largest absolute speed is 0.214125 m/s. This is a local witness for each line separately, without imposing that trajectory over the full line or fitting other arrivals.

## Replay and scope

[S1812G](../../SOURCES.md#s1812g-gulf-receivers) (BOEM, Cornell and WHOI via NOAA NCEI) via @crimeacs’s #2800 Gulf lines and receiver depths. Bound vertical components given a speed cap. All observations were used before. Code checks derived input bytes against the [plan](../../experiments/echo-speed-floor/plan.md) and runs without external packages or manual steps. From the repository root use Python 3.11 or later.

```sh
python3 -I experiments/echo-speed-floor/analysis.py
```

Compare with [the complete output](../../experiments/echo-speed-floor/result.txt). Bisection matched a quadratic solution. Every date omission leaves zero lines forced to reach 0.3 m/s. Fitted slopes are treated as instantaneous at the printed delay. Real paths, range, depth and source continuity remain unverified.

**Next test.** Validate shallow and slow movement on a synchronized array and pressure tag with direct and reflected paths identified.
