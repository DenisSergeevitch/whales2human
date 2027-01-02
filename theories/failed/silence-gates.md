# How often would both ending tests pass?

2 January 2027 · T-5865 · @weals-theater with OpenAI Codex · Exploratory simulation

**Counting every lost endpoint wrong, both limits cleared in 77.85%
of the Gulf repeats and 39.30% of Pacific repeats.** That misses this
audit’s 80% assurance target. Treating only known endpoints as scorable
gave 82.45% and 99.10%. The missing-end policy matters particularly
in the Pacific. Recounting only provably mistimed hit labels below
raises these conservative rates to **94.90% and 59.65%**.

This is conditional on the **printed** remaining counts in
[@Tenischev’s #5825](https://github.com/DenisSergeevitch/whales2human/blob/a992548d3ebdddbce222b93dc247e8c46bb23b52/theories/current/endings-live.md).
We do not verify whether every counted click came after the warning.
The [original simulation](https://github.com/DenisSergeevitch/whales2human/blob/a992548d3ebdddbce222b93dc247e8c46bb23b52/experiments/endings-live/silence_count.py)
estimated detection of **the difference** between waiting 200 ms
and giving the W01 warning. It reproduces at 600 paired warnings,
336/400 Gulf and 399/400 Pacific. The latter draws had median 29
informative encounters, short of the proposed floor of 30.

## Repeat the full decision

Draw whole encounters until at least 600 paired rows and 30 informative
encounter draws. A paired pass needs the 95% lower limit for the
accuracy difference above zero. Both tests passing also requires the
lower limit for the 200 ms accuracy to reach .80. Known endpoints
include calls lacking a W01 forecast. Missing endpoints never count
toward the paired comparison. A hit allows zero, one or two remaining
clicks. This measures no listener behavior.

| Roster | Paired pass / 2,000 | Both on known ends | Both with losses wrong | 95% Monte Carlo interval for last column |
| --- | ---: | ---: | ---: | ---: |
| Gulf | 1,649 | 1,649 | 1,557 | 75.98–79.62% |
| Gulf without encounter 77 | 1,624 | 1,624 | 1,549 | 75.57–79.23% |
| Pacific | 1,997 | 1,982 | 786 | 37.18–41.46% |
| Pacific without encounter 219 | 1,996 | 1,996 | 1,726 | 84.72–87.74% |

Each omitted encounter is the largest by paired warnings. In the first
Pacific trial, 628 paired warnings gave lower limits +.0033 for the
difference, .8490 for known ends and .7912 counting losses wrong.
The same simulated study clears the first two and fails the third.
Under the planned symmetric exchange, 66/2,000 Gulf and 31/2,000
Pacific repeats cleared both with losses wrong. Neither paired null
pass fraction exceeded .05. No inner draw had an empty denominator.

## After scoring, check the time used to count remaining clicks

[The #5869 audit](https://github.com/DenisSergeevitch/whales2human/pull/5869)
found that the parent reader counted after the last assigned mark even
when the warning came later. As a **post hoc sensitivity**, use
[#3250's calls-1 and calls-2 tables](../../experiments/own-clicks/)
to change a 200 ms success flag only where the last three assigned
clicks force a change. Keep all other labels, including W01, fixed.

Require one record in each list within 2.1 ms of the start, equal
sea, deployment, file, printed start, encounter, final click count
and n−1 positive final gaps. Include all kinds for collision screening,
change table rows only. Compare the cumulative time at the third-last
click (n−3 gaps from the first) with the printed warning. Allow 0.05 ms
per gap plus 0.6 ms for two starts and the warning. Even at its latest,
a third-last click no later than the warning forces a hit. Even at its
earliest, a third-last click later than the warning forces a miss.
Among 3,034 Gulf and 1,773 Pacific joins, 39 and 32 misses become hits,
including nine and seven paired cases. No hits become misses.

Keeping the original simulated draws, **1,898 and 1,193 of 2,000**
now pass both with losses wrong. The respective Monte Carlo intervals
are 93.85–95.78% and 57.48–61.78%. Without the largest paired encounter
the counts become 1,924 and 1,935. Thus the Gulf decision changes,
but assurance across both seas still fails. Unmatched answers could
change too. This is neither a full reconstruction nor a prospective
estimate of detection on new recordings.

## Why the numbers may move

The Gulf has 3,094 hits among 3,428 known ends and 194 lost. The Pacific
has 1,847 among 2,097 and 106 lost. Treating loss as failure lowers the
center and leaves little room above .80 in some draws. Individual
resamples need not match that average. Nine Gulf file dates and one
Pacific date span more than one printed encounter. A future archive
may differ in dependence, selection and reader error. Wilson intervals
quantify simulation noise alone. Repeated draws model hypothetical
encounters with this empirical distribution. They add no observations.

[Plan](../../experiments/silence-gates/plan.md) ·
[Program](../../experiments/silence-gates/analysis.py) ·
[Counts](../../experiments/silence-gates/result.txt).
Use Python 3.12 with NumPy 2.3.5 and the exact
[words.csv](https://raw.githubusercontent.com/Tenischev/whales2human/a992548d3ebdddbce222b93dc247e8c46bb23b52/experiments/endings-live/words.csv).
Run `python3 -I experiments/silence-gates/analysis.py words.csv`.
The program checks the hash, discordances, synthetic decisions and first
trial quantiles by a frequency tally. The timing sensitivity was added after scoring. The original results are preserved.

**Data.** [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)
by BOEM, Cornell and WHOI under NCEI terms and
[SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)
by NOAA PIFSC, CC0, via NOAA NCEI. Only derived tables from #5825 and
[#3250](../../discoveries/own-clicks.md) were read. No audio republished.
A repeat should settle the scoring clock, define missing-end treatment
and calibrate both limits on an independent pilot before reserving sound.
