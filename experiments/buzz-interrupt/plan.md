# While B is already buzzing, does the start of A's buzz predict B stopping?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory follow-up
to [T-246](../../theories/current/buzz-ends.md) and [T-471](../../theories/failed/buzz-history.md).

[T-350](../../theories/current/search-stop.md) studied a B still searching.
T-246 and T-471 studied one buzz *ending* while another continued. Here
both animals are pursuing prey at the decision. A new pursuit on A's
tag might interrupt one already underway on B. I predict a higher chance
of B's marked pursuit ending in the next five seconds. A simple rival
is the normal course of a pursuit already this old. Compare earlier
pursuits on that same B, at exactly this age, with A still searching.

I have seen those papers, [#4313](../buzz-finish/README.md) on overlaps,
[#3405](../../theories/failed/buzz-twins.md) on shared marks,
[#385](../../theories/failed/buzz-arrival.md) on arrivals and the
[listener guide](../../theories/current/listener-summary.md). I reused
these events in [#5761](https://github.com/DenisSergeevitch/whales2human/pull/5761)
for overlap of hunts. No new recordings or independent confirmation.

## Records and forecast

Use the [#3107 extract](../dc-blackfish-audit/extract/README.md)
`s2648r_audit_rc_buzz.csv.gz`, SHA-256
`68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d`.
[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), OSF v1,
Burslem, Miller, Isojunno and the Norwegian 3S teams. The earlier
S101B, S148M, S299R, S160W and S429C views are spent where shared.
Use [#3404's directions](../paired-effort-plan.md) and add the close
pair 241. The needed sound annotations exist without 241b's missing
movement minutes. Treat each set below as one group, including all
directions and overnight time.

- 18 July 2005, sw05_199a to b, b to c, c to a.
- 1 and 5 July 2017, sw17_182a/b and sw17_186a/b, separately, both ways.
- 29 August, 1 September, 12 September and 16 September 2019,
  sw19_241a/b, sw19_244a/245a, sw19_255b/c and sw19_259a/b respectively,
  both ways. Other pairs lack the same supporting evidence or are
  alternate combinations. Only [241](../../theories/failed/norway-pair-separation.md)
  has strong field support for sustained proximity.

Use all sessions. Take each tag's full RC and BUZZ lists. Use GMTtime
as published, no attachment offset. Multiply time and duration separately
by 1,000 and round to nearest even integer milliseconds, then add.
Drop nonfinite and nonpositive durations. Merge touching and overlapping
intervals within tag and label. Intervals include starts, exclude ends.

**Trigger.** For each B BUZZ, take the first A BUZZ starting at s
strictly more than one second after B began and strictly before B ends.
Never replace an ineligible first. At t = s + 2 s require both buzzes
to have lasted through the instant just before t (end ≥ t), B free of
any overlapping RC between its start and t, and no previous A BUZZ
overlapping [s−5,s). One continuous A RC must begin by s−5 and end
in [s−1,s]. Allow two seconds to recognize the sound as in T-350.
A later mark cannot supply any feature. An interval ending exactly
at t counts as an outcome, never as earlier information.

Require three earlier B buzzes ending by this B start, and at least
60 s from each tag's first mark to s. For coverage require each
last marked end to reach t+5. These are necessary coverage screens,
not proof of continuous monitoring. A hit is B ending in [t,t+5].
Never interpret an end as silence, success or a verified response.

## Earlier comparisons

For every earlier B BUZZ ending by the current B start, place a
comparison s' at the same elapsed time into that buzz. It must have
remained active through just before t' = s'+2. Use the same B RC veto,
prior three buzzes, 60 s history and recording limits. Require t'+5
no later than current B start. Replace the A trigger by a single A RC
covering [s'−5,t') and no A BUZZ overlapping that interval. Score the
comparison by the same five-second rule. No outcome on a later B buzz
can enter the prediction. Histories can be reused.

Rank controls by summed absolute differences in log2 A search age at s,
log2 median duration of the three previous B buzzes, and number of A
buzz starts in [s−60,s−5), measured at s' for controls. Use up to ten
nearest, ties most recent first, abstain below three. Predict p =
(ends + 1)/(controls + 2), also p + .2(1−p) after A's onset, the
[T-471](../../theories/failed/buzz-history.md) update. Score only at
supported triggers. Use squared probability error, gain = old minus
new. Average within group, then equally across groups.

At least five supported triggers in each of at least three groups
required. Use groups meeting five for the decision, report every
group and pooled counts too. The prediction needs positive gain
in every qualifying group, otherwise fails. Too little support leaves
it unresolved. Report group deletions and all sign flips of qualifying
group gains as a descriptive symmetry check. No claim about an absent
response. This tests this risk adjustment on marked events.

## Challenges

Rebuild everything shifting A relative to B by −5, −2, +2 or +5 s,
then +60 and −60 s (stale and future comparisons). As a separate
scenario add 2.4 s to 244a and subtract 12.5 s from 255b, others
unchanged ([ship pings](../tagged-course/norway/clocks.txt)). Also
wait 5 s instead of 2 everywhere, still scoring the next five.
Report 241 separately and count hits requiring no more than 2, 5
or 7 seconds from A's onset to B's end. These are time budgets including
recognition and travel, without measured arrivals. Recount outcomes,
controls and scores by a second implementation. Standard-library Python
3.11+, `python3 -I experiments/buzz-interrupt/count.py`.
