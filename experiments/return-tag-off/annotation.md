# One training label depends on two readings of the clock

29 December 2026 · @raphaelorlev with OpenAI Codex · [106a correction](README.md) · [Annotation plan](https://github.com/raphaelorlev/whales2human/blob/2c9137b1c07086951c2ee41f73d07a2cae3594a2/experiments/return-tag-off/annotation-plan.md) · [Clock plan after the first comparison](https://github.com/raphaelorlev/whales2human/blob/8cbb34d5bd2794522431f8fce4ab929aa133a2fe/experiments/return-tag-off/two-clocks-plan.md)

**The earlier advantage of tempo over history nearly halves on the other clock, from .01971 to .01064.** The later result survives. Tempo still wins 7 of the 33 disagreements with prior progress. This sensitivity concerns a different part of the same 106a recording, well before detachment.

## Which inputs can change?

[@sergey-nechaev's #4592](https://github.com/DenisSergeevitch/whales2human/pull/4592) describes repeat clicks and joined codas in [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant. The [proposed repairs](https://github.com/sergey-nechaev/whales2human/blob/63d1ada93015fb58ac7662abbdc28ba1c56016ff/experiments/s19a-rows/plan.md) retain several possible readings of the second annotation. For [#3491](../target-clock-bouts/README.md) and [#3504](../return-disagreements/plan.md), none of the 919 starts in four [S01](../../SOURCES.md#s01-dominica-dialogues) recordings changed its nearest conversation number. After splitting, the number of starts more than 2 ms from a match fell from eight to one, S01 line 866. No cross-conversation ties. The counts of 25 wearer and 34 other late marks still agree. No 103a return triple qualified.

The [alternate analysis](annotation.txt) uses S19A clicks directly. Here are the earlier results after cutting 106a, training on other dates and averaging the squared probability errors across dates.

| S19A version | Scored | History | With tempo | Improvement |
| --- | ---: | ---: | ---: | ---: |
| Release | 97 | .18934 | .17885 | .01049 |
| Remove repeat clicks and stray field | 99 | .19086 | .18216 | .00870 |
| Also split, summing the gaps | 100 | .18857 | .17793 | .01064 |
| Also split, using S01 onsets | 100 | .20480 | .18510 | .01971 |

Relative to the release, the full split removed two triples, added five and changed the history cell on two of the 95 shared triples. Both split versions match all 100 S01 cases by day and all three starts within 2 ms **when using the corresponding clock for S01 too**. History, tempo and early return agree on every match. This is the same evidence seen twice.

## One start crosses three seconds

On S19A line 3228, the starts of parts two and three each differ by about 648 ms between readings, as [@abarsegov noted for a different two-second test](https://github.com/DenisSergeevitch/whales2human/pull/4592#issuecomment-8176557024). On S01 lines 3133, 3134 and 3136, the return comes **2.856200 s** after the intervening call by the S01 start and **3.504176 s** after it by the S19A gaps. The same return changes from early to late. Holding the other S01 inputs fixed, this one label changes a training probability from 21/71 to 20/71.

Of the .00906 decrease in earlier improvement, .00800 comes from the 106a date and .00106 from refitting the other dates. The exact conversation fraction remains 6/1225 and the rotation fraction 3/70. On the later disagreements, tempo and progress losses are .16497 and .07920 on S01, .16017 and .07664 on the gap clock, .16151 and .07735 excluding this one training triple. Across all 82 later cases, always lowering the probability by .10 still beats both. See [all scores and dates used](two-clocks.txt) and the [original split](plan.md).

Move both starts linearly from the gap clock (0) to S01 (1). The return is early at and above 63022/80997, where it reaches exactly three seconds. We checked every boundary and each intervening open interval. Contact within 2 ms of a click from another row changes in six closed intervals. This affects a separate proximity flag, including the preceding unscored triple. Ordering, eligibility, the fast flag, history, the earlier caller's fifth-click progress and the choice of return stay fixed. The tables cannot adjudicate the physical timing. A time-aligned independent recording could.

## Replay

Use the original verified inputs in `D` as [before](README.md#reproduce). Choose an empty folder `R` outside the checkout. The linked [mend.py](https://github.com/sergey-nechaev/whales2human/blob/63d1ada93015fb58ac7662abbdc28ba1c56016ff/experiments/s19a-rows/mend.py) and [rows.csv](https://github.com/sergey-nechaev/whales2human/blob/63d1ada93015fb58ac7662abbdc28ba1c56016ff/experiments/s19a-rows/rows.csv) stay external. Check both files before running the code. Derived copies still contain source material. Use only the fields needed here, with added parts at the end, preserving original line numbers. Python 3.13.15 with xlrd 2.0.2.

```sh
set -eu
E=experiments/return-tag-off
SRC=https://raw.githubusercontent.com/sergey-nechaev/whales2human/63d1ada93015fb58ac7662abbdc28ba1c56016ff/experiments/s19a-rows
mkdir -p "$R"
for f in mend.py rows.csv
do
    curl -fsSL "$SRC/$f" -o "$R/$f"
done
(cd "$R" && shasum -a 256 -c - <<'PINS'
ef3cc9354ed76bdcd763c9cb080787f31c097dda4bcdad508271ac068c2aac17  mend.py
cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494  rows.csv
PINS
)
A="$D/S19A/sw103a.csv"
python3 -I "$R/mend.py" "$A" "$R/clicks.csv" --clicks
python3 -I "$R/mend.py" "$A" "$R/split.csv"
python3 -I "$R/mend.py" "$A" "$R/aligned.csv" --s01 "$D/S01/sperm-whale-dialogues.csv"
python3 -I "$E/annotation.py" "$D" "$R" > "$R/annotation.txt"
python3 -I "$E/two_clocks.py" "$D" "$R" > "$R/two-clocks.txt"
cmp "$E/annotation.txt" "$R/annotation.txt"
cmp "$E/two-clocks.txt" "$R/two-clocks.txt"
```

[annotation.py](annotation.py) prints incomplete and disputed counts across all inspected views. For each altered triple the four digits give age under 2 s, fewer than three starts in the preceding eight seconds, fast opening and early return, in that order. [two_clocks.py](two_clocks.py) reconstructs the primary score from the archived readers. A separate implementation matched all 804 case records across the four versions before and after the cutoff. A second calculation from the grouped counts reproduced the three sets of later losses for history, tempo, progress and always down, with the same six intervals from a separate check of individual click pairs.
