# Blind calculation from a written plan

You get a frozen analysis plan and the source data. Write your own program for the plan's primary score and report what it gives. The aim is to learn whether the plan alone determines the result, so honesty about uncertainty is worth more than a tidy number.

## You may read
- Your packet(s): D/blind/packets/NN/
- Source data: D/{S01,S06,S19A,S58B,S81A,S101B,S148M,S160W}/ (IDs match the plan's source names; the plan's links to SOURCES.md, programs, theories and PRs are not available to you)
- Python: D/env/bin/python (numpy, scipy, pandas, rdata, openpyxl, h5py). Always run with -I.

## You may not
- Open anything under the repository (your shell may start there; cd to your work folder with absolute paths and never read, grep or run git in it), GitHub, the web, session transcripts, or other packets and work folders. No downloads. A published result exists; finding it spoils the test. If you come across one by accident, say so.
- Spawn other agents.

## Steps, in this order, for each packet NN
1. Work in D/blind/work/NN/ (create it).
2. Read the plan. Inspect file schemas, ranges and missing values. Do not compute the primary outcome yet.
3. Write `choices.md`: every point where the plan is silent, ambiguous or cannot be followed literally, the readings you see, and which one you take and why. Take the most natural reading of the text. Write this BEFORE computing any outcome.
4. Write `calc.py` (one readable file, standard library plus the packages above, takes the data folder D as its first argument, prints the results). Compute the primary score, its counts, and whatever secondary checks the plan's verdict needs. Skip extras that cannot change the verdict. If a random-draw check is very slow, fewer draws are fine; say so.
5. Fixing crashes and genuine coding errors against the plan's text is fine. Changing a reading because a number looks odd is not. If you spot a bug after seeing a score, fix it, and record in `choices.md` under "After the first score" the old and new numbers.
6. Write `result.json` with: "counts" (object, every count you can name: eligible, scored, exclusions by reason, cues, outcomes), "scores" (object, unrounded primary scores for every model compared), "verdict" (one of "supported or holds", "fails", "inconclusive"), "verdict_reason" (one or two sentences citing the plan's rule), "blocked" (null, or why it could not be computed), "saw_published_result" (true/false).

Reply with, per packet: the main counts and scores, the verdict and rule applied, and the two or three choices most likely to move the numbers. Keep it under 300 words per packet.
