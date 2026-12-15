"""Read-only exact-source publication plan export for #167.

No apply operation. A plan digest binds observations, not authorization or an atomic
Drive transaction. The complete plan belongs in an authorized private location.
"""
from __future__ import annotations

import contextlib
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

import publish_drive as pd

REPOSITORY = "Irvantri-Standards/standards-design"
MAIN = "refs/heads/main"
REMOTE = "https://github.com/Irvantri-Standards/standards-design.git"
SCHEMA = "1.0.0"
MAX_ARCHIVE_DEPTH = 4
MAX_ARCHIVE_ENTRIES = 5000
MIRROR_LABEL = "standards-design-mirror"
DEFAULT_MAX_WORKERS = 8
_SIZE_RE = re.compile(r"0|[1-9][0-9]*")
_HEX32_RE = re.compile(r"[0-9a-f]{32}")
_HEX64_RE = re.compile(r"[0-9a-f]{64}")


class PortablePlanError(RuntimeError):
    """Unsafe or unverifiable input; no publication is possible."""


def dated_mirror_label(archive_date: str) -> str:
    try:
        if date.fromisoformat(archive_date).isoformat() == archive_date:
            return f"{MIRROR_LABEL}:{archive_date}"
    except ValueError:
        pass
    raise PortablePlanError("an explicit YYYY-MM-DD archive date is required")


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("utf-8")


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def fingerprint(data: bytes) -> dict[str, Any]:
    return {"size": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def safe_name(name: Any) -> str:
    if not isinstance(name, str) or not name or name in {".", ".."} or any(
        c in name for c in ("/", "\\", "\x00")
    ) or any(ord(c) < 32 or ord(c) == 127 for c in name):
        raise PortablePlanError("unsafe path component")
    return name


def git(root: Path, *args: str) -> bytes:
    try:
        return subprocess.run(
            ["git", "-C", str(root), *args], check=True, capture_output=True,
            timeout=90, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
        ).stdout
    except (OSError, subprocess.SubprocessError):
        raise PortablePlanError("Git source verification failed") from None


def check_main(root: Path) -> str:
    head = git(root, "rev-parse", "HEAD").decode("ascii").strip()
    remote = git(root, "ls-remote", "--exit-code", REMOTE, MAIN).decode("ascii").split()
    if len(remote) != 2 or remote != [head, MAIN] or len(head) != 40 or any(
        c not in "0123456789abcdef" for c in head
    ):
        raise PortablePlanError("HEAD does not match current canonical main")
    if git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all"):
        raise PortablePlanError("working tree is not clean")
    return head


def _read_blobs(root: Path, oids: list[str]) -> dict[str, bytes]:
    unique_oids = list(dict.fromkeys(oids))
    if not unique_oids:
        return {}
    payload = ("\n".join(unique_oids) + "\n").encode("ascii")
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), "cat-file", "--batch"],
            input=payload, check=True, capture_output=True,
            timeout=90, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
        )
    except (OSError, subprocess.SubprocessError):
        raise PortablePlanError("Git source verification failed") from None
    buf = proc.stdout
    pos = 0
    blobs: dict[str, bytes] = {}
    for expected_oid in unique_oids:
        nl = buf.find(b"\n", pos)
        if nl == -1:
            raise PortablePlanError("Git source verification failed")
        try:
            header = buf[pos:nl].decode("ascii").split()
            size = int(header[2]) if len(header) == 3 else -1
        except (UnicodeDecodeError, ValueError):
            raise PortablePlanError("Git source verification failed") from None
        pos = nl + 1
        if len(header) != 3 or header[0] != expected_oid or header[1] != "blob" or size < 0:
            raise PortablePlanError("Git source verification failed")
        if pos + size + 1 > len(buf) or buf[pos + size:pos + size + 1] != b"\n":
            raise PortablePlanError("Git source verification failed")
        blobs[expected_oid] = buf[pos:pos + size]
        pos += size + 1
    if pos != len(buf):
        raise PortablePlanError("Git source verification failed")
    return blobs


