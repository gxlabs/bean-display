"""Draws the display's screen as `bean-display.yaml` lays it out, 200x200 in black and white,
and a picture of it on a desk-sized device, to see a layout without flashing one.

    python mockup/render.py    # writes mockup/screen.png, device.png and on-product.jpg
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
# The board's product photos and the layouts laid over them: kept out of this folder, which is
# published. Absent in the published copy, where only the drawn pictures are made.
PHOTOS = HERE.parent.parent / "display-photos"
FONTS = HERE.parent / ".esphome" / "font"  # where ESPHome keeps the Inter it downloads
W = H = 200
ICON = 40

BAGS = [
    ("Monarch", "Onyx", "espresso", [("Grind", "15"), ("Dose", "19.5 g"), ("Yield", "30 g"), ("Ratio", "1:1.5")]),
    ("Congo Kivu", "Sey", "v60", [("Grind", "24"), ("Dose", "18 g"), ("Water", "300 mL"), ("Ratio", "1:16.7")]),
]


def font(weight: int, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / f"Inter@{weight}@False@v1.ttf"), size)


def screen(page: int = 0, scale: int = 1) -> Image.Image:
    """The same numbers as the display lambda in bean-display.yaml, `scale` times as large."""
    k = scale
    image = Image.new("1", (W * k, H * k), 1)
    d = ImageDraw.Draw(image)
    d.fontmode = "1"  # no grays: the panel has none
    bean, roaster, method, stats = BAGS[page]
    # The method's picture, top right, its top level with the bean's name (as the widget has it).
    icon = Image.open(HERE.parent / "icons" / f"{method}.png").resize((ICON * k, ICON * k), Image.LANCZOS)
    image.paste(0, ((W - 10 - ICON) * k, 10 * k), icon.point(lambda p: 255 if p > 110 else 0).convert("1"))
    title = font(700, 26 * k)
    if d.textlength(bean, font=title) > (W - 26 - ICON) * k:
        title = font(700, 20 * k)
    d.text((10 * k, 8 * k), bean, font=title, fill=0)
    d.text((10 * k, 40 * k), roaster, font=font(400, 17 * k), fill=0)
    d.line((10 * k, 68 * k, (W - 10) * k, 68 * k), fill=0, width=k)
    for i, (label, value) in enumerate(stats[:4]):
        x, y = (10 + (i % 2) * 96) * k, (78 + (i // 2) * 56) * k
        number, _, unit = value.partition(" ")
        d.text((x, y), number, font=font(700, 30 * k), fill=0)
        if unit:
            after = x + d.textlength(number, font=font(700, 30 * k)) + 3 * k
            d.text((after, y + 13 * k), unit, font=font(400, 15 * k), fill=0)
        d.text((x + k, y + 34 * k), label, font=font(400, 14 * k), fill=0)
    for i in range(len(BAGS)):
        x = (W // 2 + (i * 2 - (len(BAGS) - 1)) * 6) * k
        box = (x - 3 * k, (H - 9) * k, x + 3 * k, (H - 3) * k)
        d.ellipse(box, fill=0) if i == page else d.ellipse(box, outline=0, width=k)
    return image


def on_product(page: int = 0) -> Image.Image:
    """The screen on Waveshare's own photo of the board in its case with a blank panel
    (`product-blank.jpg`, from its product page), the layout laid over the panel as ink."""
    photo = Image.open(PHOTOS / "product-blank.jpg").convert("RGB")
    left, top, right, bottom = 291, 266, 528, 503  # the panel's window in that photo
    inset = 7  # the panel's own margin inside its window
    box = (left + inset, top + inset, right - inset, bottom - inset)
    side = min(box[2] - box[0], box[3] - box[1])
    ink = screen(page, scale=6).convert("L").resize((side, side), Image.LANCZOS)
    # Ink is dark gray, never black, and the paper keeps the photo's own tone.
    ink = ink.point(lambda p: 255 - int((255 - p) * 0.82))
    from PIL import ImageChops

    patch = photo.crop((box[0], box[1], box[0] + side, box[1] + side))
    photo.paste(ImageChops.multiply(patch, ink.convert("RGB")), (box[0], box[1]))
    return photo


def _perspective(quad: list[tuple[float, float]], side: int) -> list[float]:
    """Pillow's eight numbers that map a picture's point to the square's (0..side) point
    showing there, for a square drawn into `quad` (top-left, top-right, bottom-right,
    bottom-left)."""
    square = [(0, 0), (side, 0), (side, side), (0, side)]
    rows, right = [], []
    for (x, y), (u, v) in zip(quad, square, strict=True):
        rows.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        rows.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        right += [u, v]
    # Gaussian elimination, so the mockup needs nothing but Pillow.
    n = 8
    for column in range(n):
        pivot = max(range(column, n), key=lambda r: abs(rows[r][column]))
        rows[column], rows[pivot] = rows[pivot], rows[column]
        right[column], right[pivot] = right[pivot], right[column]
        for r in range(n):
            if r != column:
                factor = rows[r][column] / rows[column][column]
                rows[r] = [a - factor * b for a, b in zip(rows[r], rows[column], strict=True)]
                right[r] -= factor * right[column]
    return [right[i] / rows[i][i] for i in range(n)]


def on_angled_product(page: int = 0) -> Image.Image:
    """The screen on the seller's three-quarter photo of the board in its case
    (`product-angle.jpg`): what its panel showed is smoothed away to bare paper, and the
    layout is laid over it in perspective."""
    from PIL import ImageChops, ImageFilter

    photo = Image.open(PHOTOS / "product-angle.jpg").convert("RGB")
    # The panel's corners in that photo, as its picture's top-left, top-right, bottom-right
    # and bottom-left: it sits turned a quarter-turn's half to the right.
    quad = [(610, 181), (963, 480), (621, 797), (286, 475)]
    mask = Image.new("L", photo.size, 0)
    ImageDraw.Draw(mask).polygon(quad, fill=255)
    mask = mask.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    # Bare paper: one even tone, the panel's own (its median), in place of what it showed.
    inside = [p for p, m in zip(photo.get_flattened_data(), mask.get_flattened_data(), strict=True) if m > 250]
    tone = tuple(sorted(c[i] for c in inside)[len(inside) * 9 // 10] for i in range(3))
    paper = Image.new("RGB", photo.size, tone)
    side = 1200
    ink = screen(page, scale=6).convert("L")
    # A margin, as the panel keeps inside its window.
    framed = Image.new("L", (side + 80, side + 80), 255)
    framed.paste(ink, (40, 40))
    ink = framed.transform(photo.size, Image.PERSPECTIVE, _perspective(quad, side + 80), Image.BICUBIC, fillcolor=255)
    ink = ink.point(lambda p: 255 - int((255 - p) * 0.8))
    photo.paste(ImageChops.multiply(paper, ink.convert("RGB")), (0, 0), mask)
    return photo


def device(shot: Image.Image, scale: int = 3) -> Image.Image:
    """The screen in a white case, enlarged, on paper-gray glass."""
    side, bezel = W * scale, 26
    canvas = Image.new("RGB", (side + bezel * 2 + 80, side + bezel * 2 + 110), "#e9e6e1")
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((40, 40, 40 + side + bezel * 2, 40 + side + bezel * 2 + 30), 28, fill="#fbfaf8", outline="#cfcac2", width=2)
    glass = shot.convert("L").resize((side, side), Image.NEAREST).point(lambda p: 226 if p else 38)
    canvas.paste(glass, (40 + bezel, 40 + bezel))
    return canvas


if __name__ == "__main__":
    screen(0).save(HERE / "screen.png")
    pair = [device(screen(0)), device(screen(1))]
    both = Image.new("RGB", (pair[0].width * 2, pair[0].height), "#e9e6e1")
    both.paste(pair[0], (0, 0))
    both.paste(pair[1], (pair[0].width, 0))
    both.save(HERE / "device.png")
    if not PHOTOS.is_dir():
        raise SystemExit(0)
    shot = on_product(0)
    width, height = shot.size
    shot.crop((width // 5, height // 6, width - width // 5, height - height // 6)).save(PHOTOS / "on-product.jpg", quality=92)
    on_angled_product(0).save(PHOTOS / "on-product-angle.jpg", quality=92)
