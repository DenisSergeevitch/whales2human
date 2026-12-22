# T02 · Predicting after the second click

@vezmenov with OpenAI Codex. Exploratory. The agent chose and will
implement this test and a separate check. All dates already studied.
[Prior result by @khakhulin](https://github.com/DenisSergeevitch/whales2human/pull/413)
at 863e20a assumed every onset known immediately. Their follow-up
reported .00944 and .02048 nats saved per interval by five bands of
recent starts beyond counts. We saw these results. Their delay test
concerned subsequent clicks. Here change **when a start becomes usable**.
[Shared rhythm](../theories/current/shared-rhythm.md) ·
[earlier wearer forecast](https://github.com/DenisSergeevitch/whales2human/pull/19).

## Decision before scoring

I expect A onset ages to help even when A entries are first released at
their **second click plus 100 ms**. Updating a forecast on the first
pulse assumes instant recognition. An alternative is that A and B enter
together, so the information comes too late. Yet another is that detecting
a second pulse is itself enough. Compare to the same bands timed from
release. Even the delayed forecast assumes correct source labels and
series boundaries once the second mark arrives. B is a known local role,
not necessarily an individual. No conclusion about reception at B.

Reconstruct the #413 interval sample. Use S01 sw106a 114b 119a 061b
078a 085a 090a, one view per development date, leave each out for fitting.
Then freeze fits on all seven and score S19A sw103a and both S04 May
dates separately. Use the same 27 May launch sheets, both roles 0 and
1 required. Keep every recording separate. No F04 date for selection.
Use the same span of at least 28 s and two or more roles per recording,
series of at least two clicks, every nonterminal same-role B start,
all other local roles pooled as A. Dates, calls, labels and returns are
all spent. This tests an information limit on these annotations.

At B start and each 250 ms until B next starts or ten seconds elapse,
predict another B start in the next 250 ms (open left, closed right).
Count survival bins too. Aggregate bin log losses in nats per interval,
then average by date equally. Logistic models with a unit ridge penalty
except intercept. Match #413 Own, plus number of A entries since B began
(log one plus count) and recording age at least 30 s. Compare to adding
log one plus counts of A starts in [0,.25), [.25,.5), [.5,1), [1,2)
and [2,4) seconds of age. Reproduce this comparison first assuming
immediate access. Then gate **every A start input** by release time
while counting by original onset, also for the old historical summaries.
Hold the B clock, continuing B clicks (100 ms delay) and recording
start fixed. Keep the two broader 5 and 30 s counts, the near-B
flag and the old delayed band in the comparison. Use the same delayed
counts baseline for the release-age rival, only replacing the five bands.
A sensitivity gives every A start a constant 500 ms wait instead.

Require 20 intervals on each date. Retire this rule for these data if
adding delayed onset ages to delayed counts fails to save .005 nats
per interval in either panel, or trails the release-age rival in both.
A candidate must also win at least five development and all three later
dates over counts, beat release ages in both panels, survive omission
of any one evaluation date and pass the rotation below. Otherwise
inconclusive. Report actual gains by date, largest errors, omissions
and the role-1 subset. Screen two disputed May sheets (140b 27, 143a 8)
and cross-role coincidences within 2 ms of either endpoint for a
stricter comparison. Also remove the busiest training date and refit.
These are robustness checks, never a new split.

On later dates rotate just the five delayed onset counts jointly among
successive grid steps of each recording and B role, circularly by
a random nonzero number of steps. Keep trained fits, broader history
and outcomes fixed. Require at most 5% of 999 draws (plus-one tail)
to save as much. These controls preserve bands and nearby sequences
apart from wraparound. They need not preserve compatible histories.
A separate implementation will verify release eligibility and scores.

Use the original S01, S19A and S04 pins in SOURCES.md and
experiments/inputs.sha256. Planned command from root with local inputs
outside the tree and Python, NumPy and xlrd installed is
`python3 -m experiments.confirmed "$D"`. Print scope, trials,
hits, losses, counterexamples and controls. No target is a claim of
unrecorded silence. No motion, source separation or travel time is
established by these records.

## Development record before the three later dates

With ee970d58 the immediate refit agrees at 2.826848 → 2.817411 on
2,057 intervals. The delayed rule wins five dates and saves .004492
(2.829640 → 2.825148). This is **below .005**, so it fails the rule
already. At a constant 500 ms it costs .001494. No change to rule
or comparison for the later dates. Report the later panel even if it
succeeds. The screened role-1 gain .010943 rests on eight intervals
on 29 April 2014. It loses on the other six dates. As a post-score
diagnostic inspect the eight calls and the alternative sw119b view
with the same six training dates. Do not select either by performance.

## Later result before a role and label check

On the frozen later dates, delayed ages save .007894 nats, all three
dates positive. No rotation reaches it. Timing from release does slightly
better than timing from onset. Omitting March 2 from training reverses
the pooled result. Role 1 still gains .010244 after that omission and
the cross-role screen. This unexpected subset motivated a post-score
check. Refit on role 1 only, excluding disputed sheets, contacts within
2 ms with **any other series** on either endpoint and duplicate credits
on S01 (both views of equal counts of four or more clicks, label 1
on different tags on that date with every gap within 2 ms). Discard
intervals without bridging. Retain the whole preceding annotated history
for estimating pace and context. This retrospective screen cannot be
used at issue. Report both panels, with a second later fit omitting
March 2. Compare a stronger rival as well, adding one variable per
age band counting newly recognized entries regardless of their
original onset ages. Does adding the original bands on top help?
Use the same penalty. This diagnostic cannot rescue a primary failure.
