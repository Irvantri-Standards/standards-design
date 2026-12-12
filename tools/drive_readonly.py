"""Read-only Drive drift check without the signed-in `gdrive` CLI (issue #124, prototype).

A non-mutating `DriveBackend` that reads Drive through the REST API with a short-lived access
token taken from an environment variable, and a dry-run entry point that reuses
`publish_drive.build_plan` unchanged. It exists to show that the dry-run/drift half of the publish
contract can run on any runner; it cannot publish.

Guarantees, each covered by a test:
  * only HTTPS GET requests to `www.googleapis.com/drive/v3/files` are built;
  * `update`, `upload`, `mkdir` and `trash` raise and send nothing;
  * the token is read from the named variable, never printed, and never put in a URL;
  * nothing is written outside the scratch directory and the optional `--plan-json` file.

Usage:
    DRIVE_ACCESS_TOKEN=... python3 tools/drive_readonly.py --fail-on-drift [--plan-json plan.json]
The token must be a `drive.readonly` token for a principal that can read the mirror folder. This
tool does not obtain it; how a token is issued is the open decision in tools/drive-publication/.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import urllib.parse
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any

import publish_drive as pd

API = "https://www.googleapis.com/drive/v3/files"
FIELDS = "nextPageToken,files(id,name,mimeType,size,md5Checksum,modifiedTime)"
Opener = Callable[[urllib.request.Request], Any]


def _default_opener(req: urllib.request.Request) -> Any:
    return urllib.request.urlopen(req, timeout=60)


class ReadOnlyRestBackend(pd.DriveBackend):
    def __init__(self, token: str, opener: Opener | None = None) -> None:
        if not token or any(c.isspace() for c in token):
            raise ValueError("a non-empty access token without whitespace is required")
        self._token = token
        self._open = opener or _default_opener

    def _get(self, url: str) -> Any:
        if not url.startswith(API):
            raise ValueError("refusing a URL outside the Drive files endpoint")
        req = urllib.request.Request(url, method="GET", headers={"Authorization": f"Bearer {self._token}", "Accept": "application/json"})
        return self._open(req)

    def list(self, folder_id: str) -> list[dict]:
        out: list[dict] = []
        page: str | None = None
        while True:
            q = {"q": f"'{folder_id}' in parents and trashed = false", "fields": FIELDS, "pageSize": "1000",
                 "supportsAllDrives": "true", "includeItemsFromAllDrives": "true"}
            if page:
                q["pageToken"] = page
            with self._get(f"{API}?{urllib.parse.urlencode(q)}") as r:
                data = json.loads(r.read().decode("utf-8"))
            out += data.get("files", [])
            page = data.get("nextPageToken")
            if not page:
                return out

    def download(self, file_id: str, out: Path) -> None:
        with self._get(f"{API}/{urllib.parse.quote(file_id, safe='')}?alt=media&supportsAllDrives=true") as r:
            out.write_bytes(r.read())

    def update(self, file_id: str, src: Path) -> None:
        raise PermissionError("read-only backend: update is not allowed")

    def upload(self, src: Path, parent_id: str, name: str | None = None) -> str:
        raise PermissionError("read-only backend: upload is not allowed")

    def mkdir(self, name: str, parent_id: str) -> str:
        raise PermissionError("read-only backend: mkdir is not allowed")

    def trash(self, file_id: str) -> None:
        raise PermissionError("read-only backend: trash is not allowed")


def main(argv: list[str] | None = None, opener: Opener | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--drive-root-id", default=pd.DEFAULT_DRIVE_ROOT_ID)
    ap.add_argument("--token-env", default="DRIVE_ACCESS_TOKEN", help="name of the variable holding the short-lived token")
    ap.add_argument("--plan-json", type=Path)
    ap.add_argument("--fail-on-drift", action="store_true")
    a = ap.parse_args(argv)
    token = os.environ.get(a.token_env, "")
    if not token:
        print(f"drive_readonly: {a.token_env} is not set; nothing was contacted", file=sys.stderr)
        return 4
    be = ReadOnlyRestBackend(token, opener)
    with tempfile.TemporaryDirectory() as scratch:
        plan = pd.build_plan(be, a.drive_root_id, pd.LIB, "versioned", Path(scratch), verify_bytes=False, seed_dir=None, retire_drafts=False)
    print(f"=== Drive drift check (read-only) === planned actions: {len(plan.actions)}")
    for act in plan.actions:
        print(f"  [{act.kind:13s}] {act.target} - {act.detail}")
    if a.plan_json:
        a.plan_json.write_text(json.dumps([x.__dict__ for x in plan.actions], indent=2), encoding="utf-8")
    return 2 if a.fail_on_drift and plan.actions else 0


if __name__ == "__main__":
    sys.exit(main())
