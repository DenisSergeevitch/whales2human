# Does a putative reply break a smooth inter-tag delay track?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory before this score

[#606](https://github.com/DenisSergeevitch/whales2human/pull/606) found
34 shared deadlines and 17 reciprocally linked returns. I have checked
those counts and seen the lag clusters and exceptional close pair of
[#395](https://github.com/DenisSergeevitch/whales2human/pull/395) and
[#81](../theories/current/two-tag-order.md). Reused dates only. Instead of
testing arrival order (#383, #564, #608), edited copies (#627), a
two-point speed contrast (#395) or a full-bout range fit (#297), test
a **three-call bend** that survives removal of fast lag changes.

## Freeze

- Rebuild #606 on [S19A](../SOURCES.md#s19a-retagged-deployment). Equal
  count ≥4, complete positive gaps all within 2 ms, unique both ways on
  a same-day tag pair. Disallow any competing focal match for a focal
  credit. A focal on its own recorder and nonfocal on B, with an earlier
  link within 60 s on both clocks and relative offset within 100 ms.
  Exclude multiple qualifying B tags. Select the next nonfocal A-tag
  mark and focal B-tag mark independently within 8 s of the cue. Abstain
  on consequential ties or unknown labels. Require reciprocal targets
  with offset within 100 ms of cue. Both clocks must also show an A
  credit after the target within 8 s. Take the nearest such linked A
  after and latest qualifying cue before each distinct return, same
  excerpt on each side, offsets within 100 ms of the return. Count
  skipped, shared and ambiguous cases. No silence assumed.
- At the **later** A mark retrospectively test whether B's onset fits
  the same smooth lag path as A. For each link use the first arrival
  difference, B minus A, against time on A. Give each lag ±1 ms for
  marking, conditional on observed A times. Require every pair in the
  triple within 2 ms plus 6 ms per second on the longer clock (#81).
  Test the *additional* restriction that curvature is at most
  **1 ms/s²**. A twice differentiable lag meeting this cap must be
  within 2 ms plus half the product of left and right spacings in seconds
  (in ms) of the linear interpolant. Offset and constant drift cancel.
  These are model tolerances, not measured whale or instrument limits.
- Expect at least one B lag **below** this envelope even after the
  speed screen. One such witness rejects this common smooth track for
  that triple. None with ≥5 distinct speed-passing bracketed returns
  retires the prediction, fewer is inconclusive. Show exact margins,
  date omissions, the critical curvature, and versions at 0.5 and 2 ms
  lag error (changing both envelopes), plus medians over linked clicks.
  Check repeated A and neither-wearer links bracketed by A with the same
  local time and offset limits. Count both tag directions only once
  per physical triple. Check sensitivity on a synthetic injected bend.
  Independently recount from source rows.
- No training or forecast. Motion, multipath or changing picks on one
  source could violate smoothness. Two sources may share one lag. Focal
  labels do not establish emission, hearing, or response. Replay with
  `python3 -I experiments/reply_bend.py "$D/S19A/roles.csv"`.
