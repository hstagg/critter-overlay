"""A sheet of choices: panels of A and B side by side, twice real size with real size underneath. sheet(out, title, under, rows): rows of panels,
a panel (its name, [pictures drawn at three times real size]); one picture is a panel with no letters."""
from PIL import Image, ImageDraw, ImageFont

BACK, CARD, INK, DIM = (31, 27, 41), (46, 39, 58), (240, 236, 246), (178, 170, 192)


def font(size):
    for f in ('segoeui.ttf', 'DejaVuSans.ttf'):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


def crop(im, pad=6):
    b = im.getbbox()
    return im.crop((b[0] - pad, b[1] - pad, b[2] + pad, b[3] + 1))


def scaled(im, k):
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)


def sheet(out, title, under, rows, width=1864, letters='ABC'):
    y, done = 100, []
    for row in rows:
        if isinstance(row, str):
            done.append((y, row, 0))
            y += 46
            continue
        big = max(scaled(q, 2 / 3).height for _, ims in row for q in ims)
        small = max(scaled(q, 1 / 3).height for _, ims in row for q in ims)
        h = 52 + big + 20 + small + 16
        done.append((y, row, big))
        y += h + 14
    page = Image.new('RGB', (width, y + 4), BACK)
    d = ImageDraw.Draw(page)
    d.text((24, 16), title, INK, font(30))
    d.text((24, 60), under, DIM, font(21))
    d.text((width - 24, 24), 'Big, and real size underneath', DIM, font(17), anchor='ra')
    for (y0, row, big), y1 in zip(done, [q[0] for q in done[1:]] + [y]):
        if isinstance(row, str):
            d.text((24, y0 + 4), row, INK, font(23))
            continue
        cells = sum(len(ims) for _, ims in row)
        w1 = (width - 32 - 15 * (len(row) - 1)) / cells
        x = 16.0
        for name, ims in row:
            w = w1 * len(ims)
            d.rounded_rectangle((x, y0, x + w, y1 - 14), 12, CARD)
            d.text((x + w / 2, y0 + 8), name, INK, font(19), anchor='ma')
            for i, im in enumerate(ims):
                cx = x + w1 * (i + 0.5)
                if len(ims) > 1:
                    d.text((x + w1 * i + 14, y0 + 38), letters[i], INK, font(30))
                    if i:
                        d.line((x + w1 * i, y0 + 44, x + w1 * i, y1 - 26), (84, 74, 100), 1)
                for k, foot in ((2 / 3, y0 + 52 + big), (1 / 3, y1 - 30)):
                    q = scaled(im, k)
                    page.paste(q, (round(cx - q.width / 2), foot - q.height), q)
            x += w + 15
    page.save(out)
    return page.size
