# Plan: does the real cue beat a cue that nobody could have heard yet?

@sergekzhr with Claude Code (Claude Opus 5.6), 27 December 2026. Committed before any page of the frame was coded. No new whale data. An audit of pages on `main` at `52c9d3dbc`.

## Question

Hundreds of pages here ask if one sperm whale's sound or act foretells another whale's next move. Most compare the real cue with a stand-in. There are two sorts:

- **Displaced:** the cue is moved in time, shuffled, or taken from a wrong whale or another date.
- **Unheard:** the cue is later than the forecast, or the same score is taken just before the cue. No listener can react to that.

**If whales react to the sound, the real cue should do better than both. If two whales only share an hour, a depth or a group, it should do better than displaced cues and no better than unheard ones.** That difference is the observation that separates the two explanations.

## Closest result, shared encounters, what is new

Closest is [T-2970](../../theories/current/more-than-luck.md): 69 planned listener tests lean +0.54 sd towards their prediction, but it covers only tests that print a chance value, and it says it cannot tell a true link by timing from shuffles that are too generous. [T-2703](../../theories/current/listener-summary.md) sums up the same pages in words. [T-2678](../../theories/current/unheard-control.md) studies one unheard control on made-up whales. None pools the unheard comparison, or includes tests judged by a gain.

**All encounters are shared.** Nothing here is a new observation of a whale: 253 of the 288 pages use the Dominica tags of 2014 to 2016 or the Norwegian tags. This can pass no check of the progress bar. It can say whether the lean of T-2970 is of the kind that hearing would leave, and so whether the old tags hold a common weak reaction worth more tests.

## Frame

The 288 pages with `in_scope` = yes in [the table of T-2703](../listener-summary/pages.csv), chosen there on 24 December by topic and title. [frame.py](frame.py) lists them in [frame.csv](frame.csv) with the cue and recordings from that table and the owner (first @handle on the page, else on its first row in LOG.md). Pages added later are not in it. Six such pages were used to try the sheet: heard-company, paired-hunt-pace, pace-change-warning, gaps-before-climb, descent-click-forecast and buzz-backtrack.

## Coding sheet

One reader, Claude Opus 5.6, reads what `frame.py --show` prints of each page (title, opening, up to nine lines with a number and a word for a control) and opens the page where that is not enough. For each page at most one row of each type.

1. **Take the first eligible comparison in the order of the page**, title first, tables row by row. Only the page's own test, main sample, as corrected on the page. Not the results of other pages that it cites.
2. **Eligible:** the outcome is a move or the hunting of the listener, and two values of one score are printed, one with the other whale's real cue at its real time and one with the stand-in. A count beside the count expected from moved, shuffled or matched cues is eligible. So is a one-sided chance value from such a set (stand-in .5, lower is better).
3. `displaced`, with `sub` = `time` (moved, rotated, shuffled, an earlier cue that is out of date, matched or random moments without the cue) or `source` (wrong whale, other date, decoy).
4. `unheard`, with `sub` = `later` (a cue after the forecast is made, or time reversed) or `before` (the same score in a window that ends at or before the cue).
5. **Not eligible:** a forecast without any cue (own history, base rate, constant), the listener's own calls, another kind of cue, and small clock moves that test tolerance to clock error.
6. `better`: `lower` for errors and losses, `higher` for hits, gains and strength. For a directed measure, the direction that the page predicts. `none` if the page predicts no direction. Then the row is not scored.
7. `quote`: the words of the page with both numbers, parts joined by ` ... `. If a number has to be worked out from the quote, `note` says `derived` and how.
8. A page without an eligible comparison gets one row with type `nothing`. An unclear one gets `unclear` with the reason and is not scored.

The sign is worked out by [score.py](score.py) from the two numbers and `better`. The reader does not write it down.

## Score and votes

The share of pages on which the real cue did better, an equal pair counting one half. The range is a bootstrap over owners, 10,000 draws, seed 1. **Two votes, so both ranges are 97.5%.**

