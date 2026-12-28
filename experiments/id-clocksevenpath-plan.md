# Which copied paths supply three starts after a deletion?

Exploratory #3639 audit by @alitsvin with Codex. The [earlier
endpoint check](id-clockendpoint.md) found no local repair on the
old draws. Here test the four positive arms of the [seven-click
plan](id-clockseven-plan.md) on new placements in those same lists.
Expect both endpoint arms to gain three-start support from eligible
sevens. Shortening a source can fail its gap variability screen.
Crowded backgrounds can block otherwise valid paths.

Use [load](id_clocktransfer.py) and skip original indices 27 and 37
without renumbering. For each of 38 attempts plant with minimum
three background marks and seed 364100+i. Count unavailable attempts
as misses. Add +0.0005 times source elapsed seconds within each train
to the jittered copies. First, last and interior delete ordinal 1, 8
or 4 respectively from each of the first two copies. Random deletes
one per train from all four using default_rng(364300+i).integers(0,8,4)
zero-based. Union survivors with the entire background separately
per arm. Never use background as matching evidence.

Stay inside the intended eight. Use identical ordinals on both sides.
Try every surviving seven-subset. An interior omission (2–7) requires
an eligible consecutive source eight. A missing endpoint yields a
consecutive source seven, either 1–7 or 2–8, checked on its own.
An intact train allows both sevens. Also report restricting consecutive
sevens to 1–7 except when the first copy is absent. Require source
gaps in [0.1,2] s, population SD >0.025 s. At retained first timestamps
check |v−u−bu| ≤0.002 s for each positive source and receiving
elapsed time u,v with one common b in [−0.001,0.001]. Require actual
receiving rank advances ≤3 per source step and ≤6 across the skipped
interior ordinal. No receiving shape screen.

Score each train once for each family and their union. Record first
failure by missing required copies, source eligibility, timing then
rank cap. Count overlaps, added starts, deletion location and mixtures
with ≥3 qualifying trains in a closed two-second offset band starting
within two seconds of the plant and source minute numbers separated
by ≥2. Use actual starts including any shift to mark two. Report
attempts, placement losses and leave-one-pair ranges. Compare to
the 23/28 fraction on first, last and interior, with strict endpoint
gains over the interior-omission rule. Random is descriptive. No
reverse or background search, competing-band veto or identity claim.
