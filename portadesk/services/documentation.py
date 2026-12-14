# PortaDesk
# SPDX-License-Identifier: GPL-3.0-or-later
"""Resolve the root public README; stage runtime-only copies for frozen bundles."""
from pathlib import Path
from hashlib import sha256
from tempfile import NamedTemporaryFile
import os


def resolve_readme(package_root: Path) -> Path:
    """The only documentation source is README.md beside the package directory."""
    path = package_root.parent / "README.md"
    if path.is_file():
        return path.resolve()
    raise FileNotFoundError(f"The PortaDesk root README could not be found: {path}")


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