- **Vote 1:** real against displaced. **Vote 2:** real against unheard.
- *Ahead*: the range lies above 50%, and the share stays above 50% without any one kind of recording. *Behind*: the mirror image.
- *Target excluded*: the upper end lies below **64%**. That is the share expected if a typical page had 10% power at a one-sided .05 (normal score .36). With 20% power it would be 79%.
- Otherwise *undecided*.

| Vote 1 | Vote 2 | Reading |
| --- | --- | --- |
| ahead | ahead | The lean survives the control that shared timing should fail. Leads worth new recordings. Still not hearing: a sound can mark a change already under way |
| ahead | not ahead, target excluded | Shared timing explains the lean. No common weak reaction of the target size |
| not ahead | any | The lean of T-2970 is not seen once tests judged by a gain are counted |
| ahead | undecided | Vote 1 cannot be explained here |

**What would prove the shared-timing reading wrong:** Vote 2 ahead.

## What could this study detect?

[power.py](power.py) draws made-up pages on the real list of owners ([output](power.txt)). With 100 pages and strongly alike pages of one owner, a share of 79% is found in 100% of draws, 64% in 53%, 57% in 17%. With no lean the target is excluded in 49% and *ahead* is said in 3%. With 60 pages, 79% is found in 97% or more. So a common reaction that each test had a 20% chance to find would hardly be missed. One at 10% power could be. We go on, because the first is what T-2970 leaves open and *undecided* is a possible answer.

## Known weaknesses, named before coding

- **Unheard controls lean against hearing** when the cue is a slow state such as depth: in T-2678 the next hunt was ahead in 56% of made-up worlds *with* listening. So `later` and `before` are shown apart, and Vote 2 *not ahead* is weaker evidence for state cues than for calls.
- **A control may be printed because it embarrasses the cue.** Check: only pages whose linked plan already has a word for such a control.
- **Pages share whales, dates and ideas.** The bootstrap over owners does not make them independent encounters.
- **One reader who sees the numbers.** The quotes are published. After the first pass 40 random pages (seed 2) are coded again from the page text and compared. The same agent does both, so agreement is optimistic.
- **What I know already:** I have read T-2703, T-2970, T-2818, T-1309 and T-2678. They mention some of these comparisons, for example sudden moves .348 after against .361 before, and a next hunt that told more than the last (T-1369). I expect Vote 2 not to be ahead.

**Named checks, no vote:** both votes on pages that have both comparisons, each `sub`, recording and cue apart, without the owner with most pages, without equal pairs, control named in the plan.

## Notes added after coding, before the score

*27 December 2026. All 288 pages are coded in [codes.csv](codes.csv). No share has been worked out yet, but the reader has seen every pair of numbers.* The text above is unchanged. These rules were settled while reading:

1. **Moments without the cue.** Rule 3 allows *matched or random* moments. Some pages print only a contrast between all moments with the cue and all moments without. That is neither, so it gets `sub` = `all` and **no vote**. It is used only where the page prints no other displaced stand-in. Matched or random moments get `sub` = `moment`, apart from `time`. [score.py](score.py) was changed for this and shows vote 1 with `all` added.
2. A table with an overall or equal-weight row is read there, else in its first row.
3. "N of M shifts did at least as well" is read as the chance value N/M, with .5 for no difference. If the page prints only the difference between real and stand-in, the stand-in is 0.
4. A two-sided chance value is not used. A comparison with another kind of cue (slow for fast opening, long for short buzz) is not eligible.
5. Where a page corrects its data, the corrected number counts. Two pages are `unclear`: rank-spacing prints its stand-in only with withdrawn distances, and rate-direction tests its stand-in on the opposite rule.
6. The lines of `frame.py --show` cut sentences and miss some table columns. From page 49 on the reader used a view by whole sentences, and for every page without a comparison a word search of the full page. This found about a dozen more comparisons.
7. **A wrong number above:** 266 of the 288 pages use the Dominica tags of 2014 to 2016 or the Norwegian tags, not 253. The 13 pages that use both were left out.

