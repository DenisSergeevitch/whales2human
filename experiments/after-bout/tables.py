"""Read the fixed T-2038 summaries, either in a checkout or from pinned Git blobs."""
from csv import DictReader
from hashlib import sha256
from io import StringIO
from pathlib import Path
from subprocess import check_output

REV = "5de692c7a38cd3bc88d0163753409a0d8117b2a2"
KEYS = ("recordings", "bouts", "listeners")
DIGESTS = {
    2022: (
        "22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0",
        "878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4",
        "01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4",
    ),
    2023: (
        "fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d",
        "173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b",
        "43efac6587e6ae61284d1f19120b24bb905b542831c3fabddf20fc2ed9d9a919",
    ),
    2024: (
        "62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9",
        "65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31",
        "9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40",
    ),
}


def source(year, key, repo=None):
    name = f"{year}-{key}.csv"
    if repo is None:
        data = (Path(__file__).resolve().parents[1] / "slow-listeners" / name).read_bytes()
    else:
        data = check_output(["git", "-C", repo, "--no-lazy-fetch", "show",
                             f"{REV}:experiments/slow-listeners/{name}"])
    ref = DIGESTS[year][KEYS.index(key)]
    if sha256(data).hexdigest() != ref:
        data = data.replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != ref:
        raise ValueError(f"Wrong version of {name}")
    return data.decode("utf-8-sig")


def tables(year, repo=None):
    return [list(DictReader(StringIO(source(year, key, repo)))) for key in KEYS]
