# Could interleaving persistent callers produce the pooled count returns?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Post hoc after the [role comparison](role-plan.md).** On the common
three Dominica dates the pooled excess is 13.95 points (repeat removal)
and 8.90 (strict), or 12.84 and 5.42 also holding role-specific transition
counts. In the wearer alone it is −0.56 and −1.06. An alternating schedule
of speakers, each repeating its own count, could yield a pooled excess
without any coordination of the forms. I have seen role and recording
counts. No phase calculations yet.

**Keep the same date masks as the role comparison.** Use the eight
matched dates for repeat removal and the three matched dates for strict
collapse. Repeat the former on the three common dates. Also show each
date and the combined score after dropping sw061b, the largest date.
Forward ordering only. No new filters on the compressed counts.

**Breaks.** On each chosen S19A tag, sort all rows by finite TsTo then
input order, checking times are present. Use the first plan's count
and gap validity, breaking on any dropped row. Split before a change
of REC, before a start >10 s after the preceding pooled start, or
before a wearer start >10 s after the previous wearer start in that
block. Never rotate or score triples across a break. Keep even short
or single-role blocks. Report any loss of triple opportunities. Roles
and the exact sequence of onsets stay fixed.

**Reference.** In each block independently, keep every nonwearer's
actual counts in its slots. Place the wearer counts back into all wearer
slots in the same circular order, drawing the starting point uniformly.
Include the unchanged order. One choice if no wearer. Do not move
times, exchange roles, move a coda across blocks or condition on the
new length. Reapply the count collapse within each block after each
placement. This keeps the wearer's serial structure except for the cut
point. It may break a link to local time, movement or call duration.
This is a reference for marks, not a physical reconstruction or an
assumption of random phase in nature.

**Exact calculation.** Count returns K and triples L in every rotation,
then convolve their joint histograms across blocks. Report observed K/L,
the ratio of expected counts and the fraction of allocations with a
ratio at least as high as observed among allocations with L > 0. Show
undefined if observed L = 0. To diagnose an immobile comparison, report
blocks varying (K,L), the largest attainable ratio and its mass
(the smallest possible inclusive upper tail). If the observed ratio
equals the maximum in a locked comparison it is no evidence for
coordination. No new pass/fail rule. A low tail in a date with drift
does not establish exchangeability, caller identity or response.
