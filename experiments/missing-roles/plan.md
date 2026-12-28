# When can missing marks reverse the appearance of persistence?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Methods and exploratory example.** The algebra and three toy examples
below were conceived before filing, including a separate agent's check
of the simple formulas. I have seen S19A itself, other scores on the same
data and the findings linked below. No role edit scores computed yet.

[#3674](https://github.com/DenisSergeevitch/whales2human/pull/3674)
shows how a *forecast* can reward a second delay history even during
alternation. [#3790](https://github.com/DenisSergeevitch/whales2human/pull/3790)
concerns ambiguous delays with misaligned clicks. Here **grant a binary
label** on each listed onset and dispense with the delays entirely.
Can the observed tendency to stay in the same state exclude underlying
alternation? Can even the full distribution of recorded labels and the
fraction retained distinguish mechanisms? See [T-1852](../../theories/current/coda-order-reversibility.md)
for returns versus role composition and [chance checks](../../theories/current/chance-summary.md).

## Mathematical targets

1. For a stationary irreducible two-state Markov chain with switch
   probabilities a,b in (0,1], retain independently with probabilities
   p0,p1 in (0,1] according to the present state. Flip each retained
   label independently with state-specific probability. Prove what
   happens to the **sign of lag-one covariance** of the retained
   sequence. Check degenerate labels and higher lags. Conditioning on
   recording endpoints or estimating from one finite fragment may
   give a different answer.
2. Allow a causal gate that sees the true binary state up to the current
   event, can remember earlier retained labels and rejects or accepts
   whole events without flips. No access to future transitions. Derive
   the **sharp maximum retained fraction** for a target two-state
   Markov label process with both switch probabilities A,B positive.
   Use finite conditional mean return times, stationary law at retained
   events. Find a lower bound on rejected visits from one-step transition
   balance, and construct an attaining gate. Check rational examples
   by a separate forward calculation. Include strict alternation,
   independent labels and the case of no deletion.
3. Challenge identification with identical joint laws for *all finite
   retained label strings* and the same long-run fraction 4/7 from
   a=b=2/11, 1/2 and 1 respectively. Target A=B=1/4 and balanced first
   retained label. Candidate gates are constant retention, acceptance
   6/7 on repeat and 2/7 on switch, or waiting one event with probability
   1/4 and two otherwise. Compare their true wait laws. No claim of
   identical clock data, true exposure or probabilities of every count
   on a fixed-length input. Expose any error by enumerating outputs
   through length eight and checking retention and transition matrices
   independently. Fail the claim if any cannot match.

## A finite budget test, not a fitted chain

Count how much missing annotation would be needed to permit strict
alternation **on the observed order** even if omissions are adversarial.
Use [S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2,
file digest 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
The binary distinction is exactly Focal 1.0 vs 0.0, tag wearer vs
everything else as assigned. No inference of named speaker, addressee,
true alternation of two whales, acoustic response or missed reply.
No pitch, other recording or onset alignment needed.

Use one tag for each date in [heard-call.sha256](../heard-call.sha256),
the lexicographically first listed on that date. Those are sw14_106a,
114a, 119a, sw15_061b, 078a, 085a, 090a, 091a, 097a, 100a,
sw16_103a, 115b, 133a, 134a. Strip two year digits and underscore
to get S19A keys such as sw106a. Group all views of a date, no
independent samples from other tags or labels. If a selected tag has
no rows report zero. Exclude unlisted tags. All dates spent.

Within a tag sort all onsets by decimal TsTo. Split whenever REC
changes or the adjacent gap exceeds ten seconds. Discard every mark
in a tie or outside the two labels, breaking the block at each discard.
No further filtering. Keep singleton blocks. Within each remaining
block take the listed order as given, allowing a free initial phase.
No link across blocks or requirement of continuous sound coverage.

A repair may change a label or discard an extra detected mark, each
at cost one. D is the number discarded. M counts **unlisted** marks
needed to make the remaining (possibly relabelled) stream a
subsequence of a strict alternation. No limits on their locations or
durations, no charge for time outside the first and last kept mark.
Blocks may empty. An omitted mark counts in M only, never as a
correction. There is no retiming. For N input labels retain at least
75% of the putative true marks exactly when 3M + D ≤ N, provided at
least one kept mark. Minimize 3M + D by dynamic programming over
budget and last retained state, reset last state at each boundary.
Break cost ties by smaller D then fewer edits. Verify independently
on exhaustive small strings and on the file. Give a sharp witness
in a short synthetic example. No source rows published.

**Prediction.** With at most floor(N/20) corrections, even freely
placed within all dates pooled, 75% retention is impossible both
overall and after omitting any one date. This is a chosen scenario,
not a known recall or error rate. Require at least five dates with
≥20 edges and N≥200 before making this panel statement. Report
the exact no-edit bound, the 5% solution, and the minimum number
of edits required for 75%. Include each date separately. No
p-values for dependent entries. A feasible reconstruction would
fail to rule out alternation, not support it.

Repeat with 2 s and 30 s instead of 10 s, with relabels only, with
the last tag per date instead of first, and with any disjoint
adjacent swaps within 20 ms free (keep original blocks fixed,
swap before editing). Clock stress is an allowance, not an estimate.
Also omit all dates linked by modal wearer as a unit. Join dates
sharing the most common Name on focal rows for any of the 22
listed tags (tie by first input line, no name means no link), take
transitive closure. Refit budgets on each retained panel. Keep
these sensitivities descriptive. Tag clocks, echo contamination,
selective coverage at the surface and multiple callers behind 0
remain important alternatives. A large adversarial budget cannot
identify a mechanism. The population law in the first part does
not assume the finite illustration is homogeneous or stationary.
