"""The squirrel with the toy sword in its paws: the clips of ottsq_sword.py, for its game sheet."""
import ottsq_sword
import squirrel_clips as _own

SPECIES, USES = 'squirrel', ('ottsq_sword', 'squirrel_model', 'otter_model')
LOOKS, SKULL = _own.LOOKS, _own.SKULL
model = ottsq_sword.hands(_own.model)
CLIPS, POSES = ottsq_sword.clips('squirrel', _own)
