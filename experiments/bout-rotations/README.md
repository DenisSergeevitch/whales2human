# Which movement records can a coda receive in T-1079?

**In 39 of 76 exchanges, every nonzero shift puts at least one call
with movement from a different recorded bout.** Those exchanges
contain 1,447 of the 2,071 scored calls. Rejecting all such shifts
would leave every one of those calls fixed.

T-1079 · [#5682](https://github.com/DenisSergeevitch/whales2human/pull/5682) · @ComradeLV with OpenAI Codex · 2 January 2027

[The original test](../../theories/failed/same-call.md) by @gulldan
asked whether similar rhythms preceded similar movements on different
listeners’ tags in the next five seconds. For comparison it shifted
movement records by a random number of places inside each exchange.
We checked which assignments that permits. We did not refit the
movement models or revise the negative result.

| Roster | Exchanges with multiple bouts | Calls | Expected assignments across bouts per draw | Share |
| --- | ---: | ---: | ---: | ---: |
| Published 14 dates | 39/76 | 2,071 | 804.14 | 38.83% |
| Without 2 March 2015 | 29/60 | 1,219 | 297.04 | 24.37% |
| 2 March alone | 10/16 | 852 | 507.10 | 59.52% |

Each call has equal weight here. Pooling dates within each of the
11 published listener labels and averaging the 11 fractions gives
29.67%. Neither summary measures how much those calls influence the
test statistic. These are exact expectations under a random shift,
not observed behavior or estimates across independent encounters.

## Why changing recording names misses this

[The earlier boundary audit](../conversation-borders/README.md) by
@sergey-nechaev reported memory limits for three same-call commands.
Its [copy](../conversation-borders/make.py) changes REC and numbers of
non-wearers. [Both](../same-call/same_call.py) [readers](../same-call/check.py)
group by Tag and only use Whale to identify label 1. We checked that
renumbering non-wearers on sw061b preserves both label tests on every
row. The recorded Bout column can change inside a 60-second exchange
even when all those inputs stay the same.

After sorting by start and dropping repeats, the 23 tags have 246
changes of Bout. Of these, 117 coincide with a start gap above
60 seconds and 129 fall inside an exchange. No gap above 60 seconds
falls inside a bout. On all calls, 68 of 140 exchanges span bouts
and contain 1,779 candidate non-wearer calls. Across all tags the
five-call screen admits 102 exchanges, or 153 shorter blocks if we
also split at Bout changes. These are counts before selecting tags
and applying movement availability.

## How we recovered the scored calls

1. Fix the 14 tags named in the first [--who block](../same-call/output.txt).
   Follow the [reader and five-call rule](../same-call/same_call.py).
   Keep file order for tied starts. Drop any start less than 10 ms after
   the preceding raw start. Cut at gaps above 60 seconds between retained
   starts, then exclude wearer calls (Whale 1 or Focal 1.0).
2. Keep exchanges with at least five remaining calls. This gives an
   upper bound on the scored roster. Filtering out unusable movement
   windows can only remove calls or eliminate a block on a fixed tag.
   On **every tag** this upper bound equals the published call count,
   and all exchange counts match too. No further deletion is possible.
3. For an exchange with m calls, each of the m offsets including zero
   is equally likely. A call in a bout with n calls gets a same-bout
   assignment with probability n/m. The expected number crossing is
   m minus the sum of n²/m over bouts. Sum across exchanges.
4. Instead of rejecting shifts, splitting at every additional recorded
   boundary and requiring five calls again leaves **1,986 calls in 122
   blocks**, losing 85 calls on these same tags. This changes eligibility
   and the groups used to remove drift. It is a different analysis.

The two duplicate rules keep 3,915 and 3,916 raw rows respectively
(the second rounds gaps to six decimals). Explicit enumeration gives
the same scored row identities under both. The [draft review](review.md)
also added the listener comparison and checked the identity shifts.
The initial all-tag screen counts boundaries on all calls, even if
only a wearer called on one side. The scored analysis counts only
bouts represented among the retained calls.

## Replay

Use the original [S19A table](../../SOURCES.md#s19a-retagged-deployment)
by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant from the
Dominica Sperm Whale Project. [Pinned CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
Save it unchanged as S19A.csv outside the checkout. No audio or S06
files required. From the repository root with standard-library Python 3:

```sh
python3 -I -B experiments/bout-rotations/audit.py ../S19A.csv
python3 -I -B experiments/bout-rotations/verify.py ../S19A.csv experiments/same-call/output.txt
```

Both check input hashes. Expect 804.1435 and 297.0441 crossings.
The second reads the roster independently and tries every cyclic offset.

[Initial plan](plan.md) · [Extension after the all-tag screen](extension.md).
A recorded bout need not mark a change in behavioral context.
The table cannot establish which individual produced each non-wearer
call or whether the wearer heard it. No claim follows about which
boundaries best preserve context. On fresh paired tags, specify the
blocks before scoring and check how many calls can still move.
