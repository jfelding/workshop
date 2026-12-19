"""Text from a TrueType/OpenType font as shapely geometry in mm, for art.py: (u, v) with v down.

    shape = text('Norah', 'Parisienne-Regular.ttf', width=48)
"""
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from shapely import affinity
from shapely.geometry import Polygon
from shapely.ops import unary_union

STEPS = 12     # straight segments per Bézier curve


class _Flatten(BasePen):
    """Collects each contour of a glyph as a list of points, curves cut into STEPS lines."""

    def __init__(self, glyphs, dx):
        super().__init__(glyphs)
        self.dx, self.rings, self.cur = dx, [], []

    def _moveTo(self, p):
        self.cur = [p]

    def _lineTo(self, p):
        self.cur.append(p)

    def _curveToOne(self, a, b, c):
        p = self.cur[-1]
        for i in range(1, STEPS + 1):
            t = i / STEPS
            s = 1 - t
            self.cur.append(tuple(s ** 3 * p[k] + 3 * s * s * t * a[k] + 3 * s * t * t * b[k] + t ** 3 * c[k]
                                  for k in (0, 1)))

    def _qCurveToOne(self, a, b):
        p = self.cur[-1]
        for i in range(1, STEPS + 1):
            t = i / STEPS
            s = 1 - t
            self.cur.append(tuple(s * s * p[k] + 2 * s * t * a[k] + t * t * b[k] for k in (0, 1)))

    def _closePath(self):
        if len(self.cur) > 2:
            self.rings.append([(x + self.dx, y) for x, y in self.cur])
        self.cur = []

    _endPath = _closePath


def text(s, font, width=None, height=None, bold=0.0):
    """`s` set in `font`, scaled to `width` or `height` mm, its bounding box's top left at (0, 0), v down.

    bold: grow every stroke by this much on each side (mm), so a script's hairlines get thick enough to print."""
    f = TTFont(font)
    cmap, glyphs, metrics = f.getBestCmap(), f.getGlyphSet(), f['hmtx']
    x, letters = 0, []
    for ch in s:
        g = cmap[ord(ch)]
        pen = _Flatten(glyphs, x)
        glyphs[g].draw(pen)
        shape = Polygon()
        for r in pen.rings:      # even-odd: a contour inside another is a counter
            shape = shape.symmetric_difference(Polygon(r).buffer(0))
        letters.append(shape)
        x += metrics[g][0]
    t = affinity.scale(unary_union(letters), 1, -1, origin=(0, 0))      # font y up -> v down
    x0, y0, x1, y1 = t.bounds
    k = width / (x1 - x0) if width else height / (y1 - y0)
    t = affinity.scale(affinity.translate(t, -x0, -y0), k, k, origin=(0, 0))
    return t.buffer(bold, quad_segs=8) if bold else t
