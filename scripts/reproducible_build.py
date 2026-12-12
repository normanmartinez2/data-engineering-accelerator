"""Deterministic source archives: canonical UTF-8 text, stored ZIP entries, fixed metadata.

Only known source types are normalized; binary assets are never rewritten. Using
ZIP_STORED avoids compressor/version differences. No environment/cloud access.
"""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import PurePosixPath
from zipfile import ZipFile, ZipInfo, ZIP_STORED
import os
import re

TEXT_SUFFIXES = {'.py', '.sql'}


def canonical_bytes(data, name):
    if PurePosixPath(name).suffix in TEXT_SUFFIXES:
        return data.decode('utf-8').replace('\r\n', '\n').replace('\r', '\n').encode('utf-8')
    return data


def timestamp():
    value = os.environ.get('SOURCE_DATE_EPOCH', '315532800')
    if not re.fullmatch(r'[0-9]{1,10}', value):
        raise ValueError('SOURCE_DATE_EPOCH must be integer UTC seconds in ZIP range')
    epoch = int(value)
    if not 315532800 <= epoch <= 4354819198:
        raise ValueError('SOURCE_DATE_EPOCH outside supported ZIP range')
    dt = datetime.fromtimestamp(epoch - epoch % 2, timezone.utc)
    if not 1980 <= dt.year <= 2107:
        raise ValueError('SOURCE_DATE_EPOCH outside ZIP range')
    return (dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second)


def package(output, files):
    entries = sorted(files, key=lambda x: x[1])
    names = set()
    stamp = timestamp()
    with ZipFile(output, 'w', compression=ZIP_STORED) as archive:
        for path, name in entries:
            p = PurePosixPath(name)
            if not name or p.is_absolute() or '..' in p.parts or '\\' in name or ':' in name or p.as_posix() != name or name.casefold() in names:
                raise ValueError(f'Unsafe or duplicate ZIP entry: {name}')
            names.add(name.casefold())
            info = ZipInfo(name, stamp)
            info.compress_type = ZIP_STORED
            info.create_system = 3  # identical Unix metadata on Windows/Linux
            info.external_attr = 0o100644 << 16
            info.create_version = 20
            info.extract_version = 20
            archive.writestr(info, canonical_bytes(path.read_bytes(), name))


def archive_content(path):
    """Manifest of canonical entry content, independent of compression and metadata."""
    with ZipFile(path) as archive:
        names = archive.namelist()
        if len(set(names)) != len(names):
            raise ValueError('Duplicate ZIP entry')
        return {name: sha256(canonical_bytes(archive.read(name), name)).hexdigest() for name in sorted(names)}
