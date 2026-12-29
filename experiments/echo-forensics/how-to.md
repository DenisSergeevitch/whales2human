# How to use the echo program

Documentation of [the program](tool/README.md) of T-3791, for a person who wants to use it. Nothing here has to be run.

An echo is a second look at the same whale. One echo gives one equation, and depth and distance are two unknowns. So the work is to find out what else is known. Never give a depth from an echo line alone.

## 1. Name the recorder

| Recorder | What the surface echo gives |
| --- | --- |
| On the calling whale (tag) | The depth of the tag, and so of the caller: `tag` |
| On another whale | Only a least depth, for the tag and for the caller: at most the shallower of the two. The delay does not say whose depth it is. Of 16 such clips it was within 3% of the depth of the tag in 10 and too shallow in 6, down to less than half |
| On the seabed, depth known | A curve of places: `track`, then add a fact |
| Near the surface (boat, towed) | An angle at best, no depth |
| Place or depth unknown | Only whether there is an echo |

## 2. Is there an echo?

    echo-forensics call SOUND from=40 upto=1500 steady=1 draws=2000 < calls.txt

In: `id t1 t2 ...`. Out: `id p delay_ms strength_db limit_db click_db`.

- **Look at `click_db` first.** Under 6 the listed clicks are not in this sound: wrong file, wrong clock or a trimmed copy. We nearly reported 20 echoes at exactly 1.000 s that were the calls themselves: our working copy had a second of silence in front. The original files and the published times were right.
- The same round delay in every call is a fault of the file or a machine, not water.
- `upto`: a little over 2 x recorder depth / 1.5, in ms.
- Always `steady=1`. Without it the whale's own next click can pass for an echo.
- `steady=1` is not enough for evenly spaced clicks. If the delay is within 15 ms of a gap of the call, look after the clicks that have no next click there, the last one above all. Nothing there: it was the next click, not an echo.
- Always run it again with `shift=-4` and `shift=4`. If more than 2% of those reach p < .01, do not use the collection.
- Many calls: correct for many tests (5% false discovery) inside each collection.
- Hits up to 45 ms, or at the edge of the search, are the click's own tail. Drop them.
- Expect few. Of 3,341 calls in collections with good controls 19 had an echo by the rule of the plan. A smooth change of delay from call to call is stronger evidence than one strong echo.
- No echo found is not "no echo". Say "undecided".

For steady clicking use `verdict` on a table of clicks. "Undecided" is the normal answer with many whales.

## 3. Where was the whale?

    echo-forensics track depth=880 water=water.txt [seabed=seabed.txt] far=8000 < track.txt

Add facts in this order. The numbers are from real whales.

1. **Water of the place and month**, always. One speed of sound misses distant echoes by 20 to 60 ms. 
2. **Angle of the click** (two microphones a known way apart): `angle=12:2`. Depth range from 770 m to 110 m on 45 tracks.
3. **Distance** (second recorder, ship, sighting): `range=2000:200`.
4. **Usual depth of such whales**: `depth=700:250`. It narrows a lot, but it is a habit and not a measurement. Say so every time.
5. **Seabed bounce**, only if its delay moves as the seabed map says. If moving it by 10 minutes fits as well, leave it out.
6. **Seabed map**: matters for bounces. It does not give a direction.

Read `limits`. The 5/50/95% columns assume that all places are equally likely, and missed real whales.
`surface` below .9 means that the echo may have come by the seabed. Then give both answers.
"Nothing fits" means a wrong depth, a `far` too small, or a wrong fact. Do not widen errors until it fits.

## 4. Say it right

- Write the limits, the facts used and what each one rests on.
- A late copy at a fixed delay is an echo until shown otherwise. Never count it as a second whale or as an answer.
- Candidates stay candidates. This tool confirms no species and no call.
- A trend of the delay on a tag is its wearer going down or up only if the wearer calls. If another whale calls, either of the two can have moved: we saw the delay grow while the tag was rising.
- Report failed controls, and calls without an echo, beside the ones found.
