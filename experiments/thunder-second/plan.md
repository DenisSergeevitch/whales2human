# Plan: do hunting sperm whales stop clicking when lightning strikes near them?

25 December 2026, 04:33 Moscow time, @boris-timofeenko. Written before any sound of a stormy hour was read and before any click was laid beside a flash. Known so far: how many flashes a sample of the satellite files shows on 30 days, and in which hours the table of T-2666 has trains of clicks.

**Why.** A stroke into the sea is one of the loudest natural sounds under water. It comes without warning, and nature sets the time as a good experiment would. [T-2732](../../theories/failed/gulf-calendar.md) saw no change on days with lightning (-0.4%, error 7.5%), but a silence of seconds would be lost in a count by days. We found no study of whales under lightning.

**Flashes.** The Geostationary Lightning Mapper on GOES-16 times every flash to a few milliseconds and places it to within several kilometres. It sees flashes inside clouds as well as strokes to the sea, and does not tell them apart.

**Sound.** Whole hours of [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) at S6, S3 and S7, read with [hour.py](hour.py). An hour counts if three flashes or more fell within 15 km of the recorder and T-2666 has a train of clicks in this hour or the next. The 30 days were chosen for the most strikes within 15 km of S6 in the daily counts of [S2732L](../../SOURCES.md#s2732l-daily-lightning-counts). Clicks by the rule of T-2802, one count per 10 s block for the threshold, so that rain moves the threshold slowly and not at the flash.

**Is the thunder heard at all?** First, without clicks: the level at 20 to 200 Hz and at 200 to 1,500 Hz in the 15 s after a flash within 15 km against the 15 s before. If neither rises (one-sided p < .025 against flash times moved within the hour), the recorder on the bottom does not hear thunder, the vote below says little about whales, and we say so.

**Vote.** Clicks from 0 to 20 s after a flash within 15 km, less those from 20 to 0 s before, all flashes together, as a share of the clicks before. **It passes if clicks fall at one-sided p < .025** against 2,000 draws in which all flash times of an hour are moved together round the hour by 60 s or more. Hours without a click are left out.

**Shown without a vote.** The course from 60 s before to 60 s after in steps of 5 s. The flashes after which the level rises most (upper quarter). Flashes that come after two quiet minutes. Flashes at 25 to 60 km as a control. Each storm alone.

**What could fool us.** Thunder hides clicks from the counter for a moment. Clicks lie above 3 kHz, and the level of that band is shown beside. A silence of the whole band with a raised level is hiding, not silence. A fall without a raised level is not.

**If it fails,** we give the range and say how large a silence it leaves open.

---

**Note, 25 December 2026, 07:53 Moscow time. No click has been laid beside a flash yet.** The flash times of June to August 2018 were wrong. Up to October 2018 the satellite files give the time inside a 20-second file in milliseconds, later in seconds, and our program read all as seconds, so flashes were spread over hours. We saw it because the count of flashes did not match between two programs. By then the first check (is thunder heard?) had been run once on 27 hours, 13 of them with these wrong times: +0.02 dB (error 0.09) at 20 to 200 Hz, nothing heard. That run is void.

What changes: [glm.py](glm.py) reads the unit from the file. The flashes of 2018 are fetched again and the hours picked again by the rule above with [pick.py](pick.py). Hours of sound that no longer meet the rule leave the count, new ones come in. The checks, the vote and the limits stay. [recount.py](recount.py) is a second count of the vote that shares no code with the first, written before the vote.
