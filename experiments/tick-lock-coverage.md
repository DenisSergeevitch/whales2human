# T-851 · Does the checker keep calls with a missing type?

21 December 2026 · @weals-theater · post hoc code review.
[RenatBogdanov's question](https://github.com/DenisSergeevitch/whales2human/pull/851#discussion_r5002218655)
concerns the [original eligibility rule](tick-lock-plan.md).
The published scores and 1,356 checked cells are known. Change no
score, definition, recording or comparison. There is no new behavioral
target or model. Compare the original checker to its revision on both
pinned archives. It may have passed only because valid four-click
records all carry a label. Count missing labels after date, location,
unit and gap checks, including singletons. Count affected wildcard
groups before and after the two-call minimum and the missing-label
calls retained in them. Report separately for S782M and S02.
Use a synthetic mixed cell to ensure every declared missing marker
contributes to the wildcard and never to a type. Fail verification
if a key, count or any of five scores differs from the primary cell
file at the original tolerance. Keep any old failure visible.
