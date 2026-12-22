"""Reproduce the T-686 extension. Local source joins are written only outside Git."""

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "context"))
import build_context as core

import collect
from collect import PARENT, base, require


def external(path):
    path = path.resolve()
    require(not path.is_relative_to(PARENT.parents[1]), "Choose a cache outside the checkout")
    return path


def local_joins(root, local):
    out = root / "local"
    out.mkdir(exist_ok=True, parents=True)
    for name, rows in local.items():
        (out / name).write_bytes(core.csv_bytes(rows))
        print("Local only", out / name, len(rows))


def build(root, domains, fetch, check, export):
    for domain in domains:
        collect.prepare(root, domain, fetch)
        target = HERE / domain
        print("Building", domain, flush=True)
        if domain == "pacific":
            import pacific

            for name in ("daily.csv", "optics.csv"):
                expected = next(
                    line.split()[0]
                    for line in (PARENT / "context" / "outputs.sha256").read_text().splitlines()
                    if line.split()[1] == name
                )
                require(
                    expected == base.digest((PARENT / "context" / name).read_bytes()),
                    "Unexpected parent input",
                )
            tables = pacific.build(root)
        else:
            import dominica
            import tags

            names = tags.prepare_tags(root, fetch)
            tables, joins = dominica.build(root, names)
            if export:
                local_joins(root, joins)
        outputs = {path: core.csv_bytes(rows) for path, rows in sorted(tables.items())}
        outputs["outputs.sha256"] = "".join(
            f"{base.digest(content)}  {name}\n" for name, content in outputs.items()
        ).encode()
        if not check:
            target.mkdir(exist_ok=True)
        for path, content in outputs.items():
            if check:
                require((target / path).read_bytes() == content, f"Output mismatch: {path}")
            else:
                (target / path).write_bytes(content)
            print(path, content.count(b"\n") - int(path.endswith(".csv")), base.digest(content))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="external directory for this extension")
    parser.add_argument(
        "--domain",
        choices=("pacific", "dominica", "all", "noise"),
        default="all",
        help="noise builds only private joins without tag files",
    )
    parser.add_argument("--fetch", action="store_true", help="retrieve missing inputs over HTTPS")
    parser.add_argument(
        "--export", action="store_true", help="also export local per-event noise and motion joins"
    )
    parser.add_argument(
        "--check", action="store_true", help="compare release outputs without rewriting"
    )
    args = parser.parse_args()
    root = external(args.cache)
    if args.domain == "noise":
        if args.check:
            parser.error("--check applies to published tables. Omit it for local noise exports")
        import dominica

        collect.prepare(root, "dominica", args.fetch)
        local_joins(root, dominica.noise_only(root))
    else:
        build(
            root,
            ["pacific", "dominica"] if args.domain == "all" else [args.domain],
            args.fetch,
            args.check,
            args.export,
        )
