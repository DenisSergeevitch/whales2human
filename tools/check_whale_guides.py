"""Check routing, frontmatter, and relative references of repository skills offline."""

from __future__ import annotations

import re
import sys
import urllib.parse
from pathlib import Path

WHALE_GUIDES = ("whale-data-audit", "whale-acoustic-validation")

FENCE_RE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"(`+)([^`]*?)\1")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+[\"'][^\"']*[\"'])?\)")
MD_REF_DEF_RE = re.compile(r"^\s{0,3}\[([^\]]+)\]:\s*(?:<([^>\s]+)>|([^\s]+))")
URL_SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
PLACEHOLDER_CHARS = frozenset("<>{}*")


def _strip_quotes(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1].strip()
    return value


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Parse leading YAML frontmatter and return (fields, body)."""
    normalized = text.replace("\r\n", "\n")
    lines = normalized.split("\n")
    if not lines or lines[0].strip() != "---":
        raise ValueError("Missing opening YAML frontmatter delimiter '---'")

    end_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        raise ValueError("Missing closing YAML frontmatter delimiter '---'")

    fields: dict[str, str] = {}
    for line in lines[1:end_idx]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line[0].isspace():
            continue
        if ":" not in line:
            raise ValueError(f"Malformed frontmatter line: {line!r}")
        key, raw_val = line.split(":", 1)
        key = key.strip()
        if key:
            fields[key] = _strip_quotes(raw_val)

    body = "\n".join(lines[end_idx + 1 :])
    return fields, body


def extract_relative_links(text: str, start_lineno: int = 1) -> list[tuple[int, str]]:
    """Extract (1-based line number, raw target) for Markdown links outside code."""
    results: list[tuple[int, str]] = []
    in_fence_char: str | None = None
    in_fence_len = 0

    for lineno, line in enumerate(text.replace("\r\n", "\n").split("\n"), start_lineno):
        fm = FENCE_RE.match(line)
        if fm:
            marker = fm.group(1)
            if in_fence_char is None:
                in_fence_char = marker[0]
                in_fence_len = len(marker)
            elif (
                marker[0] == in_fence_char
                and len(marker) >= in_fence_len
                and line.strip() == marker
            ):
                in_fence_char = None
                in_fence_len = 0
            continue
        if in_fence_char is not None:
            continue

        dm = MD_REF_DEF_RE.match(line)
        if dm:
            raw_target = (dm.group(2) or dm.group(3) or "").strip()
            if _is_checkable_relative_target(raw_target):
                results.append((lineno, raw_target))
            continue

        cleaned = INLINE_CODE_RE.sub("", line)
        for m in MD_LINK_RE.finditer(cleaned):
            raw_target = m.group(1).strip()
            if _is_checkable_relative_target(raw_target):
                results.append((lineno, raw_target))

    return results


def _is_checkable_relative_target(raw_target: str) -> bool:
    if not raw_target or raw_target.startswith("#"):
        return False
    if URL_SCHEME_RE.match(raw_target):
        return False
    target = raw_target.split("#", 1)[0].split("?", 1)[0]
    if not target or any(ch in PLACEHOLDER_CHARS for ch in target):
        return False
    return True


def validate_skill_links(
    skill_md: Path, root: Path, text: str, start_lineno: int = 1
) -> list[str]:
    """Return error messages for any broken or escaping relative links."""
    errors: list[str] = []
    root_resolved = root.resolve()
    for lineno, raw_target in extract_relative_links(text, start_lineno=start_lineno):
        target_str = urllib.parse.unquote(
            raw_target.split("#", 1)[0].split("?", 1)[0]
        )
        if target_str.startswith("/"):
            target = (root_resolved / target_str.lstrip("/")).resolve()
        else:
            target = (skill_md.parent / target_str).resolve()
        if not target.is_relative_to(root_resolved) or not target.exists():
            errors.append(
                f"{skill_md.relative_to(root_resolved)}:{lineno}: broken relative link {raw_target!r}"
            )
    return errors


def check_skills(root: Path) -> tuple[list[str], list[str]]:
    """Validate autoresearch routing for whale guides and all .agents/skills/ entries.

    Returns (validated_skill_names, errors).
    """
    root_resolved = root.resolve()
    skills_dir = root_resolved / ".agents" / "skills"
    if not skills_dir.is_dir():
        return [], [f"Missing skills directory: {skills_dir}"]

    skill_dirs = sorted(
        p for p in skills_dir.iterdir() if p.is_dir() and not p.name.startswith(".")
    )
    if not skill_dirs:
        return [], [f"No skill directories found under {skills_dir}"]

    errors: list[str] = []

    # Preserve existing routing & frontmatter-prefix checks for the two whale guides.
    entry_path = skills_dir / "autoresearch" / "SKILL.md"
    if not entry_path.is_file():
        errors.append("Missing autoresearch/SKILL.md for whale guide routing check")
        entry_text = ""
    else:
        entry_text = entry_path.read_text(encoding="utf-8")

    for name in WHALE_GUIDES:
        guide_path = skills_dir / name / "SKILL.md"
        if not guide_path.is_file():
            errors.append(f"Check discovery for {name}: missing SKILL.md")
            continue
        guide_text = guide_path.read_text(encoding="utf-8")
        if (
            not guide_text.startswith(f"---\nname: {name}\ndescription: ")
            or f"../{name}/SKILL.md" not in entry_text
        ):
            errors.append(f"Check discovery for {name}")

    validated: list[str] = []
    for skill_dir in skill_dirs:
        name = skill_dir.name
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"{name}: missing SKILL.md")
            continue
        text = skill_md.read_text(encoding="utf-8")
        try:
            fields, body = parse_frontmatter(text)
        except ValueError as exc:
            errors.append(f"{name}: {exc}")
            continue

        fm_name = fields.get("name", "").strip()
        fm_desc = fields.get("description", "").strip()
        if not fm_name:
            errors.append(f"{name}: missing frontmatter 'name:'")
        elif fm_name != name:
            errors.append(
                f"{name}: frontmatter name {fm_name!r} does not match directory {name!r}"
            )
        if not fm_desc:
            errors.append(f"{name}: missing frontmatter 'description:'")
        if not body.strip():
            errors.append(f"{name}: empty SKILL.md body")

        body_start_line = (
            len(text.replace("\r\n", "\n").split("\n"))
            - len(body.split("\n"))
            + 1
        )
        link_errors = validate_skill_links(
            skill_md, root_resolved, body, start_lineno=body_start_line
        )
        errors.extend(link_errors)
        if not any(err.startswith(f"{name}:") for err in errors) and not link_errors:
            validated.append(name)

    return validated, errors


def disposition(
    train, test, margin_ms, error_ms, *, direct=True, covered=True, underway=False
):
    """Apply the guide examples to known encounter keys and bounded times."""
    if not train or not test or train & test:
        return "unresolved split"
    if not covered:
        return "unknown follow-up"
    if underway:
        return "already moving"
    if not direct:
        return "unverified path"
    if margin_ms + error_ms < 0:
        return "too early"
    if margin_ms - error_ms <= 0:
        return "uncertain order"
    return "timing possible"


# Here both annotation views of sw119b have the same encounter key.
GUIDE_EXAMPLES = (
    ({"119"}, 100, 5, {}, "unresolved split"),
    (set(), 100, 5, {}, "unresolved split"),
    ({"other"}, 100, 5, {"covered": False}, "unknown follow-up"),
    ({"other"}, 100, 5, {"underway": True}, "already moving"),
    ({"other"}, -115.5, 0, {"direct": False}, "unverified path"),
    ({"other"}, -115.5, 0, {}, "too early"),
    ({"other"}, -115.5, 120, {}, "uncertain order"),
    ({"other"}, 5, 5, {}, "uncertain order"),
    ({"other"}, 100, 5, {}, "timing possible"),
)


def check_guide_examples() -> list[str]:
    """Verify the nine worked split, coverage, and clock examples."""
    errors: list[str] = []
    for test, margin, error, flags, expected in GUIDE_EXAMPLES:
        if disposition({"119"}, test, margin, error, **flags) != expected:
            errors.append(f"Check guide example: {expected}")
    return errors


def main(root: Path | None = None) -> int:
    repo_root = (root or Path(__file__).resolve().parents[1]).resolve()
    validated, errors = check_skills(repo_root)
    errors.extend(check_guide_examples())

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    for name in validated:
        print(name, "OK")
    print(f"All {len(validated)} skills OK")
    print("Nine split, coverage and clock examples OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
