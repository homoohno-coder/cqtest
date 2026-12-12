#!/usr/bin/env python3
"""
Turn the studio's Dropbox folder ("for website") into the web images index.html expects.

  python3 scripts/prepare_images.py "/path/to/for website" ./img

Needs Pillow (pip install pillow). Handles the 150-300 MB TIFFs.
Output per image: full size (2400 px long edge, JPEG q86) and a thumbnail (900 px, q82).
Exhibition folders become img/exhibitions/<slug>/01.jpg, thumb-01.jpg ... in filename order.
"""
import sys, re
from pathlib import Path
from PIL import Image, ImageOps

Image.MAX_IMAGE_PIXELS = None

# source file name starts with ... -> (output folder, slug)
WORKS = {
    "Crystal Town": ("paintings", "crystal-town"),
    "Aerial!": ("paintings", "aerial"),
    "And Yer Gunna Find out Hell is Cold": ("paintings", "hell-is-cold"),
    "Yew Kno Tha Sun Is In Yew Eyes": ("paper", "sun-in-yew-eyes"),
    "Now Tha Sky Could Be Blue": ("paper", "sky-could-be-blue"),
    "Wicked Little Town": ("paper", "wicked-little-town"),
    "Yew Kno Yew Can Follow My Voice": ("paper", "follow-my-voice"),
    "I Have Loved, And I Have Lost": ("paper", "loved-and-lost"),
}
# Dropbox sub-folder name starts with ... -> slug
EXHIBITIONS = {
    "Now We're There": "lacma-2026",
    "The Ground Glows Black": "hauser-wirth-la-2026",
    "Living in the Wake": "kistefos-2025",
    "In The Shadow of Burning Light": "gammel-strand-2024",
    "Collapsed Time": "hamburger-bahnhof-2023",
    "The Milk of Dreams": "venice-2022",
}
EXTS = {".tif", ".tiff", ".jpg", ".jpeg", ".png"}


def save(src: Path, out_full: Path, out_thumb: Path):
    out_full.parent.mkdir(parents=True, exist_ok=True)
    out_thumb.parent.mkdir(parents=True, exist_ok=True)
    im = ImageOps.exif_transpose(Image.open(src))
    if im.mode not in ("RGB", "L"):
        im = im.convert("RGB")
    for path, edge, q in ((out_full, 2400, 86), (out_thumb, 900, 82)):
        c = im.copy()
        c.thumbnail((edge, edge), Image.LANCZOS)
        c.save(path, "JPEG", quality=q, optimize=True, progressive=True)
    print("ok", src.name[:60], "->", out_full)


def main(src_dir, out_dir):
    src, out = Path(src_dir), Path(out_dir)
    for f in sorted(src.iterdir()):
        if f.is_file() and f.suffix.lower() in EXTS:
            for prefix, (folder, slug) in WORKS.items():
                if f.name.startswith(prefix):
                    save(f, out / folder / f"{slug}.jpg", out / f"{folder}-thumb" / f"{slug}.jpg")
                    break
            else:
                print("skip (no match):", f.name)
        elif f.is_dir():
            slug = next((s for p, s in EXHIBITIONS.items() if f.name.replace("’", "'").startswith(p)), None)
            if not slug:
                print("skip folder:", f.name)
                continue
            files = sorted(x for x in f.iterdir() if x.suffix.lower() in EXTS)
            for i, x in enumerate(files, 1):
                n = f"{i:02d}"
                save(x, out / "exhibitions" / slug / f"{n}.jpg", out / "exhibitions" / slug / f"thumb-{n}.jpg")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
