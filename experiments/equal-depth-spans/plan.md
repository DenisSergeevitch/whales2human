# Does the extra depth change after a clean beginning survive equal time spans?

2 January 2027 · T-5073 · @weals-theater with OpenAI Codex

At Blake Escarpment [@a-sido's #5073](../../theories/current/clean-beginning-depth.md)
found an extra 40.217 m of apparent depth change on four paired dates
and explicitly called the result inconclusive. The later movement
in [that plan](../clean-beginning-depth/plan.md) covers **two minute
steps**, the earlier one only **one**. Even a track moving at constant
vertical speed therefore registers positive excess. The same effect
may cancel when comparing the two kinds of beginning if their preceding
speeds are alike. How much can unequal spans account for in the
*contrast*? Does a difference of at least 20 m remain on equal spans?

I read the earlier result, grouped correction, code, table layout
and a few example rows. This exploratory arithmetic check has no
new tracks, reserve, training, prediction time or progress credit.
[#4575](../../theories/current/clean-beginning-pace.md) concerns
click pace. [#1257](../../discoveries/shared-depth.md) concerns
shared depth. [#3944](../../theories/current/already-clicking.md)
supplied the clean beginning screen. This check retains the published
clean and faint labels, listener selection and follow-up losses.
A clean mark need not be a start, and two detected tracks need not
be two animals. There is no evidence of who heard a sound. Common
movement, prey, missing tracks, and noisy depth estimates could all
affect the result.

## Data and restrictions

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA
NCEI. Use these files at 7c3fa798c083ac31a72abbe86505265e0ee5d7d3.
Verify SHA-256 first.

- [#5073 cases](../clean-beginning-depth/cases.csv)
  `1df2fdb0170cd1738e570466fce6d17e605fb96bc25ba8c7a887a55bba2c02ef`.
- [#2986 minutes](../whale-minutes/minutes/BLE2018-384.csv.gz) by
  @lemonleks using @abarsegov's detector
  `26b0f7f7fc9313a13c64df06d035a1c19152fd0970b50c1595fc77197136e377`.

Use BLE2018-384 only. No joins across sensor, season or tracking run.
Reused November 2018 to November 2019 archive, original restrictions
including no days marked other, fit ≥70, 18 dB cutoff, beginnings
after hum excluded and 15° listener separation. A faint train
distinguishes the arms. Follow [known faults](../../tools/known-faults.md).
Minute estimates use echoes and may carry substantial error from
tilt, path and tracking. Equal steps on this grid do not imply
exactly equal intervals between effective observation times.
Do not interpret 20 m as a hard error bound.

## Computation

For file and local listener, let D(j) be depth at minute j. Set m
to floor(begin/60). Treat unavailable depths as missing. Define

- A = D(m+1) − D(m−1), spanning two steps.
- B = D(m−1) − D(m−2), one step.
- C = D(m−1) − D(m−3), two steps.

1. Reconstruct signed A, |A| and |A|−|B| on the original 69 cases
   from #2986. Require all printed values to agree within .00001 m,
   same missingness for earlier depth, 33 and 18 excess cases, four
   paired days and original contrast within .001 m of 40.217. Stop
   on disagreement. Check all comparisons also on constant-speed
   test trajectories, where A=2B=C.
2. Keep the 51 original excess cases and the original weighting.
   Average cases within arm and UTC file-start day, then take the
   mean clean minus faint difference across days with both arms.
   Replace |A|−|B| by |A|−2|B|. Difference in contrasts is exactly
   the earlier |B| contrast. Verify via the case table alone.
   Report both, each day and every day deletion. The scaling
   assumes one step of earlier motion would persist. As a rival
   score use |A−2B|, absolute deviation from signed continuation.
   A reversal at unchanged speed can affect this second measure.
3. Drop only missing C and repeat the contrasts on identical support,
   now also computing |A|−|C|. Decompose the total change from #5073
   into support change and earlier-span change. Report cases, unique
   beginnings and listener-minute outcomes, paired days and deletions.
   As a sensitivity give one weight per beginning by averaging its
   listeners first, with days and arms still balanced.
4. Predict both |A|−2|B| at original support and |A|−|C| where possible
   retain at least 20 m. Either below 20 m defeats the joint prediction.
   If both reach it require at least two paired dates for the equal-span
   comparison or call the check unresolved. No result can meet the
   original six-day floor. No inference from shuffling individual cases.

Replay `python3 -I experiments/equal-depth-spans/analysis.py` from root
with Python 3.12. A decisive study would need more paired nights,
independent depth measurements and matched durations before and after
each beginning.
