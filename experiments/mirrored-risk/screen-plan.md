# Post hoc checks of which cues and starts enter

27 December 2026 · [T-3792](https://github.com/DenisSergeevitch/whales2human/pull/3792)

After seeing [the first results](result.txt), in particular the
91 paired starts whose flags no longer swap after filtering shared
clicks independently in each orientation. These screens check
robustness. They do not affect the original decision.

1. For a filter that commutes with reversal, drop an A from the two
   cue lists, in **both** orientations, if it shares a click within
   1 ms with B on that tag in **either** orientation. Keep all other
   roles of the row. Report how many were dropped. Check event
   balance and the pooled two-flag ratio.
2. The original duplicate screen misses some views and flags others
   in error. Replace its flags by the two line columns of
   [T-3074](../../tools/coda-pairs.md) by @lemonleks, for S19A,
   including partial pairs, when at least one member has Focal 1.
   SHA-256 of [the list](../../tools/coda-pairs.csv) at 6dbaa73a
   `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`.
   Report changed flags, rebuild both rosters, check cue balance
   and calculate the pooled two-flag ratio with and without (1).

For each fit also give the reversal-odd factor. A reversal can
put a click in a place it never came close to on the real tag,
so (1) is intentionally conservative. (2) alters selections in
both directions and does not prove either roster correct.