def source_snapshot(root: Path, dest: Path) -> dict[str, Any]:
    head = check_main(root)
    tracked: dict[str, str] = {}
    for entry in git(root, "ls-tree", "-r", "-z", head, "--", *pd.ACTIVE_TOP).split(b"\0"):
        if not entry:
            continue
        meta, raw_path = entry.split(b"\t", 1)
        mode, kind, oid = meta.decode("ascii").split()
        rel = raw_path.decode("utf-8")
        for part in rel.split("/"):
            safe_name(part)
        if mode not in {"100644", "100755"} or kind != "blob" or rel in tracked:
            raise PortablePlanError("unsupported tracked active entry")
        tracked[rel] = oid
    dirs, files = pd.local_tree(root)
    expected_dirs = {"/".join(p.split("/")[:i]) for p in tracked for i in range(1, len(p.split("/")))}
    if set(files) != set(tracked) or set(dirs) != expected_dirs:
        raise PortablePlanError("active checkout differs from tracked tree")
    if "Library-Index.md" not in tracked or not set(pd.ACTIVE_TOP[1:]).issubset(expected_dirs):
        raise PortablePlanError("required active library roots are missing")
    for rel in [*dirs, *files]:
        if (root / rel).is_symlink():
            raise PortablePlanError("symlink in active checkout")
    ordered = sorted(tracked.items())
    blobs = _read_blobs(root, [oid for _, oid in ordered])
    entries = []
    for rel, oid in ordered:
        data = blobs[oid]
        if data.startswith(b"version https://git-lfs.github.com/spec/v1\n") or files[rel].read_bytes() != data:
            raise PortablePlanError("checkout bytes differ from Git blob or unresolved LFS pointer")
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        entries.append({
            "path": rel,
            "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "md5": hashlib.md5(data).hexdigest(),
        })
    if check_main(root) != head:
        raise PortablePlanError("source changed during capture")
    return {"repository": REPOSITORY, "ref": MAIN, "commit": head, "files": entries}


Rows = list[dict[str, Any]]
Collisions = dict[str, list[str]]


def _parse_size(raw: Any) -> int | None:
    if isinstance(raw, bool):
        return None
    if isinstance(raw, int):
        return raw if raw >= 0 else None
    if isinstance(raw, str) and _SIZE_RE.fullmatch(raw):
        return int(raw)
    return None


