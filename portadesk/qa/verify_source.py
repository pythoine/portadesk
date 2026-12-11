"""Validate the authoritative source-root-relative manifest without Qt."""
from hashlib import sha256
from pathlib import Path, PurePosixPath
import re


def verify(root: Path) -> int:
    manifest = root / 'portadesk/SOURCE_MANIFEST.sha256'
    expected = {}
    for line in manifest.read_text(encoding='utf-8').splitlines():
        digest, sep, name = line.partition('  ')
        path = PurePosixPath(name)
        if (not sep or not re.fullmatch('[0-9a-f]{64}', digest) or not name
                or path.is_absolute() or '\\' in name or '..' in path.parts
                or path.as_posix() != name or name in expected):
            raise ValueError(f'Invalid manifest entry: {line!r}')
        expected[name] = digest
    actual = {}
    for path in root.rglob('*'):
        if any(part in {'__pycache__', '.git'} for part in path.relative_to(root).parts):
            continue
        if path.is_symlink():
            raise ValueError(f'Symlink in source: {path}')
        if path.is_file() and path != manifest and path.suffix not in {'.pyc', '.pyo'}:
            actual[path.relative_to(root).as_posix()] = sha256(path.read_bytes()).hexdigest()
    if expected.keys() != actual.keys():
        raise ValueError(f'Missing or unlisted paths: {expected.keys() ^ actual.keys()}')
    for name, digest in actual.items():
        if expected[name] != digest:
            raise ValueError(f'Checksum mismatch: {name}')
    return len(actual)


if __name__ == '__main__':
    print(f'Verified {verify(Path(__file__).resolve().parents[2])} source files.')
