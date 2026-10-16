"""Contact sheet of the palette-G set: py -3 -B contact_sheet.py <out.png> key1 key2 ... (keys as in out/<key>.G.png)."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parents[1] / "out"
dest, keys = Path(sys.argv[1]), sys.argv[2:]
COLS, CELL_W, PAD, LAB = 2, 1500, 40, 56
ims = [(k, Image.open(OUT / f"{k}.G.png").convert("RGB")) for k in keys]
cells = []
for k, im in ims:
    s = CELL_W / im.width
    cells.append((k, im.resize((CELL_W, round(im.height * s)), Image.LANCZOS)))
rows = [cells[i:i + COLS] for i in range(0, len(cells), COLS)]
heights = [max(c[1].height for c in r) + LAB for r in rows]
sheet = Image.new("RGB", (COLS * (CELL_W + PAD) + PAD, sum(heights) + PAD * (len(rows) + 1)), "white")
d = ImageDraw.Draw(sheet)
try:
    font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 34)
except OSError:
    font = ImageFont.load_default()
y = PAD
for r, h in zip(rows, heights):
    for j, (k, im) in enumerate(r):
        x = PAD + j * (CELL_W + PAD)
        d.text((x, y), k.replace("_g", "").replace("_h", ""), fill="black", font=font)
        sheet.paste(im, (x, y + LAB))
        d.rectangle([x - 1, y + LAB - 1, x + CELL_W, y + LAB + im.height], outline="#999999", width=2)
    y += h + PAD
sheet.save(dest)
print(dest, sheet.size)
