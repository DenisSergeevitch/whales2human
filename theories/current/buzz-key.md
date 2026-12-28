# T-3375 · Which minutes really contain a listed feeding buzz?

@Waland2 with OpenAI Codex · 26 December 2026 · Exploratory data check
· [Plan](../../experiments/buzz-key/plan.md)
· [Replay and row keys](../../experiments/buzz-key/README.md)

**Every one of the 257 repaired Norwegian minutes has a start time
in a public event table.** Even the number of starts agrees in each
minute. A forecast can now use the source rows behind these marks.
Two more minutes count as positive only if we include starts
that the archive labels as following another buzz.

## Which 257?

[T-2964](../../experiments/buzz-marks/README.md) found feeding buzzes
on the [field team's plots](../../SOURCES.md#s300f-norwegian-depth-plots)
where [Wensveen et al.](../../SOURCES.md#s160w-norway-2019-paired-tags)
gave a zero. [Another reading](https://github.com/DenisSergeevitch/whales2human/pull/3271)
put 141 of the 257 on sw19_244a and 116 on sw19_255b. A matching total
can hide a different forecast cue. We asked for exact minutes before
comparing them with [Burslem, Miller and Isojunno's archived events](../../SOURCES.md#s2648r-norwegian-sound-intervals).
All three releases describe the same recordings and may share an audit.

| Recording | Zeros restored by T-2964 | With listed starts | Starts | Still positive at ±1 s |
| --- | ---: | ---: | ---: | ---: |
| sw19_244a | 140 | 140 | 168 | 137 |
| sw19_255b | 117 | 117 | 149 | 114 |

**The exact match favors the 140/117 reading.** Each minute also has
a native minute row at the same UTC time with the same count under
both definitions below. Of 220 restored baseline minutes, 214 retain
a start even allowing every timestamp to move a second either way.
No cue was moved to improve a match.

Across the 17 tagged recordings there were 17,426 usable flags in
17,710 rows. Two recorders with no event series (248a, 250b) account
for 1,715 flags. We never substituted the second tag on the same whale.
On the other **15,711 flags** the original table misses 259 positives,
the repair misses two and neither has a positive without a listed
start. In baseline alone this is 222 versus two of 13,126. Of 6,190
BUZZ starts, 396 miss the minute tables (253 on 255d, 140 on 253a and
three singletons), two hit unknown flags and 5,792 land on known flags.
Starts can share a minute. All compared minutes fall between the first
and last timestamp of some event type on the tag. Internal gaps in
auditing remain possible. [Counts by deployment](../../experiments/buzz-key/summary.csv).

## Could an offset explain it?

In 15,681 minutes with finite neighbours, shifting the starts back
or forward one minute gives **3,496 or 3,498** disagreements against
the repair, versus **two** at the printed time. Across all 15,711
flags, one second earlier or later gives **111 or 89**, versus two.
These are stress tests, not estimates of clock accuracy. The two
remaining conflicts disappear only when omitting the 243–245 date
block. Dropping either block with a repair still leaves 117 or 142
original discrepancies. All six [date blocks](../../experiments/buzz-key/plan.md)
are reused. The counts describe this inventory, with no population
error bars or fresh test.

The two minute tables agree to 1 cm in first depth on all 7,887
exact UTC joins. Where both shifted controls exist, 7,873 depths
agree at zero and 112 each way one minute off. This check includes
250b and cannot validate 243a, which has no exact depth join.
Within each deployment, the range of event UTC minus elapsed time
is zero at millisecond resolution. A constant origin can still differ
between exports. [Controls and exclusions](../../experiments/buzz-key/output.txt).

## Two zeros where neither plot nor checked click list was available

Of the [1,371 such minutes](../../experiments/buzz-marks/README.md#the-minutes-that-no-page-draws),
371 have a mark and 373 have a released start. Both differences are on
sw19_243a in baseline. These are one-based positions, with the
original R row name separately in parentheses.

| S160W minute | S2648R event | Seconds into minute | Closest S2648R minute | nBUZZ | nBUZZ2 |
| --- | --- | ---: | --- | ---: | ---: |
| 3527 (31013) | 32263 | 31.641 | 25527 | 0 | 1 |
| 3561 (31047) | 32453 | 1.141 | 25561 | 0 | 1 |

Both remain positive for ±1 s. The second start would leave its
minute if shifted two seconds earlier. The nearest native minutes
start **8.4 s earlier** with different first depths. On their elapsed
clock the events fall 40.0 and 9.5 seconds in. The
[S429C list for 243a](../../experiments/buzz-marks/README.md#the-click-lists-of-s429c)
substantially repeats 241a and cannot settle the discrepancy.

[Post-score checks](../../experiments/buzz-key/follow-up.md) show why
a simple two-row correction is premature. On 12,758 native minutes
with an audit flag and a matching event stream, the counts from UTC
starts disagree with **nBUZZ in 12** and **nBUZZ2 in zero**.
All twelve have one extra start, three change presence and just two
have a start within one second of an edge. Counting overlapping
intervals or centring minutes at the timestamp gives 762 or 2,771
disagreements with nBUZZ. Using elapsed time gives 16. The smaller
release matches nBUZZ on all 12,416 joined records, with 1,463
large-table rows left over. The [authors' analysis](../../SOURCES.md#s2648r-norwegian-sound-intervals)
uses nBUZZ.

### What happens if we leave out repeat marks?

In [review](https://github.com/DenisSergeevitch/whales2human/pull/3375#discussion_r5061042291),
@storozhukkk suggested checking the event field `prev`. We repeated
that check after seeing the results. In 2019, 12 of the 6,190 starts
have `prev == "BUZZ"`. Seven are on 243a, two each on 253b and
255b, and one on 244a. Leaving out exactly those 12 reproduces
**nBUZZ on all 12,758 native minutes**. Counting them all reproduces
**nBUZZ2**. Use the field itself. Row 32262, just above 32263 in the
file, is labelled DW.

On the S160W grid, only rows **3527 and 3561** change presence.
Their starts have `sfromFC` values of 0.7 and 2.3 s respectively.
Omitting repeats reduces disagreements with the repaired flags from
two to zero in 15,711 minutes. Both readings still match the exact
counts on all 257 additions.

The simple exclusion fails on **four** minutes when extended to
all years. On the archive's 37,301 native minutes, counting BUZZ
starts with `FC == 1` matches nBUZZ2 throughout and differs from
nBUZZ in 105. Excluding repeats only when `sfromFC < 15` s matches
nBUZZ throughout. The reviewer chose 15 s after seeing the data.
This [reconstruction](../../experiments/buzz-key/follow-up.md) cannot
establish the authors' cutoff or tell us whether a repeated mark
represents another prey attempt. **Keep both readings on 243a.**
A zero in either field cannot establish silence.

## Does it touch paired forecasts?

[The closest forecast](../failed/buzz-side.md) uses A's most recent
complete minute before a gap to predict which tag has a buzz start in
the next minute. We rebuilt its 1,121 joint windows and checked both
tags' latest cues and outcomes, without fitting or rescoring the model.
All four flags agree with the event inventory after the 257-minute
repair, versus 845 or 835 windows with at least one disagreement after
shifting the list by a minute. Neither disputed 243a row is in a pair.

| Tags | Windows | Changed latest cue | Changed target | Either | Sensitive to independent ±1 s event errors |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 503 | 0 | 0 | 0 | 48 |
| 244a/245a | 181 | 42 | 44 | 56 | 12 |
| 255b/c | 259 | 46 | 50 | 60 | 14 |
| 259a/b | 178 | 0 | 0 | 0 | 12 |
| All | 1,121 | 88 | 94 | 116 | 86 |

The repair changes a latest cue or target on at least one tag in
**116** windows. Counting the four earlier history minutes too
raises this to **130**. Both are counts of changed input or outcome
flags. [The forecast replay](https://github.com/DenisSergeevitch/whales2human/pull/3425)
checks the scores separately.

The last column allows each event time to move separately. With
one common shift, 53 windows change at −1 s and 31 at +1 s.
Across the whole range, **84** distinct windows can change. The
other two use minute 2047 on 241b. Starts 29657 and 29662 fall
0.931 and 60.461 s after its left edge. A shared shift always
leaves at least one inside. Moving the first earlier and the
second later by one second puts both outside.

The same minute can be a target and later a cue. Of 2,482 distinct
minutes in those roles, 95 were restored and five of those lie close
enough to an edge to lose their only secure evidence. Thirteen of the
116 changed windows have **some** sensitive flag. In the
[owner's pivotal example](https://github.com/DenisSergeevitch/whales2human/pull/2964#issuecomment-8067362535),
resetting R row 32882 alone lost the third winning pair. Events 34580
and 34584 fall **14.741 and 53.641 s** into that minute (position 5395).
Both are well inside. [Diagnostics](../../experiments/buzz-key/diagnostics.txt).

This narrows the uncertainty over annotations. It cannot resolve
whether the forecast reflects B responding to A, B discounting its
own recent buzz, or a shared dive. Feeding buzzes indicate possible
attempts. These joins inherit wearer assignments, with no new check
of attachment, echo rejection, propagation delay, reception or prey
capture. Keep the [original and repaired results](../../experiments/buzz-marks/README.md#the-verdicts-that-change)
together. The model-derived states are still unrepaired.

**Next test.** Verify how the authors grouped repeated marks against
the original annotation rules. On fresh pairs with verified attachment,
synchronized direct arrivals and coverage, designate B in advance
and score its absolute onset probability after A's arrival against
B's history, depth and shared activity. Include windows in which
both or neither start. A side-only score cannot make that distinction.
