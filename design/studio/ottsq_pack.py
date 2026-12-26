"""The review page for the two: `python ottsq_pack.py OUT.html`. One file with every film and sheet inside it, to open on
a phone or a PC. Films that are not made yet are left out and listed on the console."""
import base64
import html
import glob
import io
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image

LINES = [
    ('What this is', 'The otter and the squirrel, moving in the round. Each film shows the critter large, and small in the corner, about the size it is on the desktop. Films play as you scroll to them. Start with the otter walking up and sitting down to face you.'),
    ('Not done yet', 'None of this has been seen in the game: these are films only. Clothes have a page of their own. The squirrel\'s head looks a little smaller as it turns side-on, which is what you noticed on the kitten: it is measured, and waits for the kitten\'s fix.'),
    ('For you to decide', 'The squirrel dashes about half as fast again as it does today, so that it reads as a squirrel. Keep that, or slow it down?'),
]
PAIRS = (('sniff', 'Nose to nose'), ('stare_contest', 'Who blinks first'), ('play_bow', 'Come and play'), ('mutual_groom', 'A wash for a friend'), ('sit_together', 'Side by side'), ('bump', 'Bump'))
PAGE = [
    ('The otter', [
        ('film', 'otter/film/1-walk-to-sit', 'Walking up, and sitting down to face you'), ('sheet', 'otter/otter-eight-sides.png', 'From eight sides, beside today\'s drawings'),
        ('film', 'otter/film/2-walk-and-turn', 'Setting off, turning round, stopping'), ('film', 'otter/film/5-run-and-slide', 'The rolling run and the belly slide'),
        ('film', 'otter/film/3-belly-roll', 'Rolling about on its back'), ('film', 'otter/film/4-wash-and-look', 'Washing its face, and standing up to look'), ('film', 'otter/film/6-nap', 'A nap'),
        ('film', 'otter/film/7-little-things', 'The little things it does while it sits'), ('film', 'otter/film/8-with-you', 'With you: hello, a tickle, picked up, dropped'),
        ('film', 'otter/film/9-wall', 'Up a wall, and off it (real size in the corner)'), ('film', 'otter/film/10-other-moves', 'A stretch, a hop, getting up, and the plainer ways of sitting and turning'), ('film', 'otter/film/11-other-ways', 'Walking the other ways'), ('film', 'otter/film/12-bought', 'Dancing, flying and jumping for joy: the moves that come with the headphones, the aviator cap and the confetti crown'),
        ('sheet', 'otter/otter-versions.png', 'The common, sea and snow otters'), ('sheet', 'otter/otter-wear.png', 'In a hat, glasses and a scarf')]),
    ('The squirrel', [
        ('film', 'squirrel/film/1-dash-to-sit', 'A dash, a dead stop, and up to face you'), ('sheet', 'squirrel/squirrel-eight-sides.png', 'From eight sides, beside today\'s drawings'),
        ('film', 'squirrel/film/2-stop-start-turn', 'Stop and start, freezing, turning round'), ('film', 'squirrel/film/3-chitter-and-lookout', 'Telling you off, and the lookout'),
        ('film', 'squirrel/film/5-acorn', 'Finding its acorn, nibbling it, hiding the rest'), ('film', 'squirrel/film/4-wash', 'A wash'), ('film', 'squirrel/film/6-nap', 'A nap, under its own tail'),
        ('film', 'squirrel/film/7-little-things', 'The little things it does while it sits'), ('film', 'squirrel/film/8-with-you', 'With you: hello, a tickle, picked up, dropped'),
        ('film', 'squirrel/film/9-wall', 'Up a wall, and off it (real size in the corner)'), ('film', 'squirrel/film/10-other-moves', 'A stretch, a hop, being given an acorn, getting up'), ('film', 'squirrel/film/11-other-ways', 'Dashing the other ways'), ('film', 'squirrel/film/12-bought', 'Dancing, flying and jumping for joy: the moves that come with the headphones, the aviator cap and the confetti crown'),
        ('sheet', 'squirrel/squirrel-versions.png', 'The common, cinnamon and snowy squirrels'), ('sheet', 'squirrel/squirrel-wear.png', 'In a hat, glasses and a scarf')]),
    ('Together', [('film', 'otter/film/splash', 'The otter and the duckling in a puddle')] + [('film', f'otter/film/pair-{b}-{"squirrel" if b == "mutual_groom" else "otter"}-first', t) for b, t in PAIRS]),
]
CHOICES = [                                                             # what was picked, and the other way it could go
    'The squirrel keeps its acorn in its tail, and hides what is left there again. The other way: the acorn is simply in its paws, as today.',
    'The otter ends its run in a slide on its belly. The other way: it only runs.',
    'When a friend is taller, the squirrel stands up on its back legs to reach. The other way: the taller one bends down.',
    'With the aviator cap on, both fly like a superhero, arms out in front. The other way: they only float up and down, as today.',
    'The otter dances with its paws rolling, then points to one side and the other. The squirrel dances with its tail and one arm at a time.',
    'The squirrel waves with the paw away from its tail, so that you can see it. The otter waves with the other one.',
]
JUDGE = 'Five fresh judges have looked today. The last one, this afternoon, passed the puddle and both walls, and said both critters read as flying straight away. It turned down four films. All four were changed, and on a second look it passed them too: the otter\'s arms no longer sink into its belly as it dances, the squirrel\'s raised arms stand clear of its cheeks, its wash ends softly, and nothing blinks between the otter\'s legs as it walks away. The squirrel\'s claps are still small at real size.'


