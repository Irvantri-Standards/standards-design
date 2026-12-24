"""Export committed inspection inputs and their loose Git objects offline."""

import argparse
import hashlib
import os
import re
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

from .inspection_core import MAX_BYTES, Failure
from .local_git import Objects
from .local_trust import relative


class Export(Objects):
    """Reuse the validator's traversal and materialize only the objects it reads."""

    def __init__(self, root, commit, process):
        super().__init__(root, commit)
        self.process = process

    def read(self, object_id, required_kind):
        if len(object_id) != len(self.commit) or not re.fullmatch("[0-9a-f]+", object_id):
            raise Failure("IDENTITY")
        path = self.root / object_id[:2] / object_id[2:]
        if path.exists():
            return super().read(object_id, required_kind)
        self.process.stdin.write(object_id.encode("ascii") + b"\n")
        self.process.stdin.flush()
        stream = self.process.stdout
        fields = stream.readline(128).split()
        if len(fields) != 3 or fields[:2] != [object_id.encode(), required_kind.encode()]:
            raise Failure("IDENTITY")
        size = int(fields[2])
        if not 0 <= size <= MAX_BYTES:
            raise Failure("LIMIT")
        data = stream.read(size)
        if len(data) != size or stream.read(1) != b"\n":
            raise Failure("IDENTITY")
        raw = f"{required_kind} {size}\0".encode() + data
        if hashlib.new(self.algorithm, raw).hexdigest() != object_id:
            raise Failure("IDENTITY")
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(zlib.compress(raw))
        return super().read(object_id, required_kind)


def prepare(repository, commit, output, paths):
    if not re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", commit):
        raise Failure("IDENTITY")
    if os.path.lexists(output):
        raise FileExistsError
    with tempfile.TemporaryDirectory(dir=output.parent) as temporary:
        folder = Path(temporary) / "bundle"
        objects = folder / "objects"
        objects.mkdir(parents=True)
        command = ["git", "--no-lazy-fetch", "--no-replace-objects", "cat-file", "--batch"]
        with subprocess.Popen(command, cwd=repository, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
            source = Export(objects, commit, process)
            try:
                (folder / "commit").write_bytes(source.read(commit, "commit"))
                source.paths()
                for index, path in enumerate(paths):
                    (folder / f"blob-{index}").write_bytes(source.file(relative(path)))
            except BaseException:
                process.kill()
                raise
            finally:
                assert process.stdin is not None
                process.stdin.close()
            if process.wait():
                raise Failure("IDENTITY")
        folder.rename(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", type=Path)
    parser.add_argument("commit")
    parser.add_argument("output", type=Path)
    parser.add_argument("paths", nargs="+")
    args = parser.parse_args()
    try:
        prepare(args.repository, args.commit, args.output, args.paths)
    except (Failure, OSError, ValueError):
        print("Git preparation failed. Check the local commit, paths and new output directory.",
              file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
