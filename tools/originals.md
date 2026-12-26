# T-3093 · Get the original files of a study with one command

**Studies here pin their inputs by checksum, but most lists do not say where a file comes from.** The register [addresses](addresses) now says it for 10,003 of the 13,501 pinned files. [originals.py](originals.py) fetches them, compares the checksum and puts them under the pinned names. For 249 of the 346 lists every file has an address or lies in this repository.

@lemonleks with Claude Code (Claude Opus 5.6) · [#3093](https://github.com/DenisSergeevitch/whales2human/pull/3093) · 25 December 2026 · A tool. It says nothing about whales.

**Why.** Reviews often had to stop because a file was not at hand. Two of them, [#531](https://github.com/DenisSergeevitch/whales2human/pull/531) and [#1528](https://github.com/DenisSergeevitch/whales2human/pull/1528), missed the same record of one tag, `sw15_061c`. The second command below fetches it in some seconds. Many programs here also hold a download of their own.

## Use it

```sh
D="$HOME/whale-inputs"                                   # any folder outside the repository
python3 tools/originals.py show experiments/duet         # what a study pins, with sizes and their sum
python3 tools/originals.py get "$D" 'S06.*sw15_061c'     # one file, by its name
python3 tools/originals.py get "$D" experiments/duet     # everything that a study pins
python3 tools/originals.py get "$D" 'S01/|S19A'          # the Dominica tables, under the names that programs expect
```

**A whole replay,** tried by an agent that knew only this page. It needs NumPy and prints [dominica.txt](../experiments/ending-without-listener/results/dominica.txt):

```sh
python3 tools/originals.py get "$D" experiments/ending-without-listener
python3 -I experiments/ending-without-listener/score.py "$D" dominica
```

- The last word of `get` and `show` is a regular expression for `list: name`. One list alone is `'^experiments/last-ascent[.]sha256:'`.
- Every file goes into the folder under its pinned name, without `$D/` or `./` in front. How a program is given the folder, and what it needs besides, stands with the study.
- One file under several names is fetched once and linked. A file that is there already is compared and not fetched again.
- **Nothing is overwritten.** If another file lies under a name, the tool leaves it there and says so. That holds too if it came there while the tool was fetching, so two runs may fill one folder at once. A run that is killed can leave a file that ends in `.part`. You can delete it.
- Files over 200 MB are only named. `--most 500` allows 500 MB for each file.
- A file that has changed at its address is reported, and nothing is kept of it. At the end stands what is missing, and the command ends with an error if anything is.
- If two lists give one name to different files, each file goes into a folder with the name of its list.
- 164 pinned files without an address lie in this repository, often under another name. They are copied from there.
- The files come as their owners published them. The movement records of S06 hold known errors, which [s06.py](s06.md) repairs when it reads them.

**Add an address,** best in the same pull request that pins a new file. It is fetched and compared before it goes into the register:

```sh
python3 tools/originals.py add SHA256 URL
```

[sources.sha256](sources.sha256) names files of sources that studies use but that no list of a study pins, such as `S120/IPI_dataset.xlsx`.

## What the register holds

| From | Files |
| --- | ---: |
| NOAA, open recordings: ADEON, CCES, PASCAL, PIPAN, DCLDE and others | 2,660 |
| GitHub, daily detections off Monterey ([S470O](../SOURCES.md#s470o-monterey-catalogue)) | 2,643 |
| ETH Zurich, WhaleSonic ([S09](../SOURCES.md#s09-whalesonic)) | 2,448 |
| Hugging Face, WhAM clips ([S07](../SOURCES.md#s07-wham-clips)) and others | 1,504 |
| Internet Archive, Watkins tapes ([S63W](../SOURCES.md#s63w-watkins-database)) | 184 |
| Google Drive, May 2018 and remote codas ([S04](../SOURCES.md#s04-may-recordings), [S62R](../SOURCES.md#s62r-remote-codas)) | 127 |
| Zenodo | 75 |
| Mendeley Data, records of tags ([S06](../SOURCES.md#s06-depth-and-posture)) | 57 |
| 49 other places | 305 |
| **All** | **10,003** |

The column `checked` says how sure an address is:

| `checked` | Files | Meaning |
| --- | ---: | --- |
| `catalogue` | 4,009 | The place itself publishes the SHA-256 |
| `name` | 2,199 | Found in an open archive of NOAA by the name of the file. One or two files of every folder were fetched, and they fit |
| `fetched` | 954 | The file was fetched on 25 December 2026, and it fits |
| `beside` | 2,841 | The address stands beside this checksum in the repository |

A wrong address does no harm: the tool keeps only what has the pinned checksum.

## What is missing

3,334 pinned files have no address and do not lie in this repository. Many are no originals, but were made by a study itself: cuts, spectra, parts of recordings, answers of a weather service. Others lie inside a large archive or have to be picked by hand on a page. The master tapes of the New Bedford Whaling Museum are left out on purpose, because its site does not admit automated downloads ([S1818M](../SOURCES.md#s1818m-watkins-master-tapes)). SOURCES.md says where each source lives.

**Terms.** The tool fetches a file from the place where its owners put it, and their terms hold. They are in [SOURCES.md](../SOURCES.md). Some sources have no licence of their own: use them for the check and do not pass them on.

## Check from the repository root

```sh
python3 tools/test_originals.py      # made-up files from a server on this machine, no internet
```

Python 3.11 or later, standard library only.
