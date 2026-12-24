"""The review page for the two: `python ottsq_pack.py OUT.html`. One file with every film and sheet inside it, to open on
a phone or a PC. Films that are not made yet are left out and listed on the console."""
import base64
import html
import io
import os
import sys

from PIL import Image

LINES = [
    ('What this is', 'The otter and the squirrel, moving in the round. Each film shows the critter large, and small in the corner, about the size it is on the desktop. Films play as you scroll to them. Start with the otter walking up and sitting down to face you.'),
    ('Not done yet', 'None of this has been seen in the game: these are films only. The duckling in the puddle is still being finished, and the bump film starts with the two already touching. Clothes are tried with a hat, glasses and a scarf only.'),
    ('For you to decide', 'The squirrel dashes about half as fast again as it does today, so that it reads as a squirrel. Keep that, or slow it down?'),
]
PAIRS = (('sniff', 'Nose to nose'), ('stare_contest', 'Who blinks first'), ('play_bow', 'Come and play'), ('mutual_groom', 'A wash for a friend'), ('sit_together', 'Side by side'), ('bump', 'Bump'))
PAGE = [
    ('The otter', [
        ('film', 'otter/film/1-walk-to-sit', 'Walking up, and sitting down to face you'), ('sheet', 'otter/otter-eight-sides.png', 'From eight sides, beside today\'s drawings'),
        ('film', 'otter/film/2-walk-and-turn', 'Setting off, turning round, stopping'), ('film', 'otter/film/5-run-and-slide', 'The rolling run and the belly slide'),
        ('film', 'otter/film/3-belly-roll', 'Rolling about on its back'), ('film', 'otter/film/4-wash-and-look', 'Washing its face, and standing up to look'), ('film', 'otter/film/6-nap', 'A nap'),
        ('film', 'otter/film/7-little-things', 'The little things it does while it sits'), ('film', 'otter/film/8-with-you', 'With you: hello, a tickle, picked up, dropped'),
        ('sheet', 'otter/otter-versions.png', 'The common, sea and snow otters'), ('sheet', 'otter/otter-wear.png', 'In a hat, glasses and a scarf')]),
    ('The squirrel', [
        ('film', 'squirrel/film/1-dash-to-sit', 'A dash, a dead stop, and up to face you'), ('sheet', 'squirrel/squirrel-eight-sides.png', 'From eight sides, beside today\'s drawings'),
        ('film', 'squirrel/film/2-stop-start-turn', 'Stop and start, freezing, turning round'), ('film', 'squirrel/film/3-chitter-and-lookout', 'Telling you off, and the lookout'),
        ('film', 'squirrel/film/5-acorn', 'Finding its acorn, nibbling it, hiding the rest'), ('film', 'squirrel/film/4-wash', 'A wash'), ('film', 'squirrel/film/6-nap', 'A nap, under its own tail'),
        ('film', 'squirrel/film/7-little-things', 'The little things it does while it sits'), ('film', 'squirrel/film/8-with-you', 'With you: hello, a tickle, picked up, dropped'),
        ('sheet', 'squirrel/squirrel-versions.png', 'The common, cinnamon and snowy squirrels'), ('sheet', 'squirrel/squirrel-wear.png', 'In a hat, glasses and a scarf')]),
    ('Together', [('film', 'otter/film/splash', 'The otter and the duckling in a puddle')] + [('film', f'otter/film/pair-{b}-{"squirrel" if b == "mutual_groom" else "otter"}-first', t) for b, t in PAIRS]),
]
CSS = """body{margin:0;background:#1c1823;color:#efe9f5;font:17px/1.5 system-ui,sans-serif}main{max-width:900px;margin:auto;padding:24px 16px 60px}
h1{font-size:28px;margin:0 0 16px}h2{font-size:23px;margin:44px 0 4px}p{margin:0 0 10px;color:#cfc5da}p b{color:#efe9f5}
figure{margin:18px 0 0}figcaption{margin:0 0 6px;font-weight:600}video,img{width:100%;display:block;border-radius:12px;background:#272130}"""

# A film plays while it is on the screen, with no buttons over it until it is touched.
PLAY = """const seen=new IntersectionObserver(a=>a.forEach(e=>e.isIntersecting?e.target.play().catch(()=>{}):e.target.pause()),{threshold:.6});
document.querySelectorAll('video').forEach(v=>{v.muted=true;seen.observe(v)})"""


def main(out, root='out', only=None):
    data = lambda p, kind: f'data:{kind};base64,' + base64.b64encode(open(p, 'rb').read()).decode()

    def sheet(p):                                                       # a sheet weighs a tenth as much this way, and looks the same
        im, f = Image.open(p).convert('RGB'), io.BytesIO()
        im.thumbnail((1800, 4000))
        im.save(f, 'WEBP', quality=88)
        return 'data:image/webp;base64,' + base64.b64encode(f.getvalue()).decode()
    body, missing = [], []
    for title, rows in PAGE:
        got = []
        for kind, name, text in rows:
            p = f'{root}/{name}' + ('.mp4' if kind == 'film' else '')
            if not os.path.exists(p):
                missing.append(name)
                continue
            media = f'<video controls loop muted playsinline preload="metadata" src="{data(p, "video/mp4")}"></video>' if kind == 'film' else f'<img alt="{html.escape(text)}" src="{sheet(p)}">'
            got.append(f'<figure><figcaption>{html.escape(text)}</figcaption>{media}</figure>')
        if got:
            body.append(f'<h2>{title}</h2>' + ''.join(got))
    top = ''.join(f'<p><b>{a}.</b> {html.escape(b)}</p>' for a, b in LINES)
    open(out, 'w', encoding='utf-8').write(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>The otter and the squirrel</title><style>{CSS}</style>'
                                            f'<main><h1>The otter and the squirrel</h1>{top}{"".join(body)}</main><script>{PLAY}</script></html>')
    print(out, f'{os.path.getsize(out) / 1e6:.1f} MB', '| not made yet:', ', '.join(missing) or 'nothing')


if __name__ == '__main__':
    main(sys.argv[1])
