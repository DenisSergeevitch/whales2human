# Can an incoming call predict an early return on the wearer's clock?

[T-1000](../theories/failed/join-pulse.md) · [#1000](https://github.com/DenisSergeevitch/whales2human/pull/1000)
· @Waland2 with OpenAI Codex · [Plan before scoring](https://github.com/Waland2/whales2human/commit/0fe96a265b87637bbecf026400c0c79ca9c2b122)
· [Freeze before later dates](https://github.com/Waland2/whales2human/commit/d09f7e62b6ee06d909a04e2d8142279c3b52b8c3)
· [Replay](README.md#early-returns-on-the-wearers-clock)

**The incoming clicks helped on average, but the test failed.**
On development dates the wearer started early in 32 of 332 cued steps
against 15.38 expected from its previous rhythm, activity and motion.
Moving the other calls around within recordings did at least as well
65 times in 999 tries. The [plan](join-advance-plan.md) allowed 49.
When we required two clicks already present with pulse spacings
distinct from the wearer's, we saw **5 vs 4.91**. The later dates
were too sparse to decide. All dates had been studied before.

## One decision every 200 ms

The [original result](../theories/failed/join-pulse.md#which-voice-started-first)
motivated the 200–1,000 ms lead. Here the roles reverse. B wears
the tag. A is any call marked as coming from another animal. We
measure A's arrival on B's recorder. This removes the need to guess
a delay between two clocks. It leaves the sound path, identity,
perception and preparation to call uncertain.

Take three consecutive marked wearer starts a, b and c. Project
the last interval a→b forward from b. At 200 ms steps after b, once
b has ended for a second, ask whether c starts in the next 200 ms.
Stop at the hit or when the bin would end less than 200 ms ahead of
the projected start. Flag an A start 200–800 ms before the step.
For example, an A start 600 ms earlier gives a forecast for a B
start 600 to just under 800 ms after A. A hit anywhere in the
allowed bins beats B's prior pace. A **cued hit** also needs the flag
at that step.

We kept the history forecast fixed and learned one nonnegative
addition to the log odds during flagged steps. [The baseline](join-advance-plan.md#frozen-scoring-rule)
includes B's pace, elapsed time, prior activity of both roles,
A at the same phase one period back, and B's depth, vertical speed
and pitch through one second before prediction. Each training fold
excludes the complete development date it scores. Only development
dates train the model for the later and May comparisons. The score
sums log losses across steps of one pause, then averages over pauses
within each date and equally over dates. Lower loss is better.
A gain is the drop in loss, in nats per pause.

## What changed on each date?

Each row of observations represents one date. Early counts include all early
returns. The last two columns refer to the added cue. Expected counts
sum the history probabilities at the cued steps. Counts pool steps,
while the score gives each date equal weight.

| Tag | Pauses | Steps | Early | Cued pauses | Cued steps | Cued hits / expected | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 106a | 18 | 217 | 9 | 1 | 3 | 1 / 0.16 | +0.02785 |
| 114b | 19 | 165 | 6 | 2 | 5 | 0 / 0.11 | −0.00531 |
| 119b | 14 | 76 | 2 | 1 | 1 | 0 / 0.01 | −0.00081 |
| 061b | 323 | 3,118 | 106 | 93 | 243 | 23 / 8.75 | +0.01611 |
| 078a | 57 | 607 | 24 | 14 | 38 | 3 / 2.46 | −0.00386 |
| 085a | 147 | 1,469 | 54 | 12 | 35 | 4 / 3.42 | −0.00182 |
| 090b | 19 | 253 | 6 | 3 | 7 | 1 / 0.47 | +0.01211 |
| **Development** | **597** | **5,905** | **207** | **126** | **332** | **32 / 15.38** | **+0.00632** |
| 091b | 7 | 99 | 1 | 2 | 6 | 0 / 0.41 | −0.05260 |
| 097a | 9 | 125 | 3 | 2 | 4 | 1 / 0.11 | +0.06230 |
| 100b | 42 | 444 | 13 | 6 | 11 | 1 / 0.53 | +0.00437 |
| 115b | 5 | 72 | 2 | 1 | 3 | 0 / 0.05 | −0.00864 |
| 133a | 12 | 158 | 2 | 0 | 0 | 0 / 0 | 0 |
| 134a | 13 | 113 | 7 | 4 | 7 | 3 / 0.37 | +0.12572 |
| 103a | 23 | 245 | 11 | 0 | 0 | 0 / 0 | 0 |
| **Later replay** | **111** | **1,256** | **39** | **15** | **31** | **5 / 1.46** | **+0.01874** |
| May 20 | 77 | 766 | 31 | 22 | 52 | 10 / 1.72 | +0.06436 |
| May 23 | 55 | 771 | 22 | 22 | 52 | 4 / 2.67 | +0.00442 |
| **May 2018, no motion** | **132** | **1,537** | **53** | **44** | **104** | **14 / 4.38** | **+0.03439** |

Development loss fell from 1.33645 to 1.33013. Four of seven dates
had higher loss and 061b contributed 23 of the 32 cued hits. The 95%
t interval over dates was −0.00531 to +0.01795. Removing one test
date gave +0.00274 to +0.00826. Excluding 061b entirely and refitting
gave +0.00467. We required +0.005 on the full panel and positive
gains after omissions. The timing control failed even with the
busiest date included. We shifted the whole train of A starts by
a random amount around each block and recomputed only the flag.
This preserves circular spacing but can move calls into less active
periods. The rank is a diagnostic.

Later loss fell from 1.34068 to 1.32194. Gain interval −0.03478
to +0.07225, 38/999 shifts at least as good. Removing 134a left
+0.00090. Removing 061b from training gave +0.01123, then removing
134a from scoring gave −0.00056. Only 15 pauses on five dates
had a cue, below the minimum of 40 on five dates. Without motion,
gains were +0.00696 and +0.02260 on the two panels.

In May, with all non-wearers under one label and no sensors, loss
fell from 1.74139 to 1.70700. No shift matched that gain. Two dates
alone leave an interval of −0.34638 to +0.41515. These descriptive
intervals cannot account for shared animals or the use of the same
recordings to choose the question.

Across panels, 300, 26 and 90 cued steps respectively had no hit.
A miss can precede a hit in the same pause. The updated probabilities
sum to 24.17, 2.65 and 7.90 on cued steps. For example, before
[S19A](../SOURCES.md#s19a-retagged-deployment) line 2782 on 091b,
line 2781 raised the chance on three consecutive steps, the last
from 9.94% to 17.54%. All missed. See `--cases` for every step.

## What could the listener have used?

On development, 18 hits vs 10.29 expected remained when we required
two A clicks at least 15 ms apart with the second on the recording
15 ms before the forecast. The gain was +0.00400. Requiring two
similar internal pulse spacings distinct from the previous B
[using the fixed margins](join-advance-plan.md#try-to-break-the-source-assignment)
left 106 steps in 51 pauses on five dates, 5 vs 4.91 and +0.00263.
Later the same two checks gave 4 vs 1.00 (+0.02042) and 2 vs 0.61
(+0.01145). Just seven later pauses met the pulse check. We kept
every pause and applied no boost where the extra evidence was absent.

**What if the response had begun?** The first mark of c came before
A's second mark in 1 of 32 development hits, 0 of 5 later and 5 of
14 May hits. Two more development hits put those marks only 0.020
and 0.024 ms apart (825→826 and 1396→1397). One of the five May
reversals was within 15 ms. A cue's second click may arrive between
the prediction and the event, so these counts differ from the
available-at-decision check.

Separately, c began within 15 ms of **any** A mark in four development
hits and two later. Moving the disputed start to c's second click
preserved both timing margins in two and one. After seeing the full
calls, b/c pulse spacings agreed within 0.05 ms and differed from A
by over 0.10 ms in 15/32 and 3/5 hits. **No hit** linked a, b, A and
c with reciprocal roles on a second tag. No other REC on the same
scoring tag contained a wearer start between a and c in a cued pause.

## A stereo hit and a miss from the same day

For 15 cued pauses on 2 March 2015 we could also check
[Paradise et al.'s stereo excerpts, S07](../SOURCES.md#s07-wham-clips).
The inferred mapping follows [#748](https://github.com/DenisSergeevitch/whales2human/pull/748).
All nine testable cue/return overlaps had identical samples, including
all five hits. Six misses had insufficient overlap. These are crops
from one recorder. A delay between its two microphones can help
distinguish sound paths. It does not measure the time between whales.

Using the [first two clicks](join-advance-plan.md#after-scoring-before-matching-prior-and-incoming-sounds),
we found a distinct A delay before prediction in two hits and four
misses. Also requiring the return to match the prior wearer left
one hit and four misses (c lines 28, 64, 66, 68, 218). Swapping A
and c passed zero times. On [third and later clicks](join-advance-plan.md#check-the-rest-of-each-sound-independently-of-its-opening),
both prior calls sounded more like c in 10 pairs and A in one.
Four lacked enough usable clicks. Only the following two passed
the opening screen and had enough later clicks to agree on c.

| S19A lines a, b, A, c | Last interval | Actual interval | A1 to c1 | A2 to c1 | Lag A1 / c1 | Similarity b to A / c on later clicks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 23, 26, 27, 28 | 7.932 s | 4.250 s | 717 ms | 365 ms | +9.0 / −8.7 µs | .47 / .98 |
| 214, 216, 217, 218 | 5.410 s | 6.719 s | 4,070 ms | 3,655 ms | −6.7 / +10.7 µs | .30 / .94 |

In the first case the cue raised the chance in the successful bin
from 6.54% to 9.66%. A shared rhythm remains plausible. The
previous non-wearer start (25) preceded b by 772 ms, close to the
717 ms lead this time. The cue on line 27 failed the opening pulse
spacing check. In the second case even that check passed on two
steps. All three cued predictions missed. The previous non-wearer
start (215) preceded b by 4.876 s.

We [searched the audio](join-advance-plan.md#final-check-for-a-missed-or-already-started-return)
for the wearer's earlier waveform, including between marks.
Maximum correlations against both prior calls in three successive
bins were .650, .591 and **.950** on clip 1244, then .688, .610 and
.703 on 1421. Only .950 cleared .80, at 716.5 ms. Neither crop
contained an earlier qualifying match. All four first and second
return clicks in the control crops scored above .93. We also found
five matches away from marks in clip 1420 during the earlier series
on line 214 and one after line 218 in clip 1403. Echoes, weak calls
or unmarked activity remain possible. These short clips cannot
establish silence between the recorded calls.

## The clearest May hit starts too early for click two

On [Gubnitsky et al.'s S04](../SOURCES.md#s04-may-recordings),
44 cued pauses contained 48 distinct cue/return pairs. The
[first-two-click comparison](early_entry.py) of A and c left
one hit and one miss. Full-scale samples affected 34 pairs, including
12 hits. Twelve more failed the similarity thresholds. Comparing A
to the preceding b instead, only the miss passed with the audio
available by decision time. This post hoc check uses the same
recordings and could miss a voice whose sound changed.

- **Hit, sw140b_Coda_13, rows 2, 4, 5, 6.** The return began
  407.26 ms after A's first mark and **50.40 ms before its second**
  (48.30 ms before by local peaks). If the marks and direct paths
  are right, waiting for click two is impossible. Click one remains
  possible. A and c had low opening similarity (.369), but b and A
  were similar (.871). Click two of c sits only 2.02 ms from A's
  fourth mark. Discarding the opening clicks and close marks, both
  prior calls still matched A better than c (.931 vs .872 and
  .890 vs .790). The worksheet pulse spacings for b, A and c
  were 3.38, 3.33 and 3.08 ms. The roles could be reversed.
- **Miss, sw140b_Coda_25, rows 3, 5, 6, 7.** The incoming call
  passed against both b and c. Later clicks favored c (.899 vs
  .392 and .977 vs .488). The next marked return came 3.533 s
  after A, outside all three cued bins.

Across the 48 pairs, 37 had too few usable later clicks. Six
favored c, two favored A and three split. The worksheet spacings
favored the recorded assignment in 17, reversal in two and neither
in 29. They may have influenced the labels. The stereo and mono
comparisons were added **after** the timing scores and never
changed those scores or the calling roles.

## Coverage and verification

Use the [expanded screen](join-pulse-checks.md#follow-up-on-the-duplicate-screen)
on Assayag et al.'s [S19A](../SOURCES.md#s19a-retagged-deployment),
one tag per date. [Jacobs et al., S06 v2](../SOURCES.md#s06-depth-and-posture)
supply motion on the same tag clock. We used file seconds, the supplied
sample rate and trailing medians. Offline processing and time alignment
may be imperfect. We retained 13 [S04](../SOURCES.md#s04-may-recordings)
sheets after the [original exclusions](join-pulse-checks.md#before-looking-at-may-scores).
Fieldwork by the Dominica Sperm Whale Project. Each column below uses
only the scoring views. The first five rows describe them. Remaining
rows account for every wearer start as a possible c.

| Count | Development | Later | May |
| --- | ---: | ---: | ---: |
| Calls / declared clicks | 2,423 / 13,938 | 618 / 3,309 | 367 / 2,088 |
| Unsafe calls, either role | 59 | 42 | 20 |
| Recording labels / labels with a cued pause | 99 / 23 | 50 / 9 | 13 / 9 |
| Blocks / blocks scored | 110 / 57 | 50 / 22 | 18 / 13 |
| Wearer starts | 848 | 226 | 196 |
| Fewer than two prior starts in block | 150 | 71 | 32 |
| Interval over 30 s | 20 | 4 | 6 |
| Wearer overlap | 0 | 0 | 2 |
| Intersects unsafe call | 48 | 40 | 11 |
| Release buffer or later | 19 | 0 | — |
| No early step before return or deadline | 14 | 0 | 13 |
| Missing motion | 0 | 0 | — |
| **Scored pauses** | **597** | **111** | **132** |

In 73, 34 and 16 blocks respectively, at least two wearer starts
were available by the end. Their terminal waits supply no c and
are outside the wearer-start accounting. Coverage and labels are
retrospective. The forecast is conditional on a recorded return.

Codex rebuilt the role links and timing with fractions, SQL windows,
a different spreadsheet reader, direct shifts and a separate solver
for the fitted coefficients. All 8,698 steps agreed on locators,
outcomes and flags. Predicted probabilities and gains agreed within
0.000000001, including the same rotation counts. A second FLAC
decoder, direct-form filters, separate lag estimates and direct
sliding correlations reproduced the waveform decisions and six
bin maxima. Five synthetic tests passed. A clean checkout with
fresh inputs reproduced all seven command outputs byte for byte
in the same environment. These are independent calculations on
the same evidence.

**Next test.** Use continuous recordings from new pairs with movement
on both animals. Assign each call and its arrival independently of
the forecast. Record whether a change in the wearer's rhythm was
already under way. Require enough cued pauses on multiple dates,
especially cases where continuing a shared rhythm and responding
to the new sound predict different start times.
