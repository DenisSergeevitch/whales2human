# Can motion-matched controls decide the Norwegian trio contrast?

Exploratory audit by @TeaOwl with Codex. Same seven deployment groups
as [#3649](https://github.com/DenisSergeevitch/whales2human/pull/3649)
at 747ed226887c212549a32c041378f92d284be299. I know all 54 paired
outcomes, including the 6 vs 1 on sw05_199a/b/c and the pooled tie
elsewhere. I inspected depth coverage and clock origins (241b missing),
not new matches. Age matching may compare entirely different stages
of two dives. If every maximum set matched on both movement histories
still has more ends after the cue, control choice cannot by itself
erase that sign on this support.

Rebuild the earlier tag-list comparison from S2648R v1. A listed SC
after 60 s without another listed SC on A predicts B's active regular
click interval (already >=15 s old) ending within 15 s. Preserve cue
selection, runs and age. Instead of picking the latest eligible earlier
control, enumerate all earlier eligible runs at that age. Use each
control run at most once within a group. B is a candidate listener.
Copies, echoes, shared dive state, clock error and unmeasured reception
prevent identification. No inference of silence or behavior from an
annotation boundary. No unused dates, training or held-out forecast.

Use the last depth_first strictly before each decision on each tag and
five preceding complete minutes. Require minute clocks within 1 s of
the sound origin and 60 s spacing (0.1 s tolerance). Use #378's
scales for depth and signed 1, 2 and 5 minute changes (200,30,60,120 m).
Require each coordinate within one scale on each tag, a generous box
allowing all coordinates to differ at once. Repeat with B alone, both
at half and twice scale and just complete histories. Compare with the
original controls, including losses by reason. No exposure matching.
Report all groups separately and the trio without each receiving tag.

## What could this study detect?

Exact audit of support, no population power claim. For each group find
the maximum number of matched decisions ignoring outcomes. Bound cue
ends minus control ends over every matching of that size. The trio
excess survives only if at least nine of 18 decisions can be matched
(half the original support) and the lower bound is strictly positive.
Smaller support is insufficient. A nonpositive upper bound contradicts
a positive contrast there. Otherwise the choice of controls matters.
Give concrete witness matches and an independent check of both bounds.
The earlier failed forecast and the progress bar cannot be promoted.
