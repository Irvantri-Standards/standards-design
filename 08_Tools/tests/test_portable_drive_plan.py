"""Portable plan unit tests; synthetic source and backend only."""
from __future__ import annotations

import hashlib
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import portable_drive_plan as pp
import publish_drive as pd


class Fake(pd.DriveBackend):
    def __init__(self) -> None:
        self.items = {"root": [
            {"id": "index", "name": "Library-Index.md", "mimeType": "text/markdown", "size": "3"},
            {"id": "archive", "name": "99_Archive", "mimeType": pd.FOLDER_MIME},
        ], "archive": []}
        self.content = b"old"
        self.flip = False
        self.calls = 0

    def list(self, folder_id: str) -> list[dict]:
        self.calls += 1
        rows = [dict(x) for x in self.items[folder_id]]
        if self.flip and self.calls > 2 and folder_id == "root":
            rows[0]["id"] = "changed"
        return rows

    def download(self, file_id: str, out: Path) -> None:
        if file_id != "index":
            raise AssertionError("unexpected download")
        out.write_bytes(self.content)


def source(root: Path, dest: Path) -> dict:
    data = b"new"
    (dest / "Library-Index.md").write_bytes(data)
    return {"repository": pp.REPOSITORY, "ref": pp.MAIN, "commit": "a" * 40,
            "files": [{"path": "Library-Index.md", **pp.fingerprint(data)}]}


class PlanTests(unittest.TestCase):
    def export(self, fake: Fake) -> dict:
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(pp, "source_snapshot", source), \
                mock.patch.object(pp, "check_main", return_value="a" * 40):
            return pp.export_plan(fake, "root", Path(tmp))

    def test_deterministic_and_bound_to_bytes_and_id(self) -> None:
        first = self.export(Fake())
        second = self.export(Fake())
        self.assertEqual(first, second)
        self.assertEqual(first["plan_sha256"], pp.digest({k: v for k, v in first.items() if k != "plan_sha256"}))
        self.assertEqual(first["actions"][0]["kind"], "UPDATE")
        self.assertEqual(first["actions"][0]["before"], pp.fingerprint(b"old"))
        self.assertEqual(first["actions"][0]["after"], pp.fingerprint(b"new"))
        fake = Fake()
        fake.items["archive"].append({"id": "archive-new", "name": "old.md", "mimeType": "text/markdown", "size": "1"})
        self.assertNotEqual(first["plan_sha256"], self.export(fake)["plan_sha256"])

    def test_equal_bytes_have_no_drift(self) -> None:
        fake = Fake()
        fake.content = b"new"
        self.assertEqual(self.export(fake)["actions"], [])

    def test_duplicate_and_unsafe_paths_fail(self) -> None:
        fake = Fake()
        fake.items["root"].append(dict(fake.items["root"][0], id="other"))
        with self.assertRaises(pp.PortablePlanError):
            self.export(fake)
        fake = Fake()
        fake.items["root"][0]["name"] = "../escape"
        with self.assertRaises(pp.PortablePlanError):
            self.export(fake)

    def test_changed_bytes_and_observation_fail(self) -> None:
        fake = Fake()
        fake.content = b"wrong size"
        with self.assertRaises(pp.PortablePlanError):
            self.export(fake)
        fake = Fake()
        fake.flip = True
        with self.assertRaises(pp.PortablePlanError):
            self.export(fake)

    def test_existing_output_and_repo_output_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "repo"
            root.mkdir()
            path = Path(tmp) / "plan.json"
            pp.write_plan(path, root, {"test": True})
            self.assertEqual(path.read_bytes(), b'{"test":true}\n')
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            with self.assertRaises(pp.PortablePlanError):
                pp.write_plan(path, root, {})
            link = Path(tmp) / "link.json"
            link.symlink_to(Path(tmp) / "missing.json")
            with self.assertRaises(pp.PortablePlanError):
                pp.write_plan(link, root, {})
            with self.assertRaises(pp.PortablePlanError):
                pp.write_plan(Path(tmp) / "no-dir" / "plan.json", root, {})
            with self.assertRaises(pp.PortablePlanError):
                pp.write_plan(root / "plan.json", root, {})


