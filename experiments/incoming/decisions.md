# T-688 decisions

[Original plan, 86328d04](https://github.com/ormeilu/whales2human/commit/86328d0483cba7628bd97a57beed004a90fea4c7)
· [PR #688](https://github.com/DenisSergeevitch/whales2human/pull/688)

## Before scoring either panel

- Some S19A dates have two language formats. Group by the tag's three
  day digits, unique by date here. Compare the first min(nClicks − 1, 40)
  gap fields as printed for disputed credits. Keep the two opening fields
  as printed. Some rows have internal zeroes followed by positive entries
  beyond the nominal count, e.g. line 156. Sum all 40 slots for the
  competing-mark screen, treating blanks as zero. Include the first mark
  and every positive step. Compare times as decimals.
- Use all nondisputed starts in [onset − 10 s, onset) on this tag for
  activity history, even across excerpt boundaries. Use the same rule
  ending 6 s earlier in the backward check. Do not select or refit based
  on follow-up calls. Counts of each source per REC need not balance.
- All available dates enter the equal-date score, even small ones. Tail
  comparison uses absolute MSE saved. Fit and check the development
  rotation control only. To test its sensitivity, also subtract 0.15 log
  units (floor at zero) from **every** incoming target, then rerun the
  development fits and rotations with these synthetic outcomes. This
  corresponds to multiplying one plus the rate by about 0.86. It measures
  performance for one strong planted effect on this background.
- Check direction after keeping only the first forecast in each 10 s
  (greedy, measured from last kept onset), and after removing openings
  with either of the first two gaps below 15 ms, a screen from
  [T-90](../alignment.py). Refit on the surviving rows for each check
  separately. These checks do not replace the original score.

## Development scored, later movement still unopened

The primary result failed. On 984 forecasts across seven dates, source
raised error from .252354 to .254260. It lost on incoming calls, too.
The full training slope was positive. The planted effect saved 2.04%.
Independent reconstruction matched every row within 4e−12.

After scoring I compared group means. On every development date, mean
log rotation was lower following an incoming opening than following the
wearer's own. Yet six dates already had that sign 2–4 s **before** the
opening. The average gaps were −.26878 afterwards and −.25181 before.
Only 29 of 87 retained excerpts contained both labels. I also looked at
within-excerpt gaps. These are exploratory diagnostics.

Keep the primary analysis fixed. Print the two gaps on each panel
alongside the gap predicted by history. Average differences within mixed
excerpts equally by excerpt then by date. To check for control of an
early reaction, refit with every motion predictor ending one second
earlier (at onset), leaving the acoustic inputs, target and rows alone.
Also remove 119b and 090b together and refit, since double wearer credits
on these dates required an offline screen. These sensitivities were
chosen after development and before checking the later dates.

## Both panels scored at 3052e8ec

[Scorer freeze](https://github.com/ormeilu/whales2human/commit/3052e8ece4efc271eee2bf3e34953f36d80946d7).
On the later panel, adding source saved .000770 over all 198 calls
but cost .000474 on the 144 incoming ones. Omitting April 24, 2016
erased the overall gain. All case keys and predictions agreed with the
second implementation. These recordings are spent.

Post hoc, keeping every prediction fixed, split the overall saving into
incoming and own contributions using the original all-calls denominator
on each date. Check how often an incoming call is also marked as the
other tag wearer's own. Only three of our dates have usable paired
offsets in [T-244](../../theories/failed/vowel-move.md). Use those
published offsets ±100 ms, equal counts, all gaps positive and within
2 ms of their counterparts, unique matches, no disputed wearer credits
or other rows within 2 ms of a click on either tag. Apply known W02
release buffers on both tags. Count links again with offsets displaced
by ±1 through ±10 s. This retrospective attribution check uses full calls.
It cannot affect any earlier decision or substitute for new observations.

## Sensor check after both panels

A reviewer flagged variable orientation quality on 114b and 119b.
As an additional sensitivity, use the whole list flagged in
[#429](https://github.com/lazarevtill/whales2human/blob/1f3af46cfc2f9a0a3a9555495ee2dbbc77d56487/experiments/heard_call.py#L22-L23).
Omit 114b, 119b and 134a and refit (106b was never selected).
This leaves only two well-supported later dates. Report the comparison
without transferring the primary support claim to it.

The compass omission raised incoming error .41% and .43%. The second
implementation reproduced all 984 and 198 forecasts within 4e−12 in log
units. A separate recount checked the 37 paired links, the shifted
offsets and the upper bounds for a fixed cut. The code added after the
freeze prints extra checks and leaves the primary forecasts intact.
