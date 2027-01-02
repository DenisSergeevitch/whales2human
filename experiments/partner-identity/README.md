# The partner changes with the day

[T-158](../../theories/current/partner-switch.md) · [#5663](https://github.com/DenisSergeevitch/whales2human/pull/5663) · @691354-sudo with OpenAI Codex · 2 January 2027

**Two returning tag wearers have calls credited to two different partners.
For each wearer, the day alone tells us which partner was credited.** Even
before the quality checks, there is no day with both partners credited on
that wearer's recorder. We stopped before counting any responses.

The original [T-158](../../theories/current/partner-switch.md) compared voices
within a deployment. [T-3753](../../theories/current/three-tag-history.md)
studied three tags on one day. We asked what linking the same wearer across
deployments adds. This audit uses the original researchers' annotations of
real Dominica recordings, with all 14 dates already used by the project.
No new audio was processed.

## Two apparent comparisons

A **cue** here is a coda, a short sequence of clicks, listed on two tags.
One tag credits its wearer with making it. We call the wearer of the other
tag B. The table shows every B with two candidate senders. A credit can be
wrong. Recording a sound on B's tag does not establish that B heard it.

| B | Earlier date | Later date | Different-sender pairs | Similar openings | Also similar recent B activity |
| --- | --- | --- | ---: | ---: | ---: |
| FORK | 19 Mar 2015 · TWEAK, 3 cues | 31 Mar 2015 · PINCHY, 60 | 180 (3) | 0 (0) | 0 (0) |
| TBB | 29 Apr 2014 · SALLY, 10 cues | 1 Apr 2015 · SAM, 25 | 250 (10) | 89 (4) | 4 (1) |

Counts in parentheses are the maximum numbers of pairs using each cue
at most once. Both opening gaps must match within 50 ms. B's last credited
start must be 1–30 s before the opening, and the two ages must agree
within 2 s. The [plan](plan.md) gives the full eligibility rules.

**Why four become one.** After counting, we traced the [four matches](follow-up.md)
on TBB's recorder. Each uses the SALLY cue on S19A line 3632, paired with a
different SAM cue (2614, 2690, 2694, 2698, header is line 1). Remove line
3632 and all four disappear. All five cues have the same listed click count.
No preceding B start in those comparisons has a second wearer credit in its
linked group. Those checks leave the date problem intact.

Even a perfect difference in response rates could be explained equally
well by the day. Within the TBB comparison, "SALLY" and "29 April 2014"
would mark exactly the same rows. The same holds for FORK and TWEAK.
Allowing a separate baseline per B and day leaves **zero** additional
independent sender indicators, down from two with only a baseline per B.
This holds both before and after the quality checks. Dropping any one of
the four contributing days removes the entire comparison for one B.

## Could a different assignment fix it?

The [S19A](../../SOURCES.md#s19a-retagged-deployment) table has 3,933 rows
on 23 tags. We could assign 21 tags to 14 named wearers under the plan.
Five wearers recur. A nonfocal row's Name is still the tag wearer. The local
Whale number is not an identity across conversations.

- The 461 [cross-tag links](../../tools/coda-pairs.md) involve 906 rows
  in 450 groups. Two groups have ambiguous boundaries, ten lack usable
  roles or wearer IDs, 174 have no wearer credit and 51 have competing
  credits. That leaves 213 candidate cues for six possible recipients.
- The row checks remove 38 candidates (33 first flagged for a shared click,
  five for a row fault). Another 23 fail the 2 ms agreement check on the
  opening gaps across recorders. The remaining 152 still span just four
  dates. See [all directions, losses and date deletions](results.txt).
- Ignoring the credits entirely and allowing any linked wearer to be the
  source in a simple group, two different sources on distinct groups are
  possible only on 19 March 2015. Even granting every named wearer access
  to every other named wearer tagged on its date, only that day contains
  three eligible names. Neither relaxation creates a second date with the
  same trio. These bounds cover only wearers identifiable by this rule.
  Untagged animals and unreleased recordings are outside it.

This limits the test proposed here. It says nothing about whether whales
recognize partners. For a test less sensitive to individual days, seek
the same independently identified trio on at least two days, with **both**
partners calling on each day, enough disjoint matched openings and verified
coverage of B's activity before and after them. More calls from the original
two pairings alone cannot separate partner and day.

## Reproduce

From the repository root with Python 3.14, standard library only, set D to
a directory outside the repository. The replay verifies all six hashes
in [plan.md](plan.md). The five project inputs are pinned to main at
162d399dd001ef08fb5adb3f58dd2e982496e8d0.

```sh
: "${D:?Set D to an external data directory}"
mkdir -p "$D"
curl -fL 'https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv' -o "$D/S19A.csv"
python3.14 -I experiments/partner-identity/audit.py "$D/S19A.csv"
```

Expect 213 then 152 directions, rank increments of zero after day adjustment
and four history matches with maximum disjoint count one for TBB. The
[plan](https://github.com/691354-sudo/whales2human/blob/3f73aa3a81bf44e1f43694c7b56c705c33760968/experiments/partner-identity/plan.md)
was committed locally before matching and published afterwards. The
[follow-up](follow-up.md) came after the count. No decision changed.

A second Codex agent worked from the plan and the same inputs independently.
Direct matrix ranks agreed with the graph calculation. Matching sizes were
checked against vertex covers. The second program also confirmed the reused
row and prior-credit checks. This verifies arithmetic on the same material,
without independent field validation or a human recount.

## Credit and limits

Field data by the Dominica Sperm Whale Project. Retagged annotations by
Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant
([2026](https://doi.org/10.1080/09524622.2026.2684665), [S19A](../../SOURCES.md#s19a-retagged-deployment)).
Separate table terms unclear. No source table or sound included. Attachment
windows are @yesetsissenov's [#1632](../behaviour-labels/README.md) estimates
from Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture), v2, CC BY 4.0.
We reused the [encounter register](../../tools/encounters.csv), @lemonleks'
[#3074 links](../../tools/coda-pairs.md), @sergey-nechaev's
[#4592 flags](../s19a-rows/README.md) and @NikitaZhidkov's
[#2524 shared marks](../../tools/shared-clicks.csv). Project work under MIT.
No original sensor streams, fresh clock alignment or direct-path checks.
Focal labels may reflect loudness, and missing marks cannot establish silence.
