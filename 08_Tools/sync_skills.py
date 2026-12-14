#!/usr/bin/env python3
"""Mirror repo-local skills from `.agents/skills/` into `.claude/skills/`.

Usage:
    python3 08_Tools/sync_skills.py          # copy .agents/skills -> .claude/skills
    python3 08_Tools/sync_skills.py --check  # exit 1 if the mirror differs
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE = ROOT / ".agents" / "skills"
DEFAULT_TARGET = ROOT / ".claude" / "skills"


def list_files(directory: Path) -> list[str]:
    """Return sorted POSIX relative file paths under ``directory``."""
    if not directory.is_dir():
        return []
    return sorted(
        p.relative_to(directory).as_posix()
        for p in directory.rglob("*")
        if p.is_file()
    )


def diff_skill_trees(
    source_dir: Path = DEFAULT_SOURCE,
    target_dir: Path = DEFAULT_TARGET,
) -> list[str]:
    """Return human-readable drift problems between source and target trees."""
    problems: list[str] = []
    if target_dir.is_symlink():
        problems.append(".claude/skills is a symlink; expected a directory copy (G01 §5.8.7)")
        return problems
    if target_dir.exists() and not target_dir.is_dir():
        problems.append(".claude/skills is a file, not a directory (old symlink checkout?)")
        return problems

    source_files = list_files(source_dir)
    target_files = set(list_files(target_dir))

    for rel in source_files:
        if rel not in target_files:
            problems.append(f".claude/skills/{rel} is missing")
            continue
        target_files.remove(rel)
        src_bytes = (source_dir / rel).read_bytes().replace(b"\r\n", b"\n")
        dst_bytes = (target_dir / rel).read_bytes().replace(b"\r\n", b"\n")
        if src_bytes != dst_bytes:
            problems.append(f".claude/skills/{rel} differs from .agents/skills/{rel}")

    for extra in sorted(target_files):
        problems.append(f".claude/skills/{extra} has no source in .agents/skills/")
    return problems


def sync_skills(
    source_dir: Path = DEFAULT_SOURCE,
    target_dir: Path = DEFAULT_TARGET,
) -> int:
    """Replace ``target_dir`` with an exact copy of ``source_dir`` and return file count."""
    if target_dir.is_symlink() or target_dir.is_file():
        target_dir.unlink()
    elif target_dir.exists():
        shutil.rmtree(target_dir)

    target_dir.mkdir(parents=True, exist_ok=True)
    files = list_files(source_dir)
    for rel in files:
        dest = target_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source_dir / rel, dest)
    return len(files)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if .claude/skills drifts from .agents/skills")
    args = parser.parse_args(argv)

    if args.check:
        problems = diff_skill_trees()
        if problems:
            for item in problems:
                print(f"  - {item}", file=sys.stderr)
            print("\nRun: python3 08_Tools/sync_skills.py", file=sys.stderr)
            return 1
        print(".claude/skills matches .agents/skills")
        return 0

    count = sync_skills()
    print(f"Copied {count} file(s) from .agents/skills to .claude/skills")
    return 0


if __name__ == "__main__":
    sys.exit(main())
