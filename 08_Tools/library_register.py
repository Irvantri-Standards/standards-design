"""Read and update the versioned register across its three Markdown files."""

import re
from pathlib import Path

RECORDS = Path("05_Records/Records-Index.md")
HISTORY = Path("07_Documentation/Library-Revision-History.md")
RECORD_LINK = f"[Governance record table]({RECORDS})"
HISTORY_LINK = f"[Earlier revisions]({HISTORY})"
RECENT = 5
RECORD_ROW = re.compile(r"^\| `(REC-[^ `]+)` \|.*\n", re.MULTILINE)
VERSION_ROW = re.compile(r"^\| `(v\d+\.\d+\.\d+)` \|.*\n", re.MULTILINE)
RECORD_HEADER = (
    "| Code | Record | File | Date | Related Standard | Status | Expiry Date | Summary |\n"
    "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
)
VERSION_HEADER = (
    "| Version | Date | Type | Summary of Changes | Approver |\n"
    "| :--- | :--- | :--- | :--- | :--- |\n"
)


def rows(pattern: re.Pattern, text: str) -> list[str]:
    matches = list(pattern.finditer(text))
    keys = [match[1] for match in matches]
    if len(keys) != len(set(keys)):
        raise ValueError(f"Duplicate library register row for {pattern.pattern}")
    return [match[0] for match in matches]


def read_index(path: Path, read=None) -> str:
    """Return the complete register in the layout used by existing parsers."""
    if read is None:
        def read(source: Path) -> str:
            return source.read_text(encoding="utf-8")
    text = read(path)
    records_path = path.parent / RECORDS
    history_path = path.parent / HISTORY
    split = RECORD_LINK in text or HISTORY_LINK in text
    if not split and not (records_path.exists() or history_path.exists()):
        return text
    records = read(records_path)
    history = read(history_path)
    if RECORD_LINK not in text or HISTORY_LINK not in text:
        raise ValueError("Missing continuation link in Library-Index.md")
    if RECORD_HEADER not in records or VERSION_HEADER not in history:
        raise ValueError("Malformed library register continuation table")
    if rows(RECORD_ROW, text):
        raise ValueError("Record rows must appear only in the governance record continuation")
    recent = rows(VERSION_ROW, text)
    if len(recent) != RECENT:
        raise ValueError(f"Library-Index.md must contain {RECENT} recent revisions")
    complete = text.replace(RECORD_LINK + "\n", RECORD_HEADER + "".join(rows(RECORD_ROW, records)))
    complete = complete.replace(HISTORY_LINK + "\n\n", "")
    complete = complete.rstrip("\n") + "\n" + "".join(rows(VERSION_ROW, history))
    rows(VERSION_ROW, complete)
    return complete


def split_index(path: Path, text: str) -> dict[Path, str]:
    """Convert a complete register to its on-disk continuations."""
    records = rows(RECORD_ROW, text)
    revisions = rows(VERSION_ROW, text)
    if RECORD_HEADER not in text or len(revisions) < RECENT:
        raise ValueError("Incomplete library register")
    main = RECORD_ROW.sub("", text).replace(RECORD_HEADER.rstrip(), RECORD_LINK)
    tail = "".join(revisions[RECENT:])
    if tail and not main.endswith(tail):
        raise ValueError("Noncontiguous index history rows")
    if tail:
        main = main.removesuffix(tail)
    main = main.replace(VERSION_HEADER, HISTORY_LINK + "\n\n" + VERSION_HEADER)
    return {
        path: main,
        path.parent / RECORDS: (
            "# Governance Records Register\n\n"
            "[Library Index](../Library-Index.md#7-governance-records-register)\n\n"
            "File paths are relative to the repository root.\n\n"
            + RECORD_HEADER + "".join(records)
        ),
        path.parent / HISTORY: (
            "# Library Revision History\n\n"
            "[Recent revisions](../Library-Index.md#10-revision-history)\n\n"
            "## 1. Revision History\n\n"
            + VERSION_HEADER + tail
        ),
    }


def index_updates(path: Path, complete: str, readme: Path, render) -> dict[Path, str]:
    updates = split_index(path, complete) if (path.parent / RECORDS).exists() else {path: complete}
    if readme.exists():
        updates[readme] = render(readme.read_text(encoding="utf-8"), complete)
    return updates


def write_updates(updates: dict[Path, str]) -> None:
    """Restore successfully changed files if a later file write raises."""
    before = {path: path.read_bytes() if path.exists() else None for path in updates}
    written = []
    try:
        for path, content in updates.items():
            if before[path] != content.encode("utf-8"):
                written.append(path)
                path.write_text(content, encoding="utf-8", newline="\n")
    except OSError:
        for path in reversed(written):
            original = before[path]
            if original is None:
                path.unlink(missing_ok=True)
            else:
                path.write_bytes(original)
        raise
