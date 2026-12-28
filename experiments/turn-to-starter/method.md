# The whole method in words

Written 27 December 2026 after the even weeks were scored, because [`gate.md`](gate.md) left the search to the program. Nothing here is new: every rule and number is that of [`begin.py`](begin.py), [`train.py`](train.py), [`gate.py`](gate.py)
(public in aba38ff853), [`beside.py`](beside.py), [`other.py`](other.py) (48109be531) and [`inside.py`](inside.py) (5741d4dd7a). A reader who has the text, the recordings and the click file should reach the counts without them.

## Beginnings

Input: single clicks of `BLE2018-384` from [T-2986](../../tools/whale-minutes.md) with second, bearing, height, loudness, echo mark and, if followed, the number of the whale. Clicks marked as echoes are dropped. Recordings with a fit under 70% or without
one, days of kind `other` and recordings of [`left-out.csv`](../silent-neighbour/left-out.csv) are left out. Going through the clicks of a recording in time, a click at second t begins something if

1. t is 60 or more, at most 3 clicks lie within 6 degrees of it in the 60 s before, and 20 or more, itself included, within 4 degrees in the 60 s from it on;
2. no beginning already taken lies less than 60 s earlier and less than 10 degrees away, measured to the mean direction of that one;
3. those clicks within 4 degrees have 10 steady intervals or more, and their pace is under 1.4 s. Intervals of 0.12 s or less are dropped first. An interval is steady if it and the one before are between 0.35 and 2 s and differ by less than a fifth of the one before.
   The pace is the middle steady interval.

Its direction is the mean of these clicks, its loudness their median. A **listener** is a followed whale with a pace under 1.4 s in the tables, with 5 clicks or more within 10 s of each of t − 60, t and t + 60, whose mean direction within 10 s of t is 15 degrees or more
from the beginning. Weeks are days since 1 January 1970 divided by 7, rounded down.

## Sound and direction

From the recording, 16,000 samples a second and four hydrophones, comes the piece from 62 s before the beginning to 1 s after it, zeros where the recording does not reach. It is filtered forwards and backwards with `SOS` of [`lander.py`](../adeon/lander.py), then the first
second is dropped. So second 1 of what is left is 60 s before the beginning. A direction of the tables is turned back to the arms of the recorder with the vertical of that date (`listen.array` in [`listen.py`](../whale-minutes/listen.py)), and the delay at each hydrophone is that of a
plane wave: −`VERT` · T⁻¹v / c, with `VERT` and `C` of `lander.py` and T the matrix `T` of `listen.ARRAYS`.

## The search for a faint train

1. Each hydrophone is moved ahead by its delay (in the spectrum of the whole piece). *Total* is the sum of the four squares, *beam* a quarter of the square of the sum, both averaged over 20 samples. *Rest* is (total − beam) / 3.
2. The floor is the median of the rest in each full second, taken at every eighth sample. What follows the last full second gets the floor of that one. F = beam / the larger of rest and floor.
3. A peak is a sample with F above 2.5, not below the sample before and above the one after. Of peaks less than 20 ms after the last one kept, only the higher is kept. Peaks whose rest is 2.5 floors or more are dropped: they come from elsewhere.
   Only seconds 1 to 51 count, that is from 60 to 10 s before the beginning.
4. A peak weighs 2.2 ln F − 4, at most 4. A train is a row of peaks. From one to the next, d seconds later, it pays the least of: ½ (ln(d / m p) / 0.2)² + 0.7 (m − 1) for m = 1, 2 or 3, if 0.3 p < d ≤ 3.6 p, where p is the pace after the beginning; or 3 for any d above
   0.3 p. The train with the highest sum of weights less payments wins. That sum is the score.
5. Where does it point? Round each of its clicks 64 samples are cut on all hydrophones, 24 before and 40 after, with a Hann window, and transformed at length 128. Between 1,900 and 7,700 Hz the products of each pair of hydrophones are summed over the clicks, each click
   divided by its whole energy in that band. The power of the steered sum is taken on a grid of 1 degree by 1 degree on the plane that touches the sphere at the direction asked for, out to 16 degrees. The best point tells by how many degrees the train is off.

**A faint train is found** if the score is 3.6 or more and the train is off by 5 degrees or less (score kept to two decimals, degrees to one).

## Planted trains

`gate.py pick` draws them with a fixed seed. A donor is a followed whale with a pace under 1.4 s, 60 clicks or more and a median loudness of 22 dB or more, with 20 clicks or more in each of two minutes in a row and 22 dB in the first. Its direction and pace are those of the
second minute. Hosts are recordings with a beginning, one beginning each, and a donor of another day whose direction is 20 degrees or more from every whale followed there in any minute and from every bunch of 8 clicks within 4 degrees in a minute. Each donor click is cut
from 2 ms before to 8 ms after its time in the filtered sound, with ramps of 16 and 32 samples, and added at the same second of the host minute. Power is the sum of the four squares averaged over 8 samples, taken as the highest value in the piece. The floor of the host is the median over its
seconds of the median power. For level L all clicks of the donor are scaled together so that the middle one has a power of 10^(L/10) floors less 1.12 times the median power of the host.

## Beside the gate

- **After a noise:** the power (mean of the squares of the four hydrophones) as a median of each second. In 10 or more of the 59 s before the beginning it is 6 dB above that of the second that begins with it.
- **Without the false finds:** (share − share in turned directions) / (1 − share in turned directions). The turned directions have the height of the beginning and its bearing plus 45, 90 … 315 degrees, are 15 degrees or more from it and have at most 3 clicks within 6 degrees in the
  minute before.
- **Intervals** draw whole weeks with replacement, 2,000 to 4,000 times, and take 2.5 and 97.5%.

## The same whale?

The faint train is searched as above but from second 1 to 60.95, that is to 0.05 s before the first loud click. It must be found by the rule and have 7 clicks or more. The loud train is searched in the piece from 1 s before to 61 s after the beginning, from 0.01 s before the first loud click to 50 s after it, without the
rule. It must have 7 clicks or more and start within 0.5 s. The step is the root of the product of two middle intervals, those of the last 7 faint and of the first 7 loud clicks. Intervals of 0.2 s or less are dropped, each other one is
divided by the nearest whole number of paces, at least 1, those of more than three paces are dropped, and three must be left. From the last faint to the first loud click lie x steps. Above 4.5 nothing is read. The score is −1 if x is a half or less, +1 if x is less than 0.15 from the nearest whole number, which is at least 1, else 0.

- **Another whale:** 40 times the loud train starts earlier by a random part of 5 steps of its own, faint clicks later than 0.05 s before that start are dropped, 7 must be left, and the score is taken again. Their mean stands for this beginning.
- **The same whale:** the loud train is cut at its first table click 20 s or more after the beginning (clicks within 6 degrees), and both parts are searched and scored in the same way.
- **The share** is (mean score − mean of another whale) / (mean of the same whale − mean of another whale).

[`inside.py`](inside.py) does the same with the faint train cut 10 s before the beginning (second 51), and with the loud one cut 40 s after it (second 41 of its piece). The first part must be found by the
rule, the second needs 7 clicks, and it may start at any time.
