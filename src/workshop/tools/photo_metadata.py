"""Photos go into this public repo without metadata: a phone writes where a photo was taken (GPS) into it.

    ws-photo-metadata [--strip] PATH ...

Lists every JPEG under each PATH that carries EXIF or XMP (JPEG APP1 segments) and exits 1. ``vendor/``
is skipped: other people's files stay exactly as downloaded. ``--strip`` removes those segments in place.
The pixels are untouched: the compressed image data is copied byte for byte. A photo whose EXIF says to
turn it on display (orientation other than 1) is not stripped, since it would then show turned; save it
upright first.

``ws-check-pictures`` runs the same check on every project, so ``check.sh`` and CI fail on such a photo.
"""
import sys
from pathlib import Path

SUFFIXES = {'.jpg', '.jpeg'}
APP1 = 0xE1


def _segments(data):
    """Yield (marker, start, end) for each header segment before the image data."""
    if data[:2] != b'\xff\xd8':
        raise ValueError('not a JPEG')
    i = 2
    while i + 4 <= len(data):
        if data[i] != 0xFF:
            raise ValueError(f'broken JPEG header at byte {i}')
        marker = data[i + 1]
        if marker == 0xDA:  # start of scan: the image data follows
            return
        end = i + 2 + int.from_bytes(data[i + 2:i + 4], 'big')
        yield marker, i, end
        i = end


def orientation(data):
    """The EXIF orientation tag (1 = upright), or None if there is none."""
    for marker, start, end in _segments(data):
        body = data[start + 4:end]
        if marker != APP1 or not body.startswith(b'Exif\0\0'):
            continue
        tiff = body[6:]
        order = 'little' if tiff[:2] == b'II' else 'big'
        ifd = int.from_bytes(tiff[4:8], order)
        for k in range(int.from_bytes(tiff[ifd:ifd + 2], order)):
            entry = tiff[ifd + 2 + 12 * k:ifd + 14 + 12 * k]
            if int.from_bytes(entry[:2], order) == 0x0112:
                return int.from_bytes(entry[8:10], order)
    return None


def has_metadata(data):
    return any(marker == APP1 for marker, _, _ in _segments(data))


def strip(data):
    """The JPEG without its APP1 (EXIF, XMP) segments."""
    out, last = bytearray(data[:2]), 2
    for marker, start, end in _segments(data):
        if marker != APP1:
            out += data[start:end]
        last = end
    return bytes(out + data[last:])


def photos(path):
    path = Path(path)
    files = [path] if path.is_file() else sorted(p for p in path.rglob('*') if p.is_file())
    return [p for p in files if p.suffix.lower() in SUFFIXES and 'vendor' not in p.parts[len(path.parts):]]


def problems(path, fix=False):
    out = []
    for p in photos(path):
        data = p.read_bytes()
        try:
            if not has_metadata(data):
                continue
            if fix and orientation(data) in (None, 1):
                p.write_bytes(strip(data))
                print(f'stripped {p}')
            elif fix:
                out.append(f'{p}: EXIF says to turn it (orientation {orientation(data)}); save it upright, then strip')
            else:
                out.append(f'{p}: carries EXIF/XMP, which can hold where it was taken (ws-photo-metadata --strip {p})')
        except ValueError as e:
            out.append(f'{p}: {e}')
    return out


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    fix = '--strip' in args
    paths = [a for a in args if a != '--strip'] or ['.']
    found = [x for a in paths for x in problems(a, fix)]
    print('\n'.join(found) if found else f'photos carry no metadata: {", ".join(paths)}')
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main())
