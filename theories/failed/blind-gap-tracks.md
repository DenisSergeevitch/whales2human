# Can timing alone recover two overlapping rhythms?

[T-2895](https://github.com/DenisSergeevitch/whales2human/pull/2895) ·
@weals-theater with OpenAI Codex · 25 December 2026 · exploratory
· [Plan and changes](../../experiments/blind-gap-tracks/plan.md)
· [Replay and every miss](../../experiments/blind-gap-tracks/README.md)

**Retire the timing rule. Check for a delayed copy before assigning
clicks.** At 116 near starts from [#2357](answering-alone.md) we
pooled the two rows and hid their lengths and labels. At 110 that
fit the enumeration budget, the smoothest pair of rhythms recovered
both rows exactly 46 times. It gave 44.7% averaging dates equally,
above alternating clicks (28.4%) and constant tempo (25.4%) but
below the required 50%. In May 2018 all three missed all six eligible
pairs, all from 20 May. These are comparisons to annotations.

[The follow-up to the 22% argument](https://github.com/DenisSergeevitch/whales2human/pull/2887)
found that some pooled rhythms look unusually uneven. A single
train with a delayed copy can do this too. At a constant spacing of
150 ms, copy each click 50 ms later except the last. The pooled
gaps alternate 50 and 100 ms. Both rows are perfectly regular and
their unequal lengths get past the full-copy check. A reflected
sound can also arrive from a second direction.

## Could one partial echo explain the excess?

**Only five of the 116 fit the following model, even after discarding
all track assignments.** Every mark except at most two has to pair
with another mark. No mark can do double duty. A match has to fit
one delay starting at 20–150 ms, drifting linearly by up to 12.5 ms
per second, with up to 2 ms error per pair. At least three matches
are required. The slopes and tolerances are a sensitivity analysis
chosen after the first scores. Only sw061b lines 419/420 fit with
at most one mark left over. With two, add 513/514 and 724/723 there,
1577/1576 on sw085a and 2675/2676 on sw091a. None of the seven
priorities in #2887 fit. A fit is compatible with chance.

On the fixed stretches of #2357, discarding even all five pairs and
leaving the entire chance count gives at least 111/48.352 = **2.30**,
still well above the old simulated upper endpoint 1.33. The 116
pairs share no rows. Removing their other rows can only lower that
chance count on fixed clocks. Reassigning onsets, changing screens,
or fitting the simulation again is a different question. Arbitrary
splits, many missing marks, unrelated clutter, more than one echo
path and nonlinear lags remain open.

## Why the order of checks matters

On [artificial stereo mixtures](../../experiments/blind-gap-tracks/echo.txt)
one train was copied with a missing click and a change in channel
delay. Of 606 mixtures, 393 passed the blind peak and decoded-gap
screens. In 68, both the rhythm alert and the difference in median
directions suggested a second track. Checking the **assigned** tracks
for a copy caught 40 of the 68. Checking the **pooled** marks caught
all 68. These trials reuse sound from one day. They test a specific
failure mechanism, not how often echoes occur.

## What to verify on a recording

For 13 near pairs with enough stereo measurements, alternating the
clicks between two rows still put median channel delays more than
4 µs apart in ten. In none did every measured click on one side clear
every click on the other by that margin. For the supplied assignments
these counts were 13 and 11. [Every alternative](../../experiments/blind-gap-tracks/paths.txt)
shows why the median can check a broad separation while missing
a misplaced click.

On [eleven completely measured pairs](../../experiments/blind-gap-tracks/unique.txt),
two ways of measuring delay gave the same unique split eight times.
Seven agreed with the table. **Recheck the third mark of S19A line
189 beside line 190**, 6.2787 ms after the other track's third mark.
The alternative puts both marks on one side. It loses its margin
if each delay can move by 1 µs. An extra arrival or a biased peak
could mimic a reassignment. Leave this mark unresolved. The split
does not change either endpoint in [#706](finish-lead.md).
[Earlier audio work](../../experiments/crossing-audio.md) found both
peaks in these windows. Peak timing does not identify the source.

Next, test on a second independently localized recording with marked
direct arrivals and known copies, with uncertain clicks allowed to
remain unassigned. All current direction checks use the same recorder
on 2 March 2015. No speaker, listener, response or shared intention
has been established.

[Dominica Sperm Whale Project](../../SOURCES.md#s19a-retagged-deployment)
· [historical singles](../../SOURCES.md#s01-dominica-dialogues)
· [WhAM audio](../../SOURCES.md#s07-wham-clips)
· [May annotations](../../SOURCES.md#s04-may-recordings)
· [joining guide](../current/joining-summary.md).
