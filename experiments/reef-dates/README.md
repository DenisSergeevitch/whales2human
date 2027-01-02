# Different days at the same twelve deployments

[T-2847](../../theories/failed/dive-call-search.md#choosing-on-sea-sound-helped-but-less-on-new-recordings)
· [#5637](https://github.com/DenisSergeevitch/whales2human/pull/5637)
· @ignatnikitenko with OpenAI Codex · 2 January 2027 UTC

The 187 hours used to set test thresholds at Gray’s Reef share **zero
calendar dates** with the reef windows used to choose the search setting.
All 44 test files come from deployments used in tuning. A detector that
depends on local background or recorder characteristics could therefore
work across these days and still fail at a new deployment.

We checked the [NOAA and U.S. Navy SANCTGR files](../../SOURCES.md#sanctgr-sanctsound-at-grays-reef)
against the [plan](plan.md) frozen in 79df36988e. All 100 headers passed.
Total duration was 418.87052 h, rounding to the reported 419. The start
labels alone give 56 tuning and 44 test dates. Including time after midnight
gives 58 and 50 respectively, still with zero shared dates and zero seconds
of simultaneous use. Tuning used 28 h plus 20 minutes for background.
Test reads skipped 38 final fragments shorter than a second, 29.054 s in all.

| Test exposure retained | Files | Dates | Hours | Rank at 1 per 100 h | Rank at 7 per 100 h |
| --- | ---: | ---: | ---: | ---: | ---: |
| All, also after dropping shared dates | 44 | 50 | 187.19991 | 2 | 14 |
| Without GR01 | 30 | 33 | 120.00000 | 2 | 9 |
| Without GR02 | 32 | 38 | 139.19991 | 2 | 10 |
| Without GR03 | 26 | 29 | 115.19991 | 2 | 9 |
| Without shared deployments | 0 | 0 | 0 | — | — |
| Explicit UTC suffix only | 6 | 7 | 35.19991 | 1 | 3 |

[The threshold code](../dive-call-search/programs/final.py) takes the
score at that position in descending order and requires a strict win.
At the lower target at most one reef score can exceed the threshold,
or 0.534 per 100 h, even though the target is one per 100 h.
Ties can reduce this count. The reef scores themselves set the cutoff.
Estimating a false alarm rate elsewhere needs a frozen cutoff and another
deployment with checked negatives.

These are exact counts for nominal file times. We assumed UTC for the
90 short stamps. The ten explicit stamps alone give four tuning days
and no shared dates, all at GR01 deployment 01. Recorder clocks, gaps
inside files, absence of whales and identities remain unverified.
The [original scan](../dive-call-search/README.md) already used this
material. This audit neither reruns the detector nor changes its verdict.

## Replay from the repository root

```sh
python3 -I experiments/reef-dates/check.py
python3 -I experiments/reef-dates/recount.py
python3 -I experiments/reef-dates/check.py --fetch
```

The first command checks the list and [ledger](headers.tsv) digests and
prints the table. The ledger gives basename, samples and SHA-256 of bytes
0–41. The second checks the result by constructing five-minute read jobs
and comparing first and last dates for each. Expect 58/50 dates with zero
shared and 12/12 deployments with 12 shared. An initial check incorrectly
expected no short tails. Replaying the original one-second rule recovered
the same 187.19991 h as interval arithmetic. The last command requires
curl and network access and compares all headers with the ledger.