# The second page: what was added on 24 December. `python ottsq_pack.py OUT.html second`
SECOND = dict(
    lines=[
        ('What is new', 'The three moves that come with clothes you can buy, for both of them, and eighteen clothes drawn in the round, so that they turn with the head and the body.'),
        ('Not done yet', 'None of this has been seen in the game: these are films only. The other chats are drawing the rest of the clothes.'),
        ('For you to decide', 'Today the toy sword stands beside them, point up. Here they wear it at their side on a strap, because nothing held it and from the side it would cross the face. Keep it this way?'),
    ],
    page=[
        ('Moves that come with clothes', [('film', 'otter/film/13-wardrobe', 'The otter: disco headphones, aviator cap, confetti crown'), ('film', 'squirrel/film/13-wardrobe', 'The squirrel: the same three')]),
        ('A day in costume', [('film', 'otter/film/14-day-2', 'The otter as a pirate'), ('film', 'otter/film/14-day-3', 'The otter as a viking, in a star cape'), ('film', 'otter/film/14-day-4', 'The otter in the frog hood'), ('film', 'otter/film/14-day-1', 'The otter in its own shell clip and kelp scarf'),
                              ('film', 'squirrel/film/14-day-2', 'The squirrel as a pirate'), ('film', 'squirrel/film/14-day-3', 'The squirrel as a viking, in a star cape'), ('film', 'squirrel/film/14-day-4', 'The squirrel in the frog hood'), ('film', 'squirrel/film/14-day-1', 'The squirrel in its own acorn cap and pendant')]),
        ('Together, dressed', [('film', 'otter/film/15-together-sit_together', 'Side by side, heads touching in their hats'), ('film', 'otter/film/15-together-mutual_groom', 'A wash for a friend')]),
        ('Every one, turned round', [('sheet', 'otter/otter-wardrobe.png', 'The otter, eight of them (the last two are its own)'), ('sheet', 'otter/otter-wardrobe-2.png', 'The otter, eight more'), ('sheet', 'squirrel/squirrel-wardrobe.png', 'The squirrel, eight of them (the last two are its own)'), ('sheet', 'squirrel/squirrel-wardrobe-2.png', 'The squirrel, eight more')]),
        ('Changed since the first page', [('film', 'otter/film/4-wash-and-look', 'The otter\'s wash: a slower shake of the head at the end, and a slower stretch as it stands to look')]),
        ('The puddle', [('film', 'otter/film/splash', 'The otter and the duckling')]),
    ],
    choices=[
        'A cape, a sword or a scarf with a long end changes its shape as they get up or lie down, in a few steps. In the game the otter would have to take a cape or a sword off to roll on its back; that is not built.',
        'The squirrel\'s ears stand up behind the frog hood. Today\'s game hides them; that would need the squirrel drawn a second time without ears.',
        'When they face left, a feather or a sword stays on its own side, so a sword worn on the right is hidden behind the body. Today everything is mirrored and changes sides.',
    ],
    judge='One helper was shown the clothes without being told what they were: it named sixteen of the eighteen at once, and was unsure of the knight\'s helmet and the acorn pendant. Both were redrawn, and nobody new has looked since. Two judges then watched the films, and the second came back three times. On what they said, hats and collars no longer lean the wrong way as they walk away, capes, scarves and the sword\'s strap no longer jump or vanish as they get up and lie down, and the otter shakes its head more slowly after a wash. The second judge passes every film it watched but the otter as a pirate: it held that one for the sword\'s strap, which was cured after that, and it has not seen the cure. Still there: the cape swells a little for one picture now and then, and in a deep bow a hem or a tip goes just under the floor.')


