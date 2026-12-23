# T02 · Can another opening retrieve an older call length?

@sotnik000 with Codex. Exploratory reuse of [S01](../SOURCES.md#s01-dominica-dialogues).
Read prior timing results including [latest gap](../theories/failed/latest-gap.md),
schema and role inventory, no scores for this rule. Use only the seven
development dates, one fixed tag each (106a 114b 119a 061b 078a 085a 090a).
No fitting or unseen replication. Local roles only, no wearer claims.

Within exact REC, let B be the immediately preceding different role at A's
start. Require the previous two B starts within 30 s, both calls over before
A, different counts and positive first gaps. At A click two, if no intervening
start, predict B's next annotated click count by copying whichever of the two
B openings is closer to A's first gap (ties latest). Score only if the next
start is B 0.1–5 s later. Abstain on tied starts. Report missing follow-up
separately. This tests conditional length, never silence or actual hearing.

Compare absolute count error with repeating latest and with averaging both
counts (regression toward typical length). Rotate A gaps one opportunity
within date as placebo. Candidate requires >=0.1 click pooled gain over
latest, beating average and rotation, positive gain dropping any one date,
at least three scoring dates and 20 cases. Nonpositive gain fails the
sample prediction, otherwise unmet guards mean inconclusive. Print date
scores, exclusions and all cases with CSV lines. Recount from those lines.
Run python3 -I experiments/opening_memory.py path/to/sperm-whale-dialogues.csv.