class FrozenDrive(pd.DriveBackend):
    """Cache one observed tree and raw bytes; the canonical planner reads only this cache."""

    def __init__(
        self,
        backend: pd.DriveBackend,
        root_id: str,
        scratch: Path,
        *,
        expected_files: dict[str, dict[str, Any]] | None = None,
        max_workers: int = DEFAULT_MAX_WORKERS,
    ) -> None:
        if max_workers < 1:
            raise ValueError("max_workers must be at least 1")
        self.backend = backend
        self.scratch = scratch
        self._expected_files = expected_files
        self._max_workers = max_workers
        self._items_by_id: dict[str, dict[str, Any]] = {}
        self._dl_seq = 0
        self.pages: dict[str, list[dict]] = {}
        self.bytes_by_id: dict[str, Path] = {}
        self.files: dict[str, dict[str, Any]] = {}
        self.dirs: dict[str, str] = {"": root_id}
        self.archive: list[dict] = []
        self.where: dict[str, str] = {}
        self.seen = {root_id}
        self._walk(root_id, "")

    @staticmethod
    def _where(prefix: str) -> str:
        if prefix == "99_Archive" or prefix.startswith("99_Archive/"):
            return "archive"
        return "root" if not prefix else "active"

    def _items(self, folder: str, where: str) -> list[dict]:
        """List one folder. Duplicate names are refused except in the append-only archive, where they are inventoried."""
        rows = self.backend.list(folder)
        if not isinstance(rows, list):
            raise PortablePlanError("invalid folder listing")
        names: set[str] = set()
        items = []
        for item in rows:
            if not isinstance(item, dict):
                raise PortablePlanError("invalid folder listing")
            name = safe_name(item.get("name"))
            fid, mime = item.get("id"), item.get("mimeType")
            if not isinstance(fid, str) or not fid or not isinstance(mime, str) or not mime:
                if where == "archive":
                    raise PortablePlanError("missing file identity in archive")
                if where == "root":
                    raise PortablePlanError("missing file identity in root")
                raise PortablePlanError("missing file identity in active folder")
            if where != "archive" and name in names:
                if where == "root":
                    raise PortablePlanError("duplicate name in root")
                raise PortablePlanError("duplicate name in active folder")
            names.add(name)
            row = dict(item)
            if where == "root" and name == pd.JOURNAL_DIR:
                row.pop("modifiedTime", None)  # journal writes change it during a run; the folder is never read or planned
            items.append(row)
        # Deterministic order by name and then by Drive identity, so equal observations hash equally.
        return sorted(items, key=lambda row: (row["name"], row["id"]))

    def _list_folders(self, folders: list[tuple[str, str]]) -> list[list[dict]]:
        if self._max_workers == 1 or len(folders) <= 1:
            return [self._items(folder, where) for folder, where in folders]
        with ThreadPoolExecutor(max_workers=min(self._max_workers, len(folders))) as pool:
            futures = [pool.submit(self._items, folder, where) for folder, where in folders]
            return [fut.result() for fut in futures]

    def _matches_expected(self, rel: str, item: dict[str, Any]) -> dict[str, Any] | None:
        if self._expected_files is None:
            return None
        expected = self._expected_files.get(rel)
        if expected is None:
            return None
        size = _parse_size(item.get("size"))
        sha256 = item.get("sha256Checksum")
        md5 = item.get("md5Checksum")
        if (
            size is None
            or not isinstance(sha256, str)
            or not _HEX64_RE.fullmatch(sha256)
            or not isinstance(md5, str)
            or not _HEX32_RE.fullmatch(md5)
        ):
            return None
        if size == expected.get("size") and sha256 == expected.get("sha256") and md5 == expected.get("md5"):
            return {"size": size, "sha256": sha256}
        return None

    def _download_and_verify(self, item: dict[str, Any]) -> tuple[Path, dict[str, Any]]:
        fid = item["id"]
        p = self.scratch / str(self._dl_seq)
        self._dl_seq += 1
        self.backend.download(fid, p)
        data = p.read_bytes()
        info = fingerprint(data)
        if str(item.get("size")) != str(info["size"]):
            raise PortablePlanError("missing or inconsistent Drive byte size")
        if item.get("md5Checksum") and item["md5Checksum"] != hashlib.md5(data).hexdigest():
            raise PortablePlanError("Drive MD5 mismatch")
        if item.get("sha256Checksum") and item["sha256Checksum"] != info["sha256"]:
            raise PortablePlanError("Drive SHA-256 mismatch")
        self.bytes_by_id[fid] = p
        return p, info

    def _process_item(self, folder: str, prefix: str, where: str, item: dict[str, Any], next_frontier: list[tuple[str, str]]) -> None:
        name, fid, mime = item["name"], item["id"], item["mimeType"]
        rel = f"{prefix}/{name}" if prefix else name
        if fid in self.seen:
            raise PortablePlanError("duplicate Drive identity or cycle")
        self.seen.add(fid)
        if where == "archive":
            # Existing archive content is inventoried (identity, type, size, checksums) and never fetched or changed.
            if mime != pd.FOLDER_MIME and mime.startswith("application/vnd.google-apps."):
                raise PortablePlanError("non-raw Drive file in archive")
            self.archive.append({**item, "path": prefix, "parent_id": folder})
            if mime == pd.FOLDER_MIME:
                if prefix.count("/") >= MAX_ARCHIVE_DEPTH or len(self.archive) > MAX_ARCHIVE_ENTRIES:
                    raise PortablePlanError("archive inventory is too large or too deep")
                next_frontier.append((fid, rel))
            elif len(self.archive) > MAX_ARCHIVE_ENTRIES:
                raise PortablePlanError("archive inventory is too large or too deep")
            return
        if not prefix:
            if name not in {*pd.ACTIVE_TOP, *pd.SKIP_DIRS}:
                raise PortablePlanError("unexpected mirror root entry")
            if (name == "Library-Index.md") == (mime == pd.FOLDER_MIME):
                raise PortablePlanError("unexpected mirror root entry type")
        if mime == pd.FOLDER_MIME:
            self.dirs[rel] = fid
            if rel not in {"98_Drafts", pd.JOURNAL_DIR}:
                next_frontier.append((fid, rel))
            return
        if mime.startswith("application/vnd.google-apps."):
            raise PortablePlanError("non-raw Drive file")
        self._items_by_id[fid] = item
        matched = self._matches_expected(rel, item)
        if matched is not None:
            self.files[rel] = {"id": fid, "mimeType": mime, **matched}
            return
        _, info = self._download_and_verify(item)
        self.files[rel] = {"id": fid, "mimeType": mime, **info}

    def _walk(self, folder: str, prefix: str) -> None:
        frontier: list[tuple[str, str]] = [(folder, prefix)]
        while frontier:
            batch = [(fid, self._where(pfx)) for fid, pfx in frontier]
            listings = self._list_folders(batch)
            next_frontier: list[tuple[str, str]] = []
            for (fid, pfx), (_, where), items in zip(frontier, batch, listings, strict=True):
                self.pages[fid] = items
                self.where[fid] = where
                for item in items:
                    self._process_item(fid, pfx, where, item, next_frontier)
            frontier = next_frontier

    def list(self, folder_id: str) -> list[dict]:
        return [dict(row) for row in self.pages[folder_id]]

    def download(self, file_id: str, out: Path) -> None:
        if file_id not in self.bytes_by_id:
            item = self._items_by_id.get(file_id)
            if item is None:
                raise KeyError(file_id)
            self._download_and_verify(item)
        shutil.copyfile(self.bytes_by_id[file_id], out)

    def validate_observation(self) -> None:
        observed = list(self.pages.items())
        fresh = self._list_folders([(folder, self.where[folder]) for folder, _ in observed])
        for (_, before), items in zip(observed, fresh, strict=True):
            if canonical(items) != canonical(before):
                raise PortablePlanError("Drive metadata or listing changed during capture")

    def archive_inventory(self) -> Rows:
        """Every archive entry (subfolders included), ordered by folder, name and Drive identity."""
        return sorted(self.archive, key=lambda row: (row["path"], row["name"], row["id"]))

    def archive_collisions(self) -> Collisions:
        """Archive names that exist more than once, with their sorted identities (collision state for future names)."""
        groups: Collisions = {}
        for row in self.archive:
            groups.setdefault(f"{row['path']}/{row['name']}", []).append(row["id"])
        return {k: sorted(v) for k, v in sorted(groups.items()) if len(v) > 1}

    def snapshot_digest(self) -> str:
        # Identities and archive collision state are bound but not exported as plaintext.
        return digest({"dirs": self.dirs, "files": self.files, "archive": self.archive_inventory(),
                       "archive_collisions": self.archive_collisions()})