# The third page: the night before 25 December. `python ottsq_pack.py OUT.html third`
THIRD = dict(
    lines=[
        ('They are in the game', 'Both now run in the game itself, in the version with the Admin page. The first films below are what it drew.'),
        ('Clothes', 'Both can wear all 67 things that they can wear today. Most hats, clips and glasses keep today\'s drawing, and turn with the head.'),
        ('Movement', 'The squirrel\'s head no longer shrinks as it turns side on. Both land softly from a wall, lie down without sitting up first, and sneeze like they mean it.'),
    ],
    page=[
        ('In the game', [('film', f'{a}/film/20-game-{k}', t) for a, k, t in (('otter', 'moves', 'The otter, one move after another (the word is the move)'), ('squirrel', 'moves', 'The squirrel, the same'),
                                                                              ('otter', 'climb', 'The otter climbs the edge of the screen, and slides on its belly'), ('squirrel', 'climb', 'The squirrel climbs, and runs in bursts'),
                                                                              ('otter', 'wear', 'Three otters, dressed'), ('squirrel', 'wear', 'Three squirrels, dressed'))]),
        ('The squirrel\'s head', [('film', 'squirrel/film/16-head-before-and-now', 'Before on the left, now on the right')]),
        ('Moves', [('film', 'otter/film/18-down-and-up', 'The otter: lying down and getting up without sitting first, a bigger sneeze and a bigger shake (new, not in the game yet)'), ('film', 'squirrel/film/18-down-and-up', 'The squirrel: the same'),
                   ('film', 'otter/film/6-nap', 'The otter: lying down, awake for a while, then asleep'), ('film', 'squirrel/film/6-nap', 'The squirrel: the same, under its own tail'),
                   ('film', 'otter/film/9-wall', 'The otter: up a wall, letting go, and down'), ('film', 'squirrel/film/9-wall', 'The squirrel: the same'),
                   ('film', 'otter/film/17-snuggle', 'The otter\'s half of the panda\'s cuddle (the panda is not drawn here)'), ('film', 'squirrel/film/17-snuggle', 'The squirrel\'s half')]),
        ('Clothes', [('film', 'otter/film/14-day-2', 'The pirate otter: the sword now hangs from a red cord round the neck'), ('film', 'squirrel/film/14-day-2', 'The pirate squirrel'),
                     ('film', 'otter/film/14-day-5', 'The otter in a wizard hat, sunglasses and a daisy: today\'s own drawings'), ('film', 'squirrel/film/14-day-5', 'The squirrel in the same')]
                    + [('sheet', f'{a}/{a}-all-{t}.png', f'The {a}, everything it can wear, {n} of 5') for a in ('otter', 'squirrel') for n, t in enumerate('abcde', 1)]),
    ],
    choices=[
        'The squirrel keeps its faster dash. The other way: today\'s speed.',
        'The toy sword hangs at their side. The other way: it stands beside them, as today.',
        'In the game the squirrel runs in bursts, stops dead to look, and now and then finds its acorn. The otter now and then throws itself into a slide on its walk.',
    ],
    judge='Fresh judges watched all night, and what they turned down was mended and shown to a new one. They pass the otter in the running game, the naps, the cuddles, '
          'both landings from the wall, lying down and sneezing, the pirate squirrel, and both in the wizard hat. One film still fails, narrowly: as the pirate otter lies down, its blade glints past its paw for one picture. '
          'The films from the game were made on the test machine, which has no graphics card. The bigger sneeze and shake, the new way of lying down, and the last changes to hats came after them, so those have not been seen in the game yet.',
)


