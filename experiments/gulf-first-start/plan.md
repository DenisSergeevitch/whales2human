# Is the *first* Gulf departure mark concentrated in minutes 6 to 12?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory timing
audit of [T-4386](../../discoveries/down-after-a-call.md) by @Tenischev.

A call heard at the surface may mark a broad turn in the dive cycle.
If instead it tells us fairly precisely when to expect the next fitted
departure, **the excess probability of a first start in minutes 6 to 12
should exceed that in each adjacent six minutes**. These are detections
of a fitted curve on a bottom microphone. The caller, true depth,
possible recipient, earlier activity of specific whales and even whether
the reflection is from the surface remain open.

I have seen the published scores and counts in three-minute bands,
including 15 marks in 13 encounters in the target band and 16 marks
in the next six minutes on the 73 Gulf encounters. These count all
starts. [#2886](../../theories/failed/after-a-call.md) and @solucas1
identified the timing lead. [#3248](../gulf-mended/README.md) corrected
the click finder. [#4386](../group-turns/plan.md) checked this band
against other moments. [#5740](https://github.com/DenisSergeevitch/whales2human/pull/5740)
studies matching earlier surfacing phase. Here the question is the
ordering within an 18-minute interval, allowing one mark per anchor.
No new dates, fitting, tuning or biological replication.

## Fixed count

- Use [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) through
  `experiments/group-turns/{new,known}/{encounters,moments,leaving,pieces}.csv`
  at `27f76feef04ff7e679d5665b2ddeef51d8503d30`, recording SHA-256
  for each. Use the 73 in `new` for the decision and the 87 in `known`
  separately for comparison. Same sea, deployments and possible
  recording dates. No pooling. Use UTC clock seconds from encounters,
  never filename dates. Reject S9 windows reaching 2 April 2020 or later
  ([#2700](../repeated-recordings.md)).
- The anchor is the middle of the selected call (second zero), against
  offsets in seconds from the same encounter. Use supplied echo starts
  in `leaving.at` with zero shift. Each comes from a four-minute curve
  on a 5 s grid, with starts suppressed within 90 s of a better fit
  ([rule 9](../gulf-fast-start/plan.md)). No new acoustic classification.
  Call choice can use later information. Even pieces before an anchor
  can use later sound ([#4387](../gulf-phase/README.md)). Retrospective.
- Verify the parent count of all marks in (360,720] seconds at every
  stored moment. Parent eligibility requires whole = 1 at zero and at
  least five other whole offsets (−48 to −15 and +15 to +54 minutes
  inclusive in 3-minute steps). Report total starts at zero and summed
  encounter means for all other whole offsets and earlier offsets alone.
- For the new question take only ±30, ±33, ±36, ±39 minutes. Even at
  39 minutes an 18-minute follow-up has room for four minutes of fitting
  and competition over neighbouring starts. A control can contain calls.
  Require `whole=1` and no hole touching [anchor−19, anchor+25) minutes
  at the call and each retained offset. Hole h covers [5h−4080,5h−4075)
  seconds. Only positive overlap counts. Keep calls with at least one
  eligible offset on each side. Earlier and later sides can share
  activity patterns with the call. Report them separately too.
- Label the earliest start strictly after each anchor up to and including
  1,080 s. The three bins are (0,360], (360,720] and (720,1080].
  A row with none gives three zeros. Subtract the mean indicators over
  retained controls from the three call indicators in each encounter.
  Average over encounters. Primary scores are middle excess minus
  early excess, and middle excess minus late excess.
- Group all encounters whose 140-minute records (68 minutes before
  through 72 minutes after, endpoints included) touch any common UTC
  date, transitively across stations and both panels. Draw as many
  represented groups as observed in each panel, uniformly with replacement,
  keeping all member encounters in that panel, weighting each encounter
  equally. NumPy default_rng(4386), groups ordered by earliest date,
  50,000 draws per panel, restart seed in each. Report linear 2.5 and
  97.5 percentiles of each mean contrast. Require both lower limits
  above zero on `new` to support the prediction. A nonpositive point
  estimate fails the ordering. Other results leave its precision open.
  No independent-trial interpretation of the marks or moments.

## Challenges without a vote

Report the contrasts without each deployment, then without any date
group touching the older panel for `new`. Compare the following one
change at a time with the same calls and offsets unless filtered.

1. Count every start instead of just the first. Separately count at
   most one per band, allowing the same encounter in several.
2. Drop each anchor with a start in its preceding (−360,0] seconds,
   call and controls alike. In another check keep only controls with
   at most as many echo pieces in (−360,0] and at most the call's
   net way plus 1e−9 in (−900,0]. Net way is number with way ≥ .299999
   minus number ≤ −.299999, over all pieces plus three
   ([source](../group-turns/phase_turn.py)). In both checks require
   the call and at least one remaining control, either side.
3. Add one common offset to all starts in both calls and controls,
   −90 through +90 s in steps of 5 s. Give the extremes. This checks
   dependence on an assumed time origin, not an uncertainty estimate.

Check both primary scores by a second count using separate bins and
an earlier-bin veto. No claim of response or evidence for silence.
Replay with NumPy and `python3 -I experiments/gulf-first-start/count.py`.
