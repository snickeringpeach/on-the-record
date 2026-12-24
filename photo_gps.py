"""Takes GPS positions out of the JPEGs a build publishes (Dec 22 2026, on Liam's yes). The picture itself is not re-encoded.
build.py runs strip(SITE) last, then bare() on the Downtown Ledger's photos; the originals in the sibling projects are not touched. By hand: python3 photo_gps.py <folder>"""
import pathlib, re, sys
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


CLOCK = re.compile(rb"(?:19|20)\d\d[:-]\d\d[:-]\d\d[ T]\d\d:\d\d")


def bare(root):
    """Dec 24 2026: takes out the whole EXIF and XMP blocks of each JPEG here (exact time, camera, lens). The picture, its color profile and
    its brightness map stay as they are. Stops the build if a date with a clock time is left, or if a photo needs EXIF to stand upright."""
    n = 0
    for p in sorted(pathlib.Path(root).rglob("*")):
        if p.suffix.lower() not in (".jpg", ".jpeg"): continue
        b = p.read_bytes(); out, i, cut = [b[:2]], 2, 0
        with Image.open(p) as im: turn = im.getexif().get(274, 1)
        if turn != 1: sys.exit(f"build stopped: {p} is stored on its side (EXIF orientation {turn}); turn the picture itself first")
        while b[i] == 0xFF and b[i + 1] != 0xDA:
            e = i + 2 + int.from_bytes(b[i + 2:i + 4], "big"); seg = b[i:e]
            if seg[1] == 0xE1: cut += len(seg)
            else: out.append(seg)
            i = e
        new = b"".join(out) + b[i:]
        if CLOCK.search(new): sys.exit(f"build stopped: {p} still carries an exact time")
        if cut:
            k = new.find(b"MPF\0MM\0*")      # the index of the pictures in the file gives the first one's length
            if k >= 0:
                first = (len(b) if (s := b.find(b"\xff\xd8\xff", i)) < 0 else s) - cut
                at = k + 4 + _mp_entry(new[k + 4:]); new = new[:at + 4] + first.to_bytes(4, "big") + new[at + 8:]
            p.write_bytes(new); n += 1
    return n


def _mp_entry(t):
    """where the list of pictures starts in an MPF block (big-endian): tag B002's offset"""
    at = int.from_bytes(t[4:8], "big")
    for j in range(int.from_bytes(t[at:at + 2], "big")):
        r = t[at + 2 + 12 * j:at + 14 + 12 * j]
        if r[:2] == b"\xb0\x02": return int.from_bytes(r[8:12], "big")
    sys.exit("build stopped: a photo's picture index is not as expected")


if __name__ == "__main__": print(strip(sys.argv[1]), "photos stripped")
