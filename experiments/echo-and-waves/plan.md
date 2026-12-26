# Plan: does the echo of a click tell how rough the sea is?

25 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6). The idea is @Tenischev's: a click and its echo are one wave, and the way has changed the second one. How it is changed should tell the sea surface and the sea floor that changed it.

**Written before any wind or wave of these hours was fetched or seen.** The tail of every echo is measured from sound alone, and the values are public with this plan ([waves.csv](waves.csv)).

## The idea, step by step

1. A sperm whale's click is short. Nine tenths of its energy pass within a millisecond.
2. A microphone on the sea floor hears it twice: straight, and off the sea surface. The second one is the echo, and its delay tells how deep the whale is.
3. A flat sea is a mirror. Its echo is as short as the click.
4. Waves break the mirror into many small ones. A small mirror off to the side can also send the click to the microphone, if it is tilted the right way. That way is longer, so its sound comes a little later. **The echo gets a tail.**
5. The steeper the waves, the further to the side such mirrors lie, and the longer is the tail.

[Our page on fast calls](../../theories/failed/gulf-fast-start.md) found that the echo lasts about ten times as long as the click. That is why nobody could read whether the echo is upside down, as it must be off the sea surface, and it leaves a doubt: do these echoes come from the surface at all? If their tail follows the wind, they do. The sea floor does not know the wind.

## The equation

    T = 2 h m / c          h = R1 R2 / (R1 + R2)

T is the time in which the tail falls to a third (1/e). R1 is the way from the whale to the surface, R2 the way from there to the microphone, c the speed of sound, 1,500 m/s. m is the steepness of the sea, the mean square of its slope. The equation follows from small mirrors whose slopes are spread by chance: one that is tilted by s in the plane of the sound makes the way 2 h s² longer. Underwater acoustics has used this kind of equation for long ([Thorsos 1984](https://apps.dtic.mil/sti/tr/pdf/ADA150115.pdf)).

The wind makes the steepness. [Cox and Munk 1954](https://data-ww3.ifremer.fr/BIB/Cox_Munk_JOSA1954.pdf) measured it on photographs of the sun's glitter: **m = 0.008 + 0.00156 U** for a sea whose finest ripples are gone, U the wind in m/s. The finest ripples hardly count for our sound, whose waves are 7 to 60 cm long. From a light wind (3 m/s) to a fresh one (9 m/s) the tail should grow 1.7 times.

We do not know how far away each whale is. So the equation is tested for how the tail **changes** with the wind, and one number for each recorder stays open.

## What is measured, from sound alone

[smear.py](smear.py), on the 87 encounters of the [Gulf test](../gulf-fast-start/plan.md) whose sound around the calls is kept, 140 minutes each, 2.5 to 20 kHz. 83 of them get a value.

1. A piece is one minute of one echo line, found as in [after.py](../gulf-fast-start/after.py).
2. Around the place of the echo we take the energy after every loud click, over the energy of that click. No value counts more than .3, or a click of another whale would weigh too much. Then the mean over the clicks of the minute.
3. An exponential tail is fitted to it, with its length T, its beginning, its height and a sloping ground.
4. A piece counts if the fit stands out 8 times or more over what is left, T is between .35 and 25 ms and the delay is 80 ms or more.
5. The tail also grows with the delay of the echo. Within an encounter, where the sea is the same, it goes with the delay to the power .51. That is taken out. **The value of an encounter** is the mean of the middle three fifths of its pieces, 8 at least: the tail of an echo 200 ms after its click, as a logarithm.

**How these rules were chosen, without weather.** On [made-up echoes](made_up.txt) the measure gives back the tail that was put in, to a tenth up to 8 ms, in quiet and in noise. The first way to average did not: there noise made the tail up to a quarter longer, and wind makes noise, so it could have fooled us. Among a few ways to pick and average the pieces we took one whose values for the first and the second half of an encounter agree best. They do so with r = .75 (less the mean of the recorder). So there is something steady in an encounter that differs between encounters.

**The control** is the same fit to the click itself. It goes straight to the microphone and never meets the surface.

## The weather

ERA5, the hourly record of the world's weather, at the recorder and in the hour of the call, the one before and the one after ([weather.py](weather.py)): wind 10 m above the sea, height and period of the waves. The reader was tried on one hour of the year 2010.

## The test

[compare.py](compare.py). Encounters of one recorder less than a day apart count as one day. 78 days on 14 recorders remain where a recorder has two or more. All numbers are compared within a recorder only, so place and season cannot make a tie.

1. **Smear and wind.** Ranks, less the mean of the recorder, and how well they go together, from −1 to 1. p by giving the days of a recorder each other's weather by lot, 100,000 times, one-sided.
   - **The smear follows the wind** if p ≤ .01.
   - **No tie** if not, and the upper 95% limit is below .3. Else **undecided**.
2. **Smear and height of the waves.** The short steep waves make the tail, not the high ones, so we expect a weaker tie than with the wind.
3. **Control:** the click itself should not follow the wind.
4. **Check of the weather record:** the noise of the sea in the recording ([noise.csv](noise.csv), [noise.py](noise.py)) should follow the wind, as it is known to. If it does not, something is wrong with the hours or the places. Smear and noise have not been compared, because noise already tells of the wind.
5. **The equation:** when the steepness doubles, the tail should double. ERA5 misses the true wind by a m/s or more, which lowers this number, to about 1.7.
6. **A forecast:** the wind of a day read from the sound by the equation, with one number for each recorder taken from its other days. Is it closer to ERA5 than the usual wind there?

Only 1 decides. On weather made up by chance the program says "follows" in 3 of 200 trials, where smear and wind go together with .4 in 159, with .5 in 197.

**What we expect:** a tie of about .5.

## What the answer would mean

**A yes** says that these echoes come from the sea surface, which settles the doubt about them. It gives a gauge for the wind made of whale clicks. And it is of use for finding whales: when the wind is known, we know how wide an echo must be, and can look for faint ones with the right width.

**A no** would mean that something else than the sea makes the tail, or that the distance of the whales hides the sea. Then the equation needs the distance first.

## After that: the sea floor

The microphone hangs 10 m above the bottom. So every click also comes once more off the bottom, up to 13.3 ms after it, 13.3 ms times the sine of the angle at which it comes in. On pictures of the clicks this copy can be seen, moving between 4 and 11 ms as the whale moves. Its strength should tell mud from sand and rock, and its delay gives the angle to the whale, from which depth and distance follow. That gets its own plan.

---

*Note of 15:08 UTC, 25 December 2026, after the count and the maintainer's review:* "a yes settles the doubt about them" says more than this test can show. The link is an average over recorder days. It speaks for the sea surface, but it does not show the path of each echo line, and one echo gives a depth only together with the distance. The page says so now. The mean curves of click and echo of all 83 encounters are added ([courses.csv](courses.csv)), so that the lengths can be fitted again.
