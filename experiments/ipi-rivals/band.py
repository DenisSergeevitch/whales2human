"""Common-roster band sensitivity for IPI retrieval. Only aggregate output."""
from collections import defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys

TABLE = "499a4f8bd112d4b455c8210cc2aeefd728d3b20781237015ccf4fabe52cc596b"
REPLAY = {
    "fa98ccb2a88287be35763d31958f176763f0e07c365ba57d281b47aad91e530c",
    "d5fd9a66c094dd5868e19ea757fea33522dda18b1e44e8711e2735eb22ab7d21",
}
LIMIT = Decimal("0.15")
BANDS = ("_ipi_ms", "_alt_ms")


def decisions(q, choices, early, late):
    picks = []
    for band in BANDS:
        hits = [c["track_idx"] for c in choices
                if abs(q[early + band] - c[late + band]) <= LIMIT]
        picks.append(hits[0] if len(hits) == 1 else None)
    return picks + [picks[0] if picks[0] == picks[1] else None]


def trials(path):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    assert sha256(data).hexdigest() == TABLE
    blocks = defaultdict(dict)
    seen = set()
    for r in csv.DictReader(data.decode().splitlines(), delimiter="\t"):
        for key in ["med_ici_s"] + [v+b for v in ("d1","e2","e1","d2") for b in BANDS]:
            r[key] = Decimal(r[key])
            assert r[key].is_finite()
        block = blocks[r["file_name"], r["block_idx"]]
        idx = int(r["track_idx"])
        assert idx not in block
        block[idx] = r
        seen.add(r["file_sha256"])
    assert REPLAY <= seen
    for block in blocks.values():
        for q in block.values():
            others = [c for c in block.values() if c is not q
                      and abs(q["med_ici_s"] - c["med_ici_s"]) <= LIMIT]
            if not others:
                continue
            for early, late in (("d1","e2"), ("e1","d2")):
                full = decisions(q, [q]+others, early, late)
                hidden = decisions(q, others, early, late)
                yield q, full, hidden


def main(path):
    groups = defaultdict(list)
    for q, full, hidden in trials(path):
        for panel in ("all", "omit3556"):
            if panel == "omit3556" and q["file_sha256"] in REPLAY:
                continue
            for ocean in (q["ocean"], "pooled"):
                groups[panel, ocean].append((q, full, hidden))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("panel ocean weeks method queries correct wrong precision coverage substitutes substitute_rate".split())
    for (panel, ocean), rows in sorted(groups.items()):
        weeks = len({(q["ocean"], q["iso_week"]) for q, _, _ in rows})
        n = len(rows)
        for i, method in enumerate(("primary", "alternate", "agree")):
            good = sum(f[i] == q["track_idx"] for q, f, _ in rows)
            issued = sum(f[i] is not None for _, f, _ in rows)
            sub = sum(h[i] is not None for _, _, h in rows)
            writer.writerow([panel, ocean, weeks, method, n, good, issued-good,
                             f"{good/issued:.6f}" if issued else "", f"{issued/n:.6f}",
                             sub, f"{sub/n:.6f}"])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
