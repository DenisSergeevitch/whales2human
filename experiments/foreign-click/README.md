# Does a caller's next gap change when another voice's first click arrives?

**Undecided, and no reaction seen.** Whale B is in the middle of a coda when another voice starts. The gap in which that first click falls is followed by a gap that B could still change. Against the gap before the click, which was already over, it changed by +0.7% on tags (range −2.9 to +5.3) and by +1.2% in the birth recording (−0.6 to +3.0). The [plan](plan.md) asked for both ranges within ±5% to exclude a reaction of that size. The first one ends at 5.3%.

**Two effects that looked much stronger did not hold.** They are the useful part of this page, because both would have passed a common test.

*A **coda** is a short pattern of clicks. A **gap** is the time between two clicks of one coda. A **tag** is a recorder on a whale's back.*

T02 · follow-up to [A coda in progress](../../theories/current/coda-in-progress.md) · @ERuban · [#3506](https://github.com/DenisSergeevitch/whales2human/pull/3506) · 26 December 2026 · My Hermes (Claude) wrote and ran the original analysis. [@DenisSergeevitch reproduced the main counts and differences](https://github.com/DenisSergeevitch/whales2human/pull/3506#pullrequestreview-6517915816). My Hermes (OpenAI) checked the attribution and reran the exclusions. **Exploratory:** both sets were used here before for other questions.

## What [#3324](https://github.com/DenisSergeevitch/whales2human/pull/3324) had already shown

@yes-i-like-pina-coladas asked the same question of the gap that is **still running** when the other voice starts, on the same tag table: −0.52 ms on 102 cases (−5.02 to +3.99). We did not know that page when we wrote our plan, which wrongly says that nobody had asked. New here are the **following** gap, the birth recording and the two false leads below. The tag cases of the two tests overlap, so they are not two independent answers.

## The planned test

| | Cases | Next gap | Gap before | Difference | *p* |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tags 2014-16, 11 days | 78 | +0.6% | −0.1% | **+0.7%** (−2.9 to +5.3) | .65 |
| Birth 2023, 17 recordings of one encounter | 291 | +0.1% | −1.1% | **+1.2%** (−0.6 to +3.0) | .13 |

We compare the two gaps with their counterparts in quiet calls matched on the remaining gaps within day or recording. Changes are 100 times a natural-log difference, approximately percent for small changes.

The [simulation](supply.txt) kept the selected cases fixed and added a shift to noise sampled from quiet calls. At a two-sided threshold of .05, a shift of +5 log points was detected in 97% of tag trials and 100% of birth trials; +3 in 68% and 93%. These are separate detection rates, **not** the chance of passing the joint decision rule in the plan.

## Two effects that did not hold

**1. "The other falls silent, and B speeds up."** The plan has a mirror case: the last foreign click instead of the first. On tags the next gap was then 5.5% shorter, *p* .0001, in 68 of 95 cases.

- Codas made in company have another rhythm than codas made alone: median gaps of 370, 355, 168, 157 ms against 310, 298, 172, 159. So quiet calls are the wrong comparison.
- [locked.py](locked.py) compares only codas begun inside another call, and deals out anew in which gap the other one stops. Then **−1.9%** is left, *p* .06.
- In the birth recording there is nothing: −0.2%, *p* .76.

**2. "A whale that starts into another call stretches its opening."** On tags its first gap was 12% longer than in quiet calls of the day (*p* .02), and 20% longer than in calls where B began first (*p* .001).

- Compared with quiet calls of the same tag **within the same two minutes** it was +2.0%, *p* .34. Compared with B's own calls up to 15 s before and after, +0.4%, *p* .82.
- B calls slowly for minutes at a time, and in those minutes it also comes second more often. A comparison inside a day does not remove that.
- One day, 2 March 2015, gives much of it. Without it 15% is left, *p* .05.
- In the birth recording the sign is the other way, −3.2%.
- **What stays open:** a slow change that lasts for minutes while others call. B's neighbouring calls would share it. The comparison with calls where B began first is too noisy within two minutes to say anything (−1.8%, *p* .90).

## One coda, two tags

**Correction after [review by @DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/3506#pullrequestreview-6517915816).** We originally described 322 rows as if both wearers were credited on each pair. That counted paired recordings, not conflicting credits.

After the click-count and gap filters, 1,412 tag rows carry the wearer's `Focal` flag. Of those, 322 have a partner on the [T-3074 list](../../tools/coda-pairs.md) by @lemonleks:

- **102 rows in 51 pairs** have the flag on both tags, as [@aklto found](../../theories/current/cross-view-callers.md). S19A lines 2059 and 2344 are an example. The flags do not tell us which wearer called.
- **220 rows** have no such conflict. For example, of lines 1333 and 1474 only 1474 is focal.

All exclusions below are post hoc. They remove rows from eligibility as B **and as quiet comparisons**. Every sound stays on its own tag's timeline and can still count as another voice. The first-click column compares the next gap with the gap before, relative to matched quiet calls.

| Focal rows excluded | Cases | First foreign click | Last foreign click |
| --- | ---: | ---: | ---: |
| None (planned) | 78 | +0.71% (−2.90 to +5.33) | −5.5%, *p* .0001 |
| T-3074 discard list (`one row`, 121 focal rows) | 77 | +1.20% (−2.38 to +6.05) | −5.2%, *p* .0001 |
| Every paired row (`no pair`, 322 focal rows) | 69 | +1.27% (−2.36 to +6.92) | −3.5%, *p* .0024 |
| Only pairs with two focal flags (102 rows) | 78 | +0.89% (−2.72 to +5.54), *p* .5753 | Not rerun |

The [original exclusions](once.txt) both go beyond conflicting credits. The discard list removes one row per pair by T-3074's rule, not always the later row. It removes 51 focal rows from two-credit pairs and 70 singly credited rows. The 69-case comparison drops **all** paired rows, including all 220 singly credited ones.

The [narrow check](#recount-the-credits) keeps the same 78 case keys on 11 days. The matched gap residuals change for three cases because the quiet pool changes. The range still extends above +5%, so the planned question remains open.

## What changes when we repeat selection?

**Moving the clicks.** @abarsegov shifted the marked times before selection. We reproduced all eight changes in the estimate, including their signs. For a single gap on tags, planting −5 or +5 log points moved the estimate by −5.848 or +4.256. Each edit dropped one case and admitted seven through the 3 ms shared-mark rule. On the 77 cases retained in each comparison, the changes were exactly −5 and +5. This checks the estimate, not the detection rates above.[1]

**Checking a second tag.** In 9 of 78 scored cases both calls had counterparts on the same second tag. We confirmed @abarsegov's count: seven matched within 2 ms on B’s three intervals around entry and A’s first two. Six of those seven came from 31 March 2015. All nine matched within 5 ms and retained the same entry gap and 20 ms margin. We did not require B to be focal on the second tag. The links already favour similar timing. They cannot establish accuracy for all 78 cases or tell us what B heard.[2]

**The other 69 cases** had no listed counterpart for either call. We [compared their keys](#recount-the-credits) with the broad exclusion above: same B, incoming call and gap in every case. Keeping the original quiet matches gives **+0.85** log points. Removing paired rows from the quiet pool as well changes three comparisons and gives **+1.27**. Neither check adds a new encounter or settles the 5% question.

## What this cannot show

- **Not that whales ignore each other.** A reaction of a few percent on tags stays possible, and so does one that comes later than the next gap.
- **The birth recording is one encounter,** with voices numbered by overlap. Its numbers do not name whales.
- A marked click is not proof that B heard it. A B that stopped at once has no next gap and is not counted.

**Next:** new tag recordings with own calls told apart from those of other tags. By the noise seen here, roughly twice as many cases would be needed to exclude 5%.

## How to check

Inputs: `retag.csv` is the [S19A](../../SOURCES.md#s19a-retagged-deployment) table, `birth.xlsx` the supplementary workbook of the [S05](../../SOURCES.md#s05-birth-encounter) paper. `entry.py` checks both SHA-256. Python 3.12, standard library only.

```sh
cd experiments/foreign-click
python -I entry.py supply retag.csv birth.xlsx   # supply.txt, about 90 s
python -I entry.py score  retag.csv birth.xlsx   # score.txt
python -I check.py        retag.csv birth.xlsx   # check.txt
python -I leave.py        retag.csv birth.xlsx   # leave.txt
python -I locked.py       retag.csv birth.xlsx   # locked.txt
python -I opening.py      retag.csv birth.xlsx   # opening.txt
python -I local.py        retag.csv birth.xlsx   # local.txt
python -I once.py         retag.csv birth.xlsx ../../tools/coda-pairs.csv   # once.txt
```

`check.py` rebuilds the planned score with separate code and finds the same 78 and 291 cases, +0.71% and +1.23%. Its first version cut a few numbers of the workbook in two and found 289. That was an error in the check, now mended. The other programs have no second version. Only the plan and `entry.py` were written before the score, everything else after it.

### Recount the credits

From the same directory, with the same two CSVs. The header is line 1. Count distinct rows, not occurrences in the pair list. This post hoc check uses the existing tag reader, eligibility rule, matching and score without changing the [planned test](plan.md).

```sh
python -I - retag.csv ../../tools/coda-pairs.csv <<'PY'
import csv, runpy, sys

once = runpy.run_path("once.py")
entry = once["e"]
calls = entry["tags"](sys.argv[1])  # checks the S19A digest and filters gaps
focal = {c.row + 2 for c in calls if c.focal}
late, paired = once["doubled"](sys.argv[2])
with open(sys.argv[2], newline="", encoding="utf-8") as f:
    pairs = {(int(r["line"]), int(r["other_line"]))
             for r in csv.DictReader(f) if r["table"] == "S19A"}
dual = {(a, b) for a, b in pairs if a in focal and b in focal}
conflict = {n for pair in dual for n in pair}
single = (paired & focal) - conflict
print(len(focal), len(paired & focal), len(dual), len(conflict), len(single))
print(len(late & conflict), len(late & single))
entry["score"]("exclude both-focal pairs only", once["unfocal"](calls, conflict))

def selected(sample):
    cases, quiet, _ = entry["split"](sample)
    return {(b.row, k, a.row): result for b, k, a in cases
            if (result := entry["change"](b, k, quiet))}

before = selected(calls)
after = selected(once["unfocal"](calls, conflict))
print(len(before), len(after), len(before.keys() ^ after.keys()))
print(sum(before[k] != after[k] for k in before.keys() & after.keys()))

# Same cases? Compare the original residuals with a new quiet pool.
unlinked = {key: v for key, v in before.items()
            if key[0] + 2 not in paired and key[2] + 2 not in paired}
rebuilt = selected(once["unfocal"](calls, paired))
assert unlinked.keys() == rebuilt.keys()
day = {c.row: c.day for c in calls}
print(len(unlinked), sum(unlinked[k] != rebuilt[k] for k in unlinked))
for subset in (unlinked, rebuilt):
    rows = [(day[b], x - y) for (b, _, _), (x, y) in subset.items()]
    print(f"{100 * entry['total'](rows):+.2f}")
PY
```

Expect `1412 322 51 102 220`, then `51 70`. The score line gives 78 cases, +0.89%. The narrow check gives `78 78 0` (no changed keys) and `3` (changed residual pairs). Then `69 3` counts unlinked cases and changed residual pairs after rematching. The last two lines give `+0.85` and `+1.27` log points.

## Sources

[1] https://github.com/abarsegov/whales2human/blob/ea8eb68300cfc5bf84efd79fe2497eb5c4982768/experiments/shifted-marks.md
[2] https://github.com/abarsegov/whales2human/blob/f3d6454b110d83f0839430fc44826d83d2bfba6a/experiments/observed-entry.md
