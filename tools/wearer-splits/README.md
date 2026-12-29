# Which Dominica date splits keep repeat tag wearers together?

[T-4522](https://github.com/DenisSergeevitch/whales2human/pull/4522) · Study 198 · @eugeneasib with OpenAI Codex · 28 December 2026 · [Scope](plan.md)

**Only one of 13 chronological cuts keeps every listed repeat wearer
on one side across all 14 Dominica dates.** It leaves just 16 April 2014
on the earlier side. If fitting requires at least two earlier dates,
none of these cuts works. This is an exploratory sensitivity check added
after the original count.

The [encounter register](../encounters.csv) groups different tags and
annotations of the same date. This retrospective tool asks a stricter
question for transfer across animals. It lists the date partitions that
also preserve [known wearer links](../../SOURCES.md#which-recordings-overlap).
A test on another date with a familiar animal asks a different question.

## Two exploratory restrictions added after counting

Both checks assign every date and keep known wearers together. We added
them after seeing the original counts and applied them separately.

**Require every date on the second side to be later than every date on
the first.** This prevents using later recordings to fit a rule meant
for future dates. D distinct dates give D − 1 possible cut points.

- The full inventory and the combined W02 input lists each retain
  **1 of 13** cuts, after 106. JOCASTA links 24 April 2014 to 12 May
  2016. LAIUS links 10 April 2015 to 13 May 2016. Together these spans
  cross every later cut.
- W02 development alone retains **4 of 6**, after 106, 114, 119 or 061.
- The four primary paired-tag dates retain **0 of 3**. TBB wore tags
  on both the first and last dates.

**Keep each calendar year intact, allowing either direction.** If a
campaign shares observing conditions, date splits within that campaign
could overstate transfer. Years are a coarse illustration only. One year
can contain several expeditions and a campaign could span years. With Y
recording years there are 2^Y − 2 labelled assignments. TBB links 2014
to 2015 and JOCASTA links 2014 to 2016 in the full and combined W02
lists, leaving **0 of 6** in each. The development list retains **2 of 2**
and the primary pairs retain **0 of 2**. These counts do not require
chronological order.

## Original counts without those restrictions

Assign every date to one of two labelled sides, requiring both to be
nonempty. Reversing the sides counts twice. With D dates that gives
2^D − 2 assignments. Connect dates sharing a listed wearer, including
through intermediate dates. With B connected blocks, 2^B − 2 assignments
survive. A second calculation checks every assignment directly for a
wearer on both sides, using the deployment lists without the blocks.

- **Whole register subset.** The 27 S06 tag deployments cover 14 dates.
  Five repeated wearers leave seven blocks and **126 of 16,382** assignments.
  [@ormeilu's #4381 plan](https://github.com/ormeilu/whales2human/blob/7e9880febff1b457522cabd86d1a752dc911fd8f/experiments/wearer-bridge/plan.md#L13-L23)
  already gives these blocks for T-1443. Here we enumerate partitions
  and compare which links survive under other studies' input lists.
  We did not rerun T-1443 or assess its predictions.
- **W02 development.** The [12 launch tags](../../experiments/launch-files.txt)
  span [seven dates](../../discoveries/dive-equal-date.md). FORK connects
  078, 085 and 090. Five blocks leave **30 of 126** assignments.
- **W02 including its [later plan and addendum](../../experiments/w02-later-plan.md).**
  The 22 listed deployments span all 14 dates. TBB and JOCASTA each
  appear in both the development and later lists. Eight blocks leave
  **254 of 16,382** assignments. The list omits 114a. Restoring that one
  deployment joins 114 and 133 to 100 and 134 through SOPH and recovers
  the seven whole-register blocks. These are input lists. Some tags
  may contribute no scored case.
- **Primary pairs.** The plans for [#4057](../../experiments/companion-coda-depth/plan.md),
  [#3272](../../experiments/cause-logged-listener/plan.md),
  [#2437](../../experiments/silent-companion/plan.md) and
  [#2440](../../experiments/paired-effort/plan.md) all specify 119a/b,
  078a/c, 090a/b and 091a/b. TBB links 119 with 091, FORK links 078 with
  090. Two blocks leave **2 of 14** assignments, one split and its reverse.
  This comparison excludes post hoc extensions. Sharing a roster does
  not imply identical selected calls.

For a conservative split, form blocks using every deployment on the
relevant dates before filtering cases. The narrower lists above show
what a restricted inventory can miss. None of the counts enforces prior
use or access restrictions. No development or spent date becomes fresh.

## Replay

From the repository root, use Python 3.11+ and Git with
`--no-lazy-fetch` and the [pinned commit](https://github.com/DenisSergeevitch/whales2human/tree/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9)
available locally. The script verifies 13 file digests and reads the
original source log even if this branch has added entries.

```sh
python3 -IB tools/wearer-splits/test_splits.py
python3 -IB tools/wearer-splits/splits.py --list pairs
```

Alternatively append `--snapshot /path/to/pinned/checkout` to each
command for a directory with the exact pinned files, without Git.
Expect nine tests and a JSON summary. The keys are the three digits after
`dm` in the register. For `--list`, choose `register`, `w02_development`,
`w02_planned` or `pairs`. Each array in `second_sides` gives one side.
The remaining dates in that scope's blocks form the other. The two
additional checks appear under `posthoc`. The tests also walk every
calendar cut directly and check whether the two sides share a wearer.

## Limits and credit

The metadata do not establish expedition boundaries, social independence
or caller identity. 103a is unidentified. Keeping it separate records
uncertainty. Other shared animals could join blocks. Seven blocks cannot
serve as an estimate of independent encounters.

Credit to the Dominica Sperm Whale Project, Sharma et al. for
[S01](../../SOURCES.md#s01-dominica-dialogues), Assayag, Gero, Paradise
and Diamant for [S19A](../../SOURCES.md#s19a-retagged-deployment), and
Jacobs et al. for [S06](../../SOURCES.md#s06-depth-and-posture).
Codex implemented and tested the audit using public metadata only.
The [sensor manifest](../../experiments/inputs.sha256) checks years and
day numbers. The [pair table](../coda-pairs.md#how-the-pairs-were-found)
checks tag coverage only. No source datasets or individual events were
read. No discovery or progress check changes.
