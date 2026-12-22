The two rules below are as saved before each pass. Added afterwards: this line, and the count of what the eye saw and accepted, at the end. The verdict on every entry of the three passes is in [reviewed.csv](reviewed.csv).

# Rule, written before any sound of these cuts was looked at
Known beforehand from the task: a claim of eight codas, the first six alternating between 5-8 ms and 10-36 ms clicks in 19 s. Not known: which cuts, which times. Catalogue notes not read.

Click. Band 2-20 kHz (4th order Butterworth, zero phase), Hilbert envelope averaged over 1 ms. Noise = median envelope of the cut. A click is an envelope peak at least 8 times noise, the highest within 40 ms either side, whose mean envelope in the 4 ms before its onset (onset = last point before the peak below 25% of the peak, searched 45 ms back) is below 20% of the peak (sharp start).
Coda. 3 to 12 clicks in a row, gaps 0.05-0.60 s, largest gap at most 3 times the smallest, all peaks within 12 dB, and silence on both sides (no click within 1.5 times the largest gap; levels under 25% of the group's median peak are ignored). A group touching a cut edge within that margin is kept and marked "edge".
Low click (sperm whale, not pilot whale): median spectral centroid of the group's clicks (1-60 kHz, noise subtracted) below 15 kHz. Reported with and without.
Every machine candidate is then looked at as a waveform and spectrogram under a shuffled code name; the eye decides coda / train / other. Sheets for the eye mix candidates of the target tape, control tapes and reversed sound.
Duration. From the onset to the last moment within 45 ms after the peak at which the envelope exceeds 25% of the peak. Second measure: time holding 90% of noise-subtracted energy in -3 to +45 ms. Clicks shuffled with a fixed seed, measured without cut name, then rejoined.
Kind. On all clicks of accepted codas: two-group split of log duration (least within-group squares). A coda is of the kind most of its clicks have. "Two kinds" needs coda medians of the two groups not overlapping and BIC preferring two normal groups over one on coda medians AND clicks inside a coda agreeing more than shuffled clicks (10,000 shuffles).
Alternation. Codas in tape-time order; strict alternation of the first six, and longest alternating run, against all orders of the same kinds.
Controls. Same finder on an equal number of cuts (seed 1) from tapes 75010 and 75012 of the same day at the same digitizer rate; same finder on every target cut played backwards.
Rivals to test: tape speed (scales duration, gaps and spectrum by one factor); filter or gain (background spectrum differs between the two kinds); echo (second pulse at steady delay; or a coda repeating the previous one's gaps at steady lag); pilot whale clicks overlapping; one whale turning (level and centroid follow duration); the same sound in two cuts.

# Second pass, written after the first eye pass and its key, before the lane's files
Reason: the first finder cuts pieces from long trains and loses groups under pilot whale clicks. Seen so far: separate groups at cues 958.8, 965.0, 999.6, 1002.6 s; long one at 133.9 s.
Band 0.8-4.5 kHz, below most of the thin clicks. Envelope over 2 ms. Click = highest within 30 ms, at least 6 times the cut's median. Series = clicks at least 25% of the series' median peak, split where a gap is over 0.45 s or over 2.2 times the median gap of the series. At least 4 clicks. Coda candidate: 4-12 clicks. Longer = train. Every series of 4-12 clicks, and every longer one with median gap 65 ms or more, goes to a shuffled coded sheet; the eye says coda / part of train / other and may correct which clicks belong. Same on control and reversed. Kinds, durations and order as in RULE.md, on 2-20 kHz and also on 0.8-4.5 kHz.

# What the eye accepted
"Reversed" always means the 238 cuts of tape 75011 played backwards. The control cuts were not reversed.
Pass 1, 94 coded groups (37 from tape 75011, 27 from control tapes, 30 reversed), found by the first rule, which two_kinds.py does not repeat: seven coda entries, six distinct cuts, four on tape 75011 and two on control tapes (75012070, 7501206W). The two controls were not accepted in pass 2, whose rule was written after they were known.
Pass 2, 88 coded series. Tape 75011 gives 26 of 4-12 clicks and 1 longer and slow, the control tapes 30 and 3, tape 75011 backwards 27 and 1. `two_kinds.py search` rebuilds all 88 and compares them with reviewed.csv. Accepted: ten entries, which are five codas on tape 75011, each seen forward and reversed. None on control tapes.
Pass 3, 51 coded cuts, 23 of them chosen from 938-1020 s: the same five and the three slow drawn-out groups. That choice was not blind.
Reversed sound returns the same five codas mirrored, so it tests click shape and not the count.
After review (22 December): pass 1 saw three faint clicks in each of 7501104B and 7501104C and called them other, pass 3 called both cuts none. `two_kinds.py staff` finds 7 and 6 faint sharp clicks there. The verdicts stay as they were given.
