# Hidden starter · T02

@eugeneasib with OpenAI Codex. Synthetic falsification motivated by
#737, #865, #740 and #1098. No animal recordings or independent field
test. We have read those results. No synthetic scores yet.

Generate 200 panels of four artificial dates with 50 episodes each. Space
events 10 s apart. An unobserved event triggers a leader after 200 to
800 ms. Lag ranges from 200 to 1300 ms. For each panel generate (i) A
initiates and B replies, (ii) B initiates and A replies and (iii) two
separate activations by a common event with a fixed leading side per panel
(balanced across panels). Use shared random draws for twins. The common
event schedules both times in advance. In response worlds the follower
requires the actual leader event. Thin each channel independently by 10%.
Mask mechanisms, shuffle panel order and expose only labeled timestamps.

Predict A to B if events with B in the next second after A exceed those
with B in the preceding second by at least 20% of observed A starts.
Predict B to A for the opposite margin. Otherwise abstain. Count correct
direction over all panels, false directions on shared panels, results by
date and Wilson intervals across independent panels per world. Success
requires at least 90% correct in both directed worlds and at most 5%
false directions. If *whole* observations coincide, check equality for
all histories and bound classification accuracy with balanced classes.
This is a diagnostic of a timing contrast, not a replay of published
hazard models.

Positive control in simulation only. Delay half the leader starts at
random by 150 ms, balanced per date. Compare mean follower time relative
to the event in delayed versus untouched episodes, retaining complete
pairs. Guess dependence if the effect exceeds 75 ms. Same success gates.
The trigger clock, assignment and controlled delay are unavailable in
the field. No playback, inference of animal intent or discovery claim.
Use Python Random seed 15450. Preserve mistakes and report sensitivity
to the largest possible false-direction rate even at perfect coverage.
