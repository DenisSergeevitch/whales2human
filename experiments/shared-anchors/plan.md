# Can calls missed by one tag explain every repeated caller?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Question

[Two incomplete lists](https://github.com/DenisSergeevitch/whales2human/pull/4005)
can leave switching unidentified. The [one-list repair count](https://github.com/DenisSergeevitch/whales2human/pull/3974)
asks when an excess over chance disappears. [#4299](https://github.com/DenisSergeevitch/whales2human/pull/4299)
compares local names on linked Dominica calls. I reuse those dates to
ask a different question. **Between two calls shared by both tags,
could every consecutive source change if no call escaped both lists?**
A positive minimum of necessary repeats even after interleaving all
unlinked marks would rule out that explanation under stated conditions.

This is an exploratory test of a strict extreme, not a population
estimate of excess switching. No independence of detection, fitted
model, prediction time, identified recipient, response or new encounter.
Linkage is retrospective. I know the above reports, the shared-link
inventory and earlier work on these tables, including the role-pooling
question in [#4407](https://github.com/DenisSergeevitch/whales2human/pull/4407)
and the [one-view overlap check](https://github.com/DenisSergeevitch/whales2human/pull/4275).
No counts for these intervals or this comparison have been calculated.

## Inputs and selection

Use [S19A](../../SOURCES.md#s19a-retagged-deployment) from the Dominica
Sperm Whale Project via Assayag, Gero, Paradise and Diamant at aab40e2
(SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`)
and [@lemonleks's paired marks](../../tools/coda-pairs.md) from
725a7f809c655946ec1c5c8a3c648e3d07264eee (SHA-256 after CRLF to LF
`61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`).
Use exact decimal seconds. No raw marks or names redistributed.

1. Parse Date as day, month, year split at slash or hyphen with
   מרץ and מאי interpreted as March and May. Trim text fields. Verify
   the 461 S19A links by CSV line (header 1), tags and dates. Require
   all rows to have a date and a start. Within date and Tag sort all
   rows by TsTo, then line. No row is deleted before finding neighbors.
2. A usable row needs a unique start in this list, Focal 0 or 1,
   REC and Bout nonblank, positive Duration, integer nClicks from 3 to
   41 with all nClicks−1 ICI values present and each ≥.015 s. Take
   span as the larger of Duration and summed active gaps. As in
   [#4402](https://github.com/DenisSergeevitch/whales2human/pull/4402)
   exclude days 78 and 91 of 2015 for clock breaks and the 25 late
   Focal 1 marks questioned in [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389).
   Find their unique tag by 50 Focal 1 in total, and 25 Focal 1
   plus 34 Focal 0 at or after 30,625 s. Stop on any failed check.
3. On each date, consider every pair of linked tags. A usable
   **anchor** is a registry link with two usable endpoints, neither
   repeated in another link within that pair, part zero and click_twice
   empty. Choose the pair with most usable anchors, breaking ties by
   lexically first sorted tag pair. Call them A and B in that order.
   Ignore other tags. Rechoose under each sensitivity rule unless the
   rule acts only on whole intervals.
4. An interval needs two usable anchors consecutive in the same order
   on **both** linked lists, including all registry endpoints in the
   adjacency test. On each local list, all intervening rows must
   also be usable. From first anchor through last, require constant
   REC and Bout separately on each side. Each anchor's span must
   be separated from the other anchor and all interior marks by
   **more than .001 s** on its own list. Use end to start, no maximum
   wait. Interior marks may overlap each other. No constraint between
   separate chains of adjacent intervals. Count a shared endpoint of
   two consecutive intervals only once in the error budget.

## What a completion must respect

Suppose two different wearers. A correct Focal 1 mark requires its
own wearer's source, while 0 rules that source out. Other voices are
unrestricted in number. They can differ on every occasion. An error
is one changed Focal bit. A shared anchor must represent one call.
Two positive claims there cost at least one error. Denote the number
of such anchors on retained intervals by E0. A corrected anchor keeps
one source in both neighboring intervals. Keep the anchors and the
membership of every interval fixed.

Allow every order of the interior marks and even any extra pairings
of opposite-list marks within one interval. No mark may be used twice
on one side. This removes timing and propagation assumptions inside
the interval. Supply any number H of extra starts missed by **both**
recorders strictly between anchors. No minimum duration or time fit
for them. Require **different sources at every adjacent position**.
The unlimited-voice model is deliberately favorable to this condition.
It does not require the marked order to be physically feasible.
Within-list splits, echoes counted twice, broken anchors, moving
marks across anchors or different tag attachments would be other
explanations and are outside the error model.

Minimize H at each upper budget E of label errors. Equivalently,
minimize the number of repeated-source adjacencies before inserting
unheard calls, since one new source per repeat suffices. I expect
that extra pairings cannot help in this relaxation. Any one shared
interior mark has at least one true non-wearer entry on its two
sides. Split that entry into its own fresh source. Also test whether
introducing a new positive claim can ever be necessary. Derive and
check the exact minimum when the two endpoint sources are fixed.
Then combine adjacent intervals by keeping one common endpoint choice.
Prove any shortcuts and compare to direct enumeration on tiny examples.

## Decision and controls

Predict that **at E0 at least two dates still need an extra start
missed by both tags**. Require at least three dates with two or more
intervals each and at least 30 intervals overall, otherwise call
support insufficient. If supported but fewer than two dates require
anything, retire the prediction. Report per-date ranks, exclusions,
anchor conflicts, H at E0, H allowing one further error, the least
extra errors for H=0 and the complete pooled frontier. Drop the
largest date by number of intervals (earliest on ties). These are
bounds on a finite archive, no population p-value. Report separately
the worst loss of the E0 minimum on deleting one anchor and both
incident intervals, recalculating E0 on what remains. No joining
across a deletion.

One change at a time: require both anchors marked usual_rule in the
registry, restore the 25 late marks, remove day 61 of 2015 affected
by unlisted clicks, reject intervals with any double positive
anchor, use unique start order without the separation requirement,
or reject intervals where two positive claims on one list overlap
or touch. As a stronger ordering control preserve the interior start
orders on both lists, allowing any interleaving, and compute H at E0.
Check a case with no extra voices too, restricted to the two wearers,
no extra pairings and otherwise arbitrary interior order. In that case
each equal-bit anchor costs one error to make complementary claims.
Use that minimum budget. Neither control changes the primary decision.

Programs will take the original CSV as their argument and check both
hashes. Check small synthetic cases and independent derivations of
the bounds. Disagreement blocks the affected calculation. A positive
bound would force a disjunction among genuine repeats, missing calls,
wrong assignments and failed assumptions. It would not tell which.
