# PortaDesk
# SPDX-License-Identifier: GPL-3.0-or-later
"""Resolve the canonical public README; stage an identical durable copy for bundles."""
from pathlib import Path
from hashlib import sha256
from tempfile import NamedTemporaryFile
import os


def resolve_readme(launcher_root: Path, package_root: Path) -> Path:
    for path in (launcher_root / "README.md", package_root.parent / "README.md", package_root / "docs" / "README.md"):
        if path.is_file():
            return path.resolve()
    raise FileNotFoundError("The PortaDesk public README could not be found.")


def stage_readme(source: Path, cache: Path, icon: Path | None = None) -> Path:
    data = source.read_bytes()
    icon_data = icon.read_bytes() if icon is not None else None
    digest = sha256(data + (icon_data or b"")).hexdigest()
    directory = cache / digest
    directory.mkdir(parents=True, exist_ok=True)
    destination = directory / "README.md"
    if icon_data is not None:
        logo = directory / "portadesk/assets/icons/portadesk.png"
        logo.parent.mkdir(parents=True, exist_ok=True)
        _write_if_changed(logo, icon_data)
    _write_if_changed(destination, data)
    return destination


def _write_if_changed(destination: Path, data: bytes) -> None:
    if destination.is_file() and destination.read_bytes() == data:
        return
    temporary = None
    try:
        with NamedTemporaryFile(dir=destination.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(data)
        os.replace(temporary, destination)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
