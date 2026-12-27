*Copied unchanged from our own files, so it names some that are not here. `ECHO_RULE.md` is an earlier rule of ours for one microphone, not public. The score it describes is in `score.py`. "The parked 95% rule" is our own bar for counting a click as confirmed. **Its reading on the closed days: FAILS**, see the [page](../../theories/current/head-and-direction.md) and the end of `check.txt`.*

# Size and direction together, Hawaii towed line 2017: the rule, locked before the closed days (24 December 2026)
Programs: `files.py`, `split.py` (days split before any score), `dirs.py`, `score.py`, `read.py`. Only sound already on this Mac. Practice half seen; the closed half not opened by these programs.

## Rule
1. **Direction.** A click on the rear three microphones must be found again on the front three, about 36 m ahead, where its own direction says it must be. Clicks from one direction (within .008 of the cosine, at most 4 s apart), 6 or more in one minute, are a **line**.
2. **Size.** Up to 10 clicks in a row are a group. Score as in `three/ECHO_RULE.md`, bar 3.5 unchanged, band 5 to 20 kHz (the sound here is kept at 48 kHz). The second pulse must lie at 2.5 to 9.5 ms and pass at **both ends** at the same delay within .1 ms.
3. **A line passes** if two or more of its groups pass with delays within .2 ms, and those groups click no faster than one in .2 s in the middle.

## Reading, once
PASSES if all hold: (a) a passing line on at least half of the whale days that have lines; (b) no passing line of any other animal (pilot whale, other animals seen, dolphins heard, nothing marked); (c) groups by direction pass at least 1.3 times as often as the same clicks with directions mixed; (d) the window 10.5 to 17.5 ms passes at most a third as often. Otherwise FAILS. Nothing is changed after.

## Known before
- Practice: 28 of 227 whale lines pass, 3 of 5 whale days; 0 of 267 other lines, 10 days with lines. The .2 s limit and the two groups were chosen on practice.
- **It cannot confirm clicks for the count.** Few days of other animals have lines at all; none false in 10 days still allows up to .31. The parked 95% rule needs 72.
- "Whale" is NOAA's mark; on some days only heard, not seen. Whale minutes were picked earlier for other work, many for loud clicks. Pilot whales are nearly untested: 5 lines in practice.
- Rival, a bounce from the sea surface: seen on practice at 14 to 19 ms, moving, some 3 ms apart at the two ends. Upright or upside down did not decide it (.60 upright).
- Others have used these recordings; the closed days are closed only to these programs.
