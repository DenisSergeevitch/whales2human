# Plan · Do our published calculations replay?

Frozen before any sampled program was run. Owner @boris-timofeenko.

**Question.** The listener stage of the progress bar stands at 0 of 4 because of many retired forecasts. Each rests on numbers that someone else should be able to recompute. If a stranger follows [the replay guide](../README.md) on a random sample of its sections, how often do the stated numbers come back?

This tests our own records. It says nothing new about whales, and a number that replays can still come from a wrong method.

**Two explanations.** If the records are sound, replays that fail will fail on missing instructions or unavailable inputs, and the numbers will agree once a program runs. If results were copied by hand, revised without a rerun or depend on an unstated setting, programs will run and print different numbers.

## Sample

- Frame: `##` sections of `experiments/README.md` at main commit `c663921778a90c117abad4b855755629fb91c18d` with a fenced command that runs a Python file and a passage containing "expect" with a number. That gives 524 of 1,027 sections.
- Order: SHA-256 of the commit and the heading. The first 40 form the [sample](sample.csv). [sample.py](sample.py) repeats the draw. No section is replaced.
- Unit: one section. Several can share an author, an input or a parent PR. The report gives those counts.
- Already seen: the text of ranks 1 to 4 and the headings of the rest. No program from the sample had been run. The expected numbers are public, so this is a reproduction, not a forecast of unseen whales.

## Procedure

1. Work in a clean checkout of that commit. Run programs with no credentials, no access to the home directory and no network. Only a separate download step may use the network.
2. Follow the section, then the pages it links for inputs. Do not contact authors.
3. If a command fails, make the smallest repair that lets it run and record it. Do not change a scoring rule.
4. List every number in the "expect" passage that describes the output. Skip settings, versions and identifiers. A number agrees if the program prints it at the stated precision, allowing for rounding and a stated change of unit.
5. Limits per section: 2 GB of downloads and 20 minutes for one command.

| Class | Meaning |
| --- | --- |
| A | Every number agrees, following the instructions as written |
| B | Every number agrees after a recorded repair or an input located beyond the linked pages |
| C | The program runs and at least one number disagrees |
| D | The program cannot be run from public instructions and inputs |
| E | Stopped at a resource limit |

Installing a package the section names is part of the instructions. Finding out which unnamed package is missing is a repair.

## Predictions

- **P1.** At least 36 of 40 sections are A or B. Otherwise the replay guide does not support the records as well as we assume.
- **P2.** At most 1 of the sections that run is C.
- **P3.** At least 8 of 40 are not A. This is the instructions explanation. If fewer, the guide is better than expected.

Report shares with Wilson 95% intervals. E counts against P1 and is shown separately. A failure of P1 or P2 stands even if every case has an innocent cause.

## Checks on the check

- **Planted errors.** Before the replay, one expected number is changed in each of 5 sampled sections of the working copy, chosen by hash. The replaying agents are not told which or how many. If fewer than 4 of 5 are caught, agreement is not trustworthy and P2 is reported as inconclusive. The planted sections are then classified against the real text.
- **Second pass.** A separate program confirms that each quoted expected number is in the pinned guide and each quoted output is in the saved log. Every C and D is rerun by hand from the start.

## Secondary, descriptive

For sections whose plan states a numeric pass rule, does the published verdict follow from the replayed numbers? Any contradiction is reported with its page. No threshold.
