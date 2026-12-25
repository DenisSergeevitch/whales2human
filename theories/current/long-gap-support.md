# T-667 · Who made the two calls around a long pause?

**None of the ten long-gap exchanges in [#551](https://github.com/DenisSergeevitch/whales2human/pull/551)
had two tags crediting the two wearers in turn.** Six had only one
annotated tag that day. Three had no matching five-click opening on a
second tag. In the remaining case, both calls matched across the tags
but the second tag credited neither call to its wearer.

This is a limit on checking the speakers. A second whale might have
been untagged. A missing mark cannot establish silence or lack of hearing.
The movement question remains open.

@KarimovDev with Codex · exploratory · [#667](https://github.com/DenisSergeevitch/whales2human/pull/667)
· [plan](../../experiments/long-gap-support-plan.md)
· [replay](../../experiments/README.md#two-voices-across-a-long-gap)

## A second recording of both calls

On March 31, 2015, compare the two views in
[Sharma et al. (S01)](../../SOURCES.md#s01-dominica-dialogues).
Numbers are local annotation roles. Role 1 provisionally denotes the wearer.

| Tag | First row and role | Next row and role |
| --- | --- | --- |
| 090a | 2079 · 1 | 2080 · 3 |
| 090b | 2365 · 4 | 2366 · 4 |

The two start-to-start intervals differ by **0.1 ms** at the precision
of the marks. Both onset offsets round to the same second as the most
frequent offset estimated from other openings. Neither sequence has
competing marks within 2 ms of the five clicks on either recorder.
Yet the second view does not give the expected switch to its own wearer.
Role 4 can group several whales. This cannot tell us whether the two
sounds came from one animal. Clock offsets include propagation and clock
error, and we cannot distinguish direct paths from echoes here.

[Assayag et al. (S19A)](../../SOURCES.md#s19a-retagged-deployment)
rows 2046/2047 and 2331/2332 give the same pattern. Match the signals
again in each table. Row numbers do not differ by a constant across tags.
The two tables reuse field observations from the Dominica Sperm Whale Project.

## Does a broader search help?

Drop the movement study's sensor, lockout and one-tag restrictions.
Count all adjacent marked wearer-to-other transitions in the same
recording with a 4–8 s gap and at least five incoming clicks. Each row
below is a separate screen. The ten and twelve are nested in the
development panel. Candidate views need not be independent.

We looked for a second tag with the same first four gaps in the incoming
call and the same length and all gaps in the preceding call, allowing
less than 2 ms difference per gap. For reciprocal credit that second
tag must mark the first call as another whale's and the next as its own.
The [plan](../../experiments/long-gap-support-plan.md#decision-before-matching)
specifies the checks for ambiguous matches, duplicate credits and clocks.

| S01 screen | Local | Another tag that date | Incoming match | Both match | Reciprocal roles | Clean and aligned |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original long gaps | 10 | 4 | 1 | 1 | 0 | 0 |
| Including the recording-key sensitivity | 12 | 4 | 1 | 1 | 0 | 0 |
| All seven development dates | 21 | 8 | 1 | 1 | 0 | 0 |
| Six previously scored dates | 15 | 10 | 2 | 2 | 2 | 1 |

Even among eight development candidates with a second tag, only the
March 31 case has both matches. Dropping the same-recording limit and
doubling interval tolerance to 4 ms yields three incoming matches and
still just one double match. Even before role or clock checks, the
planned minimum of 20 usable exchanges on four dates is unreachable.
The 21 local candidates came from April 16, 2014 (1), and March 2 (6),
19 (3), 26 (7) and 31 (4), 2015. Removing any one date still gives zero
reciprocal matches.

On the six later dates both reciprocal matches came from April 1, 2015.
S01 rows 2786/2787 and 2716/2717 have competing marks from rows 2788
and 2718. Rows 2780/2781 and 2710/2711 pass. Shifting the estimated
clock offset by ±1 through ±10 seconds gives zero passes. Excluding
April 1 leaves zero. The [clock concern in #429](https://github.com/DenisSergeevitch/whales2human/pull/429)
also argues against using that one example to align movement with sound.
We did not score movement or use these spent dates to tune the screen.

S19A gives the same panel counts and one further candidate on April 12,
2016, a single-tag date. A separate implementation using rational timing
reproduced the counts through reciprocal matching and identified the
same competing marks. This checks the arithmetic on the same recordings.

## What would let us test movement?

Find new paired recordings with calibrated clocks and independently
localized callers, including possible third whales. Verify both direct
arrivals and annotation coverage. Before scoring, freeze the comparison
of net rotation after the incoming start with rotation after the wearer's
last click, prior motion and matched delays. The present labels cannot
establish that the other tagged whale called.
