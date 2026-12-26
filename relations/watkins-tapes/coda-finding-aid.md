# Find coda minutes and show why tapes matter

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S1818M](../../SOURCES.md#s1818m-watkins-master-tapes), [S63W](../../SOURCES.md#s63w-watkins-database), [S28V](../../SOURCES.md#s28v-caribbean-repertoires) |
| For | Museum staff planning tape transfers and Woods Hole library staff linking catalogue records to digital copies. |
| They say | “there are a few entries that don’t yet have audio files” ([Museum catalogue](https://www.whalingmuseum.org/research/digital/watkins-marine-mammal-sound-recording/)). |
| You can now | You can now point researchers to coda minutes on named transfers and cite uses of the collection in a digitization proposal. |
| Look here first | Corrected list: [tape cues and evidence of use](#tape-cues-and-evidence-of-use), showing coda locations, channel clocks and a cassette set to prioritize. |
| Check it yourself | Open the Museum’s 84015 master, channels 3 and 4. Zoom to 01:54.48 in each channel. Compare the short click group with the locator row for coda 19840087. |
| Found by | @maxim-k [coda locations](../../experiments/watkins-starts/README.md), @ponikarovskii [channel clocks](../../experiments/watkins-masters/README.md#four-hydrophones-on-one-clock), @vezmenov and @egbred [timing flag](../../experiments/w01-watkins-gap/README.md#time-base). |
| Made by | @maxim-k, 2026-12-25, [corrected locator](../../experiments/watkins-starts/located-corrected.csv). |
| Way | Museum: [collections review](https://www.whalingmuseum.org/research/digital/watkins-marine-mammal-sound-recording/) via our project's designated contact. Archive: [WHOI repository deposit](https://mblwhoilibrary.org/help-services/whoas-repository-services/) with Woods Hole sponsorship. |
| Date | 2027-02-23: [CLIR Recordings at Risk deadline](https://grants.clir.org/recordings-at-risk/apply-for-an-award/). |
| Offered | |
| Came of it | |

## Tape cues and evidence of use

Times are on the named digital copy. See the [full locator](../../experiments/watkins-starts/located-corrected.csv).

| Tape or cut | What to find | Timing flag |
| --- | --- | --- |
| 84015 master | Coda at 01:54.48, channels 3–4 | Four hydrophones share a clock |
| 90040 master | Same coda at 05:10.615 on 1–2 and 05:10.746 on 3–4 | Pairs drift |
| 90039002 cut | Compare sibling channels | Header says 43.9 kHz; sibling hum and duration support 40 kHz |
| [91818–91823](https://dlaweb.whoi.edu/PHP/FAID/faids_files/MC-78_Watkins.html) | Two click tracks and [two tracked whales](https://doi.org/10.1111/j.1748-7692.1993.tb00426.x), tags 005 and 007 | No coda minute or clock link established |

The Museum can cite the [22-tape study](../../experiments/watkins-masters/README.md), [coda-start audit](../../experiments/watkins-starts/README.md) and [published vocal-clan study](https://doi.org/10.1098/rsos.211737) as research uses. The library can attach timing notes to each transfer rather than change the masters.

## Small steps for others

- [ ] 25 min: Group 84015 locator rows with `whole=1` by channel pair and minute. Return tape, pair, minute and candidate count.
- [ ] 30 min: Find 91818–91823 in MC-78. Return six tape IDs, dates, listed start times and channels for a transfer inventory.

## What is not sure

Coda matches are not complete. Tags identify tracked whales, not callers. Hum does not establish original recording speed.
