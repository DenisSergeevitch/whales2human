# Challenges chosen after the frozen score

Written after reading `results/frozen-score.txt` and before running any of these. They can
weaken the frozen reading. They cannot strengthen it.

1. **Which moments we compare with.** [T-740](../../theories/current/onset-direction.md)
   reversed the heard / unheard order by dropping comparison moments that fall within 2 s of
   the wearer's own next start. Repeat that on the off-beat split. Then do the same inside
   planted worlds: if isolation also erases R where the listener truly follows the sound, the
   reversal cannot count against it, and if the frozen comparison invents R where nothing is
   ordered, the frozen reading falls.
2. **A joint shift as strong as the data.** The planted shift of plan.md reached a heard
   hazard ratio of 1.6, the data 2.5. Plant one that matches, with and without masking.
3. **Is masking real?** On dates with two tagged whales, the second whale's own tag proves
   when it called. Count how often that coda is missing on the first whale's tag when it
   starts in the second after the first whale does, against the second before.
4. **Lags.** A shift around a common moment is symmetric. A reaction leaves a gap at zero.

## Added after the first run of 1–4

- **Challenge 3 was wrong as first run.** It counted a coda as missing on the first tag even
  when that tag had recorded it and credited it to its *own* wearer. Both tags claim the same
  coda 98 times. The count now sets those aside and fits a clock line to each pair. The first
  version said 33/75 before and 34/80 after, and is withdrawn. The corrected count was run before
  this note was committed.
- **An exact tie.** One onset sits exactly 0.5 s off its beat. The plan includes it as on the
  beat. Floating point put it outside. Fixed in `score.py`; the independent check had it right.
5. **How hidden would a beat have to be?** The frozen worlds planted a beat weaker than the
   data. Plant stronger ones, from fully visible in A's last two intervals to not visible at
   all, and ask when on-beat and off-beat onsets look alike.
6. **The listener's own beat.** Does the listener start after an off-beat onset only when it
   was due to start anyway?

## Added after 1–6, before running them

7. **One animal or several?** A role number can cover more than one whale, and then an
   "off-beat" onset may just be a second whale on its own beat. Keep the on- and off-beat
   labels only when the coda and the two before it carry the same pulse interval within 0.1 ms.
8. **Early and late.** An early onset is the harder test, because nothing has been missed yet.
   Score early and late off-beat onsets apart. The others join the "no beat" class.
