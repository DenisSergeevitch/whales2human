# Is it the other whale's coda, or just a time with calls?

2 January 2027 · @khakhulin with OpenAI Codex · exploratory attribution
audit · main 52e08dc0 · [listener guide](../../theories/current/listener-summary.md).

On the same six dates as [@pila700 #5647](https://github.com/DenisSergeevitch/whales2human/pull/5647),
a timing advantage specific to another whale's label should survive
rotating that flag **only among times with a coda**, and should beat
acting after **any** coda. I predict both savings will be positive.
Rotating into empty bins can reward knowing when an exchange is on,
even if identifying the caller adds nothing. We can separate these
pieces on the actual record. No inference about absent responses,
fresh dates, replication or progress toward translation.

I read [#5480](../rise-clock/README.md) and its
[review](https://github.com/DenisSergeevitch/whales2human/pull/5480#pullrequestreview-6583773090),
[#5568](../repeated-rise/README.md), [#5606](../../theories/failed/rise-blend.md),
[#5586](https://github.com/DenisSergeevitch/whales2human/pull/5586),
[#5587](https://github.com/DenisSergeevitch/whales2human/pull/5587)
and #5647. I know the outcomes, flags, shifts and 31 March dependence,
including the two influential runs and their approximate clock offset.
I checked row counts near them, hashes, LOG, failures, open work,
sources and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No new occupied-bin comparison or link scores yet. I found no unused
synchronized recordings for this comparison.

## Fixed opportunities

Rebuild [#5480's clock](../rise-clock/plan.md) using [external](inputs.sha256)
and [repository](repo.sha256) pins. S06 Jacobs et al. v2 (CC BY 4.0),
S19A Dominica Sperm Whale Project via Assayag, Gero, Paradise and
Diamant (link only), S5064R masks and S3092L links. [Credits](../rise-clock/README.md#credits-and-terms).
Bind all views and reannotations including S01 to the deployment date.
All dates reused, individuals may recur. No new sound files.

- 2014-04-29 119a/b
- 2015-03-02 061b, 19 March 078a/b/c (c had no ticks)
- 2015-03-26 085a, 31 March 090a/b, 10 April 100b

Use all 194 case rows of [the published table](../rise-clock/results.txt)
once per tag and tick k. Verify selection, flags and outcomes against raw
files. Tag time t=10k seconds, i=10t, zero origin. Match swYY_DDDx to
swDDDx. S19A header line 1. Use nClicks ≥3, Focal 0 (other) or 1
(wearer), omit every line in experiments/s19a-rows/rows.csv. End is
TsTo+Duration in binary64. No wall-clock adjustment. Require either
role in (t−310,t−10]. At all positive ticks within the original file
require finite pressure on [t−310,t+30] inside [on_whale_s,off_whale_s)
and before 10×END in tools/s06.py where listed. Reject FAULTS [a,b]
from round(10a)−10 through round(10b)+10 inclusive and 078c from 16346 s.
Require finite tag A at samples i−99 through i and pressure in [10,400] m
with range ≤2 m at whole seconds t−30 through t. Check future coverage
separately. Rise y=1 if the first ten consecutive samples in i+1…i+300
all ≥2 m shallower or all ≥2 m deeper than pressure at i are shallower.
Otherwise y=0, including no crossing.

Use p = B_prob, **seven decimals as stored**, based on pressure,
acceleration, earlier counts of both labels and a current wearer flag.
Repeat with the parent's **motion-only A**, to remove that label input.
Round A to seven decimals as well. Reuse the pinned fit without changes.
Predict each date from the others. Depth, signed changes over 2/10/30/120 s,
30 s absolute travel at 1 Hz, deepest pressure in ten seconds minus
present depth and its ≥0.5 m flag, any depth <10 m in 120 s at 1 Hz,
RMS vector scatter and distance of half means over the last 100 A samples.
Standardize on training dates (weighted population SD, constants set
to zero), clip at ±4, logistic loss summed over date means times ten
plus half the squared slopes, free intercept. Throughout average ticks
within tag, tags within date and dates equally.

## Compare on the same clock

O = any other end in (t−10,t]. U = any eligible end of either label
there. Use the reduction from #5568. Predict 0.8p if triggered and
p otherwise. Score mean squared probability error. Give losses for
unchanged, always reduced, O, U and the older other bin (t−70,t−60].
Give hits, misses and false alarms at ≥0.5, wins and reversals.
Treat labels as available at listed completion only. Movement through
issue may already reflect the call.

Within each maximal consecutive tick run per tag let n be ticks,
u U positives and m O positives. Compare expected **loss**, not
averaged predictions, over all circular shifts including zero.

1. R shifts O over all n ticks as in #5647 (chance m/n).
2. K shifts O over only the u occupied ticks in time order (chance m/u
   there, zero elsewhere, all zero if u=0).

Decompose R−O into R−K (placement at listed activity) and K−O
(placement within that activity). Only runs with 0<m<u inform the
second term. Count them, their dates and ticks. No exchangeability
or significance claim. These controls change decisions, never the
fitted histories. A fixed B may itself encode the original label.

Primary prediction needs K−O and U−O both >0 on B and on A. Require
at least two dates with 0<m<u for judging K−O. Insufficient support
leaves that comparison unresolved. Ties or losses on supported primary
comparisons fail the joint prediction. Retain a candidate only if
positive also on every whole-date omission and the challenges below,
otherwise a nominal win is inconclusive.

Keep p and run boundaries fixed. Reweight after each deletion, rotate
only surviving ticks of each run. Report each date, omit each in turn,
separately keep low_gain=1 (less than half a metre gained in each of
the last two ten-second checks), and separately drop the two #5647 runs
below. Also shift only the test marks by −1 or +1 s, and separately
ignore lines listed as line or other_line for S19A in tools/shared-clicks.csv.
These stress the trigger with the original sample and forecasts held
fixed. No tuning. Show both signs, coverage and sensitivity.

## Did the two tags give independent evidence?

Use [merged #3074 links](../../tools/coda-pairs.md) between 090a and
090b on 31 March. For ticks 2922–2928 on a and 2778–2784 on b, report
matches of eligible rows by both bin indices, label pairs, unlinked
views and how much equal-rank bins overlap using the minimum and
maximum of all 256 other_tag_later_s offsets (add to a). Stress excluding
part links (part not 0). An empirical offset range cannot certify a
direct arrival, a speaker or a clock bound.

How far can attribution alone move U−O on that date? Use only A so
no reconstructed credit is in p. Hold all unlinked labels fixed. For
each full one-to-one link (part=0, both ends eligible by row rules,
including rows outside scored bins), let either wearer or neither
be the caller. Allowed Focal pairs (1,0), (0,1), (0,0). Keep the row
times. Require disjoint links or abstain. Bound U−O exactly across
these assignments on the 39 ticks and separately on the two runs.
A linked end can switch O off only if every mark in that bin is
credited to its wearer. Two bins sharing a link cannot both switch
off. Report witnesses. This is a finite sensitivity range, without
probabilities or biological interpretations. Uncertain links, missing
listings, shared clicks, echoes and group activity remain possible.
No mark does not establish silence.

Test equal and opposing synthetic cases. Independently reconstruct
keys, marks, outcomes and scores from source using the distinct #5480
audit reader, explicit rotations and a second bound calculation.
Run from root with Python 3.12, NumPy and SciPy. Stop after these
checks. The next test needs independent encounters and verified
arrivals at comparable levels of calling and earlier movement.