def facts(root):
    """How many pictures each has drawn, for how long, and how heavy they are at real size."""
    rows = []
    for s in ('otter', 'squirrel'):
        ticks = [json.load(open(p))['ticks'] for p in glob.glob(f'{root}/{s}/frames/*.json')]
        size = sum(os.path.getsize(p) for p in glob.glob(f'{root}/{s}/frames/common/*/x1/*.png')) / 1e6
        rows.append(f'<p><b>The {s}.</b> {len(ticks)} moves, {sum(map(len, ticks))} pictures, {sum(map(sum, ticks)) / 30:.0f} seconds in all; {size:.1f} MB for one version at real size, as loose pictures.</p>')
    return ''.join(rows)


CSS = """body{margin:0;background:#1c1823;color:#efe9f5;font:17px/1.5 system-ui,sans-serif}main{max-width:900px;margin:auto;padding:24px 16px 60px}
h1{font-size:28px;margin:0 0 16px}h2{font-size:23px;margin:44px 0 4px}p{margin:0 0 10px;color:#cfc5da}p b{color:#efe9f5}
figure{margin:18px 0 0}figcaption{margin:0 0 6px;font-weight:600}video,img{width:100%;display:block;border-radius:12px;background:#272130}"""

# A film plays while it is on the screen, with no buttons over it until it is touched.
PLAY = """const seen=new IntersectionObserver(a=>a.forEach(e=>e.isIntersecting?e.target.play().catch(()=>{}):e.target.pause()),{threshold:.6});
document.querySelectorAll('video').forEach(v=>{v.muted=true;seen.observe(v)})"""


def main(out, root='out', page=PAGE, lines=LINES, choices=CHOICES, judge=JUDGE):
    data = lambda p, kind: f'data:{kind};base64,' + base64.b64encode(open(p, 'rb').read()).decode()

    def film(p):                                                        # packed tighter than the film on disk: some viewers stop at 20 MB
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', p, '-c:v', 'libx264', '-preset', 'medium', '-threads', '2', '-crf', '23', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', d + '/f.mp4'], check=True)
            return data(d + '/f.mp4', 'video/mp4')

    def sheet(p):                                                       # a sheet weighs a tenth as much this way, and looks the same
        im, f = Image.open(p).convert('RGB'), io.BytesIO()
        im.thumbnail((1800, 4000))
        im.save(f, 'WEBP', quality=88)
        return 'data:image/webp;base64,' + base64.b64encode(f.getvalue()).decode()
    body, missing = [], []
    for title, rows in page:
        got = []
        for kind, name, text in rows:
            p = f'{root}/{name}' + ('.mp4' if kind == 'film' else '')
            if not os.path.exists(p):
                missing.append(name)
                continue
            media = f'<video controls loop muted playsinline preload="metadata" src="{film(p)}"></video>' if kind == 'film' else f'<img alt="{html.escape(text)}" src="{sheet(p)}">'
            got.append(f'<figure><figcaption>{html.escape(text)}</figcaption>{media}</figure>')
        if got:
            body.append(f'<h2>{title}</h2>' + ''.join(got))
    top = ''.join(f'<p><b>{a}.</b> {html.escape(b)}</p>' for a, b in lines)
    open(out, 'w', encoding='utf-8').write(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>The otter and the squirrel</title><style>{CSS}</style>'
                                            f'<main><h1>The otter and the squirrel</h1>{top}{"".join(body)}<h2>What I chose, and the other way</h2>{"".join(f"<p>{html.escape(c)}</p>" for c in choices)}{f"<h2>What the judge last said</h2><p>{html.escape(judge)}</p>" if judge else ""}<h2>How big they are</h2>{facts(root)}</main><script>{PLAY}</script></html>')
    print(out, f'{os.path.getsize(out) / 1e6:.1f} MB', '| not made yet:', ', '.join(missing) or 'nothing')


if __name__ == '__main__':
    main(sys.argv[1], **(THIRD if 'third' in sys.argv[2:] else SECOND if 'second' in sys.argv[2:] else {}))
