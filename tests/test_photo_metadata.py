from workshop.tools import photo_metadata as pm
from workshop.tools.check_pictures import problems as picture_problems


def segment(marker, body):
    return bytes([0xFF, marker]) + (len(body) + 2).to_bytes(2, "big") + body


def exif(orientation=1, order=b"MM"):
    big = order == b"MM"
    n = lambda v, k: v.to_bytes(k, "big" if big else "little")
    entry = n(0x0112, 2) + n(3, 2) + n(1, 4) + n(orientation, 2) + b"\0\0"
    tiff = order + n(42, 2) + n(8, 4) + n(1, 2) + entry + n(0, 4)
    return segment(0xE1, b"Exif\0\0" + tiff)


SCAN = segment(0xDA, b"\x01\x02") + b"compressed pixels\xff\xd9"
JFIF = segment(0xE0, b"JFIF\0\x01\x01\0\0\x01\0\x01\0\0")
QUANT = segment(0xDB, b"\0" + bytes(64))


def jpeg(*headers):
    return b"\xff\xd8" + b"".join(headers) + SCAN


def test_strip_drops_exif_and_xmp_and_keeps_the_rest_byte_for_byte():
    xmp = segment(0xE1, b"http://ns.adobe.com/xap/1.0/\0<x:xmpmeta exif:GPSLatitude='1'/>")
    data = jpeg(JFIF, exif(), xmp, QUANT)
    assert pm.has_metadata(data) and pm.orientation(data) == 1
    clean = pm.strip(data)
    assert clean == jpeg(JFIF, QUANT)
    assert not pm.has_metadata(clean) and pm.orientation(clean) is None


def test_orientation_reads_both_byte_orders():
    assert pm.orientation(jpeg(exif(6, b"MM"))) == 6
    assert pm.orientation(jpeg(exif(8, b"II"))) == 8


def test_problems_flags_strips_skips_vendor_and_refuses_a_turned_photo(tmp_path):
    (tmp_path / "images").mkdir()
    (tmp_path / "vendor").mkdir()
    (tmp_path / "images" / "a.jpg").write_bytes(jpeg(JFIF, exif()))
    (tmp_path / "images" / "turned.JPG").write_bytes(jpeg(exif(6)))
    (tmp_path / "images" / "clean.jpg").write_bytes(jpeg(JFIF))
    (tmp_path / "vendor" / "theirs.jpg").write_bytes(jpeg(exif()))
    found = pm.problems(tmp_path)
    assert sorted(f.split(":")[0].rsplit("/", 1)[1] for f in found) == ["a.jpg", "turned.JPG"]
    found = pm.problems(tmp_path, fix=True)
    assert len(found) == 1 and "orientation 6" in found[0]
    assert (tmp_path / "images" / "a.jpg").read_bytes() == jpeg(JFIF)
    assert pm.has_metadata((tmp_path / "vendor" / "theirs.jpg").read_bytes())


def test_check_pictures_fails_on_a_photo_with_metadata(tmp_path):
    (tmp_path / "images").mkdir()
    (tmp_path / "images" / "shut.jpg").write_bytes(jpeg(JFIF, exif()))
    (tmp_path / "README.md").write_text("# B\n\n![Shut](images/shut.jpg)\n")
    out = picture_problems(tmp_path)
    assert len(out) == 1 and "EXIF/XMP" in out[0]
