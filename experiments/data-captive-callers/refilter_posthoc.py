"""Post hoc, 26 December 2026: refilter the Figshare hits with descriptions.

screen.py passed an empty description for every Figshare hit, so the plan's
"title or description" rule saw titles only there. This script applies the
same three word lists of screen.py to the full public record of each hit.

Usage: python3 -I refilter_posthoc.py DIR RECORDS [--fetch]
DIR/raw holds the 28 saved responses of 25 December 2026.
RECORDS holds one Figshare article record per hit (metadata, ID.json);
--fetch downloads the missing ones. No deposited file is downloaded.
"""
import hashlib, importlib.util, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("screen", os.path.join(HERE, "screen.py"))
screen = importlib.util.module_from_spec(spec)
spec.loader.exec_module(screen)

LISTS = (("care", screen.CARE), ("whale", screen.TOOTHED), ("sound", screen.SOUND))
EXTRA = "|marineland|oceanarium|human care"  # in screen.py, not in plan.md


def words(text, lists=LISTS):
    """First match of each list, or None if any list has no match."""
    text = screen.clean(text).lower()
    found = [re.search(rx, text) for _, rx in lists]
    return [m.group(0) for m in found] if all(found) else None


def main(d, rec, fetch):
    os.makedirs(rec, exist_ok=True)
    seen, studies = {}, {}
    for i in range(len(screen.QUERIES)):
        with open(os.path.join(d, "raw", f"figshare-{i}.json")) as f:
            for h in json.load(f):
                seen.setdefault(h["id"], (h, []))[1].append(i)
    print("Figshare hits in the saved responses:", len(seen))
    for k in sorted(seen):
        h, qs = seen[k]
        p = os.path.join(rec, f"{k}.json")
        if fetch and not os.path.exists(p):
            b = screen.get(f"https://api.figshare.com/v2/articles/{k}")
            with open(p + ".part", "wb") as f:
                f.write(b)
            os.replace(p + ".part", p)
            time.sleep(1)
        with open(p, "rb") as f:
            raw = f.read()
        r = json.loads(raw)
        study = r.get("resource_title") or r["title"]
        t = r["title"]
        a = words(h["title"])
        b = words(t + " " + (r.get("description") or ""))
        c = words(t + " " + (r.get("resource_title") or ""))
        print()
        print(f"{k}  {r['doi']}  queries {qs}  {r['license']['name']}")
        print("  item: ", screen.clean(t))
        print("  study:", screen.clean(study))
        print("  title only (as screen.py ran):", a)
        print("  title + description (the plan):", b)
        print("  title + resource_title:        ", c)
        print("  record sha256:", hashlib.sha256(raw).hexdigest())
        if b or c:
            for x in r["files"]:
                print(f"  file (not downloaded): {x['name']}  {x['size']} bytes  md5 {x['computed_md5']}")
            studies.setdefault(r.get("resource_doi") or r["doi"], []).append((k, bool(b), sum(x["size"] for x in r["files"])))
    print()
    print("Studies the plan's rule should have flagged on Figshare:", len(studies))
    for s, items in sorted(studies.items()):
        print(f"  {s}: {len(items)} item(s), {sum(x[1] for x in items)} by description, {sum(x[2] for x in items)} bytes")

    # Did the three extra care words of screen.py flag anything by themselves?
    assert screen.CARE.endswith(EXTRA)
    plan = (("care", screen.CARE[:-len(EXTRA)]),) + LISTS[1:]
    lost = total = 0
    fns = {"zenodo": screen.zenodo, "dryad": screen.dryad, "datacite": screen.datacite}
    for name, fn in fns.items():
        for i, q in enumerate(screen.QUERIES):
            with open(os.path.join(d, "raw", f"{name}-{i}.json"), "rb") as f:
                body = f.read()
            screen.get = lambda url, data=None: body
            for doi, t, desc in fn(q)[2]:
                if words(t + " " + desc):
                    total += 1
                    lost += words(t + " " + desc, plan) is None
    print()
    print("Flagged hits on Zenodo, Dryad and DataCite, all queries:", total)
    print("  of these, flagged only by marineland, oceanarium or human care:", lost)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "--fetch" in sys.argv[3:])
