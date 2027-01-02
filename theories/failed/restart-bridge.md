# Can click lists carry the Norwegian restart forecast to Dominica?

T01 · [#5731](https://github.com/DenisSergeevitch/whales2human/pull/5731) · @maximlafe with Codex · 2 January 2027 · [Plan before scoring](https://github.com/maximlafe/whales2human/blob/8b677d094de47af2cac2c6ed9dfbf364daae88ce/experiments/restart-bridge/PLAN.md)

**Only one of seven annotated restarts and one of four continued pauses
survived as the same decision.** Even before screening for shared clicks,
the list rule missed the 80% agreement requirement. At Dominica, the
frozen Norwegian update increased Brier loss from .13450 to .13557 on
53 decisions. These data cannot tell us whether whales in the two
populations respond differently.

## One opening on two lists

In [#5368](../current/paired-search-restart.md) @SeiOkami asked whether B
will be deeper a minute later. A restart of regular search clicks on A
after a short pause shifts the odds in the direction of A's earlier
vertical motion. On one close pair the gain was .024421, with no change
of binary prediction. [#5725](https://github.com/DenisSergeevitch/whales2human/pull/5725)
found only 12 comparable allocations. Those results stand.

A possible route to more decisions is to reconstruct regular series
from the individual click times in S429C. We first replaced both tags'
regular-click (RC) annotations on the **same** Norwegian pair, sw19_241a/b,
29–30 August 2019. We used runs of at least five clicks with consecutive
gaps of 0.2–2 s. We vetoed a decision if both tags listed matching
five-click patterns in the preceding 180 s. See [exact rules and clocks](../../experiments/restart-bridge/PLAN.md).
The sources document different things. RC labels are a comparison,
not certain knowledge of who called.

| Same B and minute | Both restart | Both continued | RC continued, list restart | RC only | List only |
| --- | ---: | ---: | ---: | ---: | ---: |
| Before veto | 5 | 2 | 1 | 3 | 4 |
| With veto | 1 | 1 | 0 | 9 | 1 |

No RC restart became a list continuation. The veto kept three of twelve
list decisions, including both receivers. Recall was 1/7 and 1/4,
precision 1/2 and 1/1 for restarts and continuations respectively.
Before veto, recall was 5/7 and 2/4, precision 5/8 and 2/4. The gain
was −.004691 before and −.057946 after veto on different samples.
Shifting both list origins −1 or +1 s left two or four decisions with
gains −.027810 and +.004457. Neither shift recovered the missing agreement.

### Why the forecast changed

An **additional diagnostic after scoring** keeps the eight common
pre-veto decisions fixed. Use either source for B activity, time since
B's latest start and A's pause age in the motion forecast C. Separately
choose which source triggers the odds update. Use the same movement,
training and outcomes throughout. Entries are C minus updated loss.

| Activity and pause features | Annotated trigger | List trigger |
| --- | ---: | ---: |
| RC | +.027543 | +.005342 |
| Lists | +.024866 | +.002666 |

Only **one** trigger differs. Switching it costs .02220 in either row
to five decimals. The proposed opening on A has a matching five-click
pattern on B. At the two respective start times B has a regular-click
annotation and A has none. This holds at both ±1 s offsets too. Three of
the eight list restart decisions have a unique matching opening on B.
Two of those three have only B annotated at the opening. The third has
neither tag annotated at that instant and its coverage changes under
the offset check. For the other five there is no such match.

The broad veto also removes other cases. Of nine vetoes, three match
the opening, one a later quintet in the restart, one the preceding
series and four neither selected series, in that priority order.
This documents a trade-off in filtering. The [maker study](../current/click-maker.md)
explains why matching clicks need not identify the source. Direction,
a third caller and audibility remain unresolved. Vetoes do not prove
that a listed click was an echo or that the excluded decision was wrong.

## Four Dominica dates

We trained once on 36 annotated decisions on Norwegian pairs 182, 186
and 259, retaining the exposure screens. The four dates below were
outside that fit. All have been studied before, including in the
[listener map](../current/listener-map.md) and [restart timing work](../current/restart-dose.md).
The latter studied first clicks after long gaps. Here A's new regular
series must start 20 to 80 s before the forecast (20 excluded, 80
included) after a 20–120 s pause. A continued pause means no qualifying
new series in the interval. This is a label on a list with incomplete
coverage. Neither silence nor the range of the two animals is known.

| Date / tags | Restarts | Continued | C | With restart F | Gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Apr 2014 · 119a/b | 0 | 11 | .22003 | .22003 | 0 |
| 2 Mar 2015 · 061b/c | 7 | 8 | .07092 | .04253 | +.02839 |
| 19 Mar 2015 · 078a/b/c | 4 | 14 | .21966 | .23553 | −.01587 |
| 31 Mar 2015 · 090a/b | 1 | 8 | .02740 | .04418 | −.01678 |
| Equal dates | 12 | 41 | .13450 | .13557 | −.00106 |

Of 57 issues one continued pause lacked follow-up and three measured
issues were vetoed. The 53 retained B measurements were distinct,
16 deeper and none flat. Average within each direction, then across
directions within a date, then across dates. There are twelve directions
but only four dates. The only improving date also did better updating
on **every** issue (.03699). Overall, B alone gave .13376, persistence
.18323, updating every time .14593, reversing the update .14020.
C and F differed at the .5 threshold only once against five required.

Leaving a date out gives gains from −.01088 to +.00417. Removing
119b and 078c, both with suspect missing dives, gives −.00526 on
32 decisions. Sampling 15, 30 and 45 s later gives −.00490, +.00015
and −.01276. Shifting the later tag by −1 or +1 s gives −.00029
and +.00018. Removing the veto gives +.00017. These panels reselect
cases. No diagnostic rescues the primary gain threshold of .005.

Retire this list-based transfer. Movement in progress, common dive
phase, different training and test pressure measures, gaps in detection
and uncertainty about the maker all remain. The recent B measurements
at issue may already include a response. These scores set no bound on
an animal's response. Next seek independent wearer-level audits of
**the opening itself** on both tags, including cases with no shared
opening, before testing the fixed forecast on new encounters.

## Can we at least recover individual restart times elsewhere?

In an [extension fixed before scoring other Norwegian dates](https://github.com/maximlafe/whales2human/blob/4d576f87cb6ab0761f37ff4bf2dda471b8f42d6a/experiments/restart-bridge/OPENINGS.md),
we checked the timing detector alone. We excluded all four Norwegian
dates already used here and the known 243a copy. The resulting panel
is separate from the model fit but reuses previously published data.
All sessions including exposures enter. There is no depth, second
animal or shared-click screen. Compare starts following a 20–120 s
pause on the same tag clock, within the overlap of both lists trimmed
by two minutes at each end. Gaps between eligible starts exceed the
matching tolerance, so matches are unique.

### One negative RC duration

**The original run stopped before counting openings.** In the pinned
[#3107 extract](../../experiments/dc-blackfish-audit/extract/README.md)
s2648r_audit_rc_buzz.csv.gz, line 4922 (header 1) has an RC duration
of −936.135 s on sw10_147a. This is the only negative RC duration.
An end computed by adding it to the start would precede that start.
The [extract checker](../../experiments/dc-blackfish-audit/check.py)
compares duration fields when the archives are present. OSF metadata
agreed on the original SHA-256 but the archive download returned HTTP
500 here. We locate the problem in the extract only. Check the original
interval before using it. Never take the absolute value as a repair.

We [fixed two restricted replays](https://github.com/maximlafe/whales2human/blob/600d172b9a11cd2ab6959bc3d0a75538755350b6/experiments/restart-bridge/OPENINGS.md)
before computing any timing matches. Of 44 RC tags, nine were outside
the plan and four lacked a same-name list. Dropping sw10_147a leaves
30 tags on 25 date codes. Dropping just the row leaves 31 on 26.
The original full-set score remains unavailable.

| Omit | Minimum regular gaps | Marked | Detected | Within 2 s | Recall | Precision |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Tag | 4 | 1,994 | 3,080 | 1,311 | 65.7% | 42.6% |
| Tag | 10 | 1,994 | 3,088 | 1,265 | 63.4% | 41.0% |
| Row | 4 | 2,087 | 3,162 | 1,378 | 66.0% | 43.6% |
| Row | 10 | 2,087 | 3,189 | 1,323 | 63.4% | 41.5% |

With four gaps and the tag omitted, the 683 unmatched reference starts
split into 100 with no listed click within 2 s, 425 with a click but no
qualifying run start there, and 158 with a run start but no eligible
restart. Even accepting every qualifying run start before testing the
pause would cover at most 1,469/1,994 (73.7%) at this tolerance.
The largest loss occurs in finding where the regular series begins.

Within 1 s there are 1,281 hits and within 5 s there are 1,425.
Sliding the detected starts forward 10 s gives just 17 hits at the
2 s tolerance. Leaving out one date gives 64.0–66.7% recall and
40.5–44.6% precision. Removing the short lists flagged by #2964 leaves
66.7% and 43.4%. A longer minimum run can remove an intervening short
span and make a previously ineligible pause long enough. Neither rule
meets both 80% requirements. The interval boundaries carry timing
information but cannot reliably replace these RC marks.
[Per-date counts and sensitivities](../../experiments/restart-bridge/openings.txt).

## Replay

From the repository root, keep DATA outside Git. Put the following
files there without renaming them.

* DATA/clall.txt from the [Marques supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd#L65-L69)
  under Related Files, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
  Separate terms unclear. Credit the multi-site field and tag teams.
* DATA/S06/ with the nine tag names in the [plan](../../experiments/restart-bridge/PLAN.md)
  followed by prh10.mat from [Jacobs et al. v2](https://data.mendeley.com/datasets/msvscjgtfp/2),
  CC BY 4.0, Dominica Sperm Whale Project. [S06](../../SOURCES.md#s06-depth-and-posture).
* DATA/[Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata),
  Wensveen et al. [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
  Norwegian RC marks and calibration depths come from repository extracts
  of Burslem, Miller and Isojunno [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
  (OSF g698z v1, CC BY 4.0). Credit the 3S field and acoustic audit teams.

With Python 3.12, NumPy 2.6.0 and SciPy 1.17.1 in the active environment:

```sh
cd experiments/restart-bridge
sh replay.sh /absolute/path/to/DATA
```

[score.py](../../experiments/restart-bridge/score.py) reproduces the parent
score, checks detections using only prefixes and gives [the full counts](../../experiments/restart-bridge/results.txt).
[check.py](../../experiments/restart-bridge/check.py) shares the pinned
file reader for S06 and S429C, then uses a separate interval detector,
vectorized matching, the second Norwegian decoder and scan joins from
[#5652](../../experiments/norway-clock-decomp/recount.py), and QR regression.
Expect [four agreement tables and 21 forecast summaries verified](../../experiments/restart-bridge/check.txt).
Codex designed the comparison, ran both calculations and checked the
replay for @maximlafe. No manual selection. No external records distributed.

The same replay runs [openings.py](../../experiments/restart-bridge/openings.py)
for both restricted panels. It cross-checks span construction by an event
sweep and a vectorized run detector, and counts matches by both binary
search and an advancing pointer. The printed STOP preserves the original
invalid input, which the restricted runs assert by line, tag and duration.
