# T-3137 · Which whale made this call? The sound of its clicks names it in 77 of 100 cases (off Hawaii, planned test, three of four rules held)

25 December 2026, shorter since 26 December · @Tenischev with Claude Code (Claude Opus 5.6) · [#3137](https://github.com/DenisSergeevitch/whales2human/pull/3137) · [Plan](../experiments/who-called/plan.md) · [Details](../experiments/who-called/details.md) · [Replay](../experiments/README.md#which-whale-made-this-call)

**Two whales have called at one place, and a new call comes. The sound of its clicks at one microphone names the right one of the two in 77 of 100 cases.** Tossing a coin would give 50. The judge is the direction, measured with a whole line of microphones that a ship towed off Hawaii.

- **It is more than "it sounds like the last one".** Take an older call of its own whale, so that the other whale's is always the later one. Whoever goes by the last sound heard is then wrong every time. The sound of the clicks is right in 69 of 100. If both earlier calls are about equally old, it is 63, and without the cases that stand in the other counts, too, 60 (54 to 66; 47 to 72). That can be chance.
- **Alone it is not the best guess.** Whales often call several times in a row, so "the last one calls again" is right in 85 of 100. With the sound as a check on it, it would be 88. That gain can be chance, and it is the one of our four rules that failed.
- **It is no name for life.** Up to a minute after the whale's own last call the sound is right in about 8 of 10 cases, later in about 6 of 10. And we cannot tell whether we hear the body of the whale or its place in the water. All calls come from eight encounters of one survey. This project knew these recordings, only the question is new.

![Two panels of dots, one row for each encounter. Left the 240 calls of the first count, 185 of them right of the line, where the sound names the right whale. Right the 123 cases in which the other whale's call is always the later one, 85 of them right of the line. In both, half or a third of the wrong ones lie in a narrow band around the line](../experiments/who-called/every-case.png)

*How to read it: each dot is one call of the test, none is left out. Right of the black line the sound names the right whale, left of it the wrong one. The farther from the line, the clearer the sound speaks. In the grey band it is nearly even. Up and down within a row means nothing. [Why the dots on the left are there](../experiments/who-called/details.md#every-wrong-answer).*

**How to read the table.** Each row is one question, with the line that we had drawn before the count. In brackets stand two 95% ranges. The first comes from drawing whole encounters by lot, the second from drawing stretches of five minutes.

| Question | What was asked for | Result | Held? | In plain words |
| --- | --- | --- | --- | --- |
| 1. Does the sound tell whether the last caller goes on or another whale takes over? | .75 or more, where .50 is chance, both ranges above .50 | **.83** (.78 to .96; .70 to .93) | held | it does, but [this rule was badly built](#a-fault-in-our-own-first-rule) |
| 2. Does it name the right one of two whales? | 75 of 100 or more, both ranges above 60 | **77** (73 to 82; 71 to 84), 185 of 240 | held | right in three of four calls |
| 3. Does it help the rule "the last one calls again"? | a gain with both ranges above 0 | **+2.1** (0.0 to 4.8; −1.6 to 6.6) | **not held** | 85 of 100 become 88, and that can be chance |
| 4. Does it name the right whale when the other whale's call is always the later of the two? Written after the first count, public before its own | 60 of 100 or more, both ranges above 50, and more than half right in the comparisons not made before | **69** (62 to 75; 59 to 79), 85 of 123. New comparisons: 62 of 89 | held | it is the caller that we hear, not only the time |

## Why ask

The first step of this project is to hear the calls and to know who made each one. Most recordings of the world come from one microphone, and that has no direction. If the sound of the clicks names the caller, all these recordings can be asked who answers whom. [T-2686](who-clicks.md) by @gulldan and [T-2908](../theories/failed/voice-vote.md) by @eugeneasib had come close. But there the rule "the last one calls again" was as good. So a doubt was left: does the sound say more than "the same one again"?

## How it works

1. **The witness is one microphone.** A click of a sperm whale has weaker pulses behind it, because the sound runs to and fro in the whale's head. We average the clicks of a call and keep two things: the row of pulses from 1.6 to 6.8 thousandths of a second after the click, and the tone of the click itself.
2. **The judge is the whole line.** How much later a click reaches one end of the line than the other tells from where it came. Two calls within .3 ms of each other count as one whale, two calls 1 ms or more apart as two. The witness does not know this number, and the judge does not know the sound.
3. **The question.** Take a call. Take the last call before it from the same direction, at most 2 minutes old, and the last one from another direction, at most 5 minutes old. Which of the two does it sound like? The *score* is above 0 if it is its own whale's.
4. **Learned on one day, tested on eight others.** The practice day counts for nothing in the table above.

![Four curves on black ones. The row of pulses of a new call lies close to that of its own whale's earlier call and apart from that of the other whale. The tones of all three are much alike](../experiments/who-called/example.png)

*How to read it: this is not the clearest case but the middle one of the 240. 119 calls speak more clearly for the right whale, 120 less so or for the wrong one. Around 2.7 ms the blue row of pulses goes up and down with the black one, the orange row does not.*

## A fault in our own first rule

The plan said of rule 1: whoever passes it knows more than "it sounds like the last one". **That was wrong.** Sound can drift, so that a call resembles whatever was heard last. [An ear without any voice, one that only knows how long ago each call was](../experiments/who-called/clock_time.txt), would reach .80 to .84. We should have asked this before the count.

**So we wrote rule 4, made it public and only then counted it.** There the other whale's call is always the younger one, and an ear that goes by the time is wrong in every case. The sound is right in 85 of 123. These calls are held against 74 pairs of earlier ones, as @crimeacs [saw](https://github.com/DenisSergeevitch/whales2human/pull/3137#pullrequestreview-6510898577). If each pair counts once, it is right in 67 of 100. The plan had promised one more count, with two earlier calls that are about equally old. We made it on 25 December and forgot it on this page until 26 December: 73 of 116. @alitsvin [looked closer](https://github.com/DenisSergeevitch/whales2human/pull/3144): 22 of these stand in the other counts, too. Of the 94 others the sound is right in 56, and simply the younger call in 52. **So this count settles nothing,** and what we say about the time rests on rule 4 ([more on both rules, and by age](../experiments/who-called/details.md#a-fault-in-our-own-first-rule)).

## Is the judge right?

**The ship moves, so the direction of one place moves, too.** So the call of the "other whale" may be one of the caller itself, heard some minutes ago from where it was then. We asked this after the count. In 143 of the 240 cases there is no such doubt. **There the sound is right in 83 of 100** (78 to 89; 76 to 88), and as a check on "the last one again" it gains +4.9 (2.0 to 8.2; 1.5 to 9.5). That is a lead for the next test and no result ([all cases](../experiments/who-called/details.md#is-the-judge-right)).

## Every wrong answer

55 of 240 are wrong, and 38 of 123 under rule 4. **Half of the wrong answers are no answers:** 27 of the 55 lie in the grey band, where the sound did not decide. Outside it the sound is right in 164 of 192 calls, 85 of 100. In 10 more the ship's movement may have mixed up the whales. Four wrong answers we cannot explain ([each one with its reason](../experiments/who-called/details.md#every-wrong-answer)).

## How we tried to break it

- **It is not the microphone, not the loudness, not the length and not the rhythm.** Heard at the other end of the line, 38 m away, the new call still finds its whale in 77 of 100. How loud, how long and how fast it is name the right whale in 54 to 59.
- **It is not one encounter.** Without the largest it is 79, and 68 under rule 4. If every encounter counts the same, big or small, it is 79 (68 to 90) and 77 (66 to 89). With the sounds dealt out anew by lot it is 50.
- **One check speaks against us.** The card of the table asks to take only *likely* calls. With these alone the sound names the right whale in 79 of 100, but rule 1 comes to only .68 (.62 to 1.00; .31 to 1.00), and as a check on the simple rule it would lose 4.6 of 100. There are only 7 calls among them where another whale takes over.
- **In a crowd it is not enough.** With one other direction to choose from the own whale comes out on top in 87 of 100 cases, with two in 64, with three in 47.

[All 19 checks](../experiments/who-called/details.md#how-we-tried-to-break-it) · [more than two whales](../experiments/who-called/details.md#more-than-two-whales)

## What it does not show

- **The body or the place.** A whale at another angle or distance sounds different, too. To know who called just now that is no harm. For a name that lasts for days it is, and nothing here shows one. @crimeacs [took a first look](../experiments/who-called/details.md#what-it-does-not-show): two whales far apart are not easier to tell than two close together, but the ranges are wide.
- **A new sample.** The question is new, the recordings are known. New encounters have to confirm it. Eight of one survey are few, and 82 of the 240 cases come from one of them.
- **A lone microphone from the start.** The calls were found and chosen with the whole line. Only the sounds are compared at one microphone.
- **Every call.** The question can be put to 246 of 744 calls, one in three. The others have no call of their own whale or of another one shortly before.
- **Meaning.** It says who called, not to whom, nor why.

## How it was checked

A second program written from the text of the plan gives the same four numbers, and a third one that reads the sound in another way the same four verdicts. @siriusfreak [ran our replay](https://github.com/DenisSergeevitch/whales2human/pull/3137#pullrequestreview-6510868406), @crimeacs [wrote a program of their own](https://github.com/DenisSergeevitch/whales2human/pull/3137#pullrequestreview-6510898577), and all four verdicts stand. @alitsvin asked more sharply in [#3144](https://github.com/DenisSergeevitch/whales2human/pull/3144): beside a model of time and loudness our sound score still adds something, 219 instead of 209 of 240, tried afterwards on the same calls.

The plan was public at 22:14:11 UTC, the first count ran at 22:14:40, rule 4 was public at 22:19:00 and counted at 22:19:14. The [395 recordings](../experiments/who-called/recordings.csv) are listed with SHA-256. [Each version, each check, what the test could see](../experiments/who-called/details.md#how-it-was-checked).

## What comes next

- **As a second opinion it is of use now.** "The last one calls again" is a good first guess for who called. Where the sound speaks clearly against it, another whale has probably taken over, 9 times of 13 here.
- **Rule 3 again on new encounters,** where the ship's movement leaves no doubt. That needs another towed line than that of 2017, whose sperm whale encounters are all in this table.
- **At the sea floor** copies off the ground and off the waves fall into the row of pulses. They have to come out first.

The sound is NOAA's, the Hawaiian survey of 2017 ([S08](../SOURCES.md#s08-hawaiian-array)). The table of calls with their directions is by @yesetsissenov ([card](../experiments/hawaii-codas-card.md)). @gulldan asked the question first and found the doubt about the ship's movement, @eugeneasib put the last caller beside the voice ([T-2934](../theories/current/voice-at-equal-age.md)).
