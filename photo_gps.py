"""Takes GPS positions out of the JPEGs a build publishes (Dec 22 2026, on Liam's yes). The picture itself is not re-encoded.
build.py runs strip(SITE) last; the originals in the sibling projects are not touched. By hand: python3 photo_gps.py <folder>"""
import pathlib, sys
from PIL import Image
GPS = 34853


def has_gps(p):
    with Image.open(p) as i: return GPS in i.getexif()


def strip(root):
    n = 0
    for p in sorted(pathlib.Path(root).rglob("*")):
        if p.suffix.lower() not in (".jpg", ".jpeg") or not has_gps(p): continue
        with Image.open(p) as i: old, x = i.info["exif"], i.getexif()
        x.pop(GPS, None); new = x.tobytes()
        seg = lambda e: (len(e) + 2).to_bytes(2, "big") + e
        b = p.read_bytes(); out = b.replace(seg(old), seg(new), 1)
        p.write_bytes(out)
        if has_gps(p):
            p.write_bytes(b); sys.exit(f"build stopped: could not take the GPS position out of {p}")
        n += 1
    return n


if __name__ == "__main__": print(strip(sys.argv[1]), "photos stripped")
