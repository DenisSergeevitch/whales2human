# What if both names are wrong?

25 December 2026 · @Serouce with OpenAI Codex. Exploratory measurement
audit. This plan precedes all scores of the new test.

[T-2686](../../discoveries/who-clicks.md) gives the matcher the right
source and a rival. On its same 38 Norwegian nights, keeping the query
and one rival fixed while **removing the right source** distinguishes
a recognizable match from a choice that is merely closer. The earlier
all-candidate count also kept the right answer in the list. This
resolves whether a single distance limit can guard against a missing
candidate on these reused encounters. No translation check is sought.

## Decision

Given two reference trains whose internal pulse spacings differ by at
least 0.100 ms, I predict that accepting a query within **0.100 ms** of
either one can keep at least **75%** of genuine queries correctly
assigned while naming a source for at most **10%** of the queries with
the right answer withheld. The radius uses the parent's reference
separation as one fixed tolerance. The recovery floor comes from
its second question. One mistaken acceptance per ten absent cases
is the proposed error budget, not a biological constant.

The primary panel is a later minute. Require ≥50 distinct queries
on ≥3 nights, enough for at least five errors in the budget and to
omit a night with two left. Otherwise unresolved. Pass only if both
rates hold pooled and after removing any one contributing night.
Otherwise retire this precise claim. The second panel, the same
train at a distant receiver, checks whether time passing is necessary
for mistakes. Score it separately by the same rule. It cannot rescue
the primary result. No parameters fitted on another night or species.

## Population and split

Use only the [two derived tables](../who-clicks/README.md) by @gulldan
with Claude, from [Rychen et al., S09 WhaleSonic](../../SOURCES.md#s09-whalesonic),
fixed arrays in northern Norway. Compressed SHA-256, before reading:

- `voices.csv.gz` — `eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1`
- `delays.csv.gz` — `c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5`

Their [original plan](../who-clicks/plan.md) gives click detection and
the direction fit. Start from the tables, without reprocessing sound.
Join by physical row, header line 1. Check time, site and way. Treat
the printed decimals as exact, use the smaller circular difference in
degrees and absolute differences in native units for sound.

Both panels use the same previously examined nights, 20:00 through
03:59 UTC, named by their evening, 21 November–15 December 2023 and
29 December 2023–10 January 2024 inclusive. Keep both groups, all
hydrophones and the hours after midnight together. No development
nights or unused hours. May share animals between nights, and with
the [drifters](../../theories/current/s09-wideband-hear.md). Assume
overlap with [#2882](https://github.com/DenisSergeevitch/whales2human/pull/2882)
and [#2877](https://github.com/DenisSergeevitch/whales2human/pull/2877).
The parent's headline 851/922 far and 2,078/2,473 later, concentration
on three nights, all-candidate scores, split-track audit and table
schema were known. No new sample or replication claim.

## Which comparisons?

A train is one table row. Group by `site` (A or B) and `time` (UTC
Unix seconds at minute centre). As in T-2686 rules 12–16, omit
`share` ≥0.300 as possible echoes. A reading is clear if `quality` ≥2
and `voice` >5.750 ms, with the same suffix on both columns. Never
fill missing readings. Record parent scores as a check, with one
ordered case for every eligible pair and query, strict wins only.

1. **Later.** One query per non-echo train Q with clear pooled
   (unsuffixed) spacing. Try the same site's minute 60, 120, then
   180 seconds earlier, within this night. The correct reference I
   must be the only non-echo train within 2° inclusive of Q there.
   Q must also be the only non-echo train within 2° of I in Q's
   minute. Check uniqueness before filtering on readability. Use
   pooled spacing on both sides.
2. **Far.** One query for each non-echo I and each clear reading on
   that same row at C or the opposite group (B for A, A for B).
   Those readings do not use the reference group's channels. Q is
   that distant reading. References come from I's own site and
   minute, with the site's suffix. Count the two views separately
   but report distinct rows. No tracking or later evidence here.
3. In either panel I must be clear on the reference side. Require
   two further clear non-echo rows J and K from that site and minute.
   All three directions must be pairwise ≥5° apart. Thus the later
   query must be ≥3° from both rivals. Both offered pairs I/J and K/J
   must be distinguishable by the parent's rule, `|I−J|` and `|K−J|`
   in spacing both ≥0.100 ms. **No cut on I versus K**. A search
   cannot know the spacing of a missing source from the list.
4. Keep the first minute with an eligible ordered (J,K). Within it
   take the lexicographically smallest (angle I to J, angle I to K,
   J line, K line). Never choose by the query's distance to a voice.
   Report losses at the successive screens, counting each potential
   query at its deepest step over the allowed minutes. As a check
   also report the fixed rule over every eligible combination of
   minute, J and K, a descriptive count with repeats.

For the parent recount omit our uniqueness, third-train and tie-breaking
rules. Later use every non-echo clear I within 2° of Q at those lags
and each clear non-echo J in I's minute ≥5° from I and ≥3° from Q.
Far use every clear reference pair ≥3° apart, Q available for I.
Keep the 0.100 ms I/J separation in both.

## What the matcher sees

At the end of Q's minute, give it only the two reference readings
and Q's scalar measurement. Directions label the answer externally.
Each query is scored twice. Let i,j,k be its distances to I,J,K.

- With I/J count a correct name if i < j and i ≤ radius. A tie
  gives no correct name. Also report strict wins with no cutoff.
- With K/J an accepted match is false if min(k,j) ≤ radius, including
  tied matches. Neither offered direction is the target. Count both
  decisions right together when i ≤ radius < min(k,j).
- For **any one global radius** on this panel, let m = floor(N/10).
  Take the (m+1)th smallest absent distance min(k,j). Require distances
  strictly below that value. This gives the most correct names possible
  under the budget because any larger acceptance set breaks the cap.
  This is a hindsight bound, not another test. Also count how many
  queries could succeed on both tasks with a separate radius each
  (i < min(k,j)). For later queries repeat both bounds and the uncut
  choice with `gap` (seconds) and `level` (dB) on exactly these rows.
  Those measures have no separate far measurement.

Report per-night counts, equal-night means, leave-one-night ranges,
and omit the three previously dominant nights together (25 November,
6 and 8 December). No independent-click intervals. Split by whether
I and K differ by <0.100 ms. Show fixed rates and the pulse bound for references
≥20° apart pairwise and for triples passing the parent's
[split check](../who-clicks/split.py) on all three pairs: ≥4 common
hydrophones with finite delays per pair and no three on which the
between-row delay differences span ≤1.50 ms. These are sensitivities
only. Give line locators for both kinds of error.

Bearings use arrival times separately from the score. The same clicks
enter both measurements. Group clocks can disagree by milliseconds,
and the direction fit assumes one depth and distance. Direction drift,
split tracks, similar-sized whales, multipath and weak pulses remain
rivals. This asks whether a listed **direction** should be accepted.
A withheld track need not be a new animal. No known caller, recipient,
hearing time, behavior, silence or causal response is claimed.

Run `python3 -I experiments/missing-candidate/run.py --details` and
`python3 -I experiments/missing-candidate/check.py`. Rebuild eligibility
and scores separately and check the cutoff bound by enumeration.
