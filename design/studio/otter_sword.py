"""The otter with the toy sword in its paws: the clips of ottsq_sword.py, for its game sheet."""
import ottsq_sword
import otter_clips as _own

SPECIES, USES = 'otter', ('ottsq_sword', 'otter_model')
LOOKS, SKULL = _own.LOOKS, _own.SKULL
model = ottsq_sword.hands(_own.model)
CLIPS, POSES = ottsq_sword.clips('otter', _own)