@dataclass
class Capture:
    """One verified observation: the plan envelope, the frozen Drive it came from, and the exact source files."""

    envelope: dict[str, Any]
    frozen: FrozenDrive
    source_dir: Path


def export_plan(backend: pd.DriveBackend, root_id: str, repo_root: Path,
                verify_root: Callable[[], None] | None = None, *,
                target_label: str = MIRROR_LABEL,
                max_workers: int = DEFAULT_MAX_WORKERS) -> dict[str, Any]:
    with capture_plan(backend, root_id, repo_root, verify_root, target_label=target_label, max_workers=max_workers) as cap:
        return cap.envelope


@contextlib.contextmanager
def capture_plan(backend: pd.DriveBackend, root_id: str, repo_root: Path,
                 verify_root: Callable[[], None] | None = None, *,
                 target_label: str = MIRROR_LABEL,
                 max_workers: int = DEFAULT_MAX_WORKERS) -> Iterator[Capture]:
    """`verify_root` re-proves root access and the known-file anchor; it runs just before and after the Drive capture.
    The scratch files (source bytes, Drive bytes) exist only while the context is open."""
    with tempfile.TemporaryDirectory() as scratch:
        tmp = Path(scratch)
        src, raw, planner = tmp / "source", tmp / "raw", tmp / "planner"
        for folder in (src, raw, planner):
            folder.mkdir()
        source = source_snapshot(repo_root, src)
        expected_files: dict[str, dict[str, Any]] = {}
        for item in source["files"]:
            path = item["path"]
            md5 = item.get("md5")
            if md5 is None and (src / path).is_file():
                md5 = pd.md5_file(src / path)
            if md5 is not None:
                expected_files[path] = {"size": item["size"], "sha256": item["sha256"], "md5": md5}
        public_source = {
            **source,
            "files": [{"path": item["path"], "size": item["size"], "sha256": item["sha256"]} for item in source["files"]],
        }
        if verify_root:
            verify_root()
        frozen = FrozenDrive(backend, root_id, raw, expected_files=expected_files, max_workers=max_workers)
        anchor = frozen.files.get("Library-Index.md")
        if not anchor or not anchor["size"]:
            raise PortablePlanError("known Library-Index.md anchor is missing or empty in the frozen mirror")
        local = {item["path"]: {k: item[k] for k in ("size", "sha256")} for item in public_source["files"]}
        remote = {p: {k: v[k] for k in ("size", "sha256")} for p, v in frozen.files.items()}
        local_dirs, _ = pd.local_tree(src)
        if set(local) & set(frozen.dirs) or set(local_dirs) & set(remote):
            raise PortablePlanError("file/folder collision")
        plan = pd.build_plan(frozen, root_id, src, "versioned", planner, verify_bytes=True)
        # Independently check planner decisions against exact SHA-256 equality, not MD5 alone.
        expected = {("MKDIR", p) for p in local_dirs if p not in frozen.dirs}
        expected |= {("UPLOAD", p) for p in local if p not in remote}
        expected |= {("UPDATE", p) for p in local.keys() & remote.keys() if local[p] != remote[p]}
        expected |= {("REMOVE", p) for p in remote if p not in local}
        observed = {(a.kind, a.target) for a in plan.actions}
        if expected != observed or len(observed) != len(plan.actions):
            raise PortablePlanError("canonical planner disagrees with exact-byte snapshot")
        actions = []
        for a in sorted(plan.actions, key=lambda a: (a.target, a.kind)):
            before, after = remote.get(a.target), local.get(a.target)
            if a.kind == "REMOVE" and not a.archive:
                raise PortablePlanError("removal without archive")
            if a.kind == "UPDATE" and a.target.endswith(".md"):
                old = pd.read_version(frozen.bytes_by_id[frozen.files[a.target]["id"]].read_text(encoding="utf-8", errors="replace"))
                new = pd.read_version((src / a.target).read_text(encoding="utf-8", errors="replace"))
                if bool(old) != bool(new):
                    raise PortablePlanError("ambiguous controlled-version transition")
            actions.append({
                "kind": a.kind, "path": a.target, "before": before, "after": after,
                "archive": {"required": a.archive, "outgoing_sha256": before["sha256"] if a.archive and before else None,
                            "reason": a.archive_reason},
            })
        frozen.validate_observation()
        if verify_root:
            verify_root()
        if check_main(repo_root) != public_source["commit"]:
            raise PortablePlanError("canonical main changed during planning")
        result = {"schema_version": SCHEMA, "source": public_source,
                  "target": {"configured_root": target_label, "snapshot_sha256": frozen.snapshot_digest()},
                  "archive_policy": "versioned", "actions": actions}
        yield Capture({**result, "plan_sha256": digest(result)}, frozen, src)


