from pathlib import Path
from PIL import Image, ImageOps, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
IMAGES_DIR = ROOT / "output" / "images"
OUT_PATH = ROOT / "output" / "preview_sheet.png"

def main():
    files = sorted(IMAGES_DIR.glob("*.png"))[:25]
    if not files:
        raise FileNotFoundError("No generated PNGs found in output/images")

    thumbs = []
    for path in files:
        img = Image.open(path).convert("RGBA")
        img = ImageOps.contain(img, (300, 300))
        box = Image.new("RGBA", (320, 360), (18, 20, 28, 255))
        x = (320 - img.width) // 2
        box.alpha_composite(img, (x, 10))
        draw = ImageDraw.Draw(box)
        draw.text((16, 320), path.stem, fill=(235, 235, 235, 255))
        thumbs.append(box)

    cols = 5
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * 320, rows * 360), (10, 12, 18, 255))

    for i, thumb in enumerate(thumbs):
        x = (i % cols) * 320
        y = (i // cols) * 360
        sheet.alpha_composite(thumb, (x, y))

    sheet.save(OUT_PATH)
    print(f"Saved preview sheet to {OUT_PATH}")

if __name__ == "__main__":
    main()
