"""turnaround.py for these two, on the spare machine as well, where its folder must be made first: `python pu_sides.py MODULE OUT.png turn|versions`"""
import os
import sys

import turnaround

if __name__ == '__main__':
    sys.argv = [a for a in sys.argv if a != '--quick']
    os.makedirs(os.path.dirname(sys.argv[2]) or '.', exist_ok=True)
    turnaround.main()
