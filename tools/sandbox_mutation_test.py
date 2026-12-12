"""Sandbox-only write test for the user-OAuth credential (issue #167). Run only by `drive-sandbox-mutation-test.yml`.

It proves, against the unique Owner-owned sandbox folder and nowhere else, that the reviewed `WriteRestBackend` can create a
folder, upload bytes, update them in place and move the file to Drive trash, each step verified by an independent metadata
read and a SHA-256 read-back. It never addresses the production mirror: the sandbox must be unique, owned by the signed-in
account, writable, and neither the production root nor inside it (parent chain walked), or nothing is written.

Output is fixed text only: no token, no Drive ID, no name from Drive. A folder cannot be trashed by the backend, so each
run leaves one empty, timestamp-named folder inside the sandbox for the Owner to clear.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from typing import Any

import drive_readonly as dr
import drive_rest_write as dw
import publish_drive as pd

SCOPE = "https://www.googleapis.com/auth/drive"
TOKEN_URL = "https://oauth2.googleapis.com/token"
ABOUT_URL = "https://www.googleapis.com/drive/v3/about"
SANDBOX_NAME = "Standards Design — Publication Backend Sandbox (2026-12-12)"
MAX_DEPTH = 30
STAGES = frozenset({"credential presence", "token exchange", "sandbox lookup", "containment", "sandbox mutations"})

Opener = Callable[[urllib.request.Request], Any]


class SandboxError(RuntimeError):
    """A refusal or failure. Messages are fixed text."""


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_a: object, **_k: object) -> None:
        return None


def default_opener() -> Opener:
    opener = urllib.request.build_opener(_NoRedirect())

    def send(req: urllib.request.Request) -> Any:
        return opener.open(req, timeout=60)

    return send


def _json(opener: Opener, req: urllib.request.Request) -> dict[str, Any]:
    with opener(req) as resp:
        data = json.loads(resp.read(1048577))
    if not isinstance(data, dict):
        raise SandboxError("invalid response")
    return data


def exchange_token(opener: Opener, env: Mapping[str, str]) -> str:
    creds = {"client_id": env.get("GOOGLE_CLIENT_ID", ""), "client_secret": env.get("GOOGLE_CLIENT_SECRET", ""),
             "refresh_token": env.get("GOOGLE_REFRESH_TOKEN", ""), "grant_type": "refresh_token"}
    if not all(creds.values()):
        raise SandboxError("credential presence")
    req = urllib.request.Request(TOKEN_URL, data=urllib.parse.urlencode(creds).encode("ascii"), headers={
        "Accept": "application/json", "Content-Type": "application/x-www-form-urlencoded"})
    grant = _json(opener, req)
    token = grant.get("access_token")
    if (not isinstance(token, str) or not token or str(grant.get("token_type", "")).lower() != "bearer"
            or set(str(grant.get("scope", "")).split()) != {SCOPE}):
        raise SandboxError("token exchange")
    return token


def find_sandbox(opener: Opener, token: str) -> str:
    def get(url: str) -> dict[str, Any]:
        return _json(opener, urllib.request.Request(url, headers={"Authorization": f"Bearer {token}", "Accept": "application/json"}))

    about = get(ABOUT_URL + "?" + urllib.parse.urlencode({"fields": "user(permissionId)"}))
    identity = about["user"]["permissionId"]
    listing = get(dr.API + "?" + urllib.parse.urlencode({
        "q": f"name = '{SANDBOX_NAME}' and mimeType = '{pd.FOLDER_MIME}' and trashed = false",
        "spaces": "drive", "corpora": "user", "pageSize": 100,
        "fields": "nextPageToken,incompleteSearch,files(id,name,mimeType,trashed,ownedByMe,owners(permissionId),"
                  "capabilities(canListChildren,canAddChildren))"}))
    files = listing.get("files")
    if listing.get("nextPageToken") or listing.get("incompleteSearch") is not False or not isinstance(files, list) or len(files) != 1:
        raise SandboxError("sandbox lookup")
    f = files[0]
    caps = f.get("capabilities") or {}
    owners = f.get("owners") or []
    fid = f.get("id")
    if (not isinstance(fid, str) or f.get("name") != SANDBOX_NAME or f.get("mimeType") != pd.FOLDER_MIME
            or f.get("trashed") is not False or f.get("ownedByMe") is not True
            or not any(o.get("permissionId") == identity for o in owners)
            or caps.get("canListChildren") is not True or caps.get("canAddChildren") is not True):
        raise SandboxError("sandbox lookup")
    return fid


def check_containment(be: dw.WriteRestBackend, sandbox_id: str) -> None:
    """Refuse unless neither the sandbox nor any ancestor is the production mirror root."""
    current, seen = sandbox_id, set()
    for _ in range(MAX_DEPTH):
        if current == pd.DEFAULT_DRIVE_ROOT_ID or current in seen:
            raise SandboxError("containment")
        seen.add(current)
        parents = be.metadata(current).get("parents") or []
        if not parents:
            return
        if not isinstance(parents, list) or len(parents) != 1 or not isinstance(parents[0], str):
            raise SandboxError("containment")
        current = parents[0]
    raise SandboxError("containment")


def run_mutations(be: dw.WriteRestBackend, sandbox_id: str, run_name: str) -> int:
    """Create a run folder, upload, update, trash the file. Returns the number of verified mutations."""
    folder = be.mkdir(run_name, sandbox_id)
    v1, v2 = b"sandbox probe v1\n", b"sandbox probe v2, updated in place\n"
    fid = be.upload_bytes(v1, folder, "probe.txt")
    be.expect(fid, dw.md5_bytes(v1), folder, "probe.txt")
    be.update_bytes(fid, v2)
    be.expect(fid, dw.md5_bytes(v2), folder, "probe.txt")
    be.trash(fid)
    return 4


def main(env: Mapping[str, str] | None = None, opener: Opener | None = None) -> int:
    env = os.environ if env is None else env
    opener = opener or default_opener()
    stage = "credential presence"
    try:
        token = exchange_token(opener, env)
        stage = "sandbox lookup"
        sandbox = find_sandbox(opener, token)
        stage = "containment"
        be = dw.WriteRestBackend(token, opener)
        check_containment(be, sandbox)
        stage = "sandbox mutations"
        done = run_mutations(be, sandbox, "run-" + datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8])
    except dw.DriveWriteUncertain:
        print("Sandbox mutation test failed at: " + stage)
        print("Outcome uncertain: inspect the sandbox folder by hand; nothing outside it was addressed.")
        return 1
    except SandboxError as exc:
        print("Sandbox mutation test failed at: " + (str(exc) if str(exc) in STAGES else stage))
        return 1
    except Exception:  # noqa: BLE001 - fixed text only; never echo a token, ID or Drive message
        print("Sandbox mutation test failed at: " + stage)
        return 1
    print("Sandbox containment: verified (not the production mirror, not inside it)")
    print(f"Sandbox mutations: {done} verified (create folder, upload, update in place, trash file)")
    print("Production mirror touched: NO")
    return 0


if __name__ == "__main__":
    sys.exit(main())