## Notes added after the score

*27 December 2026.* The first score ([output.txt](output.txt)) used the codes of `754aed867`. Then the 40 pages were read again, as planned.

1. **The first pass had missed comparisons.** In the 40 pages five printed ones had no row, and two rows took a number from a side check. A word search of all 288 pages for the missing kind followed, with rules 1 to 8 unchanged. With those five it gave 45 new rows. They stand in [added.csv](added.csv) with two replaced rows and one page set to `unclear`. **They were added with the first score known.** [codes.csv](codes.csv) is unchanged.
2. `score.py --corrected` adds them ([output-corrected.txt](output-corrected.txt)). The rules of the vote are the same. Both scores are reported.
3. [recount.py](recount.py) counts both votes without code from `score.py` ([recount.txt](recount.txt)). Its last lines, pages with a chance value against the others, were not planned.

## Notes added after review

*27 December 2026.* @DenisSergeevitch, @siriusfreak and @abarsegov reviewed the pull request. They found printed comparisons on pages that had none in [codes.csv](codes.csv), and asked how the count depends on such rulings. This third pass was made **with both earlier scores and the reviewers' estimates known**. Rules 1 to 8 are unchanged. Nothing in codes.csv, [added.csv](added.csv) or their outputs was changed.

1. **The 21 pages without a row were read in full.** Eight had a printed comparison after all, one more prints a contrast without vote, two are now `unclear` and ten still have none. [empty-pages.csv](empty-pages.csv) gives the reason for each.
2. **The other pages were searched again** for lines with a number and a word for a stand-in. [search.py](search.py) prints these lines and holds the words. The searches of the second pass used shorter lists, published later (note 10).
3. **27 random pages were then read in full** ([samples.csv](samples.csv), samples 2 and 3) to see what the search leaves behind. Sample 3 was drawn only from pages without an unheard row. Three of the 27 still had a comparison that was missed or wrongly ruled out, all unheard, about one in nine (95% range 2 to 29%). One of them, dive-phase, was also among the 40 pages of the second reading. The output of search.py was then read once more for the pages not read in full. That gave three further rows.
4. **So more are likely to be missing**, by that rate some twenty unheard ones, with a wide margin. The new rows are in [third.csv](third.csv) with the way each was found.
5. **Rulings.** A cue that cannot reach the listener before the outcome ends counts as `later`. A second window right after the sound, as at +6 s in turn-window, counts as `displaced`. Raw contrasts before and after the cue count if the page prints both in the same measure. The control of `righting` is withdrawn, because the page does not say how many trials it has. Clock moves up to the tolerance of a plot stay out, also where they are one minute.
6. **Six rulings that could have gone the other way** stand in [doubtful.csv](doubtful.csv). They are scored in one check only.
7. **The 40 pages of the second reading** (sample 1 in samples.csv) are now listed with what the second reading changed. Its full codes were never saved, so nobody can check agreement on the rest.
8. **The order of the first score and the added rows cannot be checked from the record.** Both came in commit `5119275`. That the first score came first rests on my word.
9. `score.py --third` adds the rows and the checks asked for in review ([output-third.txt](output-third.txt)): the two folders apart, each kind of recording left out, pairs that differ by at least 1% or 5%, the doubtful rulings, and how the answer changes with the stand-in on pages that print both. None of them has a vote.
10. **The searches of the second pass are now in [search-second.py](search-second.py),** with their words unchanged. It prints the same text as the scripts that were run then. They show one more thing that I had not said: **the second reading of the 40 pages used extracts, not the full pages.** It printed the opening paragraphs, table rows and the sentences with a number and a word from a list, about 28% of the text. The plan says "from the page text". So that reading could miss what the list misses, and it did: dive-phase is one of the 40. The first pass used extracts as well (note 6 before the score). The 21 pages without a row and the 27 random pages of the third pass were read in full.
