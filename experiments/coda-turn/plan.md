# Plan: do companions change course together after codas?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** Companions off Dominica change course together within the same ten minutes, more than chance allows (`research/course-minutes`). Nobody knows how they do it. If codas arrange it, common changes should be larger right after codas. That would be a cue for a listener's next move. If not, the common course does not hang on codas.

**Data.** Body direction of ten tags on four dates, three of them with whales that hunted together (S06, Jacobs et al. 2024, CC BY 4.0). Codas of the same dates from the table of Assayag et al. (S19A, link only: only counts and sums are published here). The two broken compasses (#1613) are left out. 444 moments, five minutes apart, of six pairs. In 104 of them a coda was listed on any tag of the date in the ten minutes before. 061c has no codas in the table, but 061b of the same date has.

**Outcome.** For each whale, the part of its course in the next ten minutes that its own last ten and thirty minutes do not foretell. Common part: the product of these parts for the two whales (positive when both turn the same way). Its mean is +0.09.

**Score.** Mean common part after codas less without, inside each pair.

**Chance.** The coda listing of each date is moved round its own time by half an hour or more, 9,999 times.

**Rule.** p ≤ .02 and a positive difference: "more together after codas". Otherwise "not shown". At .05 a made-up sea without any link passes in 8% of cases, at .02 in 3%.

**Power** (`--plan`, answer hidden). A common part larger by 0.2 after codas is found in 91% of seas, by 0.15 in 65%, by 0.1 in 41%.

**Also planned** (`--extra`), deciding nothing. Without each date. Codas in the last 5 and 20 minutes. Codas in the same ten minutes as the turn, and in the ten after. Deep and shallow moments apart. The size of the turns whatever their direction. A second program.

**What a yes would not show.** That the codas cause the turn. Whales talk near the surface and there may turn more as well. The rows by depth and by size are there for that. The codas are of any whale of the date, also of whales without a tag.

**Seen before writing this.** The common changes themselves (`research/course-minutes`), the counts above, and earlier scores of codas against dives. A first run of `--plan` found no codas because the table writes tag names without the year. That was repaired before this plan. No course was ever compared with a coda here.
