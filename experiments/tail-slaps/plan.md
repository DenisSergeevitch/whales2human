# Plan: when a sperm whale slaps the water with its tail, do the other whales leave the surface?

@vectorvp with Claude Code (Opus 5.6) · 25 December 2026, before any departure was counted after a slap.

**Why.** Slapping the water with the tail and leaping make some of the loudest sounds a whale can make without its voice. Many take them for signals. [Waters and Whitehead 1990](https://doi.org/10.1139/z90-289) report from the Galápagos that groups of sperm whales often merged or split during long bouts of them (we read the abstract only). Here nearly all listener tests use codas or hunting clicks on a few tagged days, where the caller is often unsure. In the photograph log off Dominica **the slapper and the whales that leave are both known by their tails**, over 12 years. [T-2746](../../theories/failed/leap-follow.md) asked if humpback groups join in with leaps. We found no page or open pull request that uses the slaps of sperm whales.

**Data.** Photograph log of Konrad and others 2018, [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records), CC0, 2005 to 2016. Each photograph has a time, the whale, and a code for what was seen. **The archive does not explain the codes.** We read `LOB` and `LOBTAIL` as a tail slap, `BREACH` as a leap, `SF` as a side fluke (a whale lying on its side, one half of the tail in the air), `HEAD` and `ROLL` as said. Codes of a dive as in [T-2511](../../theories/failed/calf-guard.md). All lists are in [slaps.py](slaps.py).

**Seen so far.** How many slaps, leaps and side flukes there are, by whom and when. What other whales did *before* slaps, and before and after quiet acts ([output](power.txt)). Not what they did after a slap. The log itself was used here before for other questions.

## The test

- **Bout:** photographs of slaps or leaps at most 15 minutes apart on one day. It begins with the first. That second is the prediction time.
- **Who counts:** bouts with some photograph in the 15 minutes before, so that the boat was already there and did not come because of the slaps. 53 bouts on 40 days.
- **Comparison:** quiet acts at the surface, 112 side flukes and 19 heads or rolls, by the same rules and with no slap or leap within 15 minutes. 131 bouts on 87 days. Here too a whale does something at the surface and a photographer watches it.
- **Outcome:** how many *other* adult whales are photographed as they dive in the next 15 minutes.
- **Alike before:** bouts are compared only with bouts where others had, or had not, left in the 15 minutes before. If the slaps come when leaving has already begun, this takes a part of it out.
- **Score:** departures after slaps against 20,000 draws in which the words "slap" and "quiet" are dealt out again. Two-sided.
- **THEY LEAVE MORE or THEY LEAVE LESS:** p at most .05, and the same direction against random minutes of the same day, alike before too. Otherwise **NOT SHOWN**. We expect *more*, as groups are said to split during slaps. Fewer would fit whales that stay to socialise.

**What could this study detect?** About 30 departures are expected after the slaps if they mean nothing. Twice as many is called in 84% of made-up samples, two and a half times in 99%, 1.5 times in 35%. A fall to .3 is called in 88%, to .4 in 69%, to half in 46%. With no effect it calls 4%. So it finds only strong effects. A miss does not show that slaps are without effect, and we will give the range that fits.

## What a yes would not show

- **That the others heard or answered.** Slaps may come when a group is about to part anyway. The rule "alike before" and a mirror test on the 15 minutes before can weaken this rival, not remove it. The boat may cause both.
- **That sound did it.** Whales in the same cluster, within 40 m, can also see or feel a slap. Check: others from other clusters only.
- **That they truly left more often.** The log holds photographs, not dives. A photographer who watches a slapper misses others. That can hide departures, not make them, and side flukes hold the eye as well.

**Other checks, no decision:** 5, 10 and 30 minutes. Tail slaps only. Side flukes only. Bouts begun by an adult. Without the days on which two cameras ran 1 to 3 minutes apart. The first bout of each day. Within a year only. Without each year.

**The slapper itself (describes only).** Does it leave within 15 minutes more or less often than a whale after a quiet act? 49 bouts of one named adult against 110. A second program will be written from this page alone.
