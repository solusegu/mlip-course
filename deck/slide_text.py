"""Print the text of every slide, one paragraph per line, for the course/deck consistency check."""
import sys
from pptx import Presentation
def shapes(group):
    for sh in group:
        if sh.shape_type == 6: yield from shapes(sh.shapes)  # group
        else: yield sh
for i, slide in enumerate(Presentation(sys.argv[1]).slides, 1):
    print(f'<!-- Slide number: {i} -->')
    for sh in shapes(slide.shapes):
        if sh.has_text_frame:
            for p in sh.text_frame.paragraphs:
                if p.text.strip(): print(p.text)
        if getattr(sh, 'has_table', False) and sh.has_table:
            for row in sh.table.rows:
                for cell in row.cells:
                    if cell.text.strip(): print(cell.text)
    print()
