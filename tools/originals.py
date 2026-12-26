"""Get the original files of a study, each checked by its SHA-256.

  python3 tools/originals.py get FOLDER WHAT [--most 200]    fetch into FOLDER every file that a list of this repository pins, under the names pinned there.
                                                             WHAT is a regular expression for "list: name", such as experiments/duet, 'S01/|S19A' or one list
                                                             alone, '^experiments/last-ascent[.]sha256:'
                                                             Files over --most MB are only named. What is there already is not fetched again
  python3 tools/originals.py show WHAT                       the same files with their size and address, nothing is fetched
  python3 tools/originals.py add SHA256 URL                  fetch a file, compare it and add its address to the register

The register is the folder addresses: SHA-256, bytes, how the address was checked, address. Where the owners give a link on a page, that is the page, a space and a pattern for it.
The lists are the *.sha256 and inputs.tsv files. An address that no longer gives the pinned file is reported, and nothing is kept of it. No file is ever overwritten, also if two
runs fill one folder at the same time.
Terms and credits of every source are in SOURCES.md. Python 3.11 or later, standard library only."""

import argparse
import collections
import contextlib
import csv
import hashlib
import http.client
import pathlib
import re
import shutil
import sys
import urllib.request
import uuid

ROOT = pathlib.Path(__file__).resolve().parents[1]
ADDRESSES = pathlib.Path(__file__).resolve().with_name("addresses")
HASH = re.compile(r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])")
FILE = r"[^\t]*?[^\s/]\.\w{1,8}"  # a name with an ending
PAGE = 10  # MB. No page that only holds a link is larger


def named(line):
    """(hash, name) of one row of a list, or None. The name follows the hash, perhaps after a length and before further columns, or it stands before the hash"""
    if not (m := HASH.search(line)) or line.startswith("#"):
        return None
    after = re.split(r"\s+https?://", line[m.end() :])[0].strip(" \t\r\n*").split("\t")
    before = re.split(r"[ \t]+", line[: m.start()].strip())
    texts = [re.sub(r"^\d+ {2,}", "", after[0]), *after[1:]]
    for t in [*texts, *before]:
        if whole := re.fullmatch(FILE, t) or re.match(FILE + r"(?=\s|$)", t):
            return m[0], whole[0]
    if re.search("[A-Za-z]", after[0]):
        return m[0], re.split(r" {2,}", after[0])[0]
    return None  # a number alone is a part of a file


def pins(what="."):
    """(list, name, hash) of all rows whose list or name fits"""
    for p in sorted([*ROOT.rglob("*.sha256"), *ROOT.rglob("inputs.tsv")]):
        here = p.relative_to(ROOT).as_posix()
        for h, name in filter(None, map(named, p.read_text(encoding="utf-8", errors="replace").splitlines())):
            name = re.sub(r"^(?:\$\{?\w+\}?/|\./|/)+", "", name)
            if ".." not in name.split("/") and re.search(what, f"{here}: {name}"):
                yield here, name, h


def pinned(what):
    """{name: hash}. If two lists give a name to different files, each goes into a folder of its list, and if one list does so, into one more folder with the start of the hash"""
    found = collections.defaultdict(dict)
    for here, name, h in pins(what):
        found[name].setdefault(h, here)
    out = {}
    for name, hashes in found.items():
        lists = collections.Counter(hashes.values())
        for h, here in hashes.items():
            folder = "" if len(hashes) == 1 else here.rsplit(".", 1)[0] + "/" + (f"{h[:8]}/" if lists[here] > 1 else "")
            out[folder + name] = h
    return out


def own():
    """{hash: path} of the files of this repository. A pinned file may lie here, often under another name"""
    return {digest(p): p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts}


