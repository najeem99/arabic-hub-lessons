#!/usr/bin/env python3
"""Add Gemini pictures to the Verbs & nouns page (#words): trim, square, 400x400 WebP in docs/pics/words/, recorded in data/word_pics.json.

  python3 scripts/add_word_pics.py IMAGE ARABIC [IMAGE ARABIC ...]

ARABIC is the word's headword exactly as in data/vocab.json ("ar"). IMAGE is one panel (a 2x2 Gemini sheet cut
into its 4 panels first, e.g. by the browser helper described in CLAUDE.md section 5). Then run build.py.
"""
import json, os, re, sys, unicodedata
from PIL import Image, ImageChops

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "data", "word_pics.json")
VOCAB = os.path.join(ROOT, "data", "vocab.json")
SIZE = 400

def trim(im):
    """Cut away plain black, white or frame-coloured borders (screen background, gutters and frames of the 2x2 sheet)."""
    for bg in ((0, 0, 0), (255, 255, 255), "corner", "corner"):
        if bg == "corner":
            bg = im.getpixel((2, 2))
        diff = ImageChops.difference(im, Image.new("RGB", im.size, bg)).convert("L").point(lambda v: 255 if v > 28 else 0)
        box = diff.getbbox()
        if box:
            im = im.crop(box)
    return im

def square(im):
    w, h = im.size; m = min(w, h)
    return im.crop(((w - m) // 2, (h - m) // 2, (w - m) // 2 + m, (h - m) // 2 + m))

def main(a):
    V = {e["ar"]: e for e in json.load(open(VOCAB, encoding="utf-8"))}
    db = json.load(open(DB, encoding="utf-8")) if os.path.exists(DB) else {}
    os.makedirs(os.path.join(ROOT, "docs", "pics", "words"), exist_ok=True)
    for path, ar in zip(a[0::2], a[1::2]):
        if ar not in V:
            sys.exit(f"not a headword in vocab.json: {ar}")
        e = V[ar]
        slug = f"{e['k']}-" + re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", e["ten"].lower()).encode("ascii", "ignore").decode()).strip("-")
        if any(f == slug + ".webp" and k != ar for k, f in db.items()):
            slug += "-2"
        im = square(trim(Image.open(path).convert("RGB"))).resize((SIZE, SIZE), Image.LANCZOS)
        out = os.path.join(ROOT, "docs", "pics", "words", slug + ".webp")
        im.save(out, "WEBP", quality=72, method=6)
        db[ar] = slug + ".webp"
        print(ar, e["en"], "->", slug + ".webp", os.path.getsize(out) // 1024, "KB")
    json.dump(dict(sorted(db.items(), key=lambda x: x[1])), open(DB, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    if len(sys.argv) < 3 or len(sys.argv) % 2 == 0:
        sys.exit(__doc__)
    main(sys.argv[1:])
