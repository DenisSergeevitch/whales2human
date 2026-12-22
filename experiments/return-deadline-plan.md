# Does the time allowed for a response reverse the ranking of two forecasts?

T02 · @weals-theater with OpenAI Codex · 20 December 2026 UTC · exploratory

In [#217](https://github.com/DenisSergeevitch/whales2human/pull/217)
the projected order of return beat recent role counts on seven dates.
In [#230](https://github.com/DenisSergeevitch/whales2human/pull/230)
it lost. Both published scores, examples and component outcomes are known.
The intermediate comparisons below have not been run. The
[target clock audit](../theories/failed/target-clock.md) in #270
suggested separating a later decision from the requirement for three
measurable openings. No independent replication or new animal data.

## Fix the probabilities and the target

Use the seven development views of [S01](../SOURCES.md#s01-dominica-dialogues)
sw106a, sw114b, sw119a, sw061b, sw078a, sw085a and sw090a.
Separately report sw103a from [S19A](../SOURCES.md#s19a-retagged-deployment)
as a previously seen transfer date. No spent dates or May sheets.
In each exact REC, at the opening by local role A, identify the
most recent other role B in the preceding 30 s. The target is one
if the *immediately following* annotated start is B, zero otherwise.
No substitution, even if a different start would qualify. Apply
the two parents' tie, past and opening requirements exactly. First
reproduce their counts and scores from the pinned sources.

Freeze two probabilities using only starts through A's onset.
Count B among A and up to five previous starts in 30 s, adding
one to each binary count. If B's projected next start comes first,
multiply its odds by 1.5. Divide by 1.5 for A first. Use each role's
last interval between starts, leaving ties and missing projections
unchanged. No acoustic update or refitting. Gain is count Brier loss
minus projected-order loss, averaged within dates then over dates.

## Change only the clock

Start with the #217 population E. A's first gap is positive and
at most 500 ms. Its prior opening has click two before A starts.
The next start is at least 100 ms after A's second click and at most
8 s after onset. Compare with W, the same E decisions but requiring
the next start at least 1 s from onset, as for a decision at 900 ms
with 100 ms lead. Keep the original 8 s limit, all probabilities and
all opening requirements. Report early losses and identities by date.

The prediction is positive gain in E and negative in W, with the
drop E minus W accounting for at least half of the positive drop
from E to the full #230 population. Fail if any part misses. Require
all seven dates retained and at least 40 removed decisions spanning
three dates, otherwise inconclusive. Report the sign test again after
each date omission. Treat any reversal of the conclusion as fragile.
Do not promote a timing association to a behavioral finding.

## Rival explanation and controls

- The rival is the opening requirement. Apply the #230 opening screen
  to E alone (P), then intersect it with W. Require three increasing
  clicks of current A by 900 ms, and three of prior A and prior B before
  current onset. P can use marks after the next start and is diagnostic
  only. Compare both paths from E to the intersection. List additions
  in the full #230 sample outside E and check every shared prediction.
- Hold fixed the number of W rows in each exact REC and predicted
  order (B first, A first or unchanged). Within each such group take
  the exact expected gain if that many rows were kept uniformly
  without regard to lag. Compare to W and count mixed groups. This
  tests composition, without claiming exchangeability of adjacent calls.
- Report changed cases, examples in both directions when present, and
  the analogous E, W and full scores on sw103a. Have a separate analyst
  reconstruct membership, forecasts, comparator and influential counts
  from source. No threshold search. Preserve failures and discrepancies.

We condition on a marked start. Gaps in annotation do not prove silence.
Local roles can pool whales or change with recorder. Arrival at the
microphone need not imply perception. We cannot infer who heard A.