def run_git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(cwd), "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", *args],
                   check=True, capture_output=True)


class GitFixture(unittest.TestCase):
    """Real temporary Git repositories; the canonical remote is a local bare clone."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        base = Path(self._tmp.name)
        self.repo, self.bare, self.dest = base / "repo", base / "bare.git", base / "dest"
        self.repo.mkdir()
        self.dest.mkdir()
        run_git(self.repo, "init", "-q", "-b", "main")
        (self.repo / "Library-Index.md").write_text("index\n")
        for top in pd.ACTIVE_TOP[1:]:
            (self.repo / top).mkdir()
            (self.repo / top / "f.md").write_text(f"{top}\n")
        run_git(self.repo, "add", "-A")
        run_git(self.repo, "commit", "-q", "-m", "init")
        run_git(base, "clone", "-q", "--bare", str(self.repo), str(self.bare))
        patcher = mock.patch.object(pp, "REMOTE", str(self.bare))
        patcher.start()
        self.addCleanup(patcher.stop)

    def snap(self) -> dict:
        return pp.source_snapshot(self.repo, self.dest)

    def test_clean_main_snapshot_has_exact_bytes(self) -> None:
        s = self.snap()
        self.assertEqual(len(s["commit"]), 40)
        self.assertEqual({e["path"] for e in s["files"]}, {"Library-Index.md", *(f"{x}/f.md" for x in pd.ACTIVE_TOP[1:])})
        self.assertEqual((self.dest / "Library-Index.md").read_bytes(), b"index\n")

    def test_dirty_untracked_and_ignored_checkouts_fail(self) -> None:
        (self.repo / "Library-Index.md").write_text("changed\n")
        with self.assertRaises(pp.PortablePlanError):
            self.snap()
        run_git(self.repo, "checkout", "--", "Library-Index.md")
        (self.repo / "01_Standards" / "new.md").write_text("x")
        with self.assertRaises(pp.PortablePlanError):
            self.snap()
        (self.repo / "01_Standards" / "new.md").unlink()
        (self.repo / ".gitignore").write_text("secret.md\n")
        run_git(self.repo, "add", ".gitignore")
        run_git(self.repo, "commit", "-q", "-m", "ignore")
        run_git(self.repo, "push", "-q", str(self.bare), "main")
        (self.repo / "01_Standards" / "secret.md").write_text("ignored")
        with self.assertRaises(pp.PortablePlanError):
            self.snap()

    def test_head_not_equal_to_canonical_main_fails(self) -> None:
        (self.repo / "Library-Index.md").write_text("local only\n")
        run_git(self.repo, "commit", "-q", "-am", "unpushed")
        with self.assertRaises(pp.PortablePlanError):
            self.snap()
        run_git(self.repo, "reset", "-q", "--hard", "HEAD~1")
        clone = Path(self._tmp.name) / "other"
        run_git(Path(self._tmp.name), "clone", "-q", str(self.bare), str(clone))
        (clone / "Library-Index.md").write_text("moved on\n")
        run_git(clone, "commit", "-q", "-am", "advance")
        run_git(clone, "push", "-q", "origin", "main")
        with self.assertRaises(pp.PortablePlanError):
            self.snap()

    def _commit_push(self) -> None:
        run_git(self.repo, "add", "-A")
        run_git(self.repo, "commit", "-q", "-m", "x")
        run_git(self.repo, "push", "-q", str(self.bare), "main")

    def test_symlink_and_lfs_pointer_fail(self) -> None:
        (self.repo / "01_Standards" / "link.md").symlink_to("f.md")
        self._commit_push()
        with self.assertRaises(pp.PortablePlanError):
            self.snap()
        (self.repo / "01_Standards" / "link.md").unlink()
        (self.repo / "01_Standards" / "big.bin").write_bytes(b"version https://git-lfs.github.com/spec/v1\noid sha256:0\nsize 1\n")
        self._commit_push()
        with self.assertRaises(pp.PortablePlanError):
            self.snap()

    def test_missing_required_root_fails(self) -> None:
        run_git(self.repo, "rm", "-q", "-r", "02_Assets")
        self._commit_push()
        with self.assertRaises(pp.PortablePlanError):
            self.snap()


class FrozenTests(unittest.TestCase):
    def freeze(self, fake: Fake) -> pp.FrozenDrive:
        with tempfile.TemporaryDirectory() as tmp:
            return pp.FrozenDrive(fake, "root", Path(tmp))

    def test_unknown_root_entry_and_type_conflicts_fail(self) -> None:
        for mutate in (
            lambda f: f.items["root"].append({"id": "x", "name": "Unknown.md", "mimeType": "text/markdown", "size": "1"}),
            lambda f: f.items["root"].__setitem__(0, dict(f.items["root"][0], mimeType=pd.FOLDER_MIME)),
            lambda f: f.items["root"].append({"id": "x", "name": "01_Standards", "mimeType": "text/markdown", "size": "1"}),
            lambda f: f.items["root"].append({"id": "x", "name": "a", "mimeType": "application/vnd.google-apps.document"}),
        ):
            fake = Fake()
            mutate(fake)
            with self.assertRaises(pp.PortablePlanError):
                self.freeze(fake)

    def test_missing_size_and_checksum_mismatches_fail(self) -> None:
        for extra in ({"size": None}, {"md5Checksum": "0" * 32}, {"sha256Checksum": "0" * 64}):
            fake = Fake()
            fake.items["root"][0] = dict(fake.items["root"][0], **extra)
            with self.assertRaises(pp.PortablePlanError):
                self.freeze(fake)
        fake = Fake()
        fake.items["root"][0] = dict(fake.items["root"][0], size="3", sha256Checksum=hashlib.sha256(b"old").hexdigest())
        self.freeze(fake)

    def test_duplicate_identity_and_archive_folder_fail(self) -> None:
        fake = Fake()
        fake.items["archive"].append({"id": "index", "name": "dup.md", "mimeType": "text/markdown", "size": "1"})
        with self.assertRaises(pp.PortablePlanError):
            self.freeze(fake)
        fake = Fake()
        fake.items["archive"].append({"id": "doc", "name": "doc", "mimeType": "application/vnd.google-apps.document"})
        with self.assertRaises(pp.PortablePlanError):
            self.freeze(fake)

    def test_listing_changed_after_capture_fails(self) -> None:
        fake = Fake()
        frozen = self.freeze(fake)
        fake.items["archive"].append({"id": "late", "name": "late.md", "mimeType": "text/markdown", "size": "1"})
        with self.assertRaises(pp.PortablePlanError):
            frozen.validate_observation()

    def test_incomplete_later_listing_propagates(self) -> None:
        import drive_readonly as dr
        fake = Fake()
        frozen = self.freeze(fake)

        def boom(folder_id: str) -> list[dict]:
            raise dr.AccessCheckError(dr.EXIT_INCOMPLETE, "incomplete")

        fake.list = boom  # type: ignore[method-assign]
        with self.assertRaises(dr.AccessCheckError):
            frozen.validate_observation()


class ArchivePolicyTests(unittest.TestCase):
    def freeze(self, fake: Fake) -> pp.FrozenDrive:
        with tempfile.TemporaryDirectory() as tmp:
            return pp.FrozenDrive(fake, "root", Path(tmp))

    def reason(self, fake: Fake) -> str:
        with self.assertRaises(pp.PortablePlanError) as cm:
            self.freeze(fake)
        return str(cm.exception)

    @staticmethod
    def archived(fid: str, name: str = "old.md") -> dict:
        return {"id": fid, "name": name, "mimeType": "text/markdown", "size": "1"}

    def test_archive_duplicate_names_with_distinct_ids_are_inventoried(self) -> None:
        fake = Fake()
        fake.items["archive"].extend([self.archived("a2"), self.archived("a1")])
        frozen = self.freeze(fake)
        self.assertEqual([r["id"] for r in frozen.archive_inventory()], ["a1", "a2"])
        self.assertEqual(frozen.archive_collisions(), {"99_Archive/old.md": ["a1", "a2"]})

    def test_archive_order_and_collision_state_bind_the_digest(self) -> None:
        one, two = Fake(), Fake()
        one.items["archive"].extend([self.archived("a1"), self.archived("a2")])
        two.items["archive"].extend([self.archived("a2"), self.archived("a1")])
        self.assertEqual(self.freeze(one).snapshot_digest(), self.freeze(two).snapshot_digest())
        three = Fake()
        three.items["archive"].extend([self.archived("a1"), self.archived("a3")])
        self.assertNotEqual(self.freeze(one).snapshot_digest(), self.freeze(three).snapshot_digest())
        four = Fake()
        four.items["archive"].extend([self.archived("a1"), self.archived("a2", "other.md")])
        self.assertNotEqual(self.freeze(one).snapshot_digest(), self.freeze(four).snapshot_digest())

    def test_archive_subfolders_are_inventoried_not_fetched(self) -> None:
        fake = Fake()
        fake.items["archive"].append({"id": "fonts", "name": "fonts", "mimeType": pd.FOLDER_MIME})
        fake.items["fonts"] = [self.archived("f1", "a.ttf"), self.archived("f2", "a.ttf")]
        frozen = self.freeze(fake)
        self.assertEqual([(r["path"], r["name"]) for r in frozen.archive_inventory()],
                         [("99_Archive", "fonts"), ("99_Archive/fonts", "a.ttf"), ("99_Archive/fonts", "a.ttf")])
        self.assertEqual(list(frozen.bytes_by_id), ["index"])
        fake.items["fonts"].append(self.archived("f3", "a.ttf"))
        self.assertNotEqual(frozen.snapshot_digest(), self.freeze(fake).snapshot_digest())

    def test_archive_identity_problems_are_still_refused(self) -> None:
        fake = Fake()
        fake.items["archive"].extend([self.archived("a1"), self.archived("a1")])
        self.assertEqual(self.reason(fake), "duplicate Drive identity or cycle")
        fake = Fake()
        fake.items["archive"].append({"name": "x.md", "mimeType": "text/markdown"})
        self.assertEqual(self.reason(fake), "missing file identity in archive")
        fake = Fake()
        fake.items["archive"].append(self.archived("a1", "../x"))
        self.assertEqual(self.reason(fake), "unsafe path component")

    def test_active_and_root_duplicates_stay_strict_with_distinct_reasons(self) -> None:
        fake = Fake()
        fake.items["root"].append(dict(fake.items["root"][0], id="other"))
        self.assertEqual(self.reason(fake), "duplicate name in root")
        fake = Fake()
        fake.items["root"].append({"id": "std", "name": "01_Standards", "mimeType": pd.FOLDER_MIME})
        fake.items["std"] = [self.archived("s1", "x.md"), self.archived("s2", "x.md")]
        self.assertEqual(self.reason(fake), "duplicate name in active folder")
        fake = Fake()
        fake.items["root"].append({"id": "std", "name": "01_Standards", "mimeType": pd.FOLDER_MIME})
        fake.items["std"] = [{"name": "x.md", "mimeType": "text/markdown"}]
        self.assertEqual(self.reason(fake), "missing file identity in active folder")
        fake = Fake()
        fake.items["root"].append({"name": "x", "mimeType": "text/markdown"})
        self.assertEqual(self.reason(fake), "missing file identity in root")

    def test_archive_inventory_is_bounded(self) -> None:
        fake = Fake()
        fake.items["archive"].extend([self.archived(f"b{i}", f"n{i}.md") for i in range(5)])
        with mock.patch.object(pp, "MAX_ARCHIVE_ENTRIES", 3), self.assertRaises(pp.PortablePlanError):
            self.freeze(fake)

    def test_plan_with_duplicate_archive_names_still_plans(self) -> None:
        fake = Fake()
        fake.items["archive"].extend([self.archived("a1", "Library-Index_v1.0.0.md"), self.archived("a2", "Library-Index_v1.0.0.md")])
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(pp, "source_snapshot", source), \
                mock.patch.object(pp, "check_main", return_value="a" * 40):
            plan = pp.export_plan(fake, "root", Path(tmp))
        self.assertEqual([a["kind"] for a in plan["actions"]], ["UPDATE"])


class AnchorTests(unittest.TestCase):
    def export(self, fake: Fake, verify: object = None) -> dict:
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(pp, "source_snapshot", source), \
                mock.patch.object(pp, "check_main", return_value="a" * 40):
            return pp.export_plan(fake, "root", Path(tmp), verify)  # type: ignore[arg-type]

    def test_empty_or_indexless_frozen_root_is_refused(self) -> None:
        fake = Fake()
        fake.items["root"] = [fake.items["root"][1]]
        with self.assertRaises(pp.PortablePlanError):
            self.export(fake)
        fake = Fake()
        fake.items["root"][0]["size"] = "0"
        fake.content = b""
        with self.assertRaises(pp.PortablePlanError):
            self.export(fake)

    def test_root_is_reverified_before_and_after_capture(self) -> None:
        calls: list[int] = []
        self.export(Fake(), lambda: calls.append(1))
        self.assertEqual(len(calls), 2)

        def lost() -> None:
            if calls:
                raise pp.PortablePlanError("root lost")
            calls.append(1)

        calls.clear()
        with self.assertRaises(pp.PortablePlanError):
            self.export(Fake(), lost)


class VersionTransitionTests(unittest.TestCase):
    HEADER = "| **Version** | `v1.0.0` |\n"

    def run_plan(self, old: bytes, new: bytes) -> dict:
        fake = Fake()
        fake.content = old
        fake.items["root"][0]["size"] = str(len(old))

        def src(root: Path, dest: Path) -> dict:
            (dest / "Library-Index.md").write_bytes(new)
            return {"repository": pp.REPOSITORY, "ref": pp.MAIN, "commit": "a" * 40,
                    "files": [{"path": "Library-Index.md", **pp.fingerprint(new)}]}

        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(pp, "source_snapshot", src), \
                mock.patch.object(pp, "check_main", return_value="a" * 40):
            return pp.export_plan(fake, "root", Path(tmp))

    def test_update_requires_archive_and_binds_outgoing_hash(self) -> None:
        old = (self.HEADER + "old\n").encode()
        plan = self.run_plan(old, (self.HEADER.replace("1.0.0", "1.1.0") + "new\n").encode())
        action = plan["actions"][0]
        self.assertTrue(action["archive"]["required"])
        self.assertEqual(action["archive"]["outgoing_sha256"], hashlib.sha256(old).hexdigest())

    def test_version_header_appearing_or_vanishing_is_refused(self) -> None:
        with self.assertRaises(pp.PortablePlanError):
            self.run_plan(b"old\n", (self.HEADER + "new\n").encode())
        with self.assertRaises(pp.PortablePlanError):
            self.run_plan((self.HEADER + "old\n").encode(), b"new\n")


class LazyAndConcurrentTests(unittest.TestCase):
    @staticmethod
    def _file_item(fid: str, name: str, data: bytes, *, include_md5: bool = True, include_sha256: bool = True) -> dict:
        item: dict = {"id": fid, "name": name, "mimeType": "text/markdown", "size": str(len(data))}
        if include_md5:
            item["md5Checksum"] = hashlib.md5(data).hexdigest()
        if include_sha256:
            item["sha256Checksum"] = hashlib.sha256(data).hexdigest()
        return item

    def _make_multi_file_fixture(
        self,
        *,
        modified_rel: str | None = None,
        omit_md5_for: set[str] | None = None,
        omit_sha256_for: set[str] | None = None,
        tamper_download_for: dict[str, bytes] | None = None,
        flip_folder_on_second_list: str | None = None,
    ) -> tuple[pd.DriveBackend, dict[str, bytes], dict[str, str], list[str]]:
        local_files = {
            "Library-Index.md": b"# Library Index\n",
            "01_Standards/A01.md": b"A01 v1\n",
            "01_Standards/Sub/B01.md": b"B01 v1\n",
            "02_Assets/tokens.md": b"tokens v1\n",
            "03_Templates/T01.md": b"T01 v1\n",
            "08_Tools/tool.md": b"tool v1\n",
        }
        omit_md5 = omit_md5_for or set()
        omit_sha256 = omit_sha256_for or set()
        tamper = tamper_download_for or {}

        remote_bytes = dict(local_files)
        if modified_rel is not None:
            remote_bytes[modified_rel] = remote_bytes[modified_rel] + b"old-drift\n"

        items: dict[str, list[dict]] = {
            "root": [
                {"id": "dir_08", "name": "08_Tools", "mimeType": pd.FOLDER_MIME},
                {"id": "dir_02", "name": "02_Assets", "mimeType": pd.FOLDER_MIME},
                {"id": "dir_01", "name": "01_Standards", "mimeType": pd.FOLDER_MIME},
                {"id": "dir_03", "name": "03_Templates", "mimeType": pd.FOLDER_MIME},
                {"id": "dir_arc", "name": "99_Archive", "mimeType": pd.FOLDER_MIME},
                self._file_item(
                    "f_index", "Library-Index.md", remote_bytes["Library-Index.md"],
                    include_md5="Library-Index.md" not in omit_md5,
                    include_sha256="Library-Index.md" not in omit_sha256,
                ),
            ],
            "dir_01": [
                {"id": "dir_01_sub", "name": "Sub", "mimeType": pd.FOLDER_MIME},
                self._file_item(
                    "f_a01", "A01.md", remote_bytes["01_Standards/A01.md"],
                    include_md5="01_Standards/A01.md" not in omit_md5,
                    include_sha256="01_Standards/A01.md" not in omit_sha256,
                ),
            ],
            "dir_01_sub": [
                self._file_item(
                    "f_b01", "B01.md", remote_bytes["01_Standards/Sub/B01.md"],
                    include_md5="01_Standards/Sub/B01.md" not in omit_md5,
                    include_sha256="01_Standards/Sub/B01.md" not in omit_sha256,
                ),
            ],
            "dir_02": [
                self._file_item(
                    "f_tok", "tokens.md", remote_bytes["02_Assets/tokens.md"],
                    include_md5="02_Assets/tokens.md" not in omit_md5,
                    include_sha256="02_Assets/tokens.md" not in omit_sha256,
                ),
            ],
            "dir_03": [
                self._file_item(
                    "f_t01", "T01.md", remote_bytes["03_Templates/T01.md"],
                    include_md5="03_Templates/T01.md" not in omit_md5,
                    include_sha256="03_Templates/T01.md" not in omit_sha256,
                ),
            ],
            "dir_08": [
                self._file_item(
                    "f_tool", "tool.md", remote_bytes["08_Tools/tool.md"],
                    include_md5="08_Tools/tool.md" not in omit_md5,
                    include_sha256="08_Tools/tool.md" not in omit_sha256,
                ),
            ],
            "dir_arc": [
                {"id": "arc_sub", "name": "2026", "mimeType": pd.FOLDER_MIME},
                {"id": "arc_1", "name": "A01_v0.9.0.md", "mimeType": "text/markdown", "size": "4"},
            ],
            "arc_sub": [
                {"id": "arc_2", "name": "B01_v0.9.0.md", "mimeType": "text/markdown", "size": "4"},
            ],
        }
        id_by_rel = {
            "Library-Index.md": "f_index",
            "01_Standards/A01.md": "f_a01",
            "01_Standards/Sub/B01.md": "f_b01",
            "02_Assets/tokens.md": "f_tok",
            "03_Templates/T01.md": "f_t01",
            "08_Tools/tool.md": "f_tool",
        }
        content_by_id = {fid: tamper.get(rel, remote_bytes[rel]) for rel, fid in id_by_rel.items()}
        downloads: list[str] = []

        class MultiFake(pd.DriveBackend):
            def __init__(self) -> None:
                import threading
                self._lock = threading.Lock()
                self._list_counts: dict[str, int] = {}

            def list(self, folder_id: str) -> list[dict]:
                with self._lock:
                    count = self._list_counts.get(folder_id, 0) + 1
                    self._list_counts[folder_id] = count
                rows = [dict(x) for x in items[folder_id]]
                if flip_folder_on_second_list == folder_id and count >= 2:
                    rows.append({"id": "late_id", "name": "late.md", "mimeType": "text/markdown", "size": "1"})
                return rows

            def download(self, file_id: str, out: Path) -> None:
                with self._lock:
                    downloads.append(file_id)
                out.write_bytes(content_by_id[file_id])

        return MultiFake(), local_files, id_by_rel, downloads

    @staticmethod
    def _mock_source(local_files: dict[str, bytes]):
        def _snap(root: Path, dest: Path) -> dict:
            entries = []
            for rel, data in sorted(local_files.items()):
                target = dest / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                entries.append({
                    "path": rel,
                    "size": len(data),
                    "sha256": hashlib.sha256(data).hexdigest(),
                    "md5": hashlib.md5(data).hexdigest(),
                })
            return {"repository": pp.REPOSITORY, "ref": pp.MAIN, "commit": "b" * 40, "files": entries}

        return _snap

    def test_skips_downloads_for_unchanged_and_downloads_only_modified(self) -> None:
        fake_clean, local_files, id_by_rel, downloads_clean = self._make_multi_file_fixture()
        with (
            tempfile.TemporaryDirectory() as tmp,
            mock.patch.object(pp, "source_snapshot", self._mock_source(local_files)),
            mock.patch.object(pp, "check_main", return_value="b" * 40),
            pp.capture_plan(fake_clean, "root", Path(tmp)) as cap,
        ):
                self.assertEqual(cap.envelope["actions"], [])
                self.assertEqual(downloads_clean, [])
                # Downstream lazy download fetches, verifies, and caches an uncached active file.
                out = Path(tmp) / "lazy.md"
                cap.frozen.download(id_by_rel["02_Assets/tokens.md"], out)
                self.assertEqual(out.read_bytes(), local_files["02_Assets/tokens.md"])
                self.assertEqual(downloads_clean, [id_by_rel["02_Assets/tokens.md"]])
                # Second download hits the cache without contacting the backend again.
                out2 = Path(tmp) / "lazy2.md"
                cap.frozen.download(id_by_rel["02_Assets/tokens.md"], out2)
                self.assertEqual(downloads_clean, [id_by_rel["02_Assets/tokens.md"]])

        fake_mod, local_files, id_by_rel, downloads_mod = self._make_multi_file_fixture(
            modified_rel="01_Standards/A01.md"
        )
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(pp, "source_snapshot", self._mock_source(local_files)), \
                mock.patch.object(pp, "check_main", return_value="b" * 40):
            env = pp.export_plan(fake_mod, "root", Path(tmp))
            self.assertEqual(downloads_mod, [id_by_rel["01_Standards/A01.md"]])
            self.assertEqual([(a["kind"], a["path"]) for a in env["actions"]], [("UPDATE", "01_Standards/A01.md")])
            # Matches strict full-download snapshot_digest byte for byte.
            strict_raw = Path(tmp) / "strict"
            strict_raw.mkdir()
            strict = pp.FrozenDrive(fake_mod, "root", strict_raw, expected_files=None, max_workers=1)
            self.assertEqual(env["target"]["snapshot_sha256"], strict.snapshot_digest())

    def test_missing_checksum_falls_back_to_download_and_catches_tampering(self) -> None:
        # Omitting sha256Checksum triggers fallback download.
        fake_no_sha, local_files, id_by_rel, dl_no_sha = self._make_multi_file_fixture(
            omit_sha256_for={"01_Standards/A01.md"}
        )
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(pp, "source_snapshot", self._mock_source(local_files)), \
                mock.patch.object(pp, "check_main", return_value="b" * 40):
            env = pp.export_plan(fake_no_sha, "root", Path(tmp))
            self.assertEqual(env["actions"], [])
            self.assertEqual(dl_no_sha, [id_by_rel["01_Standards/A01.md"]])

        # Omitting md5Checksum triggers fallback download.
        fake_no_md5, local_files, id_by_rel, dl_no_md5 = self._make_multi_file_fixture(
            omit_md5_for={"02_Assets/tokens.md"}
        )
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(pp, "source_snapshot", self._mock_source(local_files)), \
                mock.patch.object(pp, "check_main", return_value="b" * 40):
            env = pp.export_plan(fake_no_md5, "root", Path(tmp))
            self.assertEqual(env["actions"], [])
            self.assertEqual(dl_no_md5, [id_by_rel["02_Assets/tokens.md"]])

        # Tampered bytes with missing sha256Checksum are caught by MD5 verification.
        fake_tampered_md5, local_files, _, _ = self._make_multi_file_fixture(
            omit_sha256_for={"01_Standards/A01.md"},
            tamper_download_for={"01_Standards/A01.md": b"TAMPER!"},
        )
        with (
            tempfile.TemporaryDirectory() as tmp,
            mock.patch.object(pp, "source_snapshot", self._mock_source(local_files)),
            mock.patch.object(pp, "check_main", return_value="b" * 40),
            self.assertRaises(pp.PortablePlanError),
        ):
            pp.export_plan(fake_tampered_md5, "root", Path(tmp))

        # Tampered bytes with missing md5Checksum are caught by SHA-256 verification.
        fake_tampered_sha, local_files, _, _ = self._make_multi_file_fixture(
            omit_md5_for={"02_Assets/tokens.md"},
            tamper_download_for={"02_Assets/tokens.md": b"TAMPER123"},
        )
        with (
            tempfile.TemporaryDirectory() as tmp,
            mock.patch.object(pp, "source_snapshot", self._mock_source(local_files)),
            mock.patch.object(pp, "check_main", return_value="b" * 40),
            self.assertRaises(pp.PortablePlanError),
        ):
            pp.export_plan(fake_tampered_sha, "root", Path(tmp))

    def test_concurrent_listing_matches_sequential_and_detects_observation_change(self) -> None:
        fake_seq, local_files, _, _ = self._make_multi_file_fixture(modified_rel="01_Standards/Sub/B01.md")
        fake_par, _, _, _ = self._make_multi_file_fixture(modified_rel="01_Standards/Sub/B01.md")
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(pp, "source_snapshot", self._mock_source(local_files)), \
                mock.patch.object(pp, "check_main", return_value="b" * 40):
            env_seq = pp.export_plan(fake_seq, "root", Path(tmp), max_workers=1)
            env_par = pp.export_plan(fake_par, "root", Path(tmp), max_workers=8)
            self.assertEqual(env_seq["plan_sha256"], env_par["plan_sha256"])
            self.assertEqual(env_seq["target"]["snapshot_sha256"], env_par["target"]["snapshot_sha256"])
            self.assertEqual(env_seq, env_par)

        # Mutating a nested folder listing during validate_observation must still fail.
        fake_changed, local_files, _, _ = self._make_multi_file_fixture(flip_folder_on_second_list="dir_01_sub")
        with (
            tempfile.TemporaryDirectory() as tmp,
            mock.patch.object(pp, "source_snapshot", self._mock_source(local_files)),
            mock.patch.object(pp, "check_main", return_value="b" * 40),
            self.assertRaises(pp.PortablePlanError),
        ):
            pp.export_plan(fake_changed, "root", Path(tmp), max_workers=8)


class ReasonHygieneTests(unittest.TestCase):
    def test_every_refusal_message_is_a_fixed_safe_literal(self) -> None:
        """The workflow may relay refusal reasons only because none can carry Drive or repository data."""
        import ast
        tree = ast.parse(Path(pp.__file__).read_text())
        raises = [n for n in ast.walk(tree) if isinstance(n, ast.Raise) and isinstance(n.exc, ast.Call)
                  and getattr(n.exc.func, "id", "") == "PortablePlanError"]
        self.assertGreater(len(raises), 10)
        for node in raises:
            call = node.exc
            assert isinstance(call, ast.Call)
            arg = call.args[0]
            assert isinstance(arg, ast.Constant), ast.dump(arg)
            self.assertRegex(str(arg.value), r"^[A-Za-z0-9 ./,-]{1,80}$")


if __name__ == "__main__":
    unittest.main()
