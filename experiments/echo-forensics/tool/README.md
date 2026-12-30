# echo-forensics
What one underwater microphone can say about a whale from echoes. Rust. Only two helpers need Python with numpy, and the network: `water.py` asks NOAA for the World Ocean Atlas 2023 (decav91C0, 1 degree), `seabed_map.py` for its map of the seabed (DEM_all).

    cargo build --release
    echo-forensics check < calls.txt                                  START HERE. Which calls of a collection have an echo of their own? Controls and known traps included. Rows: sound file, id, click times in seconds
    echo-forensics mark SOUND.flac < groups.txt                       which clicks of a group are only echoes of an earlier click?
    echo-forensics call SOUND.flac upto=1500 steady=1 < calls.txt     the search inside `check` alone, with every setting open
    echo-forensics track depth=880 water=water.txt < track.txt        where the whale can have been
    echo-forensics ear SOUND.wav depth=1650                           minutes of clicking at a deep seabed microphone: every whale with distance and depth from two echoes
    echo-forensics head SOUND < groups.txt                            6 or more hunting clicks per row: a second pulse at one delay
    echo-forensics ship SOUND depth=891 seabed=S.txt water=W.txt < bearings.txt   NOT PROVEN: distance of one loud ship, bearing known
    echo-forensics tag water=water.txt < delays.txt                   depth of a recorder on the CALLING whale; if another whale calls, a least depth for both
    echo-forensics follow < curves.txt                                link the calls of one whale (rows of `call ... curve=1`, time in front)
    echo-forensics verdict < clicks.txt                               each sharp sound: click, echo, machine or undecided
    echo-forensics clicks | count | size | lines | model | locate     `echo-forensics` alone lists them all

## Give it what you know

A row for `track` is `t line_ms bounce_ms`, `-` for not measured, and then any of `angle=DEG:ERR echo_angle=DEG:ERR range=M:ERR depth=M:ERR`. Angles are above the horizon, at the microphone.
`water=` is rows of depth and speed of sound (`python3 -I water.py LAT LON MONTH` asks the World Ocean Atlas). `seabed=` is rows of distance and depth in evenly spaced directions from north (`python3 -I seabed_map.py LAT LON`).

The answer has two parts. **`limits` is every place that fits; use it.** The 5%, 50% and 95% columns assume that every place was equally likely before, and real whales are not spread like that: they missed the true distance in two moments out of three.

## How it did on real whales

See [the result](../../../theories/current/echo-forensics.md). `python3 -I ../replay.py target/release/echo-forensics` repeats the scores of T-3791. The new commands: [echo toolbox](../../../theories/current/echo-toolbox.md).

| Command | What stands behind it |
| --- | --- |
| `check` | finds 18 of the 19 calls of T-3791 again, with two new ones |
| `mark` | same rule as T-4250: 71 of 87 marked clicks of known origin are echoes, 118 more unknown |
| `ear` | port of T-3251: 127 of its 128 minutes the same. Not on landers (T-4254). Up or down is not proven |
| `head` | our own test: .375 of sperm whale groups, .049 of dolphin groups on 8 days. Not in this repository, so take it as our word |
| `ship` | **no verdict**: 2 of 4 fresh ships heard, none passed |

## Limits
- An echo line alone gives neither depth nor distance. Add one more fact.
- `call` trusts your click times. If `click_db` is under 6, they do not belong to this sound.
- `follow` was made after seeing the tagged whale. It has no test of its own yet.
- Up to about 45 ms (a tag at 35 m) the click's own tail looks like an echo.
- Give a bounce only when it is known to be the seabed. A wrong one narrows the answer falsely.
- `check` and `mark` keep only the seconds around each call in memory, so day-long files are fine. The other commands read the whole file.
- `ear` needs the height of the microphone over the seabed to about 1 m. A slope of the seabed acts like a wrong height.
- `ship`: use no distance when it says heard = NO. Not tried on whales: one microphone gives no direction.
- `count` and `size`: "at least two whales" is safe; "one" proves nothing; `size` favours 7 to 11 ms even in noise: add the word `flat`.
