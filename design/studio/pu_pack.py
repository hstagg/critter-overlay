"""The review page for one of the two: `python pu_pack.py panda|unicorn OUT.html`. One file with every film and sheet inside it, to open
on a phone or a PC. What is not made yet is left out, and listed on the console."""
import base64
import glob
import html
import io
import json
import os
import sys

from PIL import Image

from ottsq_pack import CSS, PLAY

SCENES = [('sniff', 'Nose to nose'), ('stare_contest', 'Who blinks first'), ('play_bow', 'Come and play'), ('mutual_groom', 'A wash for a friend'), ('sit_together', 'Side by side'), ('bump', 'Bump')]
PACK = {
    'panda': dict(
        title='The panda', page=[
            ('How it moves', [('sheet', 'before-and-now.png', 'Beside today\'s drawings'), ('film', 'gaits', 'Walking, turning, sitting down, and the roll'), ('film', 'walk-other-ways', 'Walking the other ways'),
                              ('sheet', 'turnaround.png', 'From eight sides')]),
            ('Its day', [('film', 'nap', 'A nap'), ('film', 'little-things', 'The little things it does while it sits'), ('film', 'with-you', 'With you: hello, a tickle, picked up, put down, dropped'), ('film', 'wall', 'Up a wall, and off it'),
                         ('film', 'other-moves', 'A hop, a cheer, a dance, a flight')]),
            ('With friends', [('film', 'panda_snuggle-panda-unicorn', 'Its snuggle, with the unicorn'), ('film', 'panda_snuggle-panda-rabbit', 'Its snuggle, with the rabbit'), ('film', 'panda_snuggle-panda-hedgehog', 'Its snuggle, with the hedgehog')]
             + [('film', f'{s}-panda-unicorn', t) for s, t in SCENES]),
            ('Clothes and versions', [('sheet', 'wear-sheet.png', 'In a hat, glasses and a scarf'), ('sheet', 'versions.png', 'The common and the brown panda'), ('sheet', 'bamboo.png', 'The bamboo panda, which chews as it goes')])],
        choices=['It keeps its face turned a little towards you as it walks. The other way: a true side view, with one eye.',
                 'It lands on its bottom when it is let go. The other way: on its feet, like the others.',
                 'When a friend bows to it, it rocks back and shows its feet. The other way: it bows like the others.',
                 'It takes a bump sitting down. The other way: it hops back, like the others.',
                 'It leans right over a small friend in the snuggle. The other way: it lies down beside them.']),
    'unicorn': dict(
        title='The unicorn', page=[
            ('How it moves', [('sheet', 'before-and-now.png', 'Beside today\'s drawings'), ('film', 'gaits', 'The trot, turning, the walk, and the prance'), ('film', 'trot-other-ways', 'Trotting the other ways'),
                              ('film', 'walk-other-ways', 'Walking the other ways'), ('sheet', 'turnaround.png', 'From eight sides')]),
            ('Its day', [('film', 'nap', 'A nap'), ('film', 'little-things', 'The little things it does'), ('film', 'with-you', 'With you: hello, a tickle, picked up, put down, dropped'), ('film', 'wall', 'Up a wall, and off it'),
                         ('film', 'other-moves', 'A hop, a cheer, a dance, a flight')]),
            ('With friends', [('film', f'{s}-unicorn-panda', t) for s, t in SCENES]),
            ('Clothes and colours', [('sheet', 'wear-sheet.png', 'In a flower crown, heart glasses and pearls'), ('sheet', 'colours.png', 'All seven colours')])],
        choices=['It trots as its everyday way of getting about, and walks in quiet moments. The other way round is one number.',
                 'It is taller and longer in the leg than today, with a smaller muzzle. The other way: today\'s proportions, which leave the legs too short to trot.',
                 'Its hair is in three curls each side, with streaks that follow each lock. The other way: plainer hair, two flat colours.']),
}


def facts(root):
    ticks = [json.load(open(p))['ticks'] for p in glob.glob(f'{root}/frames/*.json')]
    size = sum(os.path.getsize(p) for p in glob.glob(f'{root}/frames/common/**/*.png', recursive=True)) / 1e6
    return f'<p>{len(ticks)} moves, {sum(map(len, ticks))} pictures, {sum(map(sum, ticks)) / 30:.0f} seconds in all; {size:.0f} MB for one version, drawn at three times its real size.</p>'


def sheet(p):
    im, f = Image.open(p).convert('RGB'), io.BytesIO()
    im.thumbnail((1800, 4000))
    im.save(f, 'WEBP', quality=88)
    return 'data:image/webp;base64,' + base64.b64encode(f.getvalue()).decode()


def main(species, out, *lines):
    """lines: three plain ones for the top, and then the judge's last word."""
    pk, root, body, missing = PACK[species], f'out/{species}', [], []
    for title, rows in pk['page']:
        got = []
        for kind, name, text in rows:
            p = f'{root}/film/{name}.mp4' if kind == 'film' else f'{root}/{name}'
            if not os.path.exists(p):
                missing.append(name)
                continue
            t = html.escape(text)
            media = (f'<img alt="{t}" src="{sheet(p)}">' if kind == 'sheet' else
                     f'<video controls loop muted playsinline preload="metadata" src="data:video/mp4;base64,{base64.b64encode(open(p, "rb").read()).decode()}"></video>')
            got.append(f'<figure><figcaption>{t}</figcaption>{media}</figure>')
        if got:
            body.append(f'<h2>{title}</h2>' + ''.join(got))
    top = ''.join(f'<p><b>{a}.</b> {html.escape(b)}</p>' for a, b in zip(('What this is', 'Not done yet', 'For you to decide'), lines))
    judge = f'<h2>What the reviewer said last</h2><p>{html.escape(lines[3])}</p>' if len(lines) > 3 else ''
    choices = ''.join(f'<p>{html.escape(c)}</p>' for c in pk['choices'])
    open(out, 'w', encoding='utf-8').write(
        f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{pk["title"]}</title><style>{CSS}</style><main><h1>{pk["title"]}</h1>{top}{"".join(body)}'
        f'<h2>What I chose, and the other way</h2>{choices}{judge}<h2>How much of it there is</h2>{facts(root)}</main><script>{PLAY}</script></html>')
    print(out, f'{os.path.getsize(out) / 1e6:.1f} MB', '| not made yet:', ', '.join(missing) or 'nothing')


if __name__ == '__main__':
    main(*sys.argv[1:])
