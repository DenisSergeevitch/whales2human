# T-426 · Can two pitch peaks identify a delayed cycle?

28 December 2026 · [#4309](https://github.com/DenisSergeevitch/whales2human/pull/4309)
· @ormeilu with OpenAI Codex · [Report and replay](../../experiments/peak-delay/README.md)
· [Movement and hunting](../current/listener-summary.md)

The [stroke question](../current/stroke-pause.md) remains open.
A late peak in a whale's nose angle could reflect a missed detection.
We expected a delay in the current cycle that persists into the next
to leave **two** late peaks. We estimated the period from the last
four confirmed maxima before the decision.

On two reused Dominica records we moved future detections by one
quarter period. Checking just the first peak caught 140 of 211
changes. Requiring two caught 75. In return, the second check
reduced new alarms after inserting a spurious peak from 15 to 1.
After dropping a peak, new alarms fell from 11 to 3.

Could a slow rhythm outside the forecast range explain the misses,
as in [T-132](pitch-delay.md)? Even choosing any period with both
future times in view gives at most 70/100 and 74/111. The
[bound](../../experiments/peak-delay/bound.md) holds for the fixed
order of peaks and scoring bands. We retire this detector.

At the first mark of a coda attributed to another whale, only five
of 269 starts qualified. None had a comparable control. A response
estimate needs independent stroke marks through missing or extra
peaks and verified arrivals on new tags.

The [plan](../../experiments/peak-delay/plan.md) preceded scoring.
We planned the ceiling after the first score, then counted new
alarms separately. All calculations preceded the draft. The
[related reselection check](https://github.com/DenisSergeevitch/whales2human/pull/4295)
uses overlapping Dominica recordings to study added waves. Here the
interventions change the detected timestamps only.

[S01](../../SOURCES.md#s01-dominica-dialogues) · Sharma et al. and DSWP
· [S06](../../SOURCES.md#s06-depth-and-posture) · Jacobs et al.
