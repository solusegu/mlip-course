"""Open the deck with python-pptx and touch every shape: a quick check that the file is well formed."""
import sys
from pptx import Presentation
p = Presentation(sys.argv[1]); n = 0
for s in p.slides:
    for sh in s.shapes: _ = sh.name
    n += 1
assert n > 0, 'deck has no slides'
print(f'deck opens cleanly: {n} slides')
