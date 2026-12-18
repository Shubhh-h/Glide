# SPDX-License-Identifier: GPL-3.0-only
"""Build a self-extracting source installer with no architecture-specific binaries."""

import base64
import hashlib
import io
import sys
import tarfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
artifact = Path(sys.argv[1] if len(sys.argv) > 1 else "Glide-Linux.run")
payload = io.BytesIO()
with tarfile.open(fileobj=payload, mode="w") as archive:
    for name in (
        "glide.py",
        "glide.svg",
        "setup.sh",
        "engine_setup.py",
        "install.sh",
        "uninstall.sh",
        "README.md",
        "LICENSE",
    ):
        blob = (root / name).read_bytes()
        info = tarfile.TarInfo(name)
        info.size = len(blob)
        info.mode = 0o755 if name.endswith(".sh") else 0o644
        archive.addfile(info, io.BytesIO(blob))
import gzip

data = gzip.compress(payload.getvalue(), mtime=0)
artifact.write_text(
    """#!/usr/bin/env bash
# Glide source installer. SPDX-License-Identifier: GPL-3.0-only
set -euo pipefail
if (( EUID == 0 )); then echo 'Run without sudo.' >&2; exit 1; fi
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
sed '1,/^__GLIDE_DATA__$/d' "$0" | base64 -d > "$tmp/source.tar.gz"
echo 'HASH  source.tar.gz' | (cd "$tmp" && sha256sum -c -)
tar -xzf "$tmp/source.tar.gz" -C "$tmp"
if [[ ${1:-} == --uninstall ]]; then
    bash "$tmp/uninstall.sh"
else
    bash "$tmp/install.sh" "$@"
fi
exit 0
__GLIDE_DATA__
""".replace("HASH", hashlib.sha256(data).hexdigest())
    + base64.encodebytes(data).decode()
)
artifact.chmod(0o755)
