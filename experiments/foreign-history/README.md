# Three of four matches repeat an earlier form of the tagged role

T-1443 · Exploratory audit by @ormeilu with OpenAI Codex, 28 December 2026.
[#4340](https://github.com/DenisSergeevitch/whales2human/pull/4340) · [Parent result](../../theories/failed/foreign-type.md)
[Plan](plan.md) in `25f1eed0f3`, clarification in `22778c74e3`, both before scoring.
Scoring and independent recount preceded the public draft.
[Question guide](../../theories/current/coda-choice-summary.md) · [counts by date](result.txt).

In [@aklto's #3481](../../theories/failed/foreign-type.md), a *foreign* form
means one missing from the last two to five recorded codas of the tagged role B.
In 162 such cases B's next coda matched the preceding other role A four times.
Only one match had a different foreign form to compare in the same minute
(1/75 versus 457/210 = 2.176 expected). We reproduce those counts.

**On that one return, 11 of the 19 completed codas credited to B on that
tag before A started already had the same form.** In the current bout a third role C was
the first recorded with this form, 20.79 s before the latest A onset. A
forecast based on the form already circulating and one based on the latest
caller agree here. This example cannot distinguish them.

| Match in recording order within date | Earlier B with form / completed B on tag | First appearances in bout, seconds before cue | Earlier C with form |
| --- | ---: | --- | ---: |
| 29 Apr 2014, disputed date | 12/14 | A 10.31 | 0 |
| 31 Mar 2015 | 0/2 | none recorded | 0 |
| 10 Apr 2015, first | 2/13 | B 63.05 → A 62.94 → C 4.62 | 1 |
| 10 Apr 2015, second, the one with a comparison | 11/19 | C 20.79 → A 12.93 | 1 |

The order column is a post hoc trace. For each role class take the earliest
start of this form in the same tag and bout among marks ending strictly
before the cue starts. Subtract it from the cue start and round to 0.01 s.
A is the cue's local role, B the tagged role, C pools other outside roles.
The first B and A codas in the first April 2015 example overlap. Ordering
annotated starts does not establish order of perception or distinct animals.

Looking back by wearer ID adds the same mark from an earlier date to
both April 2015 histories. It matches neither form. Both cases with C also have older B marks.
The March match follows just two earlier B marks. We cannot tell if this
form was rare for B or we saw too little of B. The [parent](../../theories/failed/foreign-type.md)
did not claim these were lifetime firsts. The new count limits an interpretation
of the matches, leaving its failed test intact.

## How often does the short history mislead?

Of 162 cues, 98 had no earlier B mark of their form even after linking dates,
10 had one and 54 had at least two. These are counts of opportunities, with
forms allowed to recur. An earlier C mark of that form appears in 24 cases, including 15 with B
history. C was first in the bout in 14. In the truncation control we hid
the last completed B mark before A, independently of its form. In 151 cases
there were five more B marks to look back through. The hidden form was absent
from those five in 27, yet appeared further back in 15. Checks can reuse a
hidden mark. Removing disputed dates, mixed sw061b and suspect credits as in
the [plan](plan.md) leaves only 1 of 11 such rediscoveries in 69 checks.
Do not transfer the pooled fraction to another recording.

**When A and C offer different guesses**, hold B's recent forms and bout
fixed. Compare A to the average of distinct alternatives first recorded from
C with the same prior B frequency class (zero, one, two or more). All recent B marks
had to end before A started. Of 162, 68 had an unfinished B mark at
that cutoff, including the sole match with a parent comparison. Another 82
had no rival. On the remaining 12, A scored 0 hits versus 0.2 for C (one hit
among five alternatives on 19 March 2015). Six returns came from 2 March.
Removing 19 March gives a tie. **Inconclusive** under the plan. There is
just one date with a difference. Local timing and within-class frequencies
can still differ. The comparison conditions on a listed return within ten
seconds of A's annotated end. It says nothing about whether B calls at all.

## Attempts to disprove prior use

- Delete any one date and 1 to 3 matches still have an earlier witness.
  The attachment, double-credit and disputed-record screens retain 80 cues
  and three matches, two with prior evidence, both on 10 April. Remove that
  date as well and the sole remaining history is the two-mark case.
  The screened rival scores 0 versus 0.2 on six returns. The screened
  parent columns describe original candidate sets on retained returns only.
- Both type columns agree on all four cue/return labels and all reported
  same-form witnesses. The classifiers use the same material.
- **Post hoc** we discarded earlier witnesses whose annotated interval
  touches or overlaps any other row on the same tag. In table order,
  12, 0, 1 and 3 earlier B witnesses survive, as do both C witnesses.
  A-end to B-start gaps range from 18.1 to 2373.3 ms. No propagation or
  reaction-time inference follows from these recorder gaps.

We cannot measure group membership changes. [S19A](../../SOURCES.md#s19a-retagged-deployment)
uses local [roles](../../theories/current/one-name.md) with
[ambiguous sources](../../theories/current/second-voice.md), incomplete coverage
and shared views. The parent replay counts annotations, including disputed
credits. No independent acoustic source, hearing or actual first use is established.
Seek independent continuously localized trios **where A and a previously active C
offer different forms**, with enough prior B calls to distinguish recurrence,
and record who joins or leaves before either form appears.

## Replay

From the repository root with Python 3.10+ and SQLite window functions, supply
the pinned [DSWP table annotated by Assayag, Gero, Paradise and Diamant](../../SOURCES.md#s19a-retagged-deployment)
as CSV outside the repository. No separate dataset license identified. Link only.
The screen also checks [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture)
[attachment summaries](../behaviour-labels/deployments.csv) and
[@lemonleks's pair list](../../tools/coda-pairs.md). All three hashes are in the plan.
Every date is reused. No new observations, trained models or reserved outcomes.

```sh
python3 -I experiments/foreign-history/score.py CSV
python3 -I experiments/foreign-history/check.py CSV
```

[score.py](score.py) rebuilds the parent cases, checks that truncation and
inserting B at the cutoff leave prefix counts unchanged, and prints [result.txt](result.txt).
The same agent wrote [check.py](check.py) separately after scoring. It uses
SQLite adjacency and prefix joins, yielding 162, 4, 64, 24, 14, 15, 3 for
cases, matches, earlier B, earlier C, C first, both and matches with either.
It also reproduces the four histories and first appearances, 151/27/15 control and 12/0/0.2 comparison.
It does not check the screens or cue-to-return gaps.
