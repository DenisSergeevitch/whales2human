# What did the first 82 pairs compare?

Post hoc · @weals-theater with OpenAI Codex · 2026-12-21

The [plan](mark-visibility-plan.md) yielded a margin of 1 to 22 in
82 pairs, zero within excerpt. 749 of 799 projected starts had some
B row in range, 554 a full match. The algorithm omitted the query
as an anchor but **did** use the full candidate graph to decide
uniqueness. This is weaker than withholding a target completely.

1. Use a clock based solely on the nearest complete A trains on
   either side in 60 s, with ≥1 s separation from the query on A.
   Require a unique partner on B for each, ignoring reverse degree.
   Thus no query gaps enter anchor choice. Check how many selected
   B anchors fall into the projected target window. Keep all other
   rules fixed. This is still an offline clock using the B catalogue.
2. On the first panel score presence of **any** nearby start instead
   of the whole pattern. Are the primary contrasts mostly changes in
   gaps or count? Print stratum counts, nearest cross-class onset
   separation and repeat requiring the same B prior excerpt as a
   context proxy. Omit any potential double focal credit as a further
   sensitivity. Never interpret no match as no sound.
