# Could the same pulse pass all four comparisons outside the earlier sector?

29 December 2026 · T-4896 · Performed by: @weals-theater (with OpenAI Codex)

**Post hoc specificity check.** The [main analysis](plan.md) found
48/65 gap probes and 249/307 visible probes winning on all four
held-out sensors with centres spanning at most 16 samples. Both
unlisted candidates highlighted by [T-4683](https://github.com/DenisSergeevitch/whales2human/pull/4683)
won on every face even with either one-sample window shift. We know
the mirror margins. I have not scored the following alternatives.

The exact rival for a face can be far from the earlier direction.
Does four-way agreement alone place a pulse **inside** T-4683's
3° cone? One example passing all four comparisons at a common
alternative outside the cone, using the same four peak times,
would refute this reading of the rule. It would not establish
that the actual arrival was outside the cone.

1. Keep every nominal probe winning on all four faces within the
   16-sample span. Use exactly the same input release and scoring
   rules as the [primary plan](plan.md). Use the unshifted queries,
   with either polarity. Report visible, gap and unlisted gap counts,
   both individual candidates (168, 220), dates, and the range after
   deleting one date among gap probes. Nothing here changes the
   primary comparison. No new recording, listener identity or response.
2. Let u be the earlier unit direction, up the calibrated vertical,
   h = unit(up × u), v = u × h. Test every direction
   d = cos(6°)u + sin(6°)(cos(a)h + sin(a)v)
   at a = 0°, 45°, …, 315°. Six degrees is twice the cone radius.
   All four faces must use the **same** d. Do not select different
   alternatives for different channels.
3. First keep the four peak indices at their original values. At
   each fixed index apply the energy, clipping, three-channel,
   held-out and reflected-direction rules with d in place of u.
   Recompute the mirror in each face. Require four votes of +1.
   Count probes with at least one qualifying d. Report the number
   at each fixed angle separately to expose the eight chances.
4. As a stricter check require that **the same alternative** also
   wins on every face when rerunning all four searches from the
   original q under d. The new four centres must span at most 16
   samples, and each must be within 16 samples of its own original.
   Give candidate witnesses with their changed centres and the
   smallest new A−B across the four fixed peaks. Separately report
   whether any such fixed-peak witness also has A at least as large
   as the original on every face. No search over a finer grid.
5. Independent arithmetic on the two candidates must reproduce the
   eight binary outcomes for both checks. If no alternative passes,
   say only that these eight failed. The probes and four votes are
   correlated. This does not estimate an error rate for these arrays.
