*Copied unchanged from our own files, so it names some that are not here. The files it picks are in `minutes.csv.gz`. "The parked 5% mark" is our own bar for counting a click as confirmed.*

# Next test on the full Hawaii meetings: written before this sound is scored (24 December 2026)
Sound: `fetch_list.json` (`pick.py`): 877 minutes while people saw sperm whales, 989 minutes of other animals seen, 32 days, no sperm whale marked within an hour. Seen so far: only click counts of six of these minutes, to check that the files read.

1. **The rule of `RULE.md` stays as it is** (`dirs.py`, `score.py`, `read.py`, commit f62e15e), minute by minute. Minutes already used by it are left out.
2. **Question: does any other animal pass?** Counted by day: a day counts if at least one line has two groups at .2 s or slower, so that it could pass. Reported: days with a passing line of all such days, exact two-sided 95% range; the same for pilot whales, Risso's and false killer whales alone. Every passing line is looked at in a picture, but stays counted.
3. **Reading:** 0 false days: "none seen", with its upper end. 1 or more: the rule may not be used alone. At most 32 days cannot reach the parked 5% mark (72 needed), so **nothing here becomes a confirmed click**, whatever the result.
4. **Whale half: no test, a harvest.** Passing lines give training clicks. Reported: clicks, days, share by loudness.
5. Anything new (joining lines over minutes, other bars, whale size) is built on the whale half only and needs a new closed set.
6. Days of the click detector's final look are not in the list. Before training, the detector session checks the rest against its own test days.

**24 December, 23:12, before any result was read.** The first run was stopped by the queue at about 800 of 1,819 minutes, because the program kept everything in memory; nothing was saved or looked at. `run2.py` and `read2.py` now save and load in parts. Rule, minutes and reading are unchanged; on the 47 used minutes all rows are identical to before.
