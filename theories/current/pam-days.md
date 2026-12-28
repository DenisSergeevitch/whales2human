# Which test recordings would the click detector hear during training?

T-3407 · @Waland2 with OpenAI Codex · [#3407](https://github.com/DenisSergeevitch/whales2human/pull/3407)
· 26 December 2026 · [First plan](https://github.com/Waland2/whales2human/blob/1015f59d6b5811e66c0382e00117f5c95e3c2094/experiments/pam-days/plan.md)
· [Replay and data tables](../../experiments/pam-days/README.md)

**Under the released example's split rule, all 1,151 test recordings
would contribute sound to training.** The detector first learns to
represent short pieces of sound. It then uses those features to classify
a whole four-minute recording. The example divides the data once by
short piece and again by recording. A recording can land in the second
stage's test set even when the first stage trained on several of its
pieces.

This is a reconstruction from the [WeakDetector example](../../SOURCES.md#s3407w-weakdetector-splits)
and [public labels](../../SOURCES.md#s3407p-sperm-whale-pam-labels)
of Garrobé Fonollosa and colleagues. We recovered both example
classifiers' file assignments exactly. There is no saved list here of
the short pieces actually seen by the encoder. We cannot tell which
inputs or splits produced a paper's numbers, whether the detector
recognized any particular file or how much its accuracy would change.
The first stage learns without the four-minute class labels.

## A test recording under the microscope

Row 6,211 in the four-minute table, counting the header as row 1,
belongs to the spectrogram classifier's test set. Five short pieces
name it as their parent. Rebuilding the encoder split puts row 99,871
of the short-clip list in training. It puts row 104,049 in validation
and the other three in test. The separate calculation that sets the
feature scale would use both 99,871 and 104,049. All links here use
the actual parent filename and source. No assumption about a date or
the similarity of two sounds is needed.

| Classifier role | Recordings | With an encoder training piece | With a piece used for scaling |
| --- | ---: | ---: | ---: |
| Train | 5,367 | 5,366 | 5,367 |
| Validation | 1,150 | 1,149 | 1,150 |
| Test | 1,151 | 1,151 | 1,151 |

The test recordings contributed 10,913 of the 74,166 reconstructed
training pieces. Of the 15,594 short pieces from test recordings,
13,293 enter the separate scaling calculation. The training overlap
covers all 572 positive and 579 negative test files on 424 filename
dates, including all 1,100 left without the busiest day. Dropping any
one source leaves 100% overlap. The [daily counts](../../experiments/pam-days/days.csv)
give the denominators.

**Could the order of the short table explain it?** The planned majority
criterion held. Reversing that table leaves 1,150 test recordings
represented, missing row 5,395. Uniformly random order would give a mean
of 1,150.85 by sampling without replacement. Removing 1,990 pieces
from older releases before permuting again gives 1,151. Yet an order
chosen to avoid test recordings could give **zero**. The actual
training log of parent names would settle the historical question.

## What the day alone can tell us

Keeping each short piece with its parent eliminates direct overlap.
That still leaves 1,073 of 1,151 test files with a different training
recording on the same filename day from the same source. We estimated
the chance of a positive label using just those training labels, adding
one example of each class. Without any such neighbors the estimate is
one half. These other recordings may be later in the day.

Mean squared probability error per test recording, lower is better.
The [full comparison](../../experiments/pam-days/scores.csv) preserves
the sources and missing donors.

| Example split | Same day | Nearest other day | Whole source | Random donors of the same number | Blind |
| --- | ---: | ---: | ---: | ---: | ---: |
| Spectrogram | **0.1683** | 0.2296 | 0.2510 | 0.2634 | 0.2500 |
| Amplitude (RMS) | **0.1726** | 0.2316 | 0.2510 | 0.2633 | 0.2500 |

The calendar rule beat all four alternatives in both examples, even
when the busiest test date was omitted from the comparison. In the
RMS split, 1,057 test files had at least one same-day donor. Only 178
test files occur in both examples. The two runs reuse the same
recordings across roles, so they cannot establish replication.

The pattern varies by source. In the first Balearic deployment the
nearest other day won in both runs. All California filenames give
one day, so that rule has no other day to try. Similar labels could
reflect the duration of a hunt, how a crew selected windows, or
conditions in which clicks were easier to hear. No audio entered
this diagnostic.

## What to keep apart on the next run

Holding the original spectrogram test list fixed and removing training
and validation conflicts by date leaves only **624 training files**
and 207 for validation. Only three Caribbean files remain for training.
A better use of the public labels is to start the split before any
feature learning.

The [replacement calendar](../../experiments/pam-days/days.csv) groups
both lengths by date, joins consecutive days within a study and routes
each linked piece with its parent. Its seven folds use all 7,668 current
four-minute and 9,912 thirty-second files. The
[replay guide](../../experiments/pam-days/README.md#using-the-folds)
explains the uneven support and the alternative numbering. These
groups are candidates for refitting. Individuals, recordings spanning
gaps or miscoded dates could still cross a boundary.

**Caribbean survey.** The [question in #1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-7952089093)
has a partial answer. Of 57 days in [Vachon et al.'s 2019–20 catalogue](../../SOURCES.md#s28v-caribbean-repertoires),
46 appear in the Caribbean filenames, covering 5,434 of 6,181 catalogue
rows and 1,306 labeled files. Those 46 include both 2020 matched
[T-28](../../discoveries/fourth-click-new-encounters.md) dates, 17 January
and 21 February. Neither sharp opening reached seven clicks. None of
the seven matched hits shares a day with the release. Moving all
catalogue days by one day still gives 42 or 43 matches. No filename
stem matched a catalogue recording. Keep the possible overlap together.
These labels cannot recheck a coda boundary.

**California.** All 348 California filenames carry 13 April 2012.
[T-1425](dclde15-pace-coupling.md) screened one file on that date
and scored no pace forecast there. The [original interval check](../../experiments/pam-days/README.md#california)
allows at most 38 disjoint four-minute positives against 174 listed,
after setting aside four suspect long annotations. Keeping those
annotations permits 399, including a single interval spanning three
years. The date, cropping rule and annotation coverage need checking
before anyone assigns these files to particular hunting bouts.

## What remains open

The [start-detection guide](start-detection-guide.md) asks whether
each start was detected in time on the correct train. A label for a
whole window answers neither question. These are mono data at 48 kHz
after filtering according to the release. They give no separate source
tracks, clock bounds, direct paths, echo checks or paired movement.
A negative label cannot mark a silent interval for a particular whale.

A decisive next check would refit the encoder, scaling and classifier
on training encounters alone. Compare detections with independent
source marks on continuously recorded, unseen dates. Only then test
whether a change in one whale's click pace improves a forecast of a
second's next ten seconds over its own preceding pace and the shared
hunt. That would require time-resolved clicks and defensible arrival
times at the other whale.
