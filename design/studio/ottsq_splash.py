"""The otter and the duckling in a puddle, as one film: `python ottsq_splash.py FOLDER`, FOLDER holding the duckling's scripts.
Both critters' frames, and the puddle's, must be drawn and under out/ already."""
import sys

from PIL import Image

import kit_stage as S
import otter_clips as O

sys.path.append(sys.argv[1])
import duckling_clips as D  # noqa: E402
import duckling_puddle as P  # noqa: E402

print(S.film('splash', [S.Actor(P, ['puddle'], wait=1.0), S.Actor(O, ['splash_play-a', 'stand-rest'], x=-150, wait=1.0),
                        S.Actor(D, ['splash_play-b', 'sit'], x=125, face=-1, wait=1.0)], 'out/otter/film', {'splash_play-a': 'Splashing', 'stand-rest': 'Splashing'}, follow=False,
             dress=lambda i, im, clip, k, z: Image.new('RGBA', im.size) if clip == 'puddle' and not 3 <= k <= 78 else im))
