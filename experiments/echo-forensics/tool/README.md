# echo-forensics
What one underwater microphone can say about a whale from echoes. Rust. Only the helper `water.py` needs Python with numpy, and the network: it asks NOAA for the World Ocean Atlas 2023 (decav91C0, 1 degree).

    cargo build --release
    echo-forensics call SOUND.flac upto=1500 steady=1 < calls.txt     has this call an echo of its own? one call per row: id, then click times in seconds
    echo-forensics track depth=880 water=water.txt < track.txt        where the whale can have been
    echo-forensics tag water=water.txt < delays.txt                   depth of a recorder on the CALLING whale; if another whale calls, a least depth for both
    echo-forensics follow < curves.txt                                link the calls of one whale (rows of `call ... curve=1`, time in front)
    echo-forensics verdict < clicks.txt                               each sharp sound: click, echo, machine or undecided
    echo-forensics clicks | count | size | lines | model | locate     `echo-forensics` alone lists them all

## Give it what you know

A row for `track` is `t line_ms bounce_ms`, `-` for not measured, and then any of `angle=DEG:ERR echo_angle=DEG:ERR range=M:ERR depth=M:ERR`. Angles are above the horizon, at the microphone.
`water=` is rows of depth and speed of sound (`python3 -I water.py LAT LON MONTH` asks the World Ocean Atlas). `seabed=` is rows of distance and depth in evenly spaced directions from north.

The answer has two parts. **`limits` is every place that fits; use it.** The 5%, 50% and 95% columns assume that every place was equally likely before, and real whales are not spread like that: they missed the true distance in two moments out of three.

## How it did on real whales

See [the result](../../../theories/current/echo-forensics.md). `python3 -I ../replay.py target/release/echo-forensics` repeats the scores.

## Limits
- An echo line alone gives neither depth nor distance. Add one more fact.
- `call` trusts your click times. If `click_db` is under 6, they do not belong to this sound.
- `follow` was made after seeing the tagged whale. It has no test of its own yet.
- Up to about 45 ms (a tag at 35 m) the click's own tail looks like an echo.
- Give a bounce only when it is known to be the seabed. A wrong one narrows the answer falsely.
- `count` and `size`: "at least two whales" is safe; "one" proves nothing; `size` favours 7 to 11 ms even in noise.
