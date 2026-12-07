"""Validate a Unity Gzip WebGL build with Decompression Fallback enabled."""

import argparse
import gzip
import hashlib
import json
import re
from pathlib import Path


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def inspect_build(root):
    html = (root / "index.html").read_text(encoding="utf-8")
    paths = {}
    for key, suffix in {
        "dataUrl": ".data.unityweb",
        "frameworkUrl": ".framework.js.unityweb",
        "codeUrl": ".wasm.unityweb",
    }.items():
        reference = re.search(rf'\b{key}:\s*buildUrl\s*\+\s*"/([^"/]+)"', html)
        if not reference or not reference[1].endswith(suffix):
            raise ValueError(f"Invalid or missing {key} in index.html")
        paths[key] = root / "Build" / reference[1]

    loader = re.search(r'loaderUrl\s*=\s*buildUrl\s*\+\s*"/([^"/]+\.loader\.js)"', html)
    if not loader or not (root / "Build" / loader[1]).stat().st_size:
        raise ValueError("WebGL loader is missing")

    for key, path in paths.items():
        with gzip.open(path, "rb") as resource:
            header = resource.read(16)
            unpacked = len(header)
            while chunk := resource.read(1024 * 1024):
                unpacked += len(chunk)
        if unpacked < 1024:
            raise ValueError(f"Unexpectedly small Unity resource: {path.name}")
        if key == "codeUrl" and not header.startswith(b"\x00asm\x01\x00\x00\x00"):
            raise ValueError("WebAssembly magic or version mismatch")
        if key == "dataUrl" and not header.startswith(b"UnityWebData1.0"):
            raise ValueError("Unity game data signature mismatch")

    return [
        {"path": path.relative_to(root).as_posix(),
         "bytes": path.stat().st_size,
         "sha256": digest(path)}
        for path in sorted(root.rglob("*"))
        if path.is_file() and ".git" not in path.relative_to(root).parts
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--manifest", type=Path)
    args = parser.parse_args()
    files = inspect_build(args.root)
    report = json.dumps(files, indent=2)
    print(report)
    if args.manifest:
        args.manifest.write_text(report + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