def register():
    return {r["sha256"]: r for p in sorted(ADDRESSES.glob("*.csv")) for r in csv.DictReader(p.read_text(encoding="utf-8").splitlines())}


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def opened(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (whales2human)"}), timeout=120)


@contextlib.contextmanager
def part(folder):
    """A new empty file for this run alone, gone at the end. What others have left in the folder or are writing there is not touched"""
    path = folder / f"{uuid.uuid4().hex}.part"
    path.open("xb").close()
    try:
        yield path
    finally:
        path.unlink()


def fetch(url, file, most=1e6):
    """The SHA-256 and length of what the address gives. It lies in `file`, a part of this run, until the caller has compared it"""
    page, _, pattern = url.partition(" ")
    if pattern:
        limit = min(most, PAGE)
        with opened(page) as r:
            text = r.read(int(limit * 1e6) + 1)
        if len(text) > limit * 1e6:
            raise OSError(f"the page with the link is over {limit:g} MB, not fetched")
        if not (link := re.search(pattern, text.decode("utf-8", "replace"))):
            raise OSError("the link is gone from the page")
        url = link[0].replace("dl=0", "dl=1")  # Dropbox: the file and not its page
    s, size = hashlib.sha256(), 0
    with opened(url) as r, file.open("wb") as f:
        if (all_of_it := int(r.headers.get("Content-Length") or 0)) > most * 1e6:
            raise OSError(f"{all_of_it / 1e6:.0f} MB, not fetched")
        while block := r.read(1 << 20):
            size += len(block)
            if size > most * 1e6:
                raise OSError(f"over {most:g} MB, not fetched")
            f.write(block)
            s.update(block)
    return s.hexdigest(), size


def publish(file, path):
    """Give a finished file its name. Whatever has come to lie there in the meantime stays, and FileExistsError tells of it"""
    try:
        path.hardlink_to(file)
    except FileExistsError:
        raise
    except OSError:  # a disk without links
        new = path.open("xb")
        try:
            with new, file.open("rb") as f:
                shutil.copyfileobj(f, new)
        except BaseException:
            path.unlink()
            raise


def put(path, h, r, copy, mine, most):
    """One file at its place: a link to the copy that is there, the file of the repository, or from its address"""
    if not (copy or mine or r):
        raise OSError("no address in tools/addresses and not in this repository")
    if not (copy or mine) and float(r["bytes"] or 0) > most * 1e6:
        raise OSError(f"{int(r['bytes']) / 1e6:.0f} MB, not fetched")
    path.parent.mkdir(parents=True, exist_ok=True)
    if copy:
        return publish(copy, path)
    with part(path.parent) as new:
        if mine:
            shutil.copyfile(mine, new)
        elif fetch(r["url"], new, most)[0] != h:
            raise OSError("another file now")
        publish(new, path)


def get(folder, what, most):
    known, names, there, bad = register(), pinned(what), {}, []
    if not names:
        sys.exit("no list and no name fits")
    mine = own() if names.values() - known.keys() else {}
    for name, h in names.items():
        if (folder / name).is_file() and digest(folder / name) == h:
            there[h] = folder / name
    for name, h in sorted(names.items(), key=lambda q: (q[1], q[0])):
        path, r = folder / name, known.get(h)
        try:
            try:
                if path.exists():
                    raise FileExistsError
                put(path, h, r, there.get(h), mine.get(h), most)
                print(name, flush=True)
            except FileExistsError:  # it was there before, or another run was faster
                if not path.is_file() or digest(path) != h:
                    raise OSError("another file lies there and stays") from None
            there[h] = path
        except (OSError, http.client.HTTPException) as e:
            bad.append(f"{e}   {name}   {r['url'] if r else ''}".rstrip())
    print(f"{len(names) - len(bad)} of {len(names)} files are in {folder}")
    if bad:
        sys.exit("\n".join(bad))


def show(what):
    known, names = register(), pinned(what)
    mine = own() if names.values() - known.keys() else {}
    for name, h in sorted(names.items()):
        if r := known.get(h):
            print(name, f"{int(r['bytes']) / 1e6:.1f} MB" if r["bytes"] else "size not known", r["url"], sep="   ")
        else:
            print(name, f"in this repository: {mine[h].relative_to(ROOT)}" if h in mine else "no address in tools/addresses", sep="   ")
    files = set(names.values())
    sizes = [int(known[h]["bytes"] or 0) for h in files & known.keys()]
    print(
        f"\n{len(files)} files: {len(sizes)} with an address, {sum(sizes) / 1e6:.0f} MB and {sizes.count(0)} of unknown size; "
        f"{len(files & mine.keys() - known.keys())} in this repository; {len(files - known.keys() - mine.keys())} without either"
    )


def add(h, url):
    if h in register():
        sys.exit("the register has this file")
    with part(ADDRESSES) as new:
        seen, size = fetch(url, new)
    if seen != h:
        sys.exit(f"the address gives another file: {seen}")
    with (ADDRESSES / "others.csv").open("a", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerow([h, size, "fetched", url])


if __name__ == "__main__":
    if sys.argv[1:2] == ["get"]:
        a = argparse.ArgumentParser()
        a.add_argument("folder", type=pathlib.Path)
        a.add_argument("what")
        a.add_argument("--most", type=float, default=200)
        a = a.parse_args(sys.argv[2:])
        get(a.folder, a.what, a.most)
    elif sys.argv[1:2] == ["show"] and len(sys.argv) == 3:
        show(sys.argv[2])
    elif sys.argv[1:2] == ["add"] and len(sys.argv) == 4:
        add(*sys.argv[2:])
    else:
        sys.exit(__doc__)
