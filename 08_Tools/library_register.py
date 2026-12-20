"""Read and update the versioned register across its three Markdown files."""

import re
from collections.abc import Callable
from pathlib import Path

RECORDS = Path("05_Records/Records-Index.md")
HISTORY = Path("07_Documentation/Library-Revision-History.md")
RECORD_LINK = f"[Governance record table]({RECORDS.as_posix()})"
HISTORY_LINK = f"[Earlier revisions]({HISTORY.as_posix()})"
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


def table_rows(
    text: str, header: str, pattern: re.Pattern, columns: int, source: Path
) -> list[str]:
    _, separator, body = text.partition(header)
    if not separator:
        raise ValueError(f"Missing register table in {source}")
    lines = [line + "\n" for line in body.rstrip("\n").split("\n")] if body.strip() else []
    for line in lines:
        cells = line.rstrip().strip("|").split("|")
        if not pattern.fullmatch(line) or not line.rstrip().endswith("|") or len(cells) != columns:
            raise ValueError(f"Malformed register row in {source}: {line.strip()}")
    return rows(pattern, "".join(lines))


def read_index(path: Path, read: Callable[[Path], str] | None = None) -> str:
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
    record_marker = f"\n{RECORD_LINK}\n"
    history_marker = f"\n{HISTORY_LINK}\n\n"
    if text.count(record_marker) != 1 or text.count(history_marker) != 1:
        raise ValueError("Missing or repeated continuation link in Library-Index.md")
    record_rows = table_rows(records, RECORD_HEADER, RECORD_ROW, 8, records_path)
    older_rows = table_rows(history, VERSION_HEADER, VERSION_ROW, 5, history_path)
    if rows(RECORD_ROW, text):
        raise ValueError("Record rows must appear only in the governance record continuation")
    recent = table_rows(text, VERSION_HEADER, VERSION_ROW, 5, path)
    if len(recent) != RECENT:
        raise ValueError(f"Library-Index.md must contain {RECENT} recent revisions")
    complete = text.replace(record_marker, "\n" + RECORD_HEADER + "".join(record_rows))
    complete = complete.replace(history_marker, "\n")
    complete = complete.rstrip("\n") + "\n" + "".join(older_rows)
    rows(VERSION_ROW, complete)
    return complete


def split_index(path: Path, text: str) -> dict[Path, str]:
    """Convert a complete register to its on-disk continuations."""
    record_table = text.partition(RECORD_HEADER)[2].partition("\n---\n")[0]
    records = table_rows(RECORD_HEADER + record_table, RECORD_HEADER, RECORD_ROW, 8, path)
    revisions = table_rows(text, VERSION_HEADER, VERSION_ROW, 5, path)
    if not records or len(revisions) < RECENT:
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
    except OSError as error:
        for path in reversed(written):
            original = before[path]
            try:
                if original is None:
                    path.unlink(missing_ok=True)
                elif not path.exists() or path.read_bytes() != original:
                    path.write_bytes(original)
            except OSError as rollback_error:
                error.add_note(f"Could not restore {path}: {rollback_error}")
        raise
