"""One page for a review, everything inside it: python design/studio/review_page.py OUT.html SPEC.json
SPEC: {"title", "top": [lines], "parts": [{"head", "text": [lines], "files": [[path, caption], ...]}]}   .png and .mp4, paths from design/studio."""
import base64
import html
import io
import json
import sys

from PIL import Image

CSS = '''body{margin:0;background:#221c2c;color:#f0e8f4;font:17px/1.55 Georgia,serif}main{max-width:1060px;margin:0 auto;padding:36px 20px 80px}
h1{font-size:30px;margin:0 0 14px}h2{font-size:22px;margin:52px 0 8px;border-top:1px solid #4a4058;padding-top:22px}p{margin:8px 0;max-width:46em}
.top{background:#30283d;border-radius:12px;padding:14px 20px}img,video{display:block;width:100%;border-radius:10px;margin:18px 0 6px;background:#241f2e}
figure{margin:0}figcaption{color:#b9aec8;font-size:15px}b{color:#ffe07a;font-weight:600}'''


def rich(s):
    return html.escape(s).replace('[b]', '<b>').replace('[/b]', '</b>')


def media(path, cap):
    if path.endswith('.mp4'):
        data = base64.b64encode(open(path, 'rb').read()).decode()
        tag = f'<video controls loop muted playsinline preload="metadata" src="data:video/mp4;base64,{data}"></video>'
    else:
        im, buf = Image.open(path).convert('RGB'), io.BytesIO()
        im.save(buf, 'WEBP', quality=90)
        tag = f'<img alt="{html.escape(cap)}" src="data:image/webp;base64,{base64.b64encode(buf.getvalue()).decode()}">'
    return f'<figure>{tag}<figcaption>{rich(cap)}</figcaption></figure>'


def main(out, spec):
    s = json.load(open(spec, encoding='utf8'))
    b = [f'<h1>{rich(s["title"])}</h1><div class="top">' + ''.join(f'<p>{rich(t)}</p>' for t in s['top']) + '</div>']
    for p in s['parts']:
        b.append(f'<h2>{rich(p["head"])}</h2>' + ''.join(f'<p>{rich(t)}</p>' for t in p.get('text', ())) + ''.join(media(*f) for f in p.get('files', ())))
    with open(out, 'w', encoding='utf8') as f:
        f.write(f'<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{rich(s["title"])}</title><style>{CSS}</style><main>{"".join(b)}</main></html>')
    print(out)


if __name__ == '__main__':
    main(*sys.argv[1:])
