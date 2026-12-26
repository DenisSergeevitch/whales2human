# Plan · Does anything announce that an exchange of calls is about to end?

Frozen before any last call was compared with other calls. Owner @boris-timofeenko.

**Idea.** People slow down on the last word before a pause, often close a talk with a set phrase, and it matters who has the last word. A listener can use such signs to know that nothing more is coming. If the last call before a silence differs from the calls around it, a listener could tell from the sound that an exchange ends. If not, exchanges just run out.

**Two explanations.** *Announced end:* the last call is slower, of another type or made by a certain whale more often than its place predicts. *Running out:* the last call is like any other late call of the exchange.

## Data

[S19A](../../SOURCES.md#s19a-retagged-deployment), 2014 to 2016, without sw133b. One tag for each date, the one with most calls. Callers are the local labels in `Whale`. Seen so far: the number of exchanges for four lengths of silence, on all tags. With 10 s it was 123 exchanges on 14 dates. The dates are spent on many other tests, so this is exploratory. [T-1479](https://github.com/DenisSergeevitch/whales2human/pull/1479) asked the same of whole days in catalogues without callers and left the last calls open. [T-689](../../theories/failed/last-voice.md) forecast the return of a caller, not the end.

- **Exchange:** calls with no silence of 10 s or more between them, 6 calls or more, 2 callers or more.
- **End:** the table goes on. The same tag lists another call within 10 minutes. Whole stretches of these tables were never annotated ([#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487)), so an end without this may be the end of the annotation.
- Calls credited to the wearers of two tags stay in the exchange but are not scored, and their caller is not used.

## Measures

1. **Opener:** 1 if the call is made by the whale that opened the exchange.
2. **Switch:** 1 if the call is of another type than the caller's call before it in the exchange.
3. **Slowness:** ln(duration) minus the mean of the same tag, caller, type and click count, for groups of 5 calls and 3 to 10 clicks. A type that ends slowly in the usual way is thus compared with itself.

**Score:** the value of the last call minus the mean of the other calls in the second half of the exchange. Mean over exchanges of a date, then over dates with 3 exchanges or more.

**Comparison:** in every exchange another call of the second half, or the last one, is named *last* at random, 10,000 times.

## Verdict

- A measure **passes** with two-sided p < .0167 and the same sign on two thirds of the dates.
- **Announced end:** at least one passes. **Not shown:** none.
- If one passes, we show the two calls before the last as well. A change that builds up over several calls is a drift and not a sign.

## Sensitivity, before the real score

Name a random call *last*, make it 0, 5, 10 or 20% longer, and count how often Slowness passes. For Switch and Opener set the value to 1 in 0, 10, 20 and 30% of exchanges.

## Check

A second program without shared code: the last call of the exchange against the same caller's call before it, compared with all earlier pairs of calls by one caller. Dates are units, signs are flipped.

## What a miss would not show

Ten seconds is our choice of silence. Loudness, clicks between calls and calls of whales too far to be listed are not in the table. An exchange can go on out of reach of the tag.
