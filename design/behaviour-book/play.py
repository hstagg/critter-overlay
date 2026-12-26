"""The player's end of play.gd: one action, then the screen as a PNG.

    python play.py PORT WHO LAYOUT PAGES STORY OUT_DIR look
    ... click X Y | hover X Y | scroll X Y NOTCHES | type "words" | key enter

Prints the picture's path. NOTCHES are turns of the wheel, down when above 0.
"""
import io, json, os, socket, sys

from PIL import Image

port, who, layout, pages, story, out, *act = sys.argv[1:]
act = [float(a) if a.lstrip("-").replace(".", "", 1).isdigit() and act[0] != "type" else a for a in act]
s = socket.create_connection(("127.0.0.1", int(port)), timeout=180)
s.sendall((json.dumps({"who": who, "layout": layout, "pages": int(pages), "story": int(story), "do": act}) + "\n").encode())
got = b""
while b"\n" not in got:
    more = s.recv(65536)
    if not more:
        sys.exit("The window did not answer. Try again.")
    got += more
head, png = got.split(b"\n", 1)
head = json.loads(head)
while len(png) < head["png"]:
    more = s.recv(65536)
    if not more:
        sys.exit("The picture was cut short. Try again.")
    png += more
s.close()
os.makedirs(out, exist_ok=True)
path = os.path.join(out, "%03d.png" % (len(os.listdir(out)) + 1))
Image.open(io.BytesIO(png)).convert("RGB").save(path)
print(path)
if os.environ.get("PLAY_STATE"):
    print(head["state"])
