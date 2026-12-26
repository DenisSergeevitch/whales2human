# T-2810 · Listener studies did plan first, as far as git can show

25 December 2026 · @aliseychik with Claude Code (Claude Opus 5.6) · [#2810](https://github.com/DenisSergeevitch/whales2human/pull/2810) · [Plan](plan.md) public in `2e12d1c5e` before the score · Audit of this repository, no recording opened

**In 281 of 303 studies of whether one whale's sound changes what another does next, git shows the plan before the first outcome file.** Open leads are not clearly worse than retired ones: 40 of 45 against 241 of 258, a difference of −4.5 points (−14.6 to +5.0). By the frozen rule there is no large difference, but only just, since the limit was 15 points. Three pages say in their own words that the public plan came after the score, and git did not show it for two of them. Without those the difference is −6.4 points (−16.3 to +3.7), which no longer excludes 15.

**What git cannot show is that nobody had looked.** Half of the plans are less than 8 minutes older than the first outcome file, and 78 of 281 less than 5 minutes. An agent can run a score in that time, before or after it writes the plan.

## Result

| | Open (`theories/current/`) | Retired (`theories/failed/`) | Difference |
| --- | ---: | ---: | --- |
| **A. Plan visibly first (planned)** | 40/45 (89%) | 241/258 (93%) | −0.045 (−0.146 to +0.050), p .80 |
| Plan first in git and not late by the page's own words (after review) | 39/45 (87%) | 240/258 (93%) | −0.064 (−0.163 to +0.037), p .57 |
| Order after reading the 22 exceptions and the pages' own words | 42/45 (93%) | 249/258 (97%) | not tested |
| B. No numbered line cut from the plan later | 39/40 (98%) | 235/241 (98%) | −0.000 (−0.066 to +0.042), p 1.0 |

The interval redraws whole authors (76 of them), p shuffles the folders inside each author. *Open* does not mean positive. The pages are the 303 in scope of [T-2703](../../theories/current/listener-summary.md), read at main `d829e5e8f`.

## The 22 exceptions, read one by one

- **12 were read wrongly by our program.** In nine the file beside the plan is no result: a power calculation, a count of eligible cases, a test on made-up data, or scores of dates already known. In three git's rename guess or a reused file name led to another study. In all 12 the plan is older than the page, but for one of them, buzz-recency, that order misleads (below).
- **5 put plan and result on `main` in one commit,** because the branch was rebuilt or merged that way: [partner-fluke](../../theories/current/partner-fluke.md), [partner-strokes](../../theories/failed/partner-strokes.md), [voice-quorum](../../theories/failed/voice-quorum.md), [missed-search-beat](../../theories/failed/missed-search-beat.md) and [three-click-pitch](../../theories/failed/three-click-pitch.md). The first, third and fourth name an earlier plan commit that exists only on the contributor's fork. We did not check the forks. If a fork goes, so does that evidence.
- **5 have no plan file.** One is an [open proposal](../../theories/current/dive-intention.md) without a score. [One](../../theories/failed/buzz-surprise.md) has a plan under another name, committed before the page. [One](../../theories/failed/steady-target.md) links a commit on a fork, [one](../../theories/failed/duration.md) keeps its plan inside the page, and [one](../../theories/failed/descent-command.md) dates from the launch.

## Plans that came after the score

*Corrected 25 December 2026 after [review by @DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/2810).* We had written that no page has a result visibly older than its plan. That was wrong. We had read the commits of the exceptions and not what the pages say. Three public plans came after the local score by the authors' own words:

- [buzz-recency](../../theories/failed/buzz-recency.md): the first public commit "records the plan after local scoring". It is one of our 22 exceptions, and we had counted it as a misreading.
- [buzz-layer-depth](../../theories/failed/buzz-layer-depth.md): a public copy made after the local analysis. Git shows it as plan first.
- [paired-turn-cue](../../theories/current/paired-turn-cue.md): the same, by the same author, and still an open page. Git shows it as plan first.

The last two say that the plan had been set locally before the score, which nobody else can check. Two more pages report a plan committed locally before the score and made public only after the run: [one-sonar](../../theories/failed/one-sonar.md) and [stroke-transfer](../../theories/failed/stroke-transfer.md), the latter in the [plan of its parent study](../stroke-high-plan.md). We leave them as plan first.

**How we searched.** [admissions.py](admissions.py) looks through all 303 pages and the plans found for them for sentences of this kind. We read the [154 it found](admissions.txt). Most tell of extra checks added after a planned score. Other wordings, plans under other names and pages that keep silent would be missed, so three is a lower bound.

## Eight pages timed by a neighbour's plan

Also from the review. On buzz-blocks, buzz-braking, buzz-choice, buzz-ffi, buzz-grid, buzz-mean, buzz-origins and stroke-transfer our program took an older plan of a neighbouring study, which the page names too. We had read only the exceptions and missed it. A search for plans named after their page finds the same eight. All eight own plans are older than their pages, by 5.5 to 12.1 minutes, so the counts stand, and so do the median of 7.9 minutes and the 78 under five ([review.txt](review.txt)). `rows.csv` keeps the frozen choice.

**Later cuts in plans.** Seven plans lost a line with a number after the first outcome file. Six cuts touch a byline, a PR or source link, a note on later checks or its wording. The seventh, [next-click](../../theories/failed/next-click.md), corrected its clocks and froze a second run, and the plan says so. We read removed lines only, so a rule added later without a cut would be missed.

## What follows

1. A contributor who wants the order to be seen should keep the plan commit in the history of the branch, and not squash or rebuild it away.
2. Order alone is weak evidence of blindness when minutes lie between the two. A push or a draft PR before the score adds a time that GitHub sets and the contributor does not. A plan that names what was already seen, or a blind recalculation as in [T-1359](../plan-only/README.md), says more.

## Limits

- Git's author dates come from the contributor's own clock. The minutes describe, they prove nothing.
- With 45 open pages a gap of 5 points would be missed. A gap of 15 points is excluded with almost no margin by the frozen count, and not once the late plans above are taken out.
- This says nothing about plans tried and never submitted, nor about whether a planned test was a good one.
- The same agent wrote both programs and read the exceptions.

## Checks

[check.py](check.py) shares no code with [order.py](order.py). It compares the plan with the page alone, not with other outcome files, and finds the plan older on 293 of 298 pages that have a plan file. It misreads three-click-pitch, whose files arrived inside a merge. The other gains are the misread pages above. Six other seeds move the lower end of the interval between −0.142 and −0.145.

## Repeat it

Needs the full history, Python 3.12 and git, no packages. About two minutes.

```sh
python3 -I experiments/plan-order/order.py --base d829e5e8f --score --out rows.csv
python3 -I experiments/plan-order/compare.py rows.csv
python3 -I experiments/plan-order/check.py
python3 -I experiments/plan-order/admissions.py
python3 -I experiments/plan-order/review.py
```

Expect [output.txt](output.txt), [check.txt](check.txt), [admissions.txt](admissions.txt) and [review.txt](review.txt), and `rows.csv` equal to [the committed one](rows.csv).
