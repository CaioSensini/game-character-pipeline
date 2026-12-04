"""Joins images into one sheet for review, each with a label in the corner.

    python contact_sheet.py frames/ --step 0.05 --out walk-side.jpg       frames of a clip, labelled with their time
    python contact_sheet.py views/ --names --out turnaround.jpg            views, labelled with their file names
    python contact_sheet.py frames/ --step 0.02 --every 2 --cols 8 --out slash.jpg

The sheet is at most 1600 px on its long side, because a critic reads one reduced sheet better than twenty frames.
Needs Pillow (pip install pillow).
"""
import argparse
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

KINDS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def font(size):
    try:
        return ImageFont.load_default(size)
    except TypeError:  # Pillow before 10.1 has one fixed size
        return ImageFont.load_default()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path, help="a folder of images, read in name order")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--step", type=float, help="seconds between consecutive images; labels become times")
    parser.add_argument("--start", type=float, default=0.0, help="time of the first image")
    parser.add_argument("--every", type=int, default=1, help="keep one image in every N")
    parser.add_argument("--names", action="store_true", help="label with the file name instead of the time")
    parser.add_argument("--cols", type=int, help="images per row (default: as square as possible)")
    parser.add_argument("--max", type=int, default=1600, help="long side of the sheet, in pixels")
    parser.add_argument("--gap", type=int, default=4)
    args = parser.parse_args()

    files = sorted(p for p in args.source.iterdir() if p.suffix.lower() in KINDS)
    if not files:
        sys.exit(f"No images in {args.source}")
    picked = list(enumerate(files))[:: max(1, args.every)]

    first = Image.open(picked[0][1])
    cols = args.cols or math.ceil(math.sqrt(len(picked) * first.height / first.width))
    cols = max(1, min(cols, len(picked)))
    rows = math.ceil(len(picked) / cols)
    # Every image gets the same cell; the cell is as large as the limit allows.
    scale = min(
        (args.max - args.gap * (cols + 1)) / (cols * first.width),
        (args.max - args.gap * (rows + 1)) / (rows * first.height),
        1.0,
    )
    w, h = max(1, round(first.width * scale)), max(1, round(first.height * scale))
    sheet = Image.new("RGB", (cols * w + args.gap * (cols + 1), rows * h + args.gap * (rows + 1)), (24, 24, 28))
    draw = ImageDraw.Draw(sheet)
    letters = font(max(10, h // 14))

    for place, (index, path) in enumerate(picked):
        image = Image.open(path).convert("RGB")
        # An image of another shape keeps its proportions, centred in its cell. A smaller one is never enlarged,
        # so a game-size view stays at its real pixels.
        fit = min(w / image.width, h / image.height, 1.0)
        image = image.resize((max(1, round(image.width * fit)), max(1, round(image.height * fit))), Image.LANCZOS)
        x = args.gap + (place % cols) * (w + args.gap)
        y = args.gap + (place // cols) * (h + args.gap)
        sheet.paste(image, (x + (w - image.width) // 2, y + (h - image.height) // 2))
        if args.names or args.step is None:
            label = path.stem
        else:
            label = f"{args.start + index * args.step:.2f}s"
        box = draw.textbbox((x + 4, y + 3), label, font=letters)
        draw.rectangle((box[0] - 3, box[1] - 2, box[2] + 3, box[3] + 2), fill=(0, 0, 0))
        draw.text((x + 4, y + 3), label, fill=(255, 255, 255), font=letters)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.out, quality=90)
    print(f"{args.out}: {len(picked)} images, {cols} x {rows}, {sheet.width} x {sheet.height} px")


if __name__ == "__main__":
    main()
