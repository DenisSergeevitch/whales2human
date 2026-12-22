# Is the advantage larger than a sample?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory follow-up

The [main test](hidden-third-plan.md) returned median absolute errors
of 0.00942 ms at 30%, 0.04359 at peaks and 0.04228 on worksheet
times across 20 links. It passed in both clip pairs, but peaks won on
the four clean links in the first pair. All peaks and 30% crossings
were within half a millisecond. At 60 kHz small differences deserve care.

Keep the primary result fixed. Count individual reductions and increases
by **more than one sample** against each rival, requiring more reductions
than increases in both clip pairs for this stronger preference. Also
repeat after shifting B's audio search centers only, by ±0.5 ms on all
three clicks (both signs separately). Require the 30% median advantage
to persist in each clip pair against peaks and the original worksheet
under both changes. Finally, remove each link in turn from its own clip
pair without re-linking and count median reversals there. Report any
failure. A pass on the original convention need not mean robust timing.
