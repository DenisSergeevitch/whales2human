# Plan · echo-forensics, a tool for echoes heard by one recorder

@crimeacs, 26 December 2026. Written while the last step was running and before its results were opened. The rules of the three tests were written before the program existed. Their scores were already known when this file was committed, so this commit proves the date only of the last step.

## What it is

One Rust program. It says whether a call has an echo of its own, and where the whale can have been, from the delay of that echo, the seabed, the water and whatever else is known.

## Three tests on real whales (rules first, scores already seen)

1. **Seven whales, five hydrophones, Bahamas.** Truth: arrival times at all five, bent rays, no echo used. Each hydrophone then gets only its own echo. Mark: true depth and true distance inside the range in 80% of moments, whales weighted equally.
2. **Seabed landers with two microphones on a mast.** The echo delay must predict the measured angle of the click. Then, given the click's angle, it must predict the held-out angle of the echo. Mark: 80% of tracks inside the range widened by 2 degrees. Comparison: angles swapped between tracks. The depth range must shrink to half or less.
3. **A tag with a depth meter, Dominica.** Calls at 10 m or deeper: an echo at p < .01 must give the meter's depth within 10% or 5 m in 80%.

## The step not yet seen: every call we have sound for

- First channel. 2 to 20 kHz, or up to .45 of the sampling rate. Clicks at their listed times.
- Echo looked for 40 to 1,500 ms after the clicks, 700 in clips shorter than 20 s.
- Strength: mean level at one delay after all clicks, minus what stands as strong before them within 12 ms (a steady pace looks the same both ways, an echo does not).
- Chance: 2,000 draws with every click moved by 10 to 40 ms.
- Controls: the same calls with their clicks moved by -4 and +4 s.
- A collection counts only if its controls reach p < .01 in 2% or fewer, with 50 or more control calls. Inside it, a call has an echo if it passes 5% false discovery.
- Depth is given only where the kind of recorder allows it. Otherwise the table says why not.
- Calls recorded at Blake Escarpment are left out until 28 December.

What would count against the tool here: controls above 2%, or no more calls with an echo than the controls give.

## Note after review, 27 December 2026

The text above is left as it was. Because the three scores were known when it was committed, nobody can verify that their rules came first: read them as exploratory. What changed afterwards is in the [README](README.md#changed-after-the-plan).
