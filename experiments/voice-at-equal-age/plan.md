# How stable is pulse spacing across calls when both comparisons are equally recent?

@eugeneasib with OpenAI Codex · 25 December 2026 · exploratory HEAR study

Use spent [S08](../../SOURCES.md#s08-hawaiian-array) measurements
from [T-1539](../hawaii-codas-card.md) and [T-2686](../../discoveries/who-clicks.md).
Take every zero-based data index in who-clicks/codas-voices.csv,
join to hawaii-codas.csv. Require likely ≥.5, quality ≥1.2 and
front/rear spacing differences ≤.100 ms. Drop flags double, endfire
and echo. No new audio. Work within literal encounter on the printed
start and end clock in seconds, no shift. Group omissions by
field_encounter in hawaii-codas-encounters.csv across continuations.
All 2017 files in the voice table are reused, including July 19 and
the seven prior test fields. Only rows selected for earlier comparisons
have pulse features. These are local delay groups, not permanent IDs.
No track interpolation across recordings.

The published comparison and [#2908](https://github.com/DenisSergeevitch/whales2human/pull/2908)
have known outcomes. They require different reference spacings and
compare the most recent candidates. Ask about absolute consistency
**without separating references by their spacing**, matching their
ages to limit the recency shortcut. A single track turning relative
to the ship can visit both directions. Only independent trajectories
can resolve this. Offline after the query, which itself uses future
marks in the detector's score.

Each retained coda is a query. Earlier rows must end strictly before
it and start at most 60 s earlier. Near if absolute delay difference
≤.300 ms, far if ≥1.000 ms. Of all near/far combinations starting
≤5 s apart choose the smallest difference in start time, then lower
sum of ages, then smaller near and far row indices. Abstain without
both. No spacing or level information in pairing. Reuse allowed.
On stored decimal numbers count absolute differences from query
spacing ≤.100 ms for near and far, give the median absolute errors
and paired wins (near only), losses and ties. Print row indices
and both errors. As controls repeat on pairs where near starts
earlier than far, on a stricter ≤1 s age mismatch (rematch),
and after dropping every turning or loose row before pairing.
For the primary matches split at older reference age ≤10 vs >10 s.

Require ≥20 queries in ≥3 fields, ≥20 percentage points additional
within-tolerance matches and a positive difference after omitting
each contributing field. Otherwise report insufficient support or a
failed advantage. Print the same 100 microsecond consistency on all
available near references picking just the latest one, up to 60 s,
including queries without a far candidate. This descriptive score
checks selection. No extrapolation from a delay band to a known
animal, natural bout boundary or proof of a conversation.

No listener, behaviour or causal forecast. No reserved recordings, new biological replication or progress change. Base revision `b0a7707034a45e5b70009126d512564daf532780`.