def check_output(path: Path, root: Path) -> None:
    """Refuse an output path that is inside the repository or already exists (including a symlink)."""
    if path.resolve().is_relative_to(root.resolve()):
        raise PortablePlanError("portable plan output must be outside the repository")
    if os.path.lexists(path):
        raise PortablePlanError("portable plan output already exists")
    if not path.parent.is_dir():
        raise PortablePlanError("portable plan output directory does not exist")


KINDS = ("MKDIR", "UPLOAD", "UPDATE", "REMOVE")


def summary_line(plan: dict[str, Any]) -> str:
    """The only text a public log may carry: action counts by kind and the plan digest. Validates first."""
    actions, sha = plan.get("actions"), plan.get("plan_sha256")
    if plan.get("schema_version") != SCHEMA or not isinstance(actions, list) or not isinstance(sha, str):
        raise PortablePlanError("malformed portable plan")
    if len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
        raise PortablePlanError("malformed plan digest")
    if digest({k: v for k, v in plan.items() if k != "plan_sha256"}) != sha:
        raise PortablePlanError("plan digest does not match its content")
    counts = dict.fromkeys(KINDS, 0)
    for act in actions:
        kind = act.get("kind") if isinstance(act, dict) else None
        if kind not in counts:
            raise PortablePlanError("unknown action kind")
        counts[kind] += 1
    by_kind = ", ".join(f"{k} {n}" for k, n in counts.items() if n) or "none"
    return f"Portable plan: {len(actions)} actions ({by_kind}); digest {sha}"


def write_plan(path: Path, root: Path, plan: dict[str, Any]) -> None:
    """Create the private evidence file exclusively (mode 0600, no symlink following); never overwrite."""
    check_output(path, root)
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(path, flags, 0o600)
    except OSError:
        raise PortablePlanError("portable plan output could not be created") from None
    with os.fdopen(fd, "wb") as out:
        out.write(canonical(plan) + b"\n")
