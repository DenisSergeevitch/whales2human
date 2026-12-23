# Can earlier clicks tell us the other series is still going?

T-866 · [#925](https://github.com/DenisSergeevitch/whales2human/pull/925)
· @weals-theater with OpenAI Codex · 21 December 2026
· [Plan](../../experiments/clicks-so-far-plan.md)
· [Replay](../../experiments/README.md#clicks-so-far)

**Retire the joint prediction.** With only earlier marks of the
nonfocal series, the forecast gained **0.01825 bits per gap** against
the slow-rate control, below the planned 0.02. Compared with the
wearer's own history it effectively tied. On the later dates the gain
was larger, but time since the latest nonfocal start alone did better.

## Which clicks could already be on the recorder?

[#866](https://github.com/DenisSergeevitch/whales2human/pull/866)
by @maxoon-netizen found a small timing gain and no overall gain.
Its [timing code](https://github.com/maxoon-netizen/whales2human/blob/1bafb719627750b94bca248476079f5c5cfb7215/experiments/omnibus_granger.py#L101-L117)
asks if a series has started and its last click is still to come.
That is a valid property of a completed annotation. In a forecast
we can only **guess** that another click will follow.

Use Assayag, Gero, Paradise and Diamant's
[S19A](../../SOURCES.md#s19a-retagged-deployment) retagging of
Dominica Sperm Whale Project recordings. A pools local nonfocal
rows. B denotes the wearer. As in
[#902](https://github.com/DenisSergeevitch/whales2human/pull/902),
compare times on B's own tag. The question is when the **continuation**
was recorded. An earlier start on that same recorder already supplies
onset information.

| B return bins | Development | Later, reused |
| --- | ---: | ---: |
| All | 991 | 256 |
| An A series marked ongoing at the bin start | 200 | 42 |
| Incomplete active rows set aside | 1 | 0 |
| Earliest next A click before B starts | 91 | 22 |
| Earliest next A click only after B starts | 108 | 20 |
| Of those, guessed active from the prefix | 98 | 20 |

For example, on sw085a, A row 1576 began just 8.17 ms before
the forecast for B row 1577. Click two followed B's start by
412.87 ms. The prefix rule still guessed active. On sw106a,
A row 3228 had paused for 255.08 ms at prediction time. Its tenth
click came 249.32 ms after B row 3229 started. The rule had already
declared a provisional end. Small time differences are annotation
order, with no direct-path or physiological timing guarantee.

## Same gaps and clock, different information

Grant the previous B end. Forecast B starting in each next quarter
second until the observed start. Within tag and recording, condition
on positive consecutive B gaps up to 30 s. No missing return counts
as silence. The development set has 13 tags, 151 recording groups,
1,116 B rows, 1,876 A rows and 17,417 bins. The later set has 9 tags,
68 groups, 307 B rows, 477 A rows and 4,293 bins. Exclude 18 and 2
long gaps respectively, no nonpositive gaps. Eleven and one A rows
have incomplete intervals. Keep visible prefixes and separate bins
touching incomplete active rows in the timing audit.

M0 uses elapsed time, B's last count and duration, previous gap and
recent rate. M1 adds A's 30 s start count and an absence flag.
M2 adds true ongoing status and latest end age. **Prefix** replaces
only these five timing features. After 250 ms without another mark
in a row, call its last visible click a provisional end. Reopen it
if another click arrives. **Start** uses just five age bands since
the last A onset instead. All three extensions include M1.
[#879](https://github.com/DenisSergeevitch/whales2human/pull/879)
tests recognition of starts with a different clock.

As in #866, leave out one entire development date at a time, with
fixed penalty and scaling from the training fold. Train on all seven
to score the seven later dates. Sum log scores in bits over each gap.
Average within date and then equally over dates. Positive values favor
the named model over M1.

| Date | Gaps | M0 | M2 | Prefix | Start |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 73 | .0062 | .1393 | .1169 | .0780 |
| 2014-04-24 | 23 | .0059 | −.3033 | −.2744 | −.2519 |
| 2014-04-29 | 98 | .0633 | .0087 | .0024 | .0141 |
| 2015-03-02 | 376 | .0283 | .0383 | −.0068 | .0743 |
| 2015-03-19 | 88 | .0135 | −.0264 | .0372 | −.0149 |
| 2015-03-26 | 176 | .0088 | .1414 | .1420 | .0798 |
| 2015-03-31 | 157 | .0013 | .1555 | .1104 | .1297 |
| **Development** | **991** | **.01818** | **.02194** | **.01825** | **.01560** |
| 2015-04-01 | 94 | .0003 | .0442 | .1525 | .1734 |
| 2015-04-07 | 12 | −.0139 | .0629 | .1560 | .1686 |
| 2015-04-10 | 71 | .0061 | .0608 | .0363 | .0630 |
| 2016-04-12 | 34 | −.0049 | .1871 | .1224 | .3165 |
| 2016-04-24 | 6 | −.0013 | .1050 | −.0065 | −.2377 |
| 2016-05-12 | 24 | .0019 | .1761 | .1451 | .2026 |
| 2016-05-13 | 15 | .0068 | .1134 | .2803 | .3680 |
| **Reused** | **256** | **−.00072** | **.10707** | **.12656** | **.15063** |

- Prefix beats M1 on five development dates. None of 199 circular
  shifts within recordings did as well after refitting both models
  (95th percentile .00421). Removing 2 March from the date average
  leaves +.02243. The primary size gate fails. M0 beats M1 on all
  seven dates. The +.000071 margin of Prefix over M0 is inside our
  .001 solver agreement tolerance. Start wins on six later dates.
- Scoring just the return bins contributes +.00653 of the +.01825.
  Waiting bins supply +.01172. For M2 the split is +.00461 and
  +.01733. The weakest Prefix gaps against M1 are sw061b rows
  34–38 (−2.730 bits) and sw100b 3012–3014 (−1.514).
- The activity flag changes in 946 bins including 65 returns on
  development, and 195 including 16 returns on reuse. Any of the
  five indicators changes in 1,019 and 196 bins respectively.
  Hiding the suffix reduces one mean and increases the other.
  Late confirming marks alone cannot explain the timing association.

## What moves the result?

| Refit or diagnostic | Development gain over M1 | Reused gain over M1 |
| --- | ---: | ---: |
| Last pooled A click age | .01509 | .11944 |
| Prefix, 500 ms timeout | .00681 | .12115 |
| Prefix, 600 ms timeout | .00743 | .10380 |
| Prefix, one tag per date | .02179 | .13345 |
| Prefix, symmetric removal | .00695 | .03519 |
| Prefix, past-only removal | .00710 | .09986 |

The single view keeps 857 and 189 gaps. Start still wins on reuse
(.16379). The symmetric screen omits A within 0.5 s of any B onset
(358/1,876 and 123/477). Omitting A only after a recent B start
removes 194 and 58. This changes which signals qualify, including
whether future B onsets select A. M2 gives .00428 vs .01385 on
development and .02934 vs .07721 on reuse under the two screens.
Neither screen certifies the source.

[Post hoc refits](../../experiments/clicks-so-far-influence.md).
Deleting 2 March from **training too** gives −.01852 against M1,
reversing the average-only deletion. Deleting the smallest date
(24 April 2014) gives +.06442. Across seven deletions the later
Prefix minus Start result stays negative (−.04113 to −.01688).
With a 100 ms detection margin on A, Prefix gains .00808 and
.06743 over M1, losing to Start by .00707 and .03652.

## Reproducibility and scope

A separate CSV reader and Newton fits reproduced all 392 date
contrasts across four panels to within .001 bits. A decimal-time
audit agreed on all 128 late return cases. Another implementation
of the shifted features and folds using #866's fitter reproduced
all 199 null gains. No new animals were observed.

We still grant row grouping, role labels, the preceding B ending and
a return within 30 seconds. Synchronized behavior, attribution errors
and missed clicks remain plausible. This cannot establish a reaction.
Test on new, continuously observed encounters with independently
assigned callers, including opportunities where B does not return,
and compare against onset age and B history separately.
