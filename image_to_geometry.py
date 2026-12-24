# SPDX-License-Identifier: GPL-3.0-or-later
"""Image to Geometry - IngeTrazo plugin.

Converts an image into geometry by colour regions: the
image is segmented by colour, so every colour field gets
its own loops - the white field, the black disc inside it
and the red square inside that are three regions, each
extruded as a solid painted in its own colour. With
"Displace by brightness" off every element has the
same height: its base sits on the datum and its top
exactly at the base thickness, whatever its
brightness and whatever Invert, Height scale and
Midlevel say. With "Displace by brightness" on (the
default) the tops form a connected stepped relief,
like terrain terraces: every element keeps its base
on the same common datum plane (z = 0, or the
selected image plane) and its lateral walls extend
from that common base up to its displaced top, so no
element floats above its neighbours and there is no
gap under a raised terrace. The common base does not
interrupt the displacement: each top moves by its
full signed offset. Displacement is symmetric about
the Midlevel (0.5 by default), the neutral point of
the span between the darkest and the brightest
colour present: white rises a full height scale
(0.10 by default) above the neutral top, black
sinks a full height scale below it, and darker
colours are differentiated below the Midlevel just
as brighter ones are above it, neither side clipped
or compressed. The neutral top sits one height
scale above the base thickness, so the darkest
terrace still stands the full base thickness above
the common base and the brightest stands the base
thickness plus twice the height scale. Spanning
the colours present is what makes the displacement
visible even when no colour is near white, as in a
gradient of mid tones. Each extruded element inherits
its reference colour on every face: top, base and all
lateral walls, whose winding faces outward so the
laterals render in the region colour, not grey.
Where strokes cross or interrupt each other, the
intersection is read from the base image itself: the
boundary between colour regions is split at the
junction vertices where the regions actually meet,
and each boundary chain between junctions is shared
by both sides. The closing edge of an interrupted
stroke is therefore its interface with the crossing
region, exactly as drawn - no edge is extended or
reshaped into a meeting form the image does not
contain.
Anti-aliasing is calculated, not traced as steps:
an edge pixel is a blend of the colours it separates,
in proportion to the area each colour covers in that
pixel, and a partly transparent pixel carries its
coverage in its alpha. Each boundary sample is
therefore unmixed back into colour coverages, and
the boundary between two regions is placed where
their coverages tie, interpolated between the sample
centres on either side - a subpixel position read
from the blend, not the side of a pixel cell. A
straight edge in the image gives collinear boundary
points, so it comes out straight instead of a pixel
staircase; a curved edge gives boundary points lying
on the curve, so it comes out as a smooth curve of
short segments instead of steps. Junction ends are
placed the same way, where the coverages of the
regions meeting there tie, then seated on the
tangencies of the chains meeting there: each chain
contributes the tangent fitted to its calculated
points near the junction, and the shared end point
moves to where those tangents cross, so a straight
edge keeps its line through a meeting instead of
arriving abruptly notched, and a straight stretch
scanned as a pixel staircase between junctions
collapses to its ends without an intermediate tooth.
The boundary is then traced the way Inkscape
traces a bitmap - Potrace. An optimal polygon is
chosen first: the fewest segments such that every
traced point stays within the simplify tolerance,
so a tooth at an eroded meeting is skipped
whenever one segment covers it and no run of tiny
alternating walls is left to vibrate. Corners are
detected next and seated at the intersection of
their fitted side lines, so a rectangle corner or
an angle cut stays exact instead of being cut
across by a chamfer segment. Between corners, a
straight run collapses to its ends and a curved
run is fitted with cubic Bezier segments through
the polygon vertices, tangent-continuous, so an
arc reads as an arc. No shape is completed through
a crossing: a stroke interrupted by another ends
at their interface, exactly as drawn.
Islands and holes follow the nesting:
a region inside another region's hole is its own solid.
Colour tolerance controls segmentation: higher merges
more shades into one region. Colour distinctions, when
set above zero, instead quantizes the image to at most
that many colours, so a gradient becomes exactly that
many bands (plus any line colours the count leaves
room for); zero leaves the count automatic. Speckle and
one-cell teeth along a colour boundary are cleaned away
before the boundary is read. No meeting finishing is
applied on top of the anti-aliasing calculation:
boundary chains are shared by the two regions they
separate and end at the junction the image contains,
so crossings, angle cuts and internal contours keep
the form drawn. The one heading that is set is the
loose end of a line: where its two parallel sides end
free, the scanned cap - often cut with several small
deviations, a notched heading - is replaced by the
single closing segment perpendicular to those
parallel lines, shared by both sides of the boundary.
The Loop simplify control only thins
the calculated boundary points, which removes the
collinear points of a straight edge and leaves a
curve as chords within the simplify tolerance.
Thin closed strokes enclosing an area, such as a frame
or ring, are protected from the speckle cleanup.

The image can come from a file (PNG, JPG and other
formats Qt can read) or be captured from the IngeTrazo
viewport with "Capture from viewport", which grabs
exactly what the viewport shows at that moment. When an
inserted image (or its Group, or a face) is selected,
its plane is detected: the image file of a selected
image plane is used directly when available, and the
geometry is placed on that plane, at its position,
orientation and size, rising along its normal. With no
selected plane the geometry lies on the XY plane. For a
viewport capture without a selected plane, the dominant
border colour is treated as background and cropped away.

How to use
----------
1. Click "Choose image", or frame the model in the
   viewport and click "Capture from viewport".
2. Set the resolution (cells along the longer side,
   400 by default; larger values up to 1600 read finer
   detail but take longer and make more faces), the
   model width, the height scale (0.10 by default), the
   base thickness, the colour tolerance (or a colour
   distinction count for gradients) and how much the
   loops are simplified. "Displace by brightness" and
   its Midlevel control the symmetric displacement
   described above; untick it and no displacement
   happens at all: every element keeps the same
   height, base on the datum and top exactly at the
   base thickness, regardless of brightness, Invert,
   Height scale and Midlevel. With the option on,
   every base stays on the common datum and the
   walls extend to the displaced tops, white above
   the Midlevel and black below it, so the result
   reads as joined terraces with nothing floating.
   "Displacement transition" has three spatial
   alternatives to the terraces. TIN (spatial grid)
   reads the image on a regular grid (TIN / loop /
   contour grid cells across the width, 300 by
   default): every grid node is a vertex at the displaced height of its brightness
   and each cell is two triangles on the same
   diagonal, a triangulated surface with no plateau
   and no inset. Loop to loop works inside the same
   grid: every cell loop is fixed at a 50% inset,
   collapsed to the cell centre point at the
   displaced height of the cell brightness, so the
   flat seam disappears and each cell is a pyramid
   apex joined to its neighbours, one continuous
   grid skin. Contour curves reads iso-brightness
   contour loops at the chosen number of levels on
   the same grid and skins the band between each
   successive pair of contour loops, so the relief
   rises curve by curve; the highest band caps the
   top and walls drop to the common base.
3. Optionally tick "Save one group per colour region"
   to create a separate Group for each colour region
   instead of one Group holding them all.
4. Click "Create geometry". The result can be printed,
   sectioned or edited like any other object.
"""
from __future__ import annotations

import math
import os
import time
import traceback

from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QVector3D
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDoubleSpinBox, QFileDialog,
    QFormLayout,
    QLabel, QMessageBox, QSpinBox, QPushButton, QVBoxLayout,
    QWidget,
)

try:
    from core.group import Group
    from core.mesh import Mesh
    CORE_OK = True
    CORE_ERROR = None
except Exception as exc:  # pragma: no cover
    Group = Mesh = None
    CORE_OK = False
    CORE_ERROR = exc

try:
    from tools.base import Tool
except Exception:  # pragma: no cover
    try:
        from plugins import Tool
    except Exception:  # pragma: no cover
        Tool = object

try:
    from views.extension_api import ExtensionApp
except Exception:  # pragma: no cover
    ExtensionApp = None

PLUGIN_NAME = "Image to Geometry"
EPS = 1.0e-9


# ---------------------------------------------------------------- sampling
# Plain data in and out, so the geometry is testable without Qt.

def grid_size(image_w, image_h, resolution):
    """Cell counts keeping the image aspect ratio.

    ``resolution`` is the number of cells along the longer
    side. Returns (cols, rows), each at least 1.
    """
    resolution = max(1, int(resolution))
    if image_w >= image_h:
        cols = resolution
        rows = max(1, round(resolution * image_h / image_w))
    else:
        rows = resolution
        cols = max(1, round(resolution * image_w / image_h))
    return cols, rows


def brightness(pixel):
    """Perceived brightness of an (r, g, b, a) sample, 0..1.

    Transparent pixels count as zero height.
    """
    r, g, b, a = pixel
    return (0.2126 * r + 0.7152 * g + 0.0722 * b) * a


def displacement_offset(value, height_scale,
                        midlevel=0.5, value_range=None):
    """Signed displacement for a brightness ``value``.

    ``value`` is first normalised over ``value_range``
    - the darkest and brightest colours present - so
    the span present is used in full even when no
    colour is near white (a gradient of mid tones
    used to sit entirely below the Midlevel and not
    move at all). The Midlevel is the neutral point
    of that span and the displacement is symmetric
    about it: the brightest colour rises a full
    height scale above the neutral top, the darkest
    sinks a full height scale below it, and each side
    is scaled by its own share of the span, so
    colours below the Midlevel are differentiated
    just as fully as colours above it - neither side
    is clipped flat or compressed. The offset moves
    the top; the walls extend from the common base
    datum to that top, so the relief stays connected
    and no element floats.
    """
    level = max(0.0, min(1.0, float(midlevel)))
    if value_range is not None:
        low, high = value_range
        if high - low > EPS:
            value = (value - low) / (high - low)
        else:
            value = 0.0
    value = max(0.0, min(1.0, value))
    if value >= level:
        fraction = ((value - level) / (1.0 - level)
                    if level < 1.0 else 0.0)
    else:
        fraction = (-(level - value) / level
                    if level > 0.0 else 0.0)
    return max(-1.0, min(1.0, fraction)) * height_scale


def displaced_height(value, height_scale, base_thickness,
                     displacement=False, midlevel=0.5,
                     value_range=None):
    """Top height for a brightness ``value`` in 0..1.

    Without ``displacement`` there is no brightness
    height at all: every element has the same height,
    its top exactly at ``base_thickness`` above the
    common base datum, whatever ``value``,
    ``height_scale`` and ``midlevel`` say. With
    ``displacement`` the neutral top - a colour
    normalised to the Midlevel - sits one height
    scale above the base thickness, and the top moves
    by the signed ``displacement_offset`` from there:
    the brightest top is the base thickness plus
    twice the height scale, the darkest top is
    exactly the base thickness, so even the lowest
    terrace stands the full base thickness above the
    common base its walls extend down to.
    """
    if displacement:
        return (base_thickness + height_scale
                + displacement_offset(
                    value, height_scale, midlevel,
                    value_range))
    return base_thickness


def _wall_points(x0, y0, x1, y1, z_top, ccw, z_base=0.0):
    """Lateral wall quad with its normal facing outward.

    The outer loop runs counter-clockwise and a hole
    clockwise, so the edge direction already reverses
    between them and one fixed vertex order faces
    outward on both. Reversing the order again for
    the hole faced its wall into the solid, and
    IngeTrazo rendered that inner wall grey whatever
    colour it was painted - the inside of a frame
    came out colourless while its outside kept the
    region colour.
    """
    return [(x0, y0, z_top), (x0, y0, z_base),
            (x1, y1, z_base), (x1, y1, z_top)]


def build_faces(samples, cols, rows, width, height_scale,
                base_thickness, invert=False,
                displacement=False, midlevel=0.5):
    """Heightfield solid from a (rows+1) x (cols+1) sample grid.

    ``samples`` is a list of rows of (r, g, b, a) tuples with
    components in 0..1, first row = top of the image. The
    model is centred on the origin in plan and its base
    sits on the common z = 0 datum. Without
    displacement every top sits exactly at the base
    thickness, whatever the brightness. With
    displacement each top moves by its full signed
    offset about the Midlevel - white up, black down -
    while the side walls extend from the common base
    to the displaced top, so the relief is connected
    and nothing floats. Returns a
    list of (points, colour) faces; points are
    (x, y, z) tuples and colour is an (r, g, b) tuple.
    Top cells, lateral walls and the base all carry
    the colour of the
    samples they come from.
    """
    if cols < 1 or rows < 1:
        raise ValueError("Resolution must be at least 1 cell.")
    if len(samples) != rows + 1 or any(
            len(row) != cols + 1 for row in samples):
        raise ValueError("Sample grid does not match resolution.")
    depth = width * rows / cols
    dx = width / cols
    dy = depth / rows

    def vertex(col, row):
        value = brightness(samples[row][col])
        if invert:
            value = 1.0 - value
        z = displaced_height(value, height_scale,
                             base_thickness, displacement,
                             midlevel)
        # The base vertex under the top one, on the
        # common datum: the wall extends from there to
        # the displaced top. The common base does not
        # interrupt the displacement - the top still
        # moves by its full signed offset.
        z_base = 0.0
        # Image top row maps to +y, so the relief reads like
        # the image when viewed from above with +y up.
        x = -width / 2.0 + col * dx
        y = depth / 2.0 - row * dy
        return (x, y, z), (x, y, z_base)

    pairs = [[vertex(c, r) for c in range(cols + 1)]
             for r in range(rows + 1)]
    grid = [[pair[0] for pair in row] for row in pairs]
    base_grid = [[pair[1] for pair in row]
                 for row in pairs]
    faces = []
    for r in range(rows):
        for c in range(cols):
            corners = [samples[r][c], samples[r][c + 1],
                       samples[r + 1][c + 1], samples[r + 1][c]]
            colour = tuple(
                sum(p[i] for p in corners) / 4.0
                for i in range(3))
            faces.append(([grid[r][c], grid[r][c + 1],
                           grid[r + 1][c + 1], grid[r + 1][c]],
                          colour))
    # Side walls down to the common base datum, then
    # the flat base itself.
    boundary = (
        [(c, 0) for c in range(cols + 1)] +
        [(cols, r) for r in range(1, rows + 1)] +
        [(c, rows) for c in range(cols - 1, -1, -1)] +
        [(0, r) for r in range(rows - 1, 0, -1)])
    for index in range(len(boundary)):
        c0, r0 = boundary[index]
        c1, r1 = boundary[(index + 1) % len(boundary)]
        top0, top1 = grid[r0][c0], grid[r1][c1]
        wall_colour = tuple(
            (samples[r0][c0][i] + samples[r1][c1][i]) / 2.0
            for i in range(3))
        faces.append(([top0, top1,
                       base_grid[r1][c1],
                       base_grid[r0][c0]],
                      wall_colour))
    flat = [pixel for row in samples for pixel in row]
    base_colour = tuple(
        sum(pixel[i] for pixel in flat) / len(flat)
        for i in range(3))
    faces.append(([(-width / 2.0, -depth / 2.0, 0.0),
                   (width / 2.0, -depth / 2.0, 0.0),
                   (width / 2.0, depth / 2.0, 0.0),
                   (-width / 2.0, depth / 2.0, 0.0)],
                  base_colour))
    return faces


# ---------------------------------------------------------------- contours
# Marching squares on the brightness grid, chained into
# closed loops. Plain data in and out, like build_faces.

def _contour_segments(field, cols, rows):
    """Marching-squares segments where field crosses zero.

    ``field`` is (rows+1) x (cols+1); positive means inside
    the selected area. The grid is padded with one outside
    border so areas touching the image edge still close.
    Segments are in grid coordinates, (x, y) with x along
    columns and y along rows.
    """
    def value(c, r):
        if c < 0 or r < 0 or c > cols or r > rows:
            return -1.0
        return field[r][c]

    segments = []
    for r in range(-1, rows + 1):
        for c in range(-1, cols + 1):
            corners = [(c, r), (c + 1, r), (c + 1, r + 1),
                       (c, r + 1)]
            values = [value(x, y) for x, y in corners]
            inside = [v > 0.0 for v in values]
            if all(inside) or not any(inside):
                continue
            # Crossing point on each cell edge, or None.
            # Edges: 0 top, 1 right, 2 bottom, 3 left.
            edge_pairs = [(0, 1), (1, 2), (2, 3), (3, 0)]
            crossings = []
            for a, b in edge_pairs:
                if inside[a] == inside[b]:
                    crossings.append(None)
                    continue
                t = values[a] / (values[a] - values[b])
                crossings.append((
                    corners[a][0] + t * (corners[b][0]
                                         - corners[a][0]),
                    corners[a][1] + t * (corners[b][1]
                                         - corners[a][1])))
            points = [pt for pt in crossings if pt is not None]
            if len(points) == 2:
                segments.append((points[0], points[1]))
            elif len(points) == 4:
                # Saddle: pair by the centre value so the
                # two areas join or separate consistently.
                centre_inside = sum(values) > 0.0
                if inside[0] == centre_inside:
                    pairs = [(0, 1), (2, 3)]
                else:
                    pairs = [(3, 0), (1, 2)]
                for a, b in pairs:
                    segments.append((crossings[a], crossings[b]))
    return segments


def _chain_loops(segments):
    """Chain unordered segments into closed loops."""
    def key(point):
        return (round(point[0], 6), round(point[1], 6))

    adjacency = {}
    for index, (a, b) in enumerate(segments):
        adjacency.setdefault(key(a), []).append(index)
        adjacency.setdefault(key(b), []).append(index)
    used = [False] * len(segments)
    loops = []
    for start in range(len(segments)):
        if used[start]:
            continue
        used[start] = True
        loop = [segments[start][0], segments[start][1]]
        while key(loop[-1]) != key(loop[0]):
            nxt = None
            for index in adjacency.get(key(loop[-1]), []):
                if not used[index]:
                    nxt = index
                    break
            if nxt is None:
                break
            used[nxt] = True
            a, b = segments[nxt]
            loop.append(b if key(a) == key(loop[-1]) else a)
        if len(loop) >= 4 and key(loop[-1]) == key(loop[0]):
            loops.append(loop[:-1])
    return loops


def _signed_area(loop):
    total = 0.0
    for index in range(len(loop)):
        x0, y0 = loop[index]
        x1, y1 = loop[(index + 1) % len(loop)]
        total += x0 * y1 - x1 * y0
    return total / 2.0


def _simplify_loop(loop, tolerance):
    """Douglas-Peucker on a closed loop (grid units)."""
    if tolerance <= 0.0 or len(loop) < 5:
        return loop
    # Anchor at the point farthest from the centroid so the
    # closed loop splits into two open chains.
    cx = sum(p[0] for p in loop) / len(loop)
    cy = sum(p[1] for p in loop) / len(loop)
    anchor = max(range(len(loop)),
                 key=lambda i: (loop[i][0] - cx) ** 2
                 + (loop[i][1] - cy) ** 2)
    ring = loop[anchor:] + loop[:anchor] + [loop[anchor]]

    def simplify(chain):
        if len(chain) < 3:
            return chain
        ax, ay = chain[0]
        bx, by = chain[-1]
        dx, dy = bx - ax, by - ay
        length = math.hypot(dx, dy)
        worst, worst_dist = None, tolerance
        for index in range(1, len(chain) - 1):
            px, py = chain[index]
            if length <= EPS:
                dist = math.hypot(px - ax, py - ay)
            else:
                dist = abs(dy * px - dx * py
                           + bx * ay - by * ax) / length
            if dist > worst_dist:
                worst, worst_dist = index, dist
        if worst is None:
            return [chain[0], chain[-1]]
        return (simplify(chain[:worst + 1])[:-1]
                + simplify(chain[worst:]))

    result = simplify(ring)[:-1]
    return result if len(result) >= 3 else loop


def _simplify_chain(points, tolerance):
    """Douglas-Peucker on an open chain, order preserved.

    The closed-loop simplifier above anchors at the point
    farthest from the centroid and returns the loop
    rotated to that anchor. Feeding it an open chain
    between two corners therefore started the chain at
    its far end: the rebuilt loop jumped across to that
    end and back, drawing a straight chord separated
    from, and duplicating, the line the chain belonged
    to (the diagonal between the two interrupted arcs).
    An open chain must keep its endpoints and its order.
    """
    if tolerance <= 0.0 or len(points) < 3:
        return list(points)
    ax, ay = points[0]
    bx, by = points[-1]
    dx, dy = bx - ax, by - ay
    length = math.hypot(dx, dy)
    worst, worst_dist = None, tolerance
    for index in range(1, len(points) - 1):
        px, py = points[index]
        if length <= EPS:
            dist = math.hypot(px - ax, py - ay)
        else:
            dist = abs(dy * px - dx * py
                       + bx * ay - by * ax) / length
        if dist > worst_dist:
            worst, worst_dist = index, dist
    if worst is None:
        return [points[0], points[-1]]
    return (_simplify_chain(points[:worst + 1], tolerance)[:-1]
            + _simplify_chain(points[worst:], tolerance))


def _clean_loop_points(loop):
    """Drop duplicate, near-duplicate and spike points.

    Marching squares on a noisy boundary leaves teeth: a
    vertex whose two neighbours lie in nearly the same
    direction from it, over a short distance (a smooth
    curve point has them in opposite directions).
    Extruded, each tooth becomes a thin splinter wall. Removing the spike vertex (and
    points closer than a fifth of a cell to their
    neighbour) keeps the loop shape and kills the
    splinters. Genuine corners, even acute ones with
    long edges, are untouched.
    """
    points = []
    for point in loop:
        if not points or math.hypot(
                point[0] - points[-1][0],
                point[1] - points[-1][1]) > 0.2:
            points.append(point)
    if len(points) > 1 and math.hypot(
            points[0][0] - points[-1][0],
            points[0][1] - points[-1][1]) <= 0.2:
        points.pop()
    changed = True
    while changed and len(points) > 3:
        changed = False
        kept = []
        for index, point in enumerate(points):
            prev = points[index - 1]
            nxt = points[(index + 1) % len(points)]
            ax, ay = prev[0] - point[0], prev[1] - point[1]
            bx, by = nxt[0] - point[0], nxt[1] - point[1]
            la = math.hypot(ax, ay)
            lb = math.hypot(bx, by)
            if (la > EPS and lb > EPS
                    and min(la, lb) < 1.2
                    and (ax * bx + ay * by) / (la * lb)
                    > 0.82):
                changed = True
                continue
            kept.append(point)
        points = kept
    return points


def _point_in_loop(point, loop):
    x, y = point
    inside = False
    for index in range(len(loop)):
        x0, y0 = loop[index]
        x1, y1 = loop[(index + 1) % len(loop)]
        if (y0 > y) != (y1 > y):
            cross_x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
            if x < cross_x:
                inside = not inside
    return inside


def _colour_distance(a, b):
    return math.sqrt(sum((a[i] - b[i]) ** 2
                         for i in range(3)))


def background_colour(samples, cols, rows):
    """Dominant border colour: the image background.

    Border samples are bucketed coarsely and the fullest
    bucket wins, so a viewport's flat grey surround is
    recognised even with axes crossing the border.
    """
    border = (list(samples[0]) + list(samples[rows])
              + [samples[r][0] for r in range(rows + 1)]
              + [samples[r][cols] for r in range(rows + 1)])
    buckets = {}
    for pixel in border:
        if pixel[3] < 0.5:
            continue
        key = tuple(round(pixel[i] * 8) for i in range(3))
        buckets.setdefault(key, []).append(pixel)
    if not buckets:
        return None
    fullest = max(buckets.values(), key=len)
    # Only call it background when it really dominates.
    if len(fullest) < 0.35 * len(border):
        return None
    return tuple(sum(px[i] for px in fullest) / len(fullest)
                 for i in range(3)) + (1.0,)


def prepare_loop_samples(samples, cols, rows, threshold,
                         invert=False, crop=True):
    """Crop to the subject and relativise the threshold.

    Returns (samples, cols, rows, threshold, background).
    Background-coloured and transparent samples are masked
    out by the caller through ``background``; the crop
    keeps a two-cell margin around everything that is not
    background. ``threshold`` 0.5 becomes the midpoint
    between the background brightness and the darkest
    (brightest when inverted) subject brightness, so the
    same setting works on a white page and on the grey
    viewport surround.
    """
    background = background_colour(samples, cols, rows)
    if background is None:
        return samples, cols, rows, threshold, None
    mask = [[samples[r][c][3] >= 0.5
             and _colour_distance(samples[r][c], background)
             >= 0.07 for c in range(cols + 1)]
            for r in range(rows + 1)]
    # Connected subject components. Axes, grid dots and
    # edge lines in a viewport capture form long thin
    # components with a near-empty bounding box; dropping
    # those keeps them out of the crop and the loops,
    # while separate letters of a logo all survive.
    seen = [bytearray(cols + 1)
            for _ in range(rows + 1)]
    components = []
    for r in range(rows + 1):
        for c in range(cols + 1):
            if not mask[r][c] or seen[r][c]:
                continue
            stack = [(c, r)]
            seen[r][c] = 1
            cells = []
            while stack:
                x, y = stack.pop()
                cells.append((x, y))
                for nx, ny in ((x + 1, y), (x - 1, y),
                               (x, y + 1), (x, y - 1)):
                    if (0 <= nx <= cols and 0 <= ny <= rows
                            and mask[ny][nx]
                            and not seen[ny][nx]):
                        seen[ny][nx] = 1
                        stack.append((nx, ny))
            xs = [cell[0] for cell in cells]
            ys = [cell[1] for cell in cells]
            box = ((max(xs) - min(xs) + 1)
                   * (max(ys) - min(ys) + 1))
            components.append((cells, len(cells) / box))
    if not components:
        return samples, cols, rows, threshold, background
    largest = max(len(cells) for cells, _fill in components)
    boxes = []
    for cells, _fill in components:
        xs = [cell[0] for cell in cells]
        ys = [cell[1] for cell in cells]
        boxes.append((min(xs), min(ys), max(xs), max(ys)))
    def nested(index):
        # An island inside a hole (or a ring inside a
        # region) lies within the bounding box of a larger
        # component; keep it however thin or small it is.
        box = boxes[index]
        for other, other_box in enumerate(boxes):
            if other == index:
                continue
            if (other_box[0] <= box[0] and other_box[1] <= box[1]
                    and box[2] <= other_box[2]
                    and box[3] <= other_box[3]
                    and (other_box[2] - other_box[0])
                    * (other_box[3] - other_box[1])
                    > (box[2] - box[0]) * (box[3] - box[1])):
                return True
        return False
    kept = [cells for index, (cells, fill)
            in enumerate(components)
            if fill >= 0.06 or len(cells) >= 0.5 * largest
            or nested(index)]
    if not kept:
        kept = [max(components,
                    key=lambda item: len(item[0]))[0]]
    keep_mask = [[False] * (cols + 1)
                 for _ in range(rows + 1)]
    subject = []
    min_c, min_r, max_c, max_r = cols, rows, 0, 0
    for cells in kept:
        for c, r in cells:
            keep_mask[r][c] = True
            subject.append(brightness(samples[r][c]))
            min_c = min(min_c, c)
            max_c = max(max_c, c)
            min_r = min(min_r, r)
            max_r = max(max_r, r)
    samples = [[samples[r][c] if keep_mask[r][c]
                else background for c in range(cols + 1)]
               for r in range(rows + 1)]
    bg_value = brightness(background)
    if invert:
        extreme = max(subject)
        effective = bg_value + threshold * max(
            0.0, extreme - bg_value)
    else:
        extreme = min(subject)
        effective = extreme + threshold * max(
            0.0, bg_value - extreme)
    if not crop:
        # Keep the full image frame so loop positions stay
        # registered with the image plane they came from.
        return samples, cols, rows, effective, background
    margin = 2
    c0 = max(0, min_c - margin)
    c1 = min(cols, max_c + margin)
    r0 = max(0, min_r - margin)
    r1 = min(rows, max_r + margin)
    if c1 - c0 < 2 or r1 - r0 < 2:
        return samples, cols, rows, effective, background
    cropped = [row[c0:c1 + 1] for row in samples[r0:r1 + 1]]
    return cropped, c1 - c0, r1 - r0, effective, background


def contour_loops(samples, cols, rows, threshold=0.5,
                  invert=False, simplify=0.5,
                  background=None):
    """Closed loops around the thresholded area.

    Darker than ``threshold`` is selected, brighter when
    ``invert``; background-coloured and transparent
    samples are never selected. Loops are in grid
    coordinates clamped to the image, simplified by
    ``simplify`` cells. Tiny loops and thin slivers
    (axes, edge lines in a viewport capture) are dropped.
    """
    field = []
    for r in range(rows + 1):
        row = []
        for c in range(cols + 1):
            pixel = samples[r][c]
            if pixel[3] < 0.5 or (background is not None
                    and _colour_distance(pixel, background)
                    < 0.07):
                row.append(-1.0)
                continue
            value = brightness(pixel)
            row.append(value - threshold if invert
                       else threshold - value)
        field.append(row)
    return _loops_from_field(field, cols, rows, simplify)


def _loops_from_field(field, cols, rows, simplify=0.5,
                      drop_small=True, min_area=0.75):
    """Closed, simplified loops where a field is positive.

    Tiny loops and thin slivers are dropped only when
    ``drop_small`` and they stand alone; a small or thin
    loop nested inside another loop is a hole or an
    island and must survive, however small it is.
    """
    loops = []
    for loop in _chain_loops(
            _contour_segments(field, cols, rows)):
        clamped = []
        for x, y in loop:
            point = (min(max(x, 0.0), float(cols)),
                     min(max(y, 0.0), float(rows)))
            if not clamped or math.hypot(
                    point[0] - clamped[-1][0],
                    point[1] - clamped[-1][1]) > 1.0e-6:
                clamped.append(point)
        if len(clamped) > 1 and math.hypot(
                clamped[0][0] - clamped[-1][0],
                clamped[0][1] - clamped[-1][1]) <= 1.0e-6:
            clamped.pop()
        clamped = _clean_loop_points(
            _simplify_loop(_clean_loop_points(clamped),
                           simplify))
        if len(clamped) < 3:
            continue
        if abs(_signed_area(clamped)) < min_area:
            continue
        loops.append(clamped)
    if not drop_small:
        return loops
    kept = []
    for index, loop in enumerate(loops):
        area = abs(_signed_area(loop))
        xs = [pt[0] for pt in loop]
        ys = [pt[1] for pt in loop]
        thin = min(max(xs) - min(xs),
                   max(ys) - min(ys)) < 1.6
        small = area < max(3.0, 0.001 * cols * rows)
        sliver = thin and area < 0.02 * cols * rows
        if small or sliver:
            nested = any(
                other_index != index
                and _point_in_loop(loop[0], other)
                for other_index, other in enumerate(loops))
            contains = any(
                other_index != index
                and _point_in_loop(other[0], loop)
                for other_index, other in enumerate(loops))
            if not nested and not contains:
                continue
        kept.append(loop)
    return kept


def _segments_cross(a, b, c, d):
    def orient(p, q, r):
        return ((q[0] - p[0]) * (r[1] - p[1])
                - (q[1] - p[1]) * (r[0] - p[0]))
    o1, o2 = orient(a, b, c), orient(a, b, d)
    o3, o4 = orient(c, d, a), orient(c, d, b)
    return ((o1 > 0) != (o2 > 0) and (o3 > 0) != (o4 > 0)
            and abs(o1) > EPS and abs(o2) > EPS
            and abs(o3) > EPS and abs(o4) > EPS)


def _keyhole(outer, holes, obstacles=()):
    """One polygon for a face with holes (bridge splices).

    The bridge to each hole is the shortest one that does
    not cross another loop, so an island sitting inside
    the hole is never cut by the bridge.
    """
    polygon = list(outer)
    for hole in holes:
        candidates = []
        for i, p in enumerate(polygon):
            for j, q in enumerate(hole):
                dist = (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2
                candidates.append((dist, i, j))
        candidates.sort()
        best = candidates[0]
        for dist, i, j in candidates[:200]:
            p, q = polygon[i], hole[j]
            crosses = False
            for loop in list(obstacles) + list(holes):
                if loop is hole:
                    continue
                for k in range(len(loop)):
                    if _segments_cross(
                            p, q, loop[k],
                            loop[(k + 1) % len(loop)]):
                        crosses = True
                        break
                if crosses:
                    break
            if not crosses:
                best = (dist, i, j)
                break
        _dist, i, j = best
        ring = hole[j:] + hole[:j]
        polygon = (polygon[:i + 1] + ring + [ring[0],
                   polygon[i]] + polygon[i + 1:])
    return polygon


def build_loop_faces(samples, cols, rows, width,
                     height_scale, base_thickness,
                     threshold=0.5, invert=False,
                     simplify=0.5, preserve_frame=False):
    """Extruded solids from the threshold contour loops.

    Returns (faces, loop_count). Even nesting depth loops
    are region outlines; odd depth loops are their holes.
    Each region is one closed solid with its base
    aligned on the z = 0 datum: keyhole top and base
    faces plus a wall quad per loop edge, all painted
    with the average colour of the selected samples
    inside it - top, base and laterals alike. Only a
    zero top height leaves a flat face on the base.
    """
    samples, cols, rows, threshold, background = (
        prepare_loop_samples(samples, cols, rows,
                             threshold, invert,
                             crop=not preserve_frame))
    loops = contour_loops(samples, cols, rows, threshold,
                          invert, simplify,
                          background=background)
    if not loops:
        raise ValueError(
            "No contour loops at this threshold. Adjust "
            "the threshold or invert the selection.")
    depth = width * rows / cols

    def to_model(loop):
        return [(-width / 2.0 + x / cols * width,
                 depth / 2.0 - y / rows * depth)
                for x, y in loop]

    model_loops = [to_model(loop) for loop in loops]
    # Containment tree: each loop's parent is the smallest
    # loop containing it. Depth alternates solid and hole,
    # so an island inside a hole (depth 2) is a region of
    # its own, a hole inside that island (depth 3) belongs
    # to the island, and so on at any nesting level.
    areas = [abs(_signed_area(loop)) for loop in model_loops]
    parents = []
    for index, loop in enumerate(model_loops):
        containing = [
            other for other in range(len(model_loops))
            if other != index and areas[other] > areas[index]
            and _point_in_loop(loop[0], model_loops[other])]
        parents.append(min(containing, key=lambda o: areas[o])
                       if containing else None)
    depths = []
    for index in range(len(model_loops)):
        depth = 0
        parent = parents[index]
        while parent is not None:
            depth += 1
            parent = parents[parent]
        depths.append(depth)
    regions = []
    region_by_outer = {}
    for index in range(len(model_loops)):
        if depths[index] % 2 == 0:
            region_by_outer[index] = len(regions)
            regions.append([index, []])
    for index in range(len(model_loops)):
        if depths[index] % 2 == 1:
            parent = parents[index]
            if parent in region_by_outer:
                regions[region_by_outer[parent]][1].append(index)
            else:
                # No solid parent found: never lose a loop,
                # build it as a region of its own.
                region_by_outer[index] = len(regions)
                regions.append([index, []])

    def oriented(loop, ccw):
        if (_signed_area(loop) > 0.0) != ccw:
            return list(reversed(loop))
        return list(loop)

    def region_colour(outer_index, hole_indexes):
        outer = loops[outer_index]
        holes = [loops[i] for i in hole_indexes]
        def collect(step):
            totals = [0.0, 0.0, 0.0]
            count = 0
            for r in range(0, rows + 1, step):
                for c in range(0, cols + 1, step):
                    if not _point_in_loop((c, r), outer):
                        continue
                    if any(_point_in_loop((c, r), hole)
                           for hole in holes):
                        continue
                    pixel = samples[r][c]
                    for i in range(3):
                        totals[i] += pixel[i]
                    count += 1
            return totals, count

        totals, count = collect(max(1, cols // 80))
        if not count:
            # A small region can fall between the coarse
            # samples; scan every sample so its colour is
            # still inherited instead of left unpainted.
            totals, count = collect(1)
        if not count:
            return (0.0, 0.0, 0.0)
        return tuple(total / count for total in totals)

    z_top = base_thickness + height_scale
    faces = []
    for outer_index, hole_indexes in regions:
        outer = oriented(model_loops[outer_index], True)
        holes = [oriented(model_loops[i], False)
                 for i in hole_indexes]
        colour = region_colour(outer_index, hole_indexes)
        obstacles = [model_loops[i]
                     for i in range(len(model_loops))
                     if i != outer_index
                     and i not in hole_indexes]
        top = _keyhole(outer, holes, obstacles)
        faces.append(([(x, y, z_top) for x, y in top],
                      colour))
        if z_top > EPS:
            faces.append(([(x, y, 0.0)
                           for x, y in reversed(top)],
                          colour))
            for loop in [outer] + holes:
                ccw = _signed_area(loop) > 0.0
                for index in range(len(loop)):
                    x0, y0 = loop[index]
                    x1, y1 = loop[(index + 1) % len(loop)]
                    faces.append((_wall_points(
                        x0, y0, x1, y1, z_top, ccw),
                        colour))
    return faces, len(loops)


def _quantized_centres(counts, max_colours):
    """Median-cut colour centres, at most ``max_colours``.

    Splitting the colour box with the largest population
    weighted range at its population median divides a
    gradient into that many even bands, while a flat
    field stays one centre however large the count: boxes
    holding a single sampled colour cannot split, and
    centres closer than a hundredth in RGB merge, so
    anti-aliased rim shades do not become regions.
    """
    items = []
    for total in counts.values():
        centre = ((total[0] + total[4]) / total[3],
                  (total[1] + total[5]) / total[3],
                  (total[2] + total[6]) / total[3])
        items.append((centre, total[3]))
    boxes = [items]
    while len(boxes) < max_colours:
        best = None
        for index, box in enumerate(boxes):
            if len(box) < 2:
                continue
            ranges = [
                max(item[0][i] for item in box)
                - min(item[0][i] for item in box)
                for i in range(3)]
            channel = max(range(3), key=lambda i: ranges[i])
            if ranges[channel] <= 0.01:
                continue
            population = sum(item[1] for item in box)
            score = population * ranges[channel]
            if best is None or score > best[0]:
                best = (score, index, channel)
        if best is None:
            break
        _score, index, channel = best
        box = sorted(boxes.pop(index),
                     key=lambda item: item[0][channel])
        total = sum(item[1] for item in box)
        running = 0
        split = 1
        for pos, item in enumerate(box[:-1], 1):
            running += item[1]
            split = pos
            if running >= total / 2.0:
                break
        boxes.append(box[:split])
        boxes.append(box[split:])
    centres = []
    weights = []
    for box in boxes:
        total = sum(item[1] for item in box)
        centre = tuple(
            sum(item[0][i] * item[1] for item in box) / total
            for i in range(3))
        for pos, other in enumerate(centres):
            if _colour_distance(centre, other) < 0.012:
                merged = weights[pos] + total
                centres[pos] = tuple(
                    (other[i] * weights[pos]
                     + centre[i] * total) / merged
                    for i in range(3))
                weights[pos] = merged
                break
        else:
            centres.append(centre)
            weights.append(total)
    return centres


def colour_labels(samples, cols, rows, tolerance=0.25,
                  exclude=None, max_colours=0):
    """Segment samples into colour regions.

    Returns (labels, colours): labels is a (rows+1) x
    (cols+1) grid of region indexes (-1 for transparent
    or excluded background samples) and colours is the
    mean (r, g, b) of each region. Region centres are
    the most frequent colours, at least ``tolerance``
    apart in RGB; every other sample joins its nearest
    centre, so anti-aliased edge pixels fall into one
    of the fields they separate instead of forming thin
    rings of their own. A white field, a black disc and
    a red square therefore come out as three regions.
    """
    # Aggregate sums per quantised colour instead of
    # keeping every sample: at large resolutions the
    # sample lists alone held hundreds of thousands of
    # tuples. Each channel accumulates with the same
    # compensated (Neumaier) summation built-in sum()
    # uses, in scan order, so each centre is bit for
    # bit the mean the sample lists gave.
    counts = {}
    for row_samples in samples:
        for pixel in row_samples:
            if pixel[3] < 0.5:
                continue
            if exclude is not None and _colour_distance(
                    pixel, exclude) < 0.07:
                continue
            key = (round(pixel[0] * 32),
                   round(pixel[1] * 32),
                   round(pixel[2] * 32))
            total = counts.get(key)
            if total is None:
                total = [0.0, 0.0, 0.0, 0, 0.0, 0.0, 0.0]
                counts[key] = total
            for i in range(3):
                value = pixel[i]
                running = total[i]
                merged = running + value
                if abs(running) >= abs(value):
                    total[4 + i] += (running - merged) \
                        + value
                else:
                    total[4 + i] += (value - merged) \
                        + running
                total[i] = merged
            total[3] += 1
    if not counts:
        raise ValueError(
            "No colour regions in the image. Adjust the "
            "colour tolerance.")
    tolerance = max(0.02, float(tolerance))
    if max_colours and int(max_colours) > 0:
        centres = _quantized_centres(
            counts, int(max_colours))
        centre_counts = [0] * len(centres)
    else:
        centres = []
        centre_counts = []
    for _key, total in sorted(
            counts.items(), key=lambda item: -item[1][3]):
        if max_colours and int(max_colours) > 0:
            break
        centre = ((total[0] + total[4]) / total[3],
                  (total[1] + total[5]) / total[3],
                  (total[2] + total[6]) / total[3])
        if not all(_colour_distance(centre, other)
                   >= tolerance for other in centres):
            continue
        # An anti-aliased rim colour is a blend of the two
        # fields it separates and far less frequent than
        # either; it must not become a ring region of its
        # own. A genuine field of that colour, comparable
        # in area to its neighbours, still does.
        blend = False
        for i in range(len(centres)):
            for j in range(i + 1, len(centres)):
                a, b = centres[i], centres[j]
                ab = tuple(b[k] - a[k] for k in range(3))
                size = sum(v * v for v in ab)
                if size <= EPS:
                    continue
                t = sum((centre[k] - a[k]) * ab[k]
                        for k in range(3)) / size
                if not 0.15 < t < 0.85:
                    continue
                near = tuple(a[k] + t * ab[k]
                             for k in range(3))
                if (_colour_distance(centre, near)
                        < tolerance
                        and total[3] < 0.25 * min(
                            centre_counts[i],
                            centre_counts[j])):
                    blend = True
        if blend:
            continue
        centres.append(centre)
        centre_counts.append(total[3])
        if len(centres) >= 64:
            break
    labels = []
    totals = [[0.0, 0.0, 0.0, 0] for _ in centres]
    # Flat fields repeat the same sample hundreds of
    # thousands of times at large resolutions; the
    # nearest centre of an identical sample is the
    # same, so cache it by the sample itself. Squared
    # distance ranks centres exactly as distance does,
    # ties included (first centre wins).
    index_cache = {}
    for row_samples in samples:
        row = []
        for pixel in row_samples:
            index = index_cache.get(pixel)
            if index is None:
                if pixel[3] < 0.5 or (
                        exclude is not None
                        and _colour_distance(
                            pixel, exclude) < 0.07):
                    index = -1
                else:
                    index = 0
                    best = None
                    pr, pg, pb = pixel[0], pixel[1], pixel[2]
                    for i, centre in enumerate(centres):
                        dr = pr - centre[0]
                        dg = pg - centre[1]
                        db = pb - centre[2]
                        dist = dr * dr + dg * dg + db * db
                        if best is None or dist < best:
                            best = dist
                            index = i
                index_cache[pixel] = index
            row.append(index)
            if index >= 0:
                total = totals[index]
                total[0] += pixel[0]
                total[1] += pixel[1]
                total[2] += pixel[2]
                total[3] += 1
        labels.append(row)
    # Paint with the centre colour, not the mean of every
    # assigned sample: anti-aliased rim pixels assigned to
    # a field would grey its white and lift its black.
    colours = []
    remap = {}
    for index, total in enumerate(totals):
        if total[3]:
            remap[index] = len(colours)
            colours.append(centres[index])
    labels = [[remap[label] if label >= 0 else -1
               for label in row] for row in labels]
    return labels, colours


def _thin_stroke_cells(labels, cols, rows):
    """Cells of genuine thin strokes, by label.

    A frame, a ring or an outline one sample wide is
    made of samples with at most two same-label
    neighbours, exactly like a spur tip, so label
    cleaning used to erase it whole and the blurred
    field then produced no loop for it: a black frame
    around the image vanished from the colour regions.
    A long component that is thin everywhere, spans an
    area and closes on itself (no loose ends), or
    nearly closes away from the image border, is a
    stroke. A filled field with teeth is not thin
    everywhere, a straight anti-aliased rim fragment
    along one edge does not span an area, and a
    straight axis line running into the border keeps
    its loose ends on the border, so none of those is
    a stroke.
    """
    strokes = {}
    seen = [bytearray(cols + 1)
            for _ in range(rows + 1)]
    for r in range(rows + 1):
        for c in range(cols + 1):
            if seen[r][c] or labels[r][c] < 0:
                continue
            label = labels[r][c]
            stack = [(c, r)]
            seen[r][c] = 1
            # Count thin samples, loose ends and bounds
            # during the walk instead of keeping every
            # cell of a large field and walking it again;
            # a component that qualifies as a stroke is
            # walked once more to collect its cells.
            count = 0
            thin = 0
            ends = 0
            touches = False
            min_x = max_x = c
            min_y = max_y = r
            while stack:
                x, y = stack.pop()
                count += 1
                if x < min_x:
                    min_x = x
                elif x > max_x:
                    max_x = x
                if y < min_y:
                    min_y = y
                elif y > max_y:
                    max_y = y
                same = 0
                for dr in (-1, 0, 1):
                    ny = y + dr
                    if not 0 <= ny <= rows:
                        continue
                    row_labels = labels[ny]
                    for dc in (-1, 0, 1):
                        if not dr and not dc:
                            continue
                        nx = x + dc
                        if (0 <= nx <= cols
                                and row_labels[nx] == label):
                            same += 1
                if same <= 2:
                    thin += 1
                if same <= 1:
                    ends += 1
                if x in (0, cols) or y in (0, rows):
                    touches = True
                for nx, ny in ((x + 1, y), (x - 1, y),
                               (x, y + 1), (x, y - 1)):
                    if (0 <= nx <= cols and 0 <= ny <= rows
                            and not seen[ny][nx]
                            and labels[ny][nx] == label):
                        seen[ny][nx] = 1
                        stack.append((nx, ny))
            if count < 12 or thin < 0.6 * count:
                continue
            if max_x - min_x < 4 or max_y - min_y < 4:
                continue
            if ends == 0 or (ends <= 2 and not touches):
                cells = strokes.setdefault(label, set())
                stack = [(c, r)]
                cells.add((c, r))
                while stack:
                    x, y = stack.pop()
                    for nx, ny in ((x + 1, y), (x - 1, y),
                                   (x, y + 1), (x, y - 1)):
                        if (0 <= nx <= cols
                                and 0 <= ny <= rows
                                and labels[ny][nx] == label
                                and (nx, ny) not in cells):
                            cells.add((nx, ny))
                            stack.append((nx, ny))
    return strokes


def _clean_colour_labels(labels, cols, rows,
                         samples=None, colours=None):
    """Remove speckle and one-cell teeth from the labels.

    Anti-aliased and compressed boundaries flip single
    samples to the neighbouring colour; each flip used to
    become its own tiny loop and a splinter solid. Small
    or thin connected components of one label are given
    to the label around them, and a sample with at most
    two neighbours of its own label (an isolated pixel
    or the tip of a one-cell spur) joins its majority
    neighbour. A genuine island a few cells across has
    three or more same-label neighbours everywhere and
    survives. A sample is only given away when the
    receiving colour actually covers at least as much
    of it as its own colour does, read from the
    anti-aliased blend: where one piece crosses
    another, the short stretch of the crossed piece
    beside the crossing is a small component, and
    handing its pure samples to the crossing colour
    extended that colour into it as an intermediate
    tooth with a V notch in its straight edge.
    """
    labels = [list(row) for row in labels]

    coverage_cache = {}

    def may_give_away(x, y, label, fill):
        if samples is None or colours is None:
            return True
        # The same sample is asked about in the
        # component pass and again in every spur pass;
        # unmix it once.
        coverage = coverage_cache.get((x, y))
        if coverage is None:
            coverage = _sample_coverage(
                samples[y][x], colours)
            coverage_cache[(x, y)] = coverage
        return coverage.get(fill, 0.0) >= \
            coverage.get(label, 0.0)
    # Small / thin components first.
    seen = [bytearray(cols + 1)
            for _ in range(rows + 1)]
    for r in range(rows + 1):
        for c in range(cols + 1):
            if seen[r][c] or labels[r][c] < 0:
                continue
            label = labels[r][c]
            stack = [(c, r)]
            seen[r][c] = 1
            # Only a component under 12 cells can be
            # given away, so only its first cells are
            # kept; a large field is counted and bounded
            # without building its whole cell list.
            cells = []
            count = 0
            min_x = max_x = c
            min_y = max_y = r
            while stack:
                x, y = stack.pop()
                count += 1
                if count < 12:
                    cells.append((x, y))
                if x < min_x:
                    min_x = x
                elif x > max_x:
                    max_x = x
                if y < min_y:
                    min_y = y
                elif y > max_y:
                    max_y = y
                for nx, ny in ((x + 1, y), (x - 1, y),
                               (x, y + 1), (x, y - 1)):
                    if (0 <= nx <= cols and 0 <= ny <= rows
                            and not seen[ny][nx]
                            and labels[ny][nx] == label):
                        seen[ny][nx] = 1
                        stack.append((nx, ny))
            thin = min(max_x - min_x,
                       max_y - min_y) <= 1
            if count >= 9 and not (thin and count < 12):
                continue
            around = {}
            for x, y in cells:
                for nx, ny in ((x + 1, y), (x - 1, y),
                               (x, y + 1), (x, y - 1)):
                    if (0 <= nx <= cols and 0 <= ny <= rows
                            and labels[ny][nx] >= 0
                            and labels[ny][nx] != label):
                        other = labels[ny][nx]
                        around[other] = around.get(
                            other, 0) + 1
            if around:
                fill = max(around, key=around.get)
                for x, y in cells:
                    if may_give_away(x, y, label, fill):
                        labels[y][x] = fill
    # Genuine thin strokes (a frame, a ring) look like
    # spur tips sample by sample; protect them whole.
    protected = set()
    for cells in _thin_stroke_cells(
            labels, cols, rows).values():
        protected.update(cells)
    # Isolated samples and spur tips. Only a sample
    # with at most two same-label neighbours can move,
    # so the passes work on those candidates instead
    # of rescanning the whole grid (the dominant cost
    # at large resolutions): the first pass takes
    # every candidate in one scan, and a later pass
    # only the changed samples and their neighbours,
    # the only samples whose neighbourhood changed.
    # Updates within a pass still read the labels as
    # they were at the start of the pass.
    def same_neighbours(c, r, label):
        same = 0
        for dr in (-1, 0, 1):
            nr = r + dr
            if not 0 <= nr <= rows:
                continue
            row_labels = labels[nr]
            for dc in (-1, 0, 1):
                if not dr and not dc:
                    continue
                nc = c + dc
                if (0 <= nc <= cols
                        and row_labels[nc] == label):
                    same += 1
                    if same > 2:
                        return same
        return same

    candidates = []
    for r in range(rows + 1):
        row_labels = labels[r]
        for c in range(cols + 1):
            label = row_labels[c]
            if label < 0 or (c, r) in protected:
                continue
            if same_neighbours(c, r, label) <= 2:
                candidates.append((c, r))
    for _pass in range(3):
        if not candidates:
            break
        changed_cells = []
        cleaned = [list(row) for row in labels]
        for c, r in candidates:
            label = labels[r][c]
            if label < 0 or (c, r) in protected:
                continue
            if same_neighbours(c, r, label) > 2:
                continue
            counts = {}
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if not dr and not dc:
                        continue
                    nr, nc = r + dr, c + dc
                    if (0 <= nr <= rows
                            and 0 <= nc <= cols
                            and labels[nr][nc] >= 0):
                        other = labels[nr][nc]
                        counts[other] = counts.get(
                            other, 0) + 1
            if not counts:
                continue
            fill = max(counts, key=counts.get)
            if fill != label and may_give_away(
                    c, r, label, fill):
                cleaned[r][c] = fill
                changed_cells.append((c, r))
        labels = cleaned
        if not changed_cells:
            break
        near = set()
        for c, r in changed_cells:
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    nc, nr = c + dc, r + dr
                    if 0 <= nc <= cols and 0 <= nr <= rows:
                        near.add((nc, nr))
        candidates = [
            (c, r) for c, r in sorted(
                near, key=lambda cell: (cell[1], cell[0]))
            if labels[r][c] >= 0
            and (c, r) not in protected
            and same_neighbours(c, r, labels[r][c]) <= 2]
    return labels


def _sample_coverage(pixel, colours, background=None):
    """Colour coverages of one anti-aliased sample.

    An edge pixel is not a third colour: it is the two
    colours it separates mixed in proportion to the
    area each one covers in the pixel, and a partly
    transparent pixel mixes its colour with the
    outside in proportion to its alpha. Unmixing the
    sample against the region colours therefore
    recovers how much of the pixel each region covers
    - the anti-aliasing calculation the subpixel
    boundary is read from. The best explanation is
    searched as a single colour, a blend of two, or a
    blend of three (where three regions meet in one
    pixel), whichever reproduces the sampled colour
    most closely; a genuine field colour matches its
    own centre and stays whole. Returns a dict
    {label: coverage} summing to one, with label -1
    for the outside (transparent, or the excluded
    background colour when given).
    """
    alpha = min(1.0, max(0.0, float(pixel[3])))
    candidates = list(enumerate(colours))
    if background is not None:
        candidates.append((-1, background[:3]))
    if not candidates:
        return {-1: 1.0}
    if alpha <= EPS:
        return {-1: 1.0}
    # Squared distance ranks the candidates exactly
    # as distance does; the arithmetic is inlined
    # because this runs for every boundary sample and
    # generator expressions dominated its cost at
    # large resolutions. Results are unchanged.
    pr, pg, pb = pixel[0], pixel[1], pixel[2]

    def squared(colour):
        dr = pr - colour[0]
        dg = pg - colour[1]
        db = pb - colour[2]
        return dr * dr + dg * dg + db * db

    ranked = sorted(candidates,
                    key=lambda item: squared(item[1]))
    # Single colour.
    best_error = math.sqrt(squared(ranked[0][1]))
    best = {ranked[0][0]: 1.0}
    # Blend of two colours: project onto the segment
    # between their centres; the projection parameter
    # is the covered fraction of the second colour.
    pool = ranked[:6]
    for i in range(len(pool)):
        for j in range(i + 1, len(pool)):
            (label_a, colour_a), (label_b, colour_b) = \
                pool[i], pool[j]
            abr = colour_b[0] - colour_a[0]
            abg = colour_b[1] - colour_a[1]
            abb = colour_b[2] - colour_a[2]
            size = abr * abr + abg * abg + abb * abb
            if size <= EPS:
                continue
            t = ((pr - colour_a[0]) * abr
                 + (pg - colour_a[1]) * abg
                 + (pb - colour_a[2]) * abb) / size
            t = min(1.0, max(0.0, t))
            error = math.sqrt(squared(
                (colour_a[0] + t * abr,
                 colour_a[1] + t * abg,
                 colour_a[2] + t * abb)))
            if error < best_error - 1.0e-9:
                best_error = error
                best = {label_a: 1.0 - t, label_b: t}
    # Blend of three colours, for a pixel where three
    # regions meet: barycentric coordinates in RGB.
    pool = ranked[:5]
    for i in range(len(pool)):
        for j in range(i + 1, len(pool)):
            for k in range(j + 1, len(pool)):
                labels3 = (pool[i][0], pool[j][0],
                           pool[k][0])
                base, second, third = (pool[i][1],
                                       pool[j][1],
                                       pool[k][1])
                ur = second[0] - base[0]
                ug = second[1] - base[1]
                ub = second[2] - base[2]
                vr = third[0] - base[0]
                vg = third[1] - base[1]
                vb = third[2] - base[2]
                wr = pr - base[0]
                wg = pg - base[1]
                wb = pb - base[2]
                uu = ur * ur + ug * ug + ub * ub
                uv = ur * vr + ug * vg + ub * vb
                vv = vr * vr + vg * vg + vb * vb
                uw = ur * wr + ug * wg + ub * wb
                vw = vr * wr + vg * wg + vb * wb
                det = uu * vv - uv * uv
                if abs(det) <= EPS:
                    continue
                a = (uw * vv - vw * uv) / det
                b = (vw * uu - uw * uv) / det
                weights = (1.0 - a - b, a, b)
                if min(weights) < -1.0e-6:
                    continue
                error = math.sqrt(squared((
                    weights[0] * base[0]
                    + weights[1] * second[0]
                    + weights[2] * third[0],
                    weights[0] * base[1]
                    + weights[1] * second[1]
                    + weights[2] * third[1],
                    weights[0] * base[2]
                    + weights[1] * second[2]
                    + weights[2] * third[2])))
                if error < best_error - 1.0e-9:
                    best_error = error
                    best = {labels3[n]: max(0.0, weights[n])
                            for n in range(3)}
    coverage = {}
    for label, weight in best.items():
        if weight > EPS:
            coverage[label] = coverage.get(label, 0.0) \
                + alpha * weight
    # Whatever alpha does not cover is the outside.
    coverage[-1] = coverage.get(-1, 0.0) + (1.0 - alpha)
    return {label: value for label, value
            in coverage.items() if value > EPS}


def _potrace_optimal_polygon(points, tolerance):
    """Optimal polygon through a boundary run (Potrace).

    Potrace does not thin a boundary greedily: it
    chooses the polygon with the fewest segments such
    that every traced point stays within the tolerance
    of the segment covering it, breaking ties by the
    smallest total squared deviation (the penalty).
    A greedy thinning keeps every tooth that happens
    to poke past the tolerance, and at an eroded
    meeting - where a stroke has been eaten into
    short alternating stubs - those kept teeth become
    a run of tiny alternating walls: the vibrating
    volume at the meeting. The optimal polygon skips
    a tooth whenever one segment covers it within
    tolerance, so no segment is shorter than the
    shape requires. Candidates are first thinned at
    half tolerance so the dynamic program stays
    small; the segment tolerance is reduced by the
    same amount, keeping the total deviation inside
    the simplify tolerance the user asked for.
    Endpoints are always kept, exactly.
    """
    if len(points) < 3:
        return list(points)
    tolerance = max(0.15, tolerance)
    candidates = _simplify_chain(
        points, tolerance * 0.5)
    if len(candidates) < 3:
        return candidates
    limit = tolerance * 0.85
    count = len(candidates)
    # cost[j] = (segments, penalty) reaching candidate
    # j; prev[j] = the candidate before it.
    cost = [None] * count
    prev = [-1] * count
    cost[0] = (0, 0.0)
    for start in range(count - 1):
        if cost[start] is None:
            continue
        ax, ay = candidates[start]
        furthest = min(count - 1, start + 90)
        for end in range(start + 1, furthest + 1):
            bx, by = candidates[end]
            dx, dy = bx - ax, by - ay
            length = math.hypot(dx, dy)
            if end > start + 1 and length <= EPS:
                continue
            penalty = 0.0
            valid = True
            for index in range(start + 1, end):
                px, py = candidates[index]
                if length <= EPS:
                    deviation = math.hypot(px - ax,
                                           py - ay)
                else:
                    deviation = abs(
                        dy * px - dx * py
                        + bx * ay - by * ax) / length
                if deviation > limit:
                    valid = False
                    break
                penalty += deviation * deviation
            if not valid:
                # A longer segment only helps when the
                # chord is still short; once it spans
                # several cells and a point is already
                # outside, extending it does not bring
                # that point back inside in practice,
                # and stopping keeps the program fast.
                if length > 6.0:
                    break
                continue
            # A small per-length term prefers vertices
            # spread along the run over one long chord
            # plus a stub at the end.
            candidate = (cost[start][0] + 1,
                         cost[start][1] + penalty
                         + 0.002 * length)
            if cost[end] is None \
                    or candidate < cost[end]:
                cost[end] = candidate
                prev[end] = start
    if cost[-1] is None:
        return candidates
    result = []
    index = count - 1
    while index >= 0:
        result.append(candidates[index])
        index = prev[index]
    result.reverse()
    # No stub segments: a vertex closer than a cell
    # to its neighbour is a tooth the polygon did not
    # need, unless it is an endpoint of the run.
    cleaned = [result[0]]
    for point in result[1:-1]:
        if math.hypot(point[0] - cleaned[-1][0],
                      point[1] - cleaned[-1][1]) >= 0.9:
            cleaned.append(point)
    cleaned.append(result[-1])
    return cleaned


def _potrace_curve(vertices, simplify, closed=False):
    """Cubic Bezier curve through polygon vertices.

    The second Potrace step: polygon vertices that
    are not corners become a smooth curve, fitted as
    cubic Bezier segments whose control points come
    from the neighbouring vertices (Catmull-Rom form),
    so the tangent is continuous at every vertex and
    the curve passes through the vertices themselves
    instead of cutting inside them. Segments are
    sampled finely enough that the chord error stays
    well under the simplify tolerance. A vertex where
    the direction turns sharply is not smoothed here:
    runs are split at corners before this is called,
    so a rectangle corner and an angle cut keep
    their exact angle.
    """
    count = len(vertices)
    if count < 3:
        return list(vertices)

    def vertex(index):
        if closed:
            return vertices[index % count]
        if index < 0:
            first, second = vertices[0], vertices[1]
            return (2.0 * first[0] - second[0],
                    2.0 * first[1] - second[1])
        if index >= count:
            last, before = vertices[-1], vertices[-2]
            return (2.0 * last[0] - before[0],
                    2.0 * last[1] - before[1])
        return vertices[index]

    result = []
    segments = count if closed else count - 1
    for index in range(segments):
        p0 = vertex(index - 1)
        p1 = vertex(index)
        p2 = vertex(index + 1)
        p3 = vertex(index + 2)
        control1 = (p1[0] + (p2[0] - p0[0]) / 6.0,
                    p1[1] + (p2[1] - p0[1]) / 6.0)
        control2 = (p2[0] - (p3[0] - p1[0]) / 6.0,
                    p2[1] - (p3[1] - p1[1]) / 6.0)
        chord = math.hypot(p2[0] - p1[0],
                           p2[1] - p1[1])
        steps = int(min(8, max(
            1, math.ceil(chord / 14.0))))
        # A segment that barely turns needs no
        # subdivision; one that turns a lot does, so
        # the tangent rotates gradually.
        turn = 0.0
        entering = (p1[0] - p0[0], p1[1] - p0[1])
        leaving = (p2[0] - p1[0], p2[1] - p1[1])
        if math.hypot(*entering) > EPS \
                and math.hypot(*leaving) > EPS:
            turn = abs(math.atan2(
                entering[0] * leaving[1]
                - entering[1] * leaving[0],
                entering[0] * leaving[0]
                + entering[1] * leaving[1]))
        steps = max(steps, int(min(
            8, math.ceil(math.degrees(turn) / 10.0))))
        for step in range(steps):
            t = step / steps
            u = 1.0 - t
            result.append((
                u * u * u * p1[0]
                + 3.0 * u * u * t * control1[0]
                + 3.0 * u * t * t * control2[0]
                + t * t * t * p2[0],
                u * u * u * p1[1]
                + 3.0 * u * u * t * control1[1]
                + 3.0 * u * t * t * control2[1]
                + t * t * t * p2[1]))
    if not closed:
        result.append(vertices[-1])
    return result


def _potrace_run(points, simplify):
    """One run between corners, Potrace style.

    A run that fits a straight line - allowing the
    bow of a cell or so that pixels leave on a long
    rectangle side, which must not turn the side
    into an arc - collapses to its two ends. Any
    other run becomes its optimal polygon, smoothed
    into a Bezier curve through the polygon vertices.
    """
    if len(points) < 3:
        return list(points)
    chord = math.hypot(points[-1][0] - points[0][0],
                       points[-1][1] - points[0][1])
    fit = _fit_line(points)
    if fit is not None and chord >= 3.0:
        _centre, _direction, _rms, _span, \
            deviations = fit
        worst = max(abs(d) for d in deviations)
        third = max(1, len(points) // 3)
        head = points[:third]
        tail = points[-third:]
        entering = (
            sum(p[0] for p in head) / len(head)
            - points[0][0],
            sum(p[1] for p in head) / len(head)
            - points[0][1])
        leaving = (
            points[-1][0]
            - sum(p[0] for p in tail) / len(tail),
            points[-1][1]
            - sum(p[1] for p in tail) / len(tail))
        turn = 0.0
        if math.hypot(*entering) > EPS \
                and math.hypot(*leaving) > EPS:
            turn = abs(math.atan2(
                entering[0] * leaving[1]
                - entering[1] * leaving[0],
                entering[0] * leaving[0]
                + entering[1] * leaving[1]))
        if worst <= max(1.15, 2.2 * simplify,
                        0.045 * chord) \
                and turn <= math.radians(20.0):
            return [points[0], points[-1]]
    vertices = _potrace_optimal_polygon(
        points, simplify)
    if len(vertices) < 3:
        return vertices
    curve = _potrace_curve(vertices, simplify)
    # Overshoot guard: the curve must stay near the
    # traced run. If a control point throws it well
    # outside the simplify tolerance of the polygon,
    # keep the polygon itself.
    limit = 1.8 * simplify + 0.35
    for point in curve:
        nearest = min(
            math.hypot(point[0] - vertex[0],
                       point[1] - vertex[1])
            for vertex in vertices)
        if nearest > max(limit, 2.6):
            return vertices
    return curve


def _potrace_corner_point(points, index, closed):
    """Exact corner: intersection of the side lines.

    The traced corner point itself is rounded by the
    anti-aliasing, and a polygon segment ending near
    it cuts across it - the unnecessary chamfer on
    the rectangle. Potrace adjusts the vertex to
    where the two sides meet: each side line is
    fitted to the traced points a little way from
    the corner, and the corner moves to their
    intersection, bounded so a misread corner cannot
    jump. The two runs sharing the corner share this
    one point, so the angle is exact and no chamfer
    segment is created.
    """
    cumulative = _polyline_cumulative(points, closed)
    total = cumulative[-1]
    distance = cumulative[index]
    lines = []
    for sign in (-1.0, 1.0):
        arm = []
        step = 1.5
        while step <= 7.5:
            at = distance + sign * step
            if closed or 0.0 <= at <= total:
                arm.append(_point_at_distance(
                    points, cumulative, at, closed))
            step += 0.75
        if len(arm) < 3:
            return points[index]
        fit = _fit_line(arm)
        if fit is None:
            return points[index]
        lines.append(fit)
    (centre_a, direction_a, rms_a, _s, _d), \
        (centre_b, direction_b, rms_b, _s, _d) = lines
    if rms_a > 0.6 or rms_b > 0.6:
        return points[index]
    denominator = (direction_a[0] * direction_b[1]
                   - direction_a[1] * direction_b[0])
    if abs(denominator) < math.sin(math.radians(25.0)):
        return points[index]
    offset = (centre_b[0] - centre_a[0],
              centre_b[1] - centre_a[1])
    t = (offset[0] * direction_b[1]
         - offset[1] * direction_b[0]) / denominator
    corner = (centre_a[0] + t * direction_a[0],
              centre_a[1] + t * direction_a[1])
    if math.hypot(corner[0] - points[index][0],
                  corner[1] - points[index][1]) > 1.8:
        return points[index]
    return corner


def _potrace_geometry(points, simplify, closed=False):
    """Smooth tracing of one boundary, Potrace style.

    Inkscape's Trace Bitmap is Potrace: an optimal
    polygon (fewest segments within tolerance), then
    corner detection, then Bezier curve fitting
    between corners. Applied here to the subpixel
    boundary chains read from the image, shared by
    both regions they separate, with junction ends
    kept exactly where the regions meet. Corners -
    rectangle corners, angle cuts on outer or inner
    contours - are split points seated at the
    intersection of their side lines, so they stay
    sharp with no chamfer; everything between corners
    is either a straight segment or a tangent-
    continuous Bezier curve, and the optimal polygon
    leaves no tooth or stub segment at an eroded
    meeting to vibrate.
    """
    cleaned = []
    for point in points:
        if not cleaned or math.hypot(
                point[0] - cleaned[-1][0],
                point[1] - cleaned[-1][1]) > 1.0e-6:
            cleaned.append(point)
    if closed and len(cleaned) > 1 and math.hypot(
            cleaned[0][0] - cleaned[-1][0],
            cleaned[0][1] - cleaned[-1][1]) <= 1.0e-6:
        cleaned.pop()
    if len(cleaned) < 3:
        return cleaned
    corners = _corner_indexes(cleaned, closed)
    if corners:
        seated = list(cleaned)
        for index in corners:
            seated[index] = _potrace_corner_point(
                cleaned, index, closed)
        cleaned = seated
    if closed and not corners:
        # A smooth closed loop: optimal polygon on the
        # ring, then a closed Bezier curve through it.
        anchor = max(
            range(len(cleaned)),
            key=lambda i: (
                cleaned[i][0]
                - sum(p[0] for p in cleaned)
                / len(cleaned)) ** 2
            + (cleaned[i][1]
               - sum(p[1] for p in cleaned)
               / len(cleaned)) ** 2)
        ring = cleaned[anchor:] + cleaned[:anchor]
        vertices = _potrace_optimal_polygon(
            ring + [ring[0]], simplify)
        if len(vertices) > 1 and math.hypot(
                vertices[0][0] - vertices[-1][0],
                vertices[0][1] - vertices[-1][1]) \
                <= 1.0e-6:
            vertices.pop()
        if len(vertices) < 3:
            return _simplify_loop(cleaned, simplify)
        return _potrace_curve(
            vertices, simplify, closed=True)
    if closed:
        extended = cleaned + cleaned
        bounds = corners + [corners[0] + len(cleaned)]
        runs = [extended[bounds[i]:bounds[i + 1] + 1]
                for i in range(len(bounds) - 1)]
    else:
        bounds = [0] + corners + [len(cleaned) - 1]
        runs = [cleaned[bounds[i]:bounds[i + 1] + 1]
                for i in range(len(bounds) - 1)]
    result = []
    for run in runs:
        processed = _potrace_run(run, simplify)
        if result:
            processed = processed[1:]
        result.extend(processed)
    if closed and len(result) > 1 and math.hypot(
            result[0][0] - result[-1][0],
            result[0][1] - result[-1][1]) <= 1.0e-6:
        result.pop()
    if not closed:
        result[0] = points[0]
        result[-1] = points[-1]
    minimum = 3 if closed else 2
    return result if len(result) >= minimum else cleaned


def _aa_loop_geometry(loop, simplify):
    """A closed subpixel boundary loop, Potrace style.

    The points already lie on the calculated
    anti-aliased boundary. They are traced the way
    Inkscape traces a bitmap (Potrace): optimal
    polygon, corners seated at the intersection of
    their side lines, Bezier curve between corners.
    No completion solid is added over a crossing and
    no meeting finishing is invented.
    """
    loop = _clean_loop_points(loop)
    if len(loop) < 3:
        return loop
    return _perpendicular_loop_caps(_clean_loop_points(
        _potrace_geometry(loop, simplify, closed=True)))


def _fit_line(points):
    """Least-squares line through points.

    Returns (centroid, unit direction, rms deviation,
    span along the line), or None for a degenerate set.
    """
    count = len(points)
    if count < 2:
        return None
    cx = sum(p[0] for p in points) / count
    cy = sum(p[1] for p in points) / count
    sxx = sum((p[0] - cx) ** 2 for p in points)
    syy = sum((p[1] - cy) ** 2 for p in points)
    sxy = sum((p[0] - cx) * (p[1] - cy)
              for p in points)
    if sxx + syy <= EPS:
        return None
    theta = 0.5 * math.atan2(2.0 * sxy, sxx - syy)
    direction = (math.cos(theta), math.sin(theta))
    # atan2 branch can pick the minor axis when the
    # spread is mostly vertical; keep the major axis.
    along = sum(((p[0] - cx) * direction[0]
                 + (p[1] - cy) * direction[1]) ** 2
                for p in points)
    if along < 0.5 * (sxx + syy):
        direction = (-direction[1], direction[0])
    normal = (-direction[1], direction[0])
    deviations = [(p[0] - cx) * normal[0]
                  + (p[1] - cy) * normal[1]
                  for p in points]
    rms = math.sqrt(sum(d * d for d in deviations)
                    / count)
    projections = [(p[0] - cx) * direction[0]
                   + (p[1] - cy) * direction[1]
                   for p in points]
    span = max(projections) - min(projections)
    return (cx, cy), direction, rms, span, deviations


def _fit_circle(points):
    """Algebraic (Kasa) circle fit through points.

    Returns (centre, radius, rms radial deviation,
    largest radial deviation), or None when the points
    do not describe a circle.
    """
    count = len(points)
    if count < 5:
        return None
    cx = sum(p[0] for p in points) / count
    cy = sum(p[1] for p in points) / count
    sxx = syy = sxy = sx = sy = 0.0
    sxz = syz = sz = 0.0
    for px, py in points:
        x, y = px - cx, py - cy
        z = x * x + y * y
        sxx += x * x
        syy += y * y
        sxy += x * y
        sx += x
        sy += y
        sxz += x * z
        syz += y * z
        sz += z
    # Solve for D, E, F in x^2 + y^2 + D x + E y + F = 0
    # by Gaussian elimination with partial pivoting.
    matrix = [[sxx, sxy, sx, -sxz],
              [sxy, syy, sy, -syz],
              [sx, sy, float(count), -sz]]
    for col in range(3):
        pivot = max(range(col, 3),
                    key=lambda r: abs(matrix[r][col]))
        if abs(matrix[pivot][col]) <= EPS:
            return None
        matrix[col], matrix[pivot] = \
            matrix[pivot], matrix[col]
        for row in range(col + 1, 3):
            factor = matrix[row][col] / matrix[col][col]
            for k in range(col, 4):
                matrix[row][k] -= factor * matrix[col][k]
    solution = [0.0, 0.0, 0.0]
    for row in (2, 1, 0):
        value = matrix[row][3] - sum(
            matrix[row][k] * solution[k]
            for k in range(row + 1, 3))
        solution[row] = value / matrix[row][row]
    dcoef, ecoef, fcoef = solution
    radius_sq = (dcoef * dcoef + ecoef * ecoef) / 4.0 \
        - fcoef
    if radius_sq <= EPS:
        return None
    centre = (cx - dcoef / 2.0, cy - ecoef / 2.0)
    radius = math.sqrt(radius_sq)
    deviations = [abs(math.hypot(px - centre[0],
                                 py - centre[1])
                      - radius)
                  for px, py in points]
    rms = math.sqrt(sum(d * d for d in deviations)
                    / count)
    return centre, radius, rms, max(deviations)


def _polyline_cumulative(points, closed=False):
    """Cumulative arc lengths along a polyline."""
    cumulative = [0.0]
    count = len(points)
    steps = count if closed else count - 1
    for index in range(steps):
        a = points[index]
        b = points[(index + 1) % count]
        cumulative.append(cumulative[-1] + math.hypot(
            b[0] - a[0], b[1] - a[1]))
    return cumulative


def _point_at_distance(points, cumulative, distance,
                       closed=False):
    """Point at an arc distance along a polyline."""
    total = cumulative[-1]
    if closed and total > EPS:
        distance %= total
    distance = min(max(distance, 0.0), total)
    # Binary search for the containing segment.
    lo, hi = 0, len(cumulative) - 1
    while lo < hi - 1:
        mid = (lo + hi) // 2
        if cumulative[mid] <= distance:
            lo = mid
        else:
            hi = mid
    a = points[lo % len(points)]
    b = points[(lo + 1) % len(points)]
    span = cumulative[lo + 1] - cumulative[lo]
    if span <= EPS:
        return a
    t = (distance - cumulative[lo]) / span
    return (a[0] + t * (b[0] - a[0]),
            a[1] + t * (b[1] - a[1]))


def _corner_indexes(points, closed=False):
    """Sharp corners of a calculated boundary.

    A corner is where the direction measured over an
    arm of a few cells on either side turns sharply -
    the angle cut and the rectangle corner of the
    reference. An arc turns gradually over the same
    arm, so it is not split here; its tangency is
    handled by resampling, not by keeping a vertex.
    """
    cumulative = _polyline_cumulative(points, closed)
    total = cumulative[-1]
    if total < 12.0 or len(points) < 5:
        return []
    arm = min(3.0, total / 6.0)
    turns = []
    for index, point in enumerate(points):
        distance = cumulative[index]
        if not closed and (distance < 0.8 * arm
                           or distance
                           > total - 0.8 * arm):
            turns.append(0.0)
            continue
        before = _point_at_distance(
            points, cumulative, distance - arm, closed)
        after = _point_at_distance(
            points, cumulative, distance + arm, closed)
        entering = (point[0] - before[0],
                    point[1] - before[1])
        leaving = (after[0] - point[0],
                   after[1] - point[1])
        if math.hypot(*entering) <= EPS \
                or math.hypot(*leaving) <= EPS:
            turns.append(0.0)
            continue
        turns.append(math.atan2(
            entering[0] * leaving[1]
            - entering[1] * leaving[0],
            entering[0] * leaving[0]
            + entering[1] * leaving[1]))
    selected = []
    order = sorted(range(len(points)),
                   key=lambda i: -abs(turns[i]))
    for index in order:
        if abs(turns[index]) < math.radians(38.0):
            break
        separated = True
        for other in selected:
            gap = abs(cumulative[index]
                      - cumulative[other])
            if closed:
                gap = min(gap, total - gap)
            # Only suppress duplicate candidates on the
            # same rounded corner. A wider gap also
            # suppressed the second corner of a thin
            # stroke end (the cap is only a few cells
            # wide), leaving one corner per end and
            # decomposing the line into a wedge.
            if gap <= 2.0:
                separated = False
                break
        if separated:
            selected.append(index)
    return sorted(selected)


def _aa_open_chain(points, simplify):
    """One boundary chain between junctions, traced
    Potrace style (see ``_potrace_geometry``).

    The ends are the junction positions read from
    the anti-aliased coverages where the regions
    actually meet, seated on the tangencies of the
    chains meeting there, and they stay exactly
    there: nothing is extended over the crossing,
    completed through it or reshaped into a meeting
    form. Between the ends the optimal polygon
    leaves no tooth or stub at an eroded meeting,
    a straight stretch collapses to its ends and a
    curved stretch becomes a tangent-continuous
    Bezier curve, shared by both regions.
    """
    if len(points) < 3:
        return list(points)
    result = _potrace_geometry(points, simplify)
    result[0] = points[0]
    result[-1] = points[-1]
    return result


def _polyline_length(points):
    return sum(math.hypot(points[i + 1][0] - points[i][0],
                          points[i + 1][1] - points[i][1])
               for i in range(len(points) - 1))


def _heading(cap_points, line_a, line_b, direction):
    """Perpendicular heading across two parallel lines.

    ``line_a``/``line_b`` are (centre, direction) of the
    two parallel side lines of a stroke and ``direction``
    their common direction, pointing toward the loose
    end. The heading is the single segment across the
    stroke at the mean projection of the scanned cap
    points, exactly perpendicular to the parallel
    sides, ending on each side line. Returns
    (point_a, point_b, projection, deviation), where
    deviation is how far the scanned cap points stray
    from that one segment - the notched deviations a
    loose end is not to keep.
    """
    ux, uy = direction
    projection = sum(p[0] * ux + p[1] * uy
                     for p in cap_points) / len(cap_points)
    ends = []
    for centre, side_direction in (line_a, line_b):
        denom = (side_direction[0] * ux
                  + side_direction[1] * uy)
        if abs(denom) <= EPS:
            return None
        step = (projection - centre[0] * ux
                - centre[1] * uy) / denom
        ends.append((centre[0] + side_direction[0] * step,
                     centre[1] + side_direction[1] * step))
    point_a, point_b = ends
    deviation = 0.0
    for point in cap_points:
        deviation = max(
            deviation,
            abs(point[0] * ux + point[1] * uy
                - projection))
    return point_a, point_b, projection, deviation


def _perpendicular_loop_caps(loop):
    """Perpendicular heading on a loose stroke end.

    A closed boundary whose two long parallel sides are
    joined at one end by a short scanned run - the cap
    of a loose line end, often cut with several small
    deviations - gets that run replaced by the single
    heading segment perpendicular to the parallel
    sides. A cap already closing perpendicular, a wide
    field and a shape without parallel sides are left
    exactly as scanned.
    """
    loop = list(loop)
    for _attempt in range(4):
        count = len(loop)
        if count < 4:
            return loop
        segments = []
        for index in range(count):
            start = loop[index]
            end = loop[(index + 1) % count]
            length = math.hypot(end[0] - start[0],
                                end[1] - start[1])
            direction = ((end[0] - start[0]) / length,
                         (end[1] - start[1]) / length) \
                if length > EPS else (0.0, 0.0)
            segments.append((length, direction))
        long_sides = [index for index, (length, _dir)
                      in enumerate(segments)
                      if length >= 7.0]
        best = None
        for i in long_sides:
            for j in long_sides:
                if j == i:
                    continue
                dir_i = segments[i][1]
                dir_j = segments[j][1]
                if abs(dir_i[0] * dir_j[0]
                       + dir_i[1] * dir_j[1]) \
                        < math.cos(math.radians(7.0)):
                    continue
                width = abs(
                    dir_i[0] * (loop[j][1] - loop[i][1])
                    - dir_i[1] * (loop[j][0] - loop[i][0]))
                if not 0.8 <= width <= 18.0:
                    continue
                # The two runs joining the parallel sides:
                # the short one is the loose end cap, the
                # long way round is the stroke body.
                paths = []
                for start, end in (((i + 1) % count, j),
                                   ((j + 1) % count, i)):
                    indexes = [start]
                    while indexes[-1] != end:
                        indexes.append(
                            (indexes[-1] + 1) % count)
                    length = sum(
                        segments[indexes[k]][0]
                        for k in range(len(indexes) - 1))
                    paths.append((length, indexes))
                for cap_length, cap_indexes in paths:
                    if cap_length > max(18.0, 5.0 * width):
                        continue
                    cap_points = [loop[index]
                                  for index in cap_indexes]
                    # Common side direction, toward the cap:
                    # side i is traversed toward its end,
                    # which is the cap start when the short
                    # path leaves side i, and away from it
                    # otherwise.
                    toward = dir_i if cap_indexes[0] \
                        == (i + 1) % count else \
                        (-dir_i[0], -dir_i[1])
                    other = dir_j if toward[0] * dir_j[0] \
                        + toward[1] * dir_j[1] >= 0.0 else \
                        (-dir_j[0], -dir_j[1])
                    ux = toward[0] + other[0]
                    uy = toward[1] + other[1]
                    norm = math.hypot(ux, uy)
                    if norm <= EPS:
                        continue
                    direction = (ux / norm, uy / norm)
                    line_i = (((loop[i][0]
                                 + loop[(i + 1) % count][0])
                                / 2.0,
                               (loop[i][1]
                                + loop[(i + 1) % count][1])
                               / 2.0), dir_i)
                    line_j = (((loop[j][0]
                                 + loop[(j + 1) % count][0])
                                / 2.0,
                               (loop[j][1]
                                + loop[(j + 1) % count][1])
                               / 2.0), dir_j)
                    # Heading ends in cap order: the first
                    # on the side the cap leaves, the second
                    # on the side it reaches.
                    if cap_indexes[0] == (i + 1) % count:
                        lines = (line_i, line_j)
                    else:
                        lines = (line_j, line_i)
                    heading = _heading(cap_points, lines[0],
                                       lines[1], direction)
                    if heading is None:
                        continue
                    point_a, point_b, _proj, deviation = \
                        heading
                    if deviation <= 0.12:
                        continue
                    if math.hypot(point_a[0]
                                  - cap_points[0][0],
                                  point_a[1]
                                  - cap_points[0][1]) > 7.0 \
                            or math.hypot(
                                point_b[0] - cap_points[-1][0],
                                point_b[1]
                                - cap_points[-1][1]) > 7.0:
                        continue
                    heading_length = math.hypot(
                        point_b[0] - point_a[0],
                        point_b[1] - point_a[1])
                    if not 0.7 * width <= heading_length \
                            <= 1.4 * width:
                        continue
                    if best is None or deviation > best[0]:
                        best = (deviation, cap_indexes,
                                point_a, point_b)
        if best is None:
            return loop
        _deviation, cap_indexes, point_a, point_b = best
        rest = []
        index = (cap_indexes[-1] + 1) % count
        while index != cap_indexes[0]:
            rest.append(loop[index])
            index = (index + 1) % count
        headed = [point_a, point_b] + rest
        if len(headed) < 3:
            return loop
        area_before = _signed_area(loop)
        area_after = _signed_area(headed)
        if area_before * area_after <= 0.0 or abs(
                area_after - area_before) \
                > 0.3 * abs(area_before):
            return loop
        loop = headed
    return loop


def _perpendicular_chain_caps(open_chains):
    """Perpendicular heading where one chain wraps the end.

    A loose end with no other piece meeting it has no
    junction at its corners, so its two parallel sides
    and the cap between them arrive as a single open
    chain against the outside, turning back on itself
    in a U. The separate-chain heading cannot see it -
    there are not two side chains to join - so the
    pointed or slanted cap survived while the other
    end of the same line, split by junctions, was
    headed. Here the two long parallel runs inside the
    one chain are found and the short run joining them
    is replaced by the single heading segment
    perpendicular to the parallel sides, exactly as
    for a cap split across chains. Only a chain
    against the outside qualifies: a cap between two
    colours is an angle cut where another piece
    interrupts the stroke and stays as drawn.
    Returns how many headings were set.
    """
    applied = 0
    for entry in open_chains:
        pair, chain = entry[0], entry[1]
        if -1 not in pair:
            continue
        for _attempt in range(4):
            count = len(chain)
            if count < 4:
                break
            segments = []
            for index in range(count - 1):
                start, end = chain[index], chain[index + 1]
                length = math.hypot(end[0] - start[0],
                                    end[1] - start[1])
                direction = ((end[0] - start[0]) / length,
                             (end[1] - start[1]) / length) \
                    if length > EPS else (0.0, 0.0)
                segments.append((length, direction))
            long_sides = [index for index, (length, _dir)
                          in enumerate(segments)
                          if length >= 7.0]
            best = None
            for i in long_sides:
                for j in long_sides:
                    if j <= i:
                        continue
                    dir_i = segments[i][1]
                    dir_j = segments[j][1]
                    # Traversed in one chain, the two
                    # sides of a loose end run in
                    # opposite directions: one toward
                    # the cap, the other away from it.
                    if dir_i[0] * dir_j[0] \
                            + dir_i[1] * dir_j[1] \
                            > -math.cos(math.radians(8.0)):
                        continue
                    width = abs(
                        dir_i[0] * (chain[j][1] - chain[i][1])
                        - dir_i[1] * (chain[j][0]
                                      - chain[i][0]))
                    if not 0.8 <= width <= 18.0:
                        continue
                    cap_points = chain[i + 1:j + 1]
                    cap_length = sum(
                        segments[k][0]
                        for k in range(i + 1, j))
                    if cap_length > max(18.0, 5.0 * width):
                        continue
                    # Toward the cap along side i; side
                    # j is traversed away from the cap,
                    # so its toward direction is reversed.
                    toward = dir_i
                    other = (-dir_j[0], -dir_j[1])
                    ux = toward[0] + other[0]
                    uy = toward[1] + other[1]
                    norm = math.hypot(ux, uy)
                    if norm <= EPS:
                        continue
                    direction = (ux / norm, uy / norm)
                    line_i = (((chain[i][0]
                                 + chain[i + 1][0]) / 2.0,
                               (chain[i][1]
                                + chain[i + 1][1]) / 2.0),
                              dir_i)
                    line_j = (((chain[j][0]
                                 + chain[j + 1][0]) / 2.0,
                               (chain[j][1]
                                + chain[j + 1][1]) / 2.0),
                              dir_j)
                    # The cap run can merge into a side
                    # (the pointed tip bends back along
                    # it), so only the points near the
                    # far end of the run are the cap
                    # proper; the rest is side, replaced
                    # by the straight run to the heading.
                    projections = [
                        point[0] * direction[0]
                        + point[1] * direction[1]
                        for point in cap_points]
                    far = max(projections)
                    cap_points = [
                        point for point, projection
                        in zip(cap_points, projections)
                        if projection
                        >= far - 1.5 * width]
                    heading = _heading(cap_points, line_i,
                                       line_j, direction)
                    if heading is None:
                        continue
                    point_a, point_b, _proj, deviation = \
                        heading
                    if deviation <= 0.12:
                        continue
                    if math.hypot(point_a[0]
                                  - cap_points[0][0],
                                  point_a[1]
                                  - cap_points[0][1]) \
                            > max(7.0, width) \
                            or math.hypot(
                                point_b[0] - cap_points[-1][0],
                                point_b[1]
                                - cap_points[-1][1]) \
                            > max(7.0, width):
                        continue
                    heading_length = math.hypot(
                        point_b[0] - point_a[0],
                        point_b[1] - point_a[1])
                    if not 0.7 * width <= heading_length \
                            <= 1.4 * width:
                        continue
                    if best is None or deviation > best[0]:
                        best = (deviation, i, j,
                                point_a, point_b)
            if best is None:
                break
            _deviation, i, j, point_a, point_b = best
            chain = chain[:i + 1] + [point_a, point_b] \
                + chain[j + 1:]
            entry[1] = chain
            applied += 1
    return applied


def _perpendicular_loose_caps(open_chains):
    """Perpendicular heading on a loose line end.

    Where a stroke ends loose - its two long parallel
    sides joined by short boundary chains, at least
    one of them against the outside - the scanned cap
    is often cut with several small deviations, a
    notched heading. Those cap chains are replaced by
    the single heading segment perpendicular to the
    parallel sides: the junction nodes along the cap
    move onto that segment (its ends on the side
    lines, any junction between them projected onto
    it), every chain ending at a moved node follows,
    and each cap chain becomes the straight piece of
    the heading it spans, so the boundary stays shared
    by both sides. A cap between two colours - an
    angle cut where another piece interrupts the
    stroke - has no chain against the outside and is
    left exactly as drawn, as is a cap already closing
    perpendicular. Returns how many headings were set.
    """
    def node(point):
        return (round(point[0], 4), round(point[1], 4))

    applied = 0
    headed_centres = []
    for _attempt in range(8):
        infos = []
        for pair, chain, _traced in open_chains:
            fit = _fit_line(chain) if len(chain) >= 2 \
                else None
            infos.append({
                "pair": pair,
                "points": chain,
                "length": _polyline_length(chain),
                "fit": fit,
                "nodes": (node(chain[0]), node(chain[-1])),
            })
        labels = sorted({label for pair, _chain, _t
                         in open_chains for label in pair
                         if label >= 0})
        best = None
        for label in labels:
            mine = [index for index, info
                    in enumerate(infos)
                    if label in info["pair"]]
            adjacency = {}
            for index in mine:
                for end in (0, 1):
                    adjacency.setdefault(
                        infos[index]["nodes"][end],
                        []).append((index, end))
            # Long straight sides, each end extended
            # through short chains running on in the
            # same direction - the side continuing over
            # another piece - to the junction where the
            # cap proper begins.
            sides = []
            for index in mine:
                info = infos[index]
                if info["length"] < 7.0 \
                        or info["fit"] is None:
                    continue
                centre, fit_dir, rms, span, _dev = \
                    info["fit"]
                if rms > 0.5 or span < 7.0:
                    continue
                for end in (0, 1):
                    far = info["points"][0] if end \
                        else info["points"][-1]
                    near = info["points"][-1] if end \
                        else info["points"][0]
                    toward = (near[0] - far[0],
                              near[1] - far[1])
                    norm = math.hypot(*toward)
                    if norm <= EPS:
                        continue
                    toward = (toward[0] / norm,
                              toward[1] / norm)
                    used = {index}
                    extension = []
                    current = info["nodes"][end]
                    travelled = 0.0
                    while travelled <= 14.0:
                        choice = None
                        for other, other_end in \
                                adjacency.get(current, []):
                            if other in used:
                                continue
                            other_info = infos[other]
                            if other_info["length"] > 12.0:
                                continue
                            start = other_info["points"][
                                0 if other_end == 0 else -1]
                            finish = other_info["points"][
                                -1 if other_end == 0 else 0]
                            step = (finish[0] - start[0],
                                    finish[1] - start[1])
                            step_length = math.hypot(*step)
                            if step_length <= EPS:
                                continue
                            alignment = (
                                step[0] * toward[0]
                                + step[1] * toward[1]) \
                                / step_length
                            if alignment < math.cos(
                                    math.radians(18.0)):
                                continue
                            if choice is None or alignment \
                                    > choice[0]:
                                choice = (alignment, other,
                                          other_end)
                        if choice is None:
                            break
                        _align, other, other_end = choice
                        extension.append(other)
                        used.add(other)
                        travelled += infos[other]["length"]
                        current = infos[other]["nodes"][
                            1 - other_end]
                    sides.append({
                        "index": index,
                        "end": end,
                        "far": far,
                        "node": current,
                        "toward": toward,
                        "centre": centre,
                        "fit_dir": fit_dir,
                        "extension": extension,
                        "used": used,
                    })
            for side_a in sides:
                for side_b in sides:
                    if side_b["index"] == side_a["index"] \
                            or side_a["used"] \
                            & side_b["used"]:
                        continue
                    toward_a = side_a["toward"]
                    toward_b = side_b["toward"]
                    if toward_a[0] * toward_b[0] \
                            + toward_a[1] * toward_b[1] \
                            < math.cos(math.radians(8.0)):
                        continue
                    ux = toward_a[0] + toward_b[0]
                    uy = toward_a[1] + toward_b[1]
                    norm = math.hypot(ux, uy)
                    if norm <= EPS:
                        continue
                    direction = (ux / norm, uy / norm)
                    width = abs(
                        direction[0] * (
                            side_b["centre"][1]
                            - side_a["centre"][1])
                        - direction[1] * (
                            side_b["centre"][0]
                            - side_a["centre"][0]))
                    if not 0.8 <= width <= 18.0:
                        continue
                    start_node = side_a["node"]
                    goal_node = side_b["node"]
                    if start_node == goal_node:
                        continue
                    blocked = side_a["used"] \
                        | side_b["used"]
                    # Shortest run of short chains of
                    # this colour joining the two sides
                    # at the loose end.
                    distances = {start_node: 0.0}
                    previous = {}
                    frontier = [start_node]
                    while frontier:
                        current = min(
                            frontier,
                            key=lambda item:
                            distances[item])
                        frontier.remove(current)
                        if current == goal_node:
                            break
                        for other, other_end in \
                                adjacency.get(current, []):
                            if other in blocked:
                                continue
                            other_info = infos[other]
                            if other_info["length"] > 12.0:
                                continue
                            nxt = other_info["nodes"][
                                1 - other_end]
                            total = distances[current] \
                                + other_info["length"]
                            if total < distances.get(
                                    nxt, 1.0e18):
                                distances[nxt] = total
                                previous[nxt] = (
                                    current, other)
                                if nxt not in frontier:
                                    frontier.append(nxt)
                    if goal_node not in distances:
                        continue
                    cap_total = distances[goal_node]
                    if cap_total <= EPS or cap_total \
                            > max(18.0, 5.0 * width):
                        continue
                    cap = []
                    cursor = goal_node
                    while cursor != start_node:
                        before, other = previous[cursor]
                        cap.append(other)
                        cursor = before
                    cap.reverse()
                    if not any(
                            -1 in infos[other]["pair"]
                            for other in cap):
                        continue
                    cap_points = []
                    cursor = start_node
                    for other in cap:
                        points = infos[other]["points"]
                        if infos[other]["nodes"][0] \
                                != cursor:
                            points = list(
                                reversed(points))
                        for point in points:
                            if not cap_points \
                                    or point != cap_points[-1]:
                                cap_points.append(point)
                        cursor = node(points[-1])
                    heading = _heading(
                        cap_points,
                        (side_a["centre"],
                         side_a["fit_dir"]),
                        (side_b["centre"],
                         side_b["fit_dir"]),
                        direction)
                    if heading is None:
                        continue
                    point_a, point_b, projection, \
                        deviation = heading
                    if deviation <= 0.12:
                        continue
                    start_point = cap_points[0]
                    goal_point = cap_points[-1]
                    if math.hypot(point_a[0]
                                  - start_point[0],
                                  point_a[1]
                                  - start_point[1]) > 7.0 \
                            or math.hypot(
                                point_b[0] - goal_point[0],
                                point_b[1]
                                - goal_point[1]) > 7.0:
                        continue
                    heading_length = math.hypot(
                        point_b[0] - point_a[0],
                        point_b[1] - point_a[1])
                    if not 0.7 * width <= heading_length \
                            <= 1.4 * width:
                        continue
                    # The stroke body extends well back
                    # from the heading on both sides.
                    if projection - (
                            side_a["far"][0] * direction[0]
                            + side_a["far"][1]
                            * direction[1]) < 6.0 \
                            or projection - (
                                side_b["far"][0]
                                * direction[0]
                                + side_b["far"][1]
                                * direction[1]) < 6.0:
                        continue
                    centre = ((point_a[0] + point_b[0])
                              / 2.0,
                              (point_a[1] + point_b[1])
                              / 2.0)
                    if any(math.hypot(
                            centre[0] - done[0],
                            centre[1] - done[1]) <= 6.0
                            for done in headed_centres):
                        continue
                    if best is None \
                            or deviation > best[0]:
                        best = (deviation, side_a, side_b,
                                cap, point_a, point_b,
                                projection, direction)
        if best is None:
            return applied
        _deviation, side_a, side_b, cap, point_a, \
            point_b, projection, direction = best
        # Move every junction node along the cap onto
        # the heading segment, in cap order.
        moves = {side_a["node"]: point_a,
                 side_b["node"]: point_b}
        heading_vector = (point_b[0] - point_a[0],
                          point_b[1] - point_a[1])
        heading_sq = heading_vector[0] ** 2 \
            + heading_vector[1] ** 2
        cursor = side_a["node"]
        last_t = 0.0
        for other in cap:
            points = open_chains[other][1]
            end_node = node(points[-1]) \
                if node(points[0]) == cursor \
                else node(points[0])
            if end_node != side_b["node"]:
                end_point = points[-1] \
                    if node(points[0]) == cursor \
                    else points[0]
                t = ((end_point[0] - point_a[0])
                     * heading_vector[0]
                     + (end_point[1] - point_a[1])
                     * heading_vector[1]) / heading_sq \
                    if heading_sq > EPS else 0.0
                t = min(1.0, max(last_t, t))
                last_t = t
                moves[end_node] = (
                    point_a[0] + heading_vector[0] * t,
                    point_a[1] + heading_vector[1] * t)
            cursor = end_node
        straighten = set(cap) | set(side_a["extension"]) \
            | set(side_b["extension"])
        collapsed = set()
        for index, entry in enumerate(open_chains):
            chain = entry[1]
            start = moves.get(node(chain[0]), chain[0])
            finish = moves.get(node(chain[-1]),
                               chain[-1])
            if index in straighten:
                if math.hypot(finish[0] - start[0],
                              finish[1] - start[1]) \
                        <= 0.05:
                    collapsed.add(index)
                else:
                    entry[1] = [start, finish]
            elif index in (side_a["index"],
                           side_b["index"]):
                kept = [point for point in chain
                        if point[0] * direction[0]
                        + point[1] * direction[1]
                        <= projection + 0.05]
                if len(kept) < 2:
                    kept = list(chain)
                if node(chain[0]) in moves:
                    kept[0] = start
                if node(chain[-1]) in moves:
                    if node(kept[-1]) == node(chain[-1]):
                        kept[-1] = finish
                    else:
                        kept.append(finish)
                entry[1] = kept
            else:
                if node(chain[0]) in moves:
                    chain[0] = start
                if node(chain[-1]) in moves:
                    chain[-1] = finish
        if collapsed:
            open_chains[:] = [
                entry for index, entry
                in enumerate(open_chains)
                if index not in collapsed]
        headed_centres.append(
            ((point_a[0] + point_b[0]) / 2.0,
             (point_a[1] + point_b[1]) / 2.0))
        applied += 1
    return applied


def _image_boundary_chains(labels, cols, rows,
                           samples=None, colours=None,
                           background=None):
    """Boundary chains between the image regions.

    The label grid gives the topology: the boundary
    of a region is the set of cell sides facing a
    different label (or the outside), a planar graph
    whose vertices of degree other than two, and
    vertices where the pair of regions changes, are
    the intersections of the image itself. The graph
    is split into chains between those junction
    vertices (a chain with no junction is a closed
    loop: a disc, a hole, the image frame).

    The geometry of each chain is calculated from
    the anti-aliasing, not taken from the cell sides:
    every boundary side separates two samples, and
    the boundary point on the line between their
    centres is where the two regions' coverages tie,
    interpolated from the unmixed blend of each
    sample (see ``_sample_coverage``). Along a
    straight image edge those points are collinear,
    so the result is straight where the pixel edge
    was a staircase; along a curved edge they lie on
    the curve. A junction end is placed where the
    coverages of the regions meeting there tie, by
    bilinear interpolation of the four samples around
    it. Sides on the image frame keep the frame line,
    so a field reaching the edge is not inset. Each
    chain separates one pair of labels along its
    whole length, so it is calculated once and shared
    by both regions - no meeting shape is finished
    or invented after the fact.
    Returns [(pair, points, closed)] in grid
    coordinates, clamped to the image frame.
    """
    edges = {}
    sides_of = {}
    for r in range(rows + 1):
        for c in range(cols + 1):
            label = labels[r][c]
            if label < 0:
                continue
            # An interior sample, same label on all
            # four sides, contributes no boundary side;
            # at large resolutions most samples are
            # interior and building their side tuples
            # was pure overhead. Order is unchanged.
            if (0 < c < cols and 0 < r < rows
                    and labels[r][c - 1] == label
                    and labels[r][c + 1] == label
                    and labels[r - 1][c] == label
                    and labels[r + 1][c] == label):
                continue
            x0, x1 = 2 * c - 1, 2 * c + 1
            y0, y1 = 2 * r - 1, 2 * r + 1
            sides = (
                ((x0, y0), (x1, y0),
                 labels[r - 1][c] if r > 0 else -1,
                 (c, r - 1) if r > 0 else None),
                ((x0, y1), (x1, y1),
                 labels[r + 1][c] if r < rows else -1,
                 (c, r + 1) if r < rows else None),
                ((x0, y0), (x0, y1),
                 labels[r][c - 1] if c > 0 else -1,
                 (c - 1, r) if c > 0 else None),
                ((x1, y0), (x1, y1),
                 labels[r][c + 1] if c < cols else -1,
                 (c + 1, r) if c < cols else None),
            )
            for a, b, other, neighbour in sides:
                if other == label:
                    continue
                key = (a, b) if a < b else (b, a)
                if key in edges:
                    continue
                edges[key] = tuple(sorted((label, other)))
                # The two samples this side separates;
                # neighbour None means the image frame.
                sides_of[key] = ((c, r), label,
                                 neighbour, other)
    adjacency = {}
    for key in edges:
        for vertex in key:
            adjacency.setdefault(vertex, []).append(key)
    junctions = set()
    for vertex, incident in adjacency.items():
        pairs = {edges[key] for key in incident}
        if len(incident) != 2 or len(pairs) != 1:
            junctions.add(vertex)

    def to_grid(vertex):
        return (min(max(vertex[0] / 2.0, 0.0),
                    float(cols)),
                min(max(vertex[1] / 2.0, 0.0),
                    float(rows)))

    # Coverages are only needed beside the boundary,
    # so unmix lazily and cache by sample.
    coverage_cache = {}
    pixel_cache = {}

    def coverage_at(c, r):
        if (c, r) not in coverage_cache:
            if samples is None or colours is None:
                coverage_cache[(c, r)] = {
                    labels[r][c]: 1.0}
            else:
                # Identical samples repeat along a
                # straight edge; unmix each distinct
                # sample once.
                pixel = samples[r][c]
                coverage = pixel_cache.get(pixel)
                if coverage is None:
                    coverage = _sample_coverage(
                        pixel, colours, background)
                    pixel_cache[pixel] = coverage
                coverage_cache[(c, r)] = coverage
        return coverage_cache[(c, r)]

    def crossing(key):
        """Subpixel boundary point for one cell side.

        Where the coverages of the two labels tie
        along the line between the sample centres.
        None on the image frame, where the frame line
        itself is the boundary.
        """
        (c0, r0), label_a, neighbour, label_b = \
            sides_of[key]
        if neighbour is None:
            return None
        c1, r1 = neighbour
        cov_a = coverage_at(c0, r0)
        cov_b = coverage_at(c1, r1)
        # Positive on the label_a side, negative on
        # the label_b side, zero on the true edge.
        # Normalise by the pair's own coverage: where
        # a third region also covers part of a sample
        # (another piece meeting this edge), its share
        # must not drag the tie point off the edge -
        # unnormalised, the boundary dipped toward the
        # third region between the two junctions and
        # left an intermediate tooth at the meeting.
        def pair_balance(coverage):
            own = coverage.get(label_a, 0.0)
            other = coverage.get(label_b, 0.0)
            total = own + other
            if total <= EPS:
                return 0.0
            return (own - other) / total

        f_a = pair_balance(cov_a)
        f_b = pair_balance(cov_b)
        if abs(f_a - f_b) <= EPS:
            t = 0.5
        else:
            t = f_a / (f_a - f_b)
            t = min(1.0, max(0.0, t))
        return (c0 + t * (c1 - c0),
                r0 + t * (r1 - r0))

    def junction_point(vertex):
        """Subpixel position of a junction vertex.

        The four samples around the vertex are
        bilinearly interpolated and the point where
        the coverages of the regions meeting there
        tie - their spread is smallest - is the
        junction the anti-aliasing describes. A frame
        junction is the tie point along the frame
        between its bracketing samples.
        """
        point = to_grid(vertex)
        if samples is None or colours is None:
            return point
        x, y = point
        on_vertical = x <= 0.0 or x >= cols
        on_horizontal = y <= 0.0 or y >= rows
        if on_vertical and on_horizontal:
            return point
        if on_vertical or on_horizontal:
            # Junction on the image frame: the tie
            # point along the frame between the two
            # frame samples bracketing it, from their
            # coverages. Keeping the cell corner here
            # would tilt an otherwise straight edge
            # ending at the frame by half a cell.
            if on_vertical:
                c = 0 if x <= 0.0 else cols
                r0 = min(max(int(math.floor(y)), 0),
                         rows - 1)
                ends = [(c, r0), (c, r0 + 1)]
            else:
                r = 0 if y <= 0.0 else rows
                c0 = min(max(int(math.floor(x)), 0),
                         cols - 1)
                ends = [(c0, r), (c0 + 1, r)]
            present = []
            for c, r in ends:
                if labels[r][c] not in present:
                    present.append(labels[r][c])
            if len(present) < 2:
                return point
            coverages = [coverage_at(c, r)
                         for c, r in ends]

            def frame_spread(t):
                values = [
                    (1.0 - t) * coverages[0].get(
                        label, 0.0)
                    + t * coverages[1].get(label, 0.0)
                    for label in present]
                mean = sum(values) / len(values)
                return sum((value - mean) ** 2
                           for value in values)

            lo, hi = 0.0, 1.0
            for _step in range(40):
                mid_a = lo + (hi - lo) / 3.0
                mid_b = hi - (hi - lo) / 3.0
                if frame_spread(mid_a) \
                        < frame_spread(mid_b):
                    hi = mid_b
                else:
                    lo = mid_a
            t = (lo + hi) / 2.0
            return (ends[0][0]
                    + t * (ends[1][0] - ends[0][0]),
                    ends[0][1]
                    + t * (ends[1][1] - ends[0][1]))
        # Sample centres at the corners of the unit
        # square around the vertex.
        c0 = int(math.floor(x))
        r0 = int(math.floor(y))
        corners = [(c0, r0), (c0 + 1, r0),
                   (c0, r0 + 1), (c0 + 1, r0 + 1)]
        if any(not (0 <= c <= cols and 0 <= r <= rows)
               for c, r in corners):
            return point
        present = []
        for c, r in corners:
            if labels[r][c] not in present:
                present.append(labels[r][c])
        if len(present) < 2:
            return point
        coverages = [coverage_at(c, r)
                     for c, r in corners]

        def spread(px, py):
            dx, dy = px - c0, py - r0
            weights = ((1.0 - dx) * (1.0 - dy),
                       dx * (1.0 - dy),
                       (1.0 - dx) * dy, dx * dy)
            values = [
                sum(weights[i] * coverages[i].get(
                    label, 0.0) for i in range(4))
                for label in present]
            mean = sum(values) / len(values)
            return sum((value - mean) ** 2
                       for value in values)

        # Deterministic local search on the square.
        px, py = x, y
        best = spread(px, py)
        step = 0.25
        while step > 1.0e-4:
            moved = False
            for ox, oy in ((step, 0.0), (-step, 0.0),
                           (0.0, step), (0.0, -step),
                           (step, step), (step, -step),
                           (-step, step), (-step, -step)):
                qx = min(max(px + ox, float(c0)),
                         float(c0 + 1))
                qy = min(max(py + oy, float(r0)),
                         float(r0 + 1))
                value = spread(qx, qy)
                if value < best - 1.0e-12:
                    px, py, best = qx, qy, value
                    moved = True
            if not moved:
                step *= 0.5
        return (px, py)

    junction_points = {vertex: junction_point(vertex)
                       for vertex in junctions}

    visited = set()
    chains = []

    def walk(start, first):
        """Traverse one chain; return its edge keys in
        order, each with its traversal direction."""
        traversed = []
        edge = first
        current = start
        while True:
            visited.add(edge)
            nxt = edge[1] if edge[0] == current \
                else edge[0]
            traversed.append((edge, current, nxt))
            if nxt in junctions or nxt == start:
                return traversed
            following = [key for key in adjacency[nxt]
                         if key != edge]
            if len(following) != 1:
                return traversed
            edge = following[0]
            current = nxt

    def chain_points(traversed, closed):
        points = []
        if not closed:
            points.append(
                junction_points[traversed[0][1]])
        for key, start, end in traversed:
            point = crossing(key)
            if point is not None:
                points.append(point)
            else:
                # Image frame side: keep the frame
                # line itself, in traversal order.
                for vertex in (start, end):
                    frame = to_grid(vertex)
                    if not points or frame != points[-1]:
                        points.append(frame)
        if not closed:
            points.append(
                junction_points[traversed[-1][2]])
        return points

    # Open chains first, from a junction end; whatever
    # remains unvisited is a closed loop.
    for key in list(edges):
        if key in visited:
            continue
        if key[0] in junctions:
            start = key[0]
        elif key[1] in junctions:
            start = key[1]
        else:
            continue
        traversed = walk(start, key)
        chains.append((edges[key],
                       chain_points(traversed, False),
                       False))
    for key in list(edges):
        if key in visited:
            continue
        traversed = walk(key[0], key)
        chains.append((edges[key],
                       chain_points(traversed, True),
                       True))
    # Seat each junction on the tangencies of the
    # chains meeting there. The coverage tie point can
    # sit off the line a straight edge is travelling
    # on - where a diagonal stroke crosses another
    # piece, the tie point pulled the edge sideways
    # and the line arrived at the meeting abruptly
    # notched instead of tangent. Each incident chain
    # contributes the tangent line fitted to its
    # calculated points near the junction (the
    # junction point itself excluded, so a displaced
    # tie point cannot tilt its own tangent), and the
    # junction moves to the least-squares intersection
    # of those tangents, shared by every chain ending
    # there. A chain arriving as an arc contributes
    # the tangent to its fitted circle at the end of
    # the arc, not the chord line through its near
    # points, whose direction lags the true tangent by
    # half the angle the arc turns over those points
    # and would seat the junction off the arc, leaving
    # the last segment kinked against the curve. A
    # chain that turns at the junction - an end cap -
    # fits its tangent poorly and is weighted down, so
    # it cannot drag the meeting;
    # the move is bounded, and a frame junction stays
    # on the frame. Nothing is extended past the
    # junction: only the shared end point is seated
    # where the meeting lines themselves cross.
    ends_at = {}
    for index, (_pair, points, closed) in enumerate(
            chains):
        if closed or len(points) < 2:
            continue
        for end in (0, -1):
            key = (round(points[end][0], 4),
                   round(points[end][1], 4))
            ends_at.setdefault(key, []).append(
                (index, end))
    for key, ends in ends_at.items():
        if len(ends) < 3:
            continue
        origin = chains[ends[0][0]][1][ends[0][1]]
        matrix = [[0.0, 0.0], [0.0, 0.0]]
        vector = [0.0, 0.0]
        weight_total = 0.0
        for index, end in ends:
            points = chains[index][1]
            ordered = points if end == 0 \
                else list(reversed(points))
            near = []
            travelled = 0.0
            previous = ordered[0]
            for point in ordered[1:]:
                travelled += math.hypot(
                    point[0] - previous[0],
                    point[1] - previous[1])
                previous = point
                near.append((travelled, point))
                if travelled >= 9.0:
                    break
            if len(near) < 2:
                continue
            line_points = [point for distance, point
                           in near if distance <= 6.5] \
                or [near[0][1], near[-1][1]]
            fit = _fit_line(line_points)
            if fit is None:
                continue
            centre, direction, rms, span, _dev = fit
            if span <= EPS:
                continue
            # An arc arriving at the junction: replace
            # the chord line by the tangent to the
            # circle fitted over a longer stretch, at
            # the arc's end nearest the junction.
            arc_points = [point for _distance, point
                          in near]
            if len(arc_points) >= 6:
                circle = _fit_circle(arc_points)
                middle = next(
                    (point for distance, point in near
                     if distance >= 3.0), arc_points[-1])
                entering = (middle[0] - arc_points[0][0],
                            middle[1] - arc_points[0][1])
                leaving = (arc_points[-1][0]
                           - middle[0],
                           arc_points[-1][1]
                           - middle[1])
                turn = 0.0
                if math.hypot(*entering) > EPS \
                        and math.hypot(*leaving) > EPS:
                    turn = math.atan2(
                        entering[0] * leaving[1]
                        - entering[1] * leaving[0],
                        entering[0] * leaving[0]
                        + entering[1] * leaving[1])
                if circle is not None:
                    circle_centre, radius, circle_rms, \
                        _worst = circle
                    radial = (
                        arc_points[0][0]
                        - circle_centre[0],
                        arc_points[0][1]
                        - circle_centre[1])
                    radial_length = math.hypot(*radial)
                    if radial_length > EPS \
                            and circle_rms <= 0.28 \
                            and circle_rms <= 0.65 * rms \
                            and 2.5 <= radius <= 400.0 \
                            and math.radians(6.0) \
                            <= abs(turn) \
                            <= math.radians(70.0):
                        tangent = (
                            -radial[1] / radial_length,
                            radial[0] / radial_length)
                        travel = (
                            arc_points[-1][0]
                            - arc_points[0][0],
                            arc_points[-1][1]
                            - arc_points[0][1])
                        if tangent[0] * travel[0] \
                                + tangent[1] * travel[1] \
                                < 0.0:
                            tangent = (-tangent[0],
                                       -tangent[1])
                        alignment = abs(
                            tangent[0] * direction[0]
                            + tangent[1] * direction[1])
                        if alignment >= math.cos(
                                math.radians(22.0)):
                            centre = (
                                circle_centre[0]
                                + radial[0] * radius
                                / radial_length,
                                circle_centre[1]
                                + radial[1] * radius
                                / radial_length)
                            direction = tangent
                            rms = circle_rms
                            span = max(span, min(
                                near[-1][0], 6.0))
            weight = min(1.0, span / 4.0) / (
                1.0 + (rms / 0.3) ** 2)
            if weight < 0.05:
                continue
            # Projector onto the tangent's normal:
            # penalise distance from the tangent line.
            nx, ny = -direction[1], direction[0]
            matrix[0][0] += weight * nx * nx
            matrix[0][1] += weight * nx * ny
            matrix[1][0] += weight * ny * nx
            matrix[1][1] += weight * ny * ny
            offset = nx * centre[0] + ny * centre[1]
            vector[0] += weight * nx * offset
            vector[1] += weight * ny * offset
            weight_total += weight
        if weight_total <= EPS:
            continue
        # A weak pull back to the coverage tie point
        # keeps a junction of near-parallel tangents
        # from sliding along them.
        anchor = 0.05 * weight_total
        matrix[0][0] += anchor
        matrix[1][1] += anchor
        vector[0] += anchor * origin[0]
        vector[1] += anchor * origin[1]
        determinant = (matrix[0][0] * matrix[1][1]
                       - matrix[0][1] * matrix[1][0])
        if abs(determinant) <= EPS * weight_total ** 2:
            continue
        seated = (
            (vector[0] * matrix[1][1]
             - vector[1] * matrix[0][1]) / determinant,
            (matrix[0][0] * vector[1]
             - matrix[1][0] * vector[0]) / determinant)
        move = (seated[0] - origin[0],
                seated[1] - origin[1])
        distance = math.hypot(*move)
        if distance > 2.0:
            seated = (origin[0] + move[0] * 2.0
                      / distance,
                      origin[1] + move[1] * 2.0
                      / distance)
        seated = (min(max(seated[0], 0.0), float(cols)),
                  min(max(seated[1], 0.0), float(rows)))
        if origin[0] <= 0.0 or origin[0] >= cols:
            seated = (origin[0], seated[1])
        if origin[1] <= 0.0 or origin[1] >= rows:
            seated = (seated[0], origin[1])
        for index, end in ends:
            chains[index][1][end] = seated
    return chains


def _image_region_loops(labels, colour_count, cols, rows,
                        simplify, samples=None,
                        colours=None, background=None):
    """Loops per colour, from the image boundary graph.

    Each boundary chain is calculated once from the
    anti-aliased coverages and shared by the two
    regions it separates, with its junction ends where
    the coverages of the meeting regions tie. A
    colour's loops are then assembled by walking its
    chains from junction to junction; a closed chain
    is a loop of both colours it separates (outer
    outline of one, hole of the other).
    """
    per_colour = [[] for _ in range(colour_count)]
    open_chains = []
    for pair, points, closed in _image_boundary_chains(
            labels, cols, rows, samples=samples,
            colours=colours, background=background):
        if closed:
            loop = _aa_loop_geometry(points, simplify)
            if len(loop) < 3 or abs(
                    _signed_area(loop)) < 0.5:
                continue
            for label in pair:
                if label >= 0:
                    per_colour[label].append(loop)
        else:
            chain = _aa_open_chain(points, simplify)
            if len(chain) >= 2:
                open_chains.append([pair, chain, points])
    _perpendicular_chain_caps(open_chains)
    _perpendicular_loose_caps(open_chains)

    def node(point):
        return (round(point[0], 4), round(point[1], 4))

    for label in range(colour_count):
        mine = [index for index, (pair, _chain, _traced)
                in enumerate(open_chains)
                if label in pair]
        incident = {}
        for index in mine:
            chain = open_chains[index][1]
            incident.setdefault(node(chain[0]),
                                []).append(index)
            incident.setdefault(node(chain[-1]),
                                []).append(index)
        used = set()
        for first in mine:
            if first in used:
                continue
            used.add(first)
            chain = open_chains[first][1]
            loop = list(chain)
            start_node = node(chain[0])
            current = node(chain[-1])
            while current != start_node:
                candidates = [
                    index for index in incident.get(
                        current, [])
                    if index not in used]
                if not candidates:
                    break
                if len(candidates) > 1:
                    # The label touches itself at this
                    # junction: keep the sharpest turn,
                    # so each lobe closes on itself
                    # instead of crossing into the other.
                    incoming = (loop[-1][0] - loop[-2][0],
                                loop[-1][1] - loop[-2][1])

                    def turn(index):
                        other = open_chains[index][1]
                        if node(other[0]) == current:
                            out = (other[1][0] - other[0][0],
                                   other[1][1] - other[0][1])
                        else:
                            out = (other[-2][0]
                                   - other[-1][0],
                                   other[-2][1]
                                   - other[-1][1])
                        return math.atan2(
                            incoming[0] * out[1]
                            - incoming[1] * out[0],
                            incoming[0] * out[0]
                            + incoming[1] * out[1])

                    candidates.sort(key=turn)
                index = candidates[0]
                used.add(index)
                chain = open_chains[index][1]
                if node(chain[0]) == current:
                    loop.extend(chain[1:])
                    current = node(chain[-1])
                else:
                    loop.extend(reversed(chain[:-1]))
                    current = node(chain[0])
            if len(loop) > 1 and node(loop[0]) \
                    == node(loop[-1]):
                loop.pop()
            loop = _clean_loop_points(loop)
            if len(loop) >= 3 and abs(
                    _signed_area(loop)) >= 0.5:
                per_colour[label].append(loop)
    return per_colour


def _triangulate_polygon(points):
    """Ear-clip a simple polygon into index triples."""
    n = len(points)
    if n < 3:
        return []
    if n == 3:
        return [(0, 1, 2)]
    order = list(range(n))
    if _signed_area(points) < 0:
        order.reverse()
    def cross(a, b, c):
        return ((b[0]-a[0])*(c[1]-a[1])
                - (b[1]-a[1])*(c[0]-a[0]))
    def inside(p, a, b, c):
        return (cross(a,b,p) > EPS and cross(b,c,p) > EPS
                and cross(c,a,p) > EPS)
    tris = []
    guard = 0
    while len(order) > 3 and guard < n*n*4:
        guard += 1
        clipped = False
        for i in range(len(order)):
            ia, ib, ic = (order[i-1], order[i],
                          order[(i+1) % len(order)])
            a, b, c = points[ia], points[ib], points[ic]
            if cross(a, b, c) <= EPS:
                continue
            if any(inside(points[j], a, b, c)
                   for j in order
                   if j not in (ia, ib, ic)):
                continue
            tris.append((ia, ib, ic))
            del order[i]
            clipped = True
            break
        if not clipped:
            break
    if len(order) == 3:
        tris.append(tuple(order))
    elif len(order) > 3:
        for i in range(1, len(order)-1):
            tris.append((order[0], order[i], order[i+1]))
    return tris


def _brightness_field(samples, cols, rows, invert,
                      smoothing=0):
    """Brightness grid, optionally box-blurred."""
    field = []
    for r in range(rows+1):
        row = []
        for c in range(cols+1):
            value = brightness(samples[r][c])
            row.append(1.0-value if invert else value)
        field.append(row)
    radius = max(0, int(round(smoothing)))
    for _ in range(radius):
        blurred = [list(row) for row in field]
        for r in range(rows+1):
            for c in range(cols+1):
                total = count = 0
                for rr in (r-1, r, r+1):
                    if 0 <= rr <= rows:
                        for cc in (c-1, c, c+1):
                            if 0 <= cc <= cols:
                                total += field[rr][cc]
                                count += 1
                blurred[r][c] = total/count
        field = blurred
    return field


def _field_value(field, cols, rows, gx, gy):
    """Bilinear brightness at grid coordinates."""
    gx = max(0.0, min(float(cols), gx))
    gy = max(0.0, min(float(rows), gy))
    c0 = min(cols-1, int(gx)) if cols else 0
    r0 = min(rows-1, int(gy)) if rows else 0
    fx = gx-c0 if cols else 0.0
    fy = gy-r0 if rows else 0.0
    c1 = min(cols, c0+1); r1 = min(rows, r0+1)
    return (field[r0][c0]*(1-fx)*(1-fy)
            + field[r0][c1]*fx*(1-fy)
            + field[r1][c0]*(1-fx)*fy
            + field[r1][c1]*fx*fy)




def _grid_nodes(samples, cols, rows, grid_cells, invert,
                labels=None):
    """Node colours/brightness on a regular spatial grid.

    Returns (gx, gy, colours, values, present): colours and
    values are (gy+1) x (gx+1) node grids sampled bilinearly
    from the image samples, so a TIN vertex or a contour
    loop point reads the image where it stands.
    """
    gx = max(1, min(int(grid_cells), cols))
    gy = max(1, min(rows, round(gx * rows / cols))) if cols else 1
    colours = []
    values = []
    present = []
    for j in range(gy + 1):
        crow = []
        vrow = []
        prow = []
        gy_coord = j * rows / gy
        for i in range(gx + 1):
            gx_coord = i * cols / gx
            c0 = min(cols - 1, int(gx_coord)) if cols else 0
            r0 = min(rows - 1, int(gy_coord)) if rows else 0
            fx = gx_coord - c0 if cols else 0.0
            fy = gy_coord - r0 if rows else 0.0
            c1 = min(cols, c0 + 1)
            r1 = min(rows, r0 + 1)
            colour = []
            for channel in range(3):
                colour.append(
                    samples[r0][c0][channel] * (1 - fx) * (1 - fy)
                    + samples[r0][c1][channel] * fx * (1 - fy)
                    + samples[r1][c0][channel] * (1 - fx) * fy
                    + samples[r1][c1][channel] * fx * fy)
            alpha = (samples[r0][c0][3] * (1 - fx) * (1 - fy)
                     + samples[r0][c1][3] * fx * (1 - fy)
                     + samples[r1][c0][3] * (1 - fx) * fy
                     + samples[r1][c1][3] * fx * fy)
            ok = alpha >= 0.05
            if labels is not None:
                nearest_c = max(0, min(cols, round(gx_coord)))
                nearest_r = max(0, min(rows, round(gy_coord)))
                ok = ok and labels[nearest_r][nearest_c] >= 0
            value = brightness(tuple(colour) + (1.0,))
            if invert:
                value = 1.0 - value
            crow.append(tuple(colour))
            vrow.append(value)
            prow.append(ok)
        colours.append(crow)
        values.append(vrow)
        present.append(prow)
    return gx, gy, colours, values, present


def _node_point(i, j, gx, gy, width, depth, z):
    return (-width / 2.0 + i * width / gx,
            depth / 2.0 - j * depth / gy, z)


def _group_faces_by_colour(faces):
    grouped = {}
    order = []
    for points, colour in faces:
        key = tuple(round(channel, 3) for channel in colour)
        if key not in grouped:
            grouped[key] = (colour, [])
            order.append(key)
        grouped[key][1].append((points, colour))
    return [grouped[key] for key in order]


def _tin_grid_faces(samples, cols, rows, width, depth,
                    height_scale, base_thickness,
                    invert, midlevel, labels=None,
                    grid_cells=300):
    """Spatial TIN on a regular grid.

    Every grid node is a vertex whose height is the
    displaced brightness read at that node; each cell is
    two triangles on the same diagonal, so the surface is
    a true triangulated irregular network in plan-regular
    form: no plateau, no inset, no skirt. Neighbouring
    cells share the exact node vertices, so the TIN is
    continuous. Outer walls drop to the common base.
    Returns (grouped_faces, triangle_count).
    """
    gx, gy, colours, values, present = _grid_nodes(
        samples, cols, rows, grid_cells, invert, labels)
    flat = [values[j][i] for j in range(gy + 1)
            for i in range(gx + 1) if present[j][i]]
    if not flat:
        raise ValueError("No colour regions at this tolerance. Adjust "
                         "the colour tolerance.")
    value_range = (min(flat), max(flat))
    nodes = [[_node_point(
        i, j, gx, gy, width, depth,
        displaced_height(values[j][i], height_scale,
                         base_thickness, True, midlevel,
                         value_range=value_range))
        for i in range(gx + 1)] for j in range(gy + 1)]
    faces = []
    triangles = 0
    for j in range(gy):
        for i in range(gx):
            if not all((present[j][i], present[j][i + 1],
                        present[j + 1][i + 1],
                        present[j + 1][i])):
                continue
            a = nodes[j][i]
            b = nodes[j][i + 1]
            c = nodes[j + 1][i + 1]
            d = nodes[j + 1][i]
            # Same diagonal (a-c) in every cell.
            for tri, corners in (
                    ((a, c, b), ((j, i), (j + 1, i + 1), (j, i + 1))),
                    ((a, d, c), ((j, i), (j + 1, i),
                                 (j + 1, i + 1)))):
                colour = tuple(
                    sum(colours[r][cc][channel]
                        for r, cc in corners) / 3.0
                    for channel in range(3))
                faces.append((list(tri), colour))
                triangles += 1
    # Outer walls where a present cell meets absence or
    # the image border, down to the common base.
    def cell_present(i, j):
        return (0 <= i < gx and 0 <= j < gy
                and all((present[j][i], present[j][i + 1],
                         present[j + 1][i + 1],
                         present[j + 1][i])))
    for j in range(gy):
        for i in range(gx):
            if not cell_present(i, j):
                continue
            edges = [((i, j), (i + 1, j), (i, j - 1)),
                     ((i + 1, j), (i + 1, j + 1), (i + 1, j)),
                     ((i + 1, j + 1), (i, j + 1), (i, j + 1)),
                     ((i, j + 1), (i, j), (i - 1, j))]
            for (ci0, rj0), (ci1, rj1), neighbour in edges:
                if cell_present(*neighbour):
                    continue
                top0 = nodes[rj0][ci0]
                top1 = nodes[rj1][ci1]
                colour = tuple(
                    (colours[rj0][ci0][channel]
                     + colours[rj1][ci1][channel]) / 2.0
                    for channel in range(3))
                faces.append(([(top0[0], top0[1], 0.0),
                               (top1[0], top1[1], 0.0),
                               top1, top0], colour))
    base_colour = tuple(
        sum(colours[j][i][channel]
            for j in range(gy + 1) for i in range(gx + 1)
            if present[j][i]) / len(flat)
        for channel in range(3))
    faces.append(([(-width / 2.0, -depth / 2.0, 0.0),
                   (width / 2.0, -depth / 2.0, 0.0),
                   (width / 2.0, depth / 2.0, 0.0),
                   (-width / 2.0, depth / 2.0, 0.0)],
                  base_colour))
    return _group_faces_by_colour(faces), triangles


def _loop_to_loop_faces(samples, cols, rows, width, depth,
                        height_scale, base_thickness,
                        invert, midlevel, labels=None,
                        grid_cells=300):
    """Loop to loop inside the grid, like the TIN.

    The image is read on the same regular spatial grid
    as the TIN. Every grid cell loop is fixed at a
    50% inset: collapsed to the cell centre point at
    the displaced height of the cell mean brightness,
    so the flat seam disappears and each cell is a
    pyramid apex. Apexes join around interior grid
    nodes and to the image boundary, walls drop to
    the common base, and the surface is one continuous
    regular-grid skin: loop to loop, cell by cell,
    with no global contour reading. Returns
    (grouped_faces, loop_count), one loop per present
    cell.
    """
    gx, gy, colours, values, present = _grid_nodes(
        samples, cols, rows, grid_cells, invert, labels)
    flat = [values[j][i] for j in range(gy + 1)
            for i in range(gx + 1) if present[j][i]]
    if not flat:
        raise ValueError("No colour regions at this tolerance. Adjust "
                         "the colour tolerance.")
    value_range = (min(flat), max(flat))
    inset = 0.50  # fixed: loop collapses to cell centre
    cell_w = width / gx
    cell_d = depth / gy

    def cell_present(i, j):
        return (0 <= i < gx and 0 <= j < gy
                and all((present[j][i], present[j][i + 1],
                         present[j + 1][i + 1],
                         present[j + 1][i])))

    # One loop per cell: corners counter-clockwise from
    # above, starting at the top-left (image) corner:
    # 0 top-left, 1 top-right, 2 bottom-right,
    # 3 bottom-left in image rows, which is clockwise
    # in model XY because y falls as j grows; the cap
    # below reverses it. Sides: 0 top (0-1), 1 right
    # (1-2), 2 bottom (2-3), 3 left (3-0).
    loops = {}
    cell_colour = {}
    for j in range(gy):
        for i in range(gx):
            if not cell_present(i, j):
                continue
            corners = ((j, i), (j, i + 1),
                       (j + 1, i + 1), (j + 1, i))
            mean_value = sum(values[r][c]
                             for r, c in corners) / 4.0
            z = displaced_height(
                mean_value, height_scale, base_thickness,
                True, midlevel, value_range=value_range)
            x0 = -width / 2.0 + (i + inset) * cell_w
            x1 = -width / 2.0 + (i + 1 - inset) * cell_w
            y_top = depth / 2.0 - (j + inset) * cell_d
            y_bot = depth / 2.0 - (j + 1 - inset) * cell_d
            loops[(i, j)] = [(x0, y_top, z), (x1, y_top, z),
                             (x1, y_bot, z), (x0, y_bot, z)]
            cell_colour[(i, j)] = tuple(
                sum(colours[r][c][channel]
                    for r, c in corners) / 4.0
                for channel in range(3))
    if not loops:
        raise ValueError("No colour regions at this tolerance. Adjust "
                         "the colour tolerance.")
    faces = []

    def add_quad(a, b, c, d, colour):
        # a-b-c-d around the quad; two triangles on the
        # a-c diagonal, skipping degenerate slivers.
        # Winding is normalised upward: a band read
        # clockwise from above would face down.
        ux, uy = b[0] - a[0], b[1] - a[1]
        vx, vy = c[0] - a[0], c[1] - a[1]
        if ux * vy - uy * vx < 0:
            b, d = d, b
        for tri in ((a, b, c), (a, c, d)):
            ux, uy, uz = (tri[1][0] - tri[0][0],
                          tri[1][1] - tri[0][1],
                          tri[1][2] - tri[0][2])
            vx, vy, vz = (tri[2][0] - tri[0][0],
                          tri[2][1] - tri[0][1],
                          tri[2][2] - tri[0][2])
            cx = uy * vz - uz * vy
            cy = uz * vx - ux * vz
            cz = ux * vy - uy * vx
            if cx * cx + cy * cy + cz * cz > 1e-18:
                faces.append((list(tri), colour))

    def mean_colour(cells):
        return tuple(
            sum(cell_colour[cell][channel]
                for cell in cells) / len(cells)
            for channel in range(3))

    if True:
        # Fixed 50% inset: every loop has collapsed to
        # its cell centre point, so the flat seam is
        # gone. Each cell is a pyramid apex; apexes
        # join around interior grid nodes, boundary
        # nodes and boundary edges, one continuous
        # skin with no degenerate cap or band.
        apex = {cell: loop[0] for cell, loop in loops.items()}

        def node_height(i, j):
            cells = [c for c in ((i - 1, j - 1), (i, j - 1),
                                 (i, j), (i - 1, j))
                     if c in apex]
            return (sum(apex[c][2] for c in cells)
                    / len(cells)) if cells else 0.0

        def node(i, j):
            x, y, _z = _node_point(i, j, gx, gy,
                                   width, depth, 0.0)
            return (x, y, node_height(i, j))

        # Interior nodes: quad of the four apexes
        # around the node (the collapsed corner patch).
        for j in range(1, gy):
            for i in range(1, gx):
                cells = [(i - 1, j - 1), (i, j - 1),
                         (i, j), (i - 1, j)]
                if all(c in apex for c in cells):
                    add_quad(apex[cells[0]], apex[cells[1]],
                             apex[cells[2]], apex[cells[3]],
                             mean_colour(cells))
        # Boundary and missing-neighbour sides: triangle
        # from the apex to the cell edge segment, then
        # a wall from that segment to the common base.
        # Node triangles between side triangles of
        # neighbouring boundary cells are covered by
        # the edge triangles sharing the node point.
        for (i, j), point in apex.items():
            sides = (((i, j - 1), (i, j), (i + 1, j)),
                     ((i + 1, j), (i + 1, j), (i + 1, j + 1)),
                     ((i, j + 1), (i + 1, j + 1), (i, j + 1)),
                     ((i - 1, j), (i, j + 1), (i, j)))
            for neighbour, n0, n1 in sides:
                if neighbour in apex:
                    continue
                a, b = node(*n0), node(*n1)
                add_quad(point, a, b, b,
                         cell_colour[(i, j)])
                faces.append(([(a[0], a[1], 0.0),
                               (b[0], b[1], 0.0), b, a],
                              cell_colour[(i, j)]))
        # Fill the triangles between two apexes and a
        # shared boundary/missing node, which the side
        # triangles above leave open.
        for j in range(gy + 1):
            for i in range(gx + 1):
                around = [c for c in ((i - 1, j - 1),
                                      (i, j - 1), (i, j),
                                      (i - 1, j))
                          if c in apex]
                if len(around) == 4 or len(around) < 2:
                    continue
                # Only where the node is on the outer
                # boundary of the present cells.
                if all(c in apex for c in ((i - 1, j - 1),
                        (i, j - 1), (i, j), (i - 1, j))):
                    continue
                for a, b in zip(around, around[1:]):
                    # Adjacent around the node only.
                    if abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1:
                        add_quad(apex[a], apex[b], node(i, j),
                                 node(i, j),
                                 mean_colour([a, b]))
        base_colour = tuple(
            sum(colours[j][i][channel]
                for j in range(gy + 1)
                for i in range(gx + 1)
                if present[j][i]) / len(flat)
            for channel in range(3))
        faces.append(([(-width / 2.0, -depth / 2.0, 0.0),
                       (width / 2.0, -depth / 2.0, 0.0),
                       (width / 2.0, depth / 2.0, 0.0),
                       (-width / 2.0, depth / 2.0, 0.0)],
                      base_colour))
        return _group_faces_by_colour(faces), len(loops)

def _contour_curve_faces(samples, cols, rows, width, depth,
                         height_scale, base_thickness,
                         invert, midlevel, labels=None,
                         grid_cells=300, contour_levels=8):
    """Transition between iso-brightness contour curves.

    The image is read on the same regular spatial grid
    as the TIN. Contour loops are the iso-brightness
    curves at ``contour_levels`` thresholds spread over
    the brightness span present, located by linear
    interpolation on the grid edges (marching squares).
    Each grid cell is clipped by every threshold, so
    the cell is partitioned into bands, and each band
    is triangulated with its vertices standing at the
    displaced height of their own brightness: vertices
    on a contour curve stand exactly at that level's
    height, and the skin of each band joins one
    contour loop to the next with no gap and no
    terrace step. The highest band caps the top,
    outer walls drop to the common base, and a base
    cap closes the solid. Returns
    (grouped_faces, contour_count), the number of
    contour curves (closed loops and border-to-border
    curves alike) found across all levels.
    """
    gx, gy, colours, values, present = _grid_nodes(
        samples, cols, rows, grid_cells, invert, labels)
    flat = [values[j][i] for j in range(gy + 1)
            for i in range(gx + 1) if present[j][i]]
    if not flat:
        raise ValueError("No colour regions at this tolerance. Adjust "
                         "the colour tolerance.")
    low, high = min(flat), max(flat)
    value_range = (low, high)
    levels = max(1, min(256, int(contour_levels)))
    if high - low > EPS:
        thresholds = [low + (high - low) * k / (levels + 1)
                      for k in range(1, levels + 1)]
    else:
        thresholds = []
    bounds = [low] + thresholds + [high]

    def cell_present(i, j):
        return (0 <= i < gx and 0 <= j < gy
                and all((present[j][i], present[j][i + 1],
                         present[j + 1][i + 1],
                         present[j + 1][i])))

    def model_point(gx_coord, gy_coord, value):
        return (-width / 2.0 + gx_coord / gx * width,
                depth / 2.0 - gy_coord / gy * depth,
                displaced_height(value, height_scale,
                                 base_thickness, True,
                                 midlevel,
                                 value_range=value_range))

    def colour_at(gx_coord, gy_coord):
        # Bilinear reference colour at grid coordinates,
        # so every band face keeps the image colour
        # where it stands.
        c0 = max(0, min(gx - 1, int(gx_coord))) if gx else 0
        r0 = max(0, min(gy - 1, int(gy_coord))) if gy else 0
        fx = max(0.0, min(1.0, gx_coord - c0))
        fy = max(0.0, min(1.0, gy_coord - r0))
        c1 = min(gx, c0 + 1)
        r1 = min(gy, r0 + 1)
        return tuple(
            colours[r0][c0][channel] * (1 - fx) * (1 - fy)
            + colours[r0][c1][channel] * fx * (1 - fy)
            + colours[r1][c0][channel] * (1 - fx) * fy
            + colours[r1][c1][channel] * fx * fy
            for channel in range(3))

    def clip_band(polygon, band_low, band_high):
        # Sutherland-Hodgman against the two iso-value
        # half planes. Vertices are (gx, gy, value);
        # crossings are interpolated on the cell edges,
        # which is where the contour curve passes.
        def clip(poly, limit, keep_above):
            if not poly:
                return poly
            out = []
            for index, current in enumerate(poly):
                previous = poly[index - 1]
                cur_in = (current[2] >= limit - EPS
                          if keep_above
                          else current[2] <= limit + EPS)
                prev_in = (previous[2] >= limit - EPS
                           if keep_above
                           else previous[2] <= limit + EPS)
                if cur_in != prev_in:
                    span = current[2] - previous[2]
                    t = ((limit - previous[2]) / span
                         if abs(span) > EPS else 0.5)
                    t = max(0.0, min(1.0, t))
                    out.append((
                        previous[0] + (current[0]
                                       - previous[0]) * t,
                        previous[1] + (current[1]
                                       - previous[1]) * t,
                        limit))
                if cur_in:
                    out.append(current)
            return out
        return clip(clip(polygon, band_low, True),
                    band_high, False)

    faces = []
    for j in range(gy):
        for i in range(gx):
            if not cell_present(i, j):
                continue
            # Counter-clockwise in model XY: image
            # top-left, bottom-left, bottom-right,
            # top-right (model y falls as j grows).
            polygon = [(i, j, values[j][i]),
                       (i, j + 1, values[j + 1][i]),
                       (i + 1, j + 1, values[j + 1][i + 1]),
                       (i + 1, j, values[j][i + 1])]
            for band in range(len(bounds) - 1):
                piece = clip_band(polygon, bounds[band],
                                  bounds[band + 1])
                # Drop repeated vertices the clipping
                # leaves on a threshold corner.
                clean = []
                for point in piece:
                    if (not clean
                            or abs(point[0] - clean[-1][0]) > 1e-9
                            or abs(point[1] - clean[-1][1]) > 1e-9):
                        clean.append(point)
                if (len(clean) > 1
                        and abs(clean[0][0] - clean[-1][0]) <= 1e-9
                        and abs(clean[0][1] - clean[-1][1]) <= 1e-9):
                    clean.pop()
                if len(clean) < 3:
                    continue
                points = [model_point(x, y, value)
                          for x, y, value in clean]
                if abs(_signed_area(
                        [(pt[0], pt[1]) for pt in points])) < 1e-12:
                    continue
                colour = colour_at(
                    sum(pt[0] for pt in clean) / len(clean),
                    sum(pt[1] for pt in clean) / len(clean))
                for tri in _triangulate_polygon(
                        [(pt[0], pt[1]) for pt in points]):
                    triangle = [points[tri[0]], points[tri[1]],
                                points[tri[2]]]
                    area2 = ((triangle[1][0] - triangle[0][0])
                             * (triangle[2][1] - triangle[0][1])
                             - (triangle[1][1] - triangle[0][1])
                             * (triangle[2][0] - triangle[0][0]))
                    if abs(area2) < 1e-12:
                        continue
                    if area2 < 0:
                        triangle[1], triangle[2] = (
                            triangle[2], triangle[1])
                    faces.append((triangle, colour))
    if not faces:
        raise ValueError("No colour regions at this tolerance. Adjust "
                         "the colour tolerance.")

    # Count the contour curves themselves: marching
    # squares segments per threshold, chained by their
    # shared edge crossings into closed loops and
    # border-to-border curves.
    contour_count = 0
    for threshold in thresholds:
        segments = []
        for j in range(gy):
            for i in range(gx):
                if not cell_present(i, j):
                    continue
                corners = [(i, j, values[j][i]),
                           (i + 1, j, values[j][i + 1]),
                           (i + 1, j + 1,
                            values[j + 1][i + 1]),
                           (i, j + 1, values[j + 1][i])]
                crossings = []
                for index in range(4):
                    a = corners[index]
                    b = corners[(index + 1) % 4]
                    # A node exactly on the threshold
                    # counts as inside, so the curve
                    # passes through it instead of
                    # breaking into open pieces there.
                    if (a[2] >= threshold) != (
                            b[2] >= threshold):
                        t = ((threshold - a[2])
                             / (b[2] - a[2]))
                        point = (
                            a[0] + (b[0] - a[0]) * t,
                            a[1] + (b[1] - a[1]) * t)
                        if all(abs(point[0] - other[0]) > 1e-9
                               or abs(point[1] - other[1]) > 1e-9
                               for other in crossings):
                            crossings.append(point)
                if len(crossings) == 2:
                    segments.append(tuple(crossings))
                elif len(crossings) == 4:
                    segments.append((crossings[0],
                                     crossings[1]))
                    segments.append((crossings[2],
                                     crossings[3]))
        # Chain segments into curves by shared endpoints.
        def key(point):
            return (round(point[0], 7), round(point[1], 7))
        adjacency = {}
        for index, (a, b) in enumerate(segments):
            adjacency.setdefault(key(a), []).append(index)
            adjacency.setdefault(key(b), []).append(index)
        used = [False] * len(segments)
        for index in range(len(segments)):
            if used[index]:
                continue
            contour_count += 1
            stack = [index]
            used[index] = True
            while stack:
                current = stack.pop()
                for point in segments[current]:
                    for other in adjacency.get(key(point), []):
                        if not used[other]:
                            used[other] = True
                            stack.append(other)

    # Outer walls where a present cell meets absence
    # or the image border, down to the common base;
    # the top skin above is the cap, and the base cap
    # below closes the solid.
    nodes = [[model_point(i, j, values[j][i])
              for i in range(gx + 1)] for j in range(gy + 1)]
    for j in range(gy):
        for i in range(gx):
            if not cell_present(i, j):
                continue
            edges = [((i, j), (i + 1, j), (i, j - 1)),
                     ((i + 1, j), (i + 1, j + 1), (i + 1, j)),
                     ((i + 1, j + 1), (i, j + 1), (i, j + 1)),
                     ((i, j + 1), (i, j), (i - 1, j))]
            for (ci0, rj0), (ci1, rj1), neighbour in edges:
                if cell_present(*neighbour):
                    continue
                top0 = nodes[rj0][ci0]
                top1 = nodes[rj1][ci1]
                colour = tuple(
                    (colours[rj0][ci0][channel]
                     + colours[rj1][ci1][channel]) / 2.0
                    for channel in range(3))
                faces.append(([(top0[0], top0[1], 0.0),
                               (top1[0], top1[1], 0.0),
                               top1, top0], colour))
    present_count = len(flat)
    base_colour = tuple(
        sum(colours[j][i][channel]
            for j in range(gy + 1) for i in range(gx + 1)
            if present[j][i]) / present_count
        for channel in range(3))
    faces.append(([(-width / 2.0, -depth / 2.0, 0.0),
                   (width / 2.0, -depth / 2.0, 0.0),
                   (width / 2.0, depth / 2.0, 0.0),
                   (-width / 2.0, depth / 2.0, 0.0)],
                  base_colour))
    return _group_faces_by_colour(faces), contour_count



def build_colour_region_faces(samples, cols, rows, width,
                              height_scale, base_thickness,
                              tolerance=0.25, invert=False,
                              simplify=0.5,
                              exclude_background=False,
                              grouped=False, max_colours=0,
                              displacement=False,
                              midlevel=0.5,
                              transition="steps",
                              grid_cells=300,
                              contour_levels=8):
    """One extruded solid per colour region of the image.

    Every colour field - white ground, black disc, red
    square - gets its own closed loops, following the
    nesting hierarchy inside that colour: a loop inside
    the region is its hole, and the differently coloured
    island sitting in that hole is a region of its own.
    Each region is painted in its mean colour on every
    face - top, base and all lateral walls. Every base
    sits on the common z = 0 datum. Without
    ``displacement`` every region extrudes from there
    to exactly ``base_thickness``: all elements have
    the same height, whatever their brightness and
    whatever ``invert``, ``height_scale`` and
    ``midlevel`` say. With ``displacement`` the tops
    form joined stepped terraces: each top moves by
    its full signed offset, symmetric about
    ``midlevel`` as the neutral point of the span
    between the darkest and brightest colour present
    - the brightest a full ``height_scale`` above the
    neutral top, the darkest a full ``height_scale``
    below it, differentiated on both sides - and the
    lateral walls extend from the common base to the
    displaced top, so no terrace floats and there is
    no gap under a raised element. The neutral top is
    one ``height_scale`` above ``base_thickness``, so
    the darkest top is exactly ``base_thickness`` and
    the brightest ``base_thickness`` plus twice
    ``height_scale``. With
    ``exclude_background`` the dominant border colour
    (the grey surround of a viewport capture) is left
    out and cropped away; an image file or a selected
    image plane keeps its white field as a region.
    Returns (faces, loop_count). With ``grouped`` the
    first item is instead a list of (colour, faces), one
    entry per colour region solid.
    """
    background = None
    if exclude_background:
        background = background_colour(samples, cols, rows)
    labels, colours = colour_labels(
        samples, cols, rows, tolerance, exclude=background,
        max_colours=max_colours)
    if background is not None:
        cells = [(c, r) for r in range(rows + 1)
                 for c in range(cols + 1)
                 if labels[r][c] >= 0]
        if not cells:
            raise ValueError(
                "No colour regions outside the background.")
        margin = 2
        c0 = max(0, min(c for c, _r in cells) - margin)
        c1 = min(cols, max(c for c, _r in cells) + margin)
        r0 = max(0, min(r for _c, r in cells) - margin)
        r1 = min(rows, max(r for _c, r in cells) + margin)
        if c1 - c0 >= 2 and r1 - r0 >= 2:
            labels = [row[c0:c1 + 1]
                      for row in labels[r0:r1 + 1]]
            # Crop the samples with the labels, so the
            # anti-aliasing unmixing reads the sample
            # each cropped label came from.
            samples = [row[c0:c1 + 1]
                       for row in samples[r0:r1 + 1]]
            cols, rows = c1 - c0, r1 - r0
    depth = width * rows / cols
    labels = _clean_colour_labels(
        _clean_colour_labels(labels, cols, rows,
                             samples=samples,
                             colours=colours),
        cols, rows, samples=samples, colours=colours)

    if displacement and transition in (
            "tin", "loops", "contours"):
        builder = {"tin": _tin_grid_faces,
                   "loops": _loop_to_loop_faces,
                   "contours": _contour_curve_faces}[transition]
        extra = ({"contour_levels": contour_levels}
                 if transition == "contours" else {})
        grouped_faces, cell_count = builder(
            samples, cols, rows, width, depth,
            height_scale, base_thickness, invert,
            midlevel, labels=labels,
            grid_cells=grid_cells, **extra)
        if grouped:
            return grouped_faces, cell_count
        return ([face for _colour, region_faces
                 in grouped_faces for face in region_faces],
                cell_count)


    def to_model(loop):
        return [(-width / 2.0 + x / cols * width,
                 depth / 2.0 - y / rows * depth)
                for x, y in loop]

    def oriented(loop, ccw):
        if (_signed_area(loop) > 0.0) != ccw:
            return list(reversed(loop))
        return list(loop)

    faces = []
    grouped_faces = []
    loop_count = 0
    all_loops = []
    # Boundaries come from the image itself: the label
    # grid's boundary graph is split at its junction
    # vertices - where the regions actually meet in the
    # image - and each chain between junctions is
    # placed by the anti-aliasing calculation: samples
    # beside the boundary are unmixed into colour
    # coverages and the boundary point is where the
    # two coverages tie, between the sample centres.
    # A straight pixel edge therefore gives collinear
    # points and a curved edge points on the curve,
    # shared by both sides. No meeting finishing is
    # applied on top of that calculation.
    per_colour = [[to_model(loop) for loop in colour_loops]
                  for colour_loops in _image_region_loops(
                      labels, len(colours), cols, rows,
                      simplify, samples=samples,
                      colours=colours,
                      background=background)]
    for loops in per_colour:
        all_loops.extend(loops)
    # Brightness span of the colours present, so the
    # displacement uses the full height scale between
    # the darkest and brightest region instead of
    # leaving every mid tone below the Midlevel unmoved.
    values = []
    for colour in colours:
        value = brightness(colour + (1.0,))
        values.append(1.0 - value if invert else value)
    value_range = (min(values), max(values)) if values \
        else None
    for index, colour in enumerate(colours):
        loops = per_colour[index]
        if not loops:
            continue
        loop_count += len(loops)
        # Nesting inside this colour: even depth is a
        # region outline, odd depth its hole. The island
        # of another colour inside the hole is built when
        # its own colour is processed.
        areas = [abs(_signed_area(loop)) for loop in loops]
        parents = []
        for i, loop in enumerate(loops):
            containing = [
                other for other in range(len(loops))
                if other != i and areas[other] > areas[i]
                and _point_in_loop(loop[0], loops[other])]
            parents.append(
                min(containing, key=lambda o: areas[o])
                if containing else None)
        regions = []
        by_outer = {}
        depths = []
        for i in range(len(loops)):
            depth_level = 0
            parent = parents[i]
            while parent is not None:
                depth_level += 1
                parent = parents[parent]
            depths.append(depth_level)
            if depth_level % 2 == 0:
                by_outer[i] = len(regions)
                regions.append([i, []])
        for i in range(len(loops)):
            if depths[i] % 2 == 1:
                parent = parents[i]
                if parent in by_outer:
                    regions[by_outer[parent]][1].append(i)
                else:
                    by_outer[i] = len(regions)
                    regions.append([i, []])
        value = brightness(colour + (1.0,))
        if invert:
            value = 1.0 - value
        z_top = displaced_height(
            value, height_scale, base_thickness,
            displacement, midlevel,
            value_range=value_range)
        # Common base datum for every element: the
        # walls extend from here to the displaced top,
        # so terraces join their neighbours instead of
        # floating as loose slabs. The common base does
        # not interrupt the displacement - the top
        # above still moves by its full signed offset,
        # below the Midlevel as fully as above it.
        z_base = 0.0
        for outer_index, hole_indexes in regions:
            outer = oriented(loops[outer_index], True)
            holes = [oriented(loops[i], False)
                     for i in hole_indexes]
            obstacles = [loop for loop in all_loops
                         if loop is not loops[outer_index]
                         and all(loop is not loops[i]
                                 for i in hole_indexes)]
            top = _keyhole(outer, holes, obstacles)
            top_points = [(x, y, z_top) for x, y in top]
            region_faces = [(top_points, colour)]
            if z_top - z_base > EPS:
                bottom = [(x, y, z_base)
                          for x, y in reversed(top)]
                region_faces.append((bottom, colour))
                for loop in [outer] + holes:
                    ccw = _signed_area(loop) > 0.0
                    for i in range(len(loop)):
                        x0, y0 = loop[i]
                        x1, y1 = loop[(i + 1) % len(loop)]
                        if math.hypot(x1 - x0,
                                      y1 - y0) <= EPS:
                            continue
                        wall = _wall_points(
                            x0, y0, x1, y1, z_top, ccw,
                            z_base=z_base)
                        region_faces.append((wall, colour))
            faces.extend(region_faces)
            grouped_faces.append((colour, region_faces))
    if not faces:
        raise ValueError(
            "No colour regions at this tolerance. Adjust "
            "the colour tolerance.")
    if grouped:
        return grouped_faces, loop_count
    return faces, loop_count


def sample_qimage(image, resolution):
    """Sample a QImage on the vertex grid.

    Returns (samples, cols, rows).
    """
    if image is None or image.isNull():
        raise ValueError("The image is empty.")
    cols, rows = grid_size(image.width(), image.height(),
                           resolution)
    try:
        scaled = image.scaled(
            cols + 1, rows + 1, Qt.IgnoreAspectRatio,
            Qt.SmoothTransformation)
    except Exception:
        scaled = image.scaled(cols + 1, rows + 1)
    samples = []
    for r in range(rows + 1):
        row = []
        for c in range(cols + 1):
            colour = scaled.pixelColor(c, r)
            row.append((colour.redF(), colour.greenF(),
                        colour.blueF(), colour.alphaF()))
        samples.append(row)
    return samples, cols, rows


def sample_image(path, resolution):
    """Load an image file and sample it on the vertex grid.

    Returns (samples, cols, rows). Raises ValueError when
    the file cannot be read as an image.
    """
    image = QImage(path)
    if image.isNull():
        raise ValueError("Could not read image: %s" % path)
    return sample_qimage(image, resolution)


def _resolve(obj, *names):
    """First non-None attribute among names, called if needed."""
    for name in names:
        value = getattr(obj, name, None)
        if value is not None:
            return value() if callable(value) else value
    return None


def capture_viewport_image(app):
    """Grab the current viewport contents as a QImage.

    Tries the OpenGL framebuffer first, then the widget
    grab. Raises RuntimeError when no viewport is found
    or the grab comes back empty.
    """
    window = _resolve(app, "window")
    viewport = (_resolve(app, "viewport", "_viewport")
                or _resolve(window, "viewport", "_viewport"))
    if viewport is None:
        raise RuntimeError("No viewport is available.")
    image = None
    grab_framebuffer = getattr(viewport, "grabFramebuffer",
                               None)
    if callable(grab_framebuffer):
        try:
            image = grab_framebuffer()
        except Exception:
            image = None
    if image is None or image.isNull():
        grab = getattr(viewport, "grab", None)
        if callable(grab):
            pixmap = grab()
            if pixmap is not None and not pixmap.isNull():
                image = pixmap.toImage()
    if image is None or image.isNull() or image.width() < 2:
        raise RuntimeError(
            "The viewport capture came back empty.")
    return image

# ---------------------------------------------------------------- plane
# The plane an inserted image lies on, read from the
# selection: an ImagePlane itself, a Group holding one
# (in its images list, children included), a selected
# face, or the largest face of a selected Group. A plane
# is a dict with centre, unit u/v/normal axes, width and
# height in model units, a label and, for image planes,
# the image path. Generated geometry is mapped onto it:
# local x across the plane width, local y up the plane
# height, local z along the plane normal. No selected
# plane means the XY plane, as before.

def _vec3(value):
    """(x, y, z) tuple from a point-like value, or None."""
    if value is None:
        return None
    if callable(value):
        try:
            value = value()
        except Exception:
            return None
    for name in ("pos", "position", "point", "coords"):
        inner = getattr(value, name, None)
        if inner is not None and inner is not value:
            result = _vec3(inner)
            if result is not None:
                return result
    coords = []
    for name in ("x", "y", "z"):
        component = getattr(value, name, None)
        if component is None:
            break
        try:
            coords.append(float(
                component() if callable(component)
                else component))
        except Exception:
            return None
    if len(coords) == 3:
        return tuple(coords)
    try:
        items = list(value)
    except Exception:
        return None
    if len(items) >= 3:
        try:
            return tuple(float(items[i]) for i in range(3))
        except Exception:
            return None
    return None


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _scale(a, factor):
    return (a[0] * factor, a[1] * factor, a[2] * factor)


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def _length(a):
    return math.sqrt(_dot(a, a))


def _unit(a):
    size = _length(a)
    if size <= EPS:
        return None
    return _scale(a, 1.0 / size)


def _transform_point(xform, point):
    """Apply a group transform to a point tuple."""
    if xform is None:
        return point
    for name in ("map", "mapPoint", "transformPoint"):
        method = getattr(xform, name, None)
        if callable(method):
            try:
                result = _vec3(method(QVector3D(*point)))
            except Exception:
                result = None
            if result is not None:
                return result
    return point


def _transform_direction(xform, direction):
    if xform is None:
        return direction
    method = getattr(xform, "mapVector", None)
    if callable(method):
        try:
            result = _vec3(method(QVector3D(*direction)))
        except Exception:
            result = None
        if result is not None:
            return result
    origin = _transform_point(xform, (0.0, 0.0, 0.0))
    tip = _transform_point(xform, direction)
    return _sub(tip, origin)


def _plane_from_corners(corners, label, path=None):
    """Plane dict from four corners, bottom-left first.

    Corner order follows the image: bottom-left,
    bottom-right, top-right, top-left, so u runs across
    the image and v up it.
    """
    points = [_vec3(corner) for corner in corners or []]
    points = [point for point in points if point]
    if len(points) < 4:
        return None
    c0, c1, c2, c3 = points[:4]
    width = (_length(_sub(c1, c0))
             + _length(_sub(c2, c3))) / 2.0
    height = (_length(_sub(c3, c0))
              + _length(_sub(c2, c1))) / 2.0
    if width <= EPS or height <= EPS:
        return None
    u_raw = _add(_sub(c1, c0), _sub(c2, c3))
    v_raw = _add(_sub(c3, c0), _sub(c2, c1))
    normal = _unit(_cross(u_raw, v_raw))
    u = _unit(u_raw)
    if normal is None or u is None:
        return None
    v = _unit(_cross(normal, u))
    centre = _scale(
        _add(_add(c0, c1), _add(c2, c3)), 0.25)
    return {"centre": centre, "u": u, "v": v,
            "normal": normal, "width": width,
            "height": height, "label": label,
            "path": path}


def _is_image_plane(obj):
    if type(obj).__name__ == "ImagePlane":
        return True
    return (hasattr(obj, "corners")
            and hasattr(obj, "path")
            and (hasattr(obj, "u") or hasattr(obj, "normal")))


def _plane_from_image(image, group=None):
    """Plane of an ImagePlane, group transform applied.

    Moving an inserted image lives in the group xform,
    not in the image corners, so the corners are mapped
    through it.
    """
    xform = getattr(group, "xform", None)
    label = (getattr(group, "name", None)
             or getattr(image, "name", None)
             or "selected image")
    path = getattr(image, "path", None)
    corners = getattr(image, "corners", None)
    try:
        corners = corners() if callable(corners) else corners
    except Exception:
        corners = None
    if corners:
        mapped = [_transform_point(xform, point)
                  for point in
                  (_vec3(corner) for corner in corners)
                  if point]
        plane = _plane_from_corners(mapped, label, path)
        if plane is not None:
            return plane
    origin = _vec3(getattr(image, "origin", None))
    u = _vec3(getattr(image, "u", None))
    v = _vec3(getattr(image, "v", None))
    if origin is None or u is None or v is None:
        return None
    try:
        width = float(image.width())
        height = float(image.height())
    except Exception:
        return None
    if width <= EPS or height <= EPS:
        return None
    origin = _transform_point(xform, origin)
    u_world = _transform_direction(xform, u)
    v_world = _transform_direction(xform, v)
    # u and v may already carry the size; rescale so the
    # stated width and height are the plane size.
    u_unit = _unit(u_world)
    v_unit = _unit(v_world)
    if u_unit is None or v_unit is None:
        return None
    if _length(u_world) > 1.5:
        width = _length(u_world)
    if _length(v_world) > 1.5:
        height = _length(v_world)
    centre = _add(origin, _add(_scale(u_unit, width / 2.0),
                               _scale(v_unit, height / 2.0)))
    corners = [
        origin,
        _add(origin, _scale(u_unit, width)),
        _add(centre, _add(_scale(u_unit, width / 2.0),
                          _scale(v_unit, height / 2.0))),
        _add(origin, _scale(v_unit, height)),
    ]
    return _plane_from_corners(corners, label, path)


def _face_points(face, xform=None):
    points = []
    vertices = None
    for name in ("vertices", "points", "loop", "corners"):
        vertices = getattr(face, name, None)
        if vertices:
            break
    try:
        vertices = (vertices() if callable(vertices)
                    else vertices)
    except Exception:
        vertices = None
    for vertex in vertices or []:
        point = _vec3(vertex)
        if point is not None:
            points.append(_transform_point(xform, point))
    return points


def _plane_from_points(points, label):
    """Plane of a polygon: first edge across, normal out."""
    if len(points) < 3:
        return None
    normal_raw = (0.0, 0.0, 0.0)
    for index in range(len(points)):
        a = points[index]
        b = points[(index + 1) % len(points)]
        normal_raw = _add(normal_raw, _cross(a, b))
    normal = _unit(normal_raw)
    if normal is None:
        return None
    u = None
    for index in range(len(points)):
        edge = _sub(points[(index + 1) % len(points)],
                    points[index])
        edge = _sub(edge, _scale(normal, _dot(edge, normal)))
        u = _unit(edge)
        if u is not None:
            break
    if u is None:
        return None
    v = _unit(_cross(normal, u))
    us = [_dot(point, u) for point in points]
    vs = [_dot(point, v) for point in points]
    width = max(us) - min(us)
    height = max(vs) - min(vs)
    if width <= EPS or height <= EPS:
        return None
    centre = _add(
        _scale(u, (min(us) + max(us)) / 2.0),
        _add(_scale(v, (min(vs) + max(vs)) / 2.0),
             _scale(normal, _dot(points[0], normal))))
    return {"centre": centre, "u": u, "v": v,
            "normal": normal, "width": width,
            "height": height, "label": label,
            "path": None}


def _group_images(group, seen=None):
    """(image, owner group) pairs, children included."""
    if seen is None:
        seen = set()
    if id(group) in seen:
        return []
    seen.add(id(group))
    found = [(image, group)
             for image in getattr(group, "images", None)
             or []]
    for child in getattr(group, "children", None) or []:
        found.extend(_group_images(child, seen))
    return found


def _group_face_planes(group, seen=None):
    """Planes of the group's faces, largest first."""
    if seen is None:
        seen = set()
    if id(group) in seen:
        return []
    seen.add(id(group))
    planes = []
    mesh = getattr(group, "mesh", None)
    xform = getattr(group, "xform", None)
    for face in getattr(mesh, "faces", None) or []:
        points = _face_points(face, xform)
        plane = _plane_from_points(
            points, getattr(group, "name", None)
            or "selected group")
        if plane is not None:
            planes.append((plane["width"] * plane["height"],
                           plane))
    for child in getattr(group, "children", None) or []:
        for area, plane in _group_face_planes(child, seen):
            planes.append((area, plane))
    planes.sort(key=lambda item: -item[0])
    return planes


def detect_selected_plane(scene, exclude=None):
    """Plane of the current selection, or None for XY.

    Priority: a selected image plane, an image plane in
    a selected Group, a selected face, then the largest
    face of a selected Group.
    """
    selection = []
    for name in ("selection", "selected"):
        value = getattr(scene, name, None)
        if value:
            try:
                selection = list(value)
            except Exception:
                selection = [value]
            break
    if exclude is not None:
        # The group(s) just created become the selection;
        # they must not become the plane of the next build.
        excluded = (exclude if isinstance(
            exclude, (list, tuple, set)) else [exclude])
        selection = [item for item in selection
                     if all(item is not other
                            for other in excluded)]
    for item in selection:
        if _is_image_plane(item):
            plane = _plane_from_image(item)
            if plane is not None:
                return plane
    for item in selection:
        for image, owner in _group_images(item):
            plane = _plane_from_image(image, owner)
            if plane is not None:
                return plane
    for item in selection:
        points = _face_points(item)
        if len(points) >= 3:
            plane = _plane_from_points(points,
                                       "selected face")
            if plane is not None:
                return plane
    for item in selection:
        planes = _group_face_planes(item)
        if planes:
            return planes[0][1]
    return None


def transform_faces_to_plane(faces, plane, local_width,
                             local_depth):
    """Map local XY geometry onto a detected plane.

    Local x spans the plane width, local y the plane
    height, and local z rises along the plane normal,
    scaled by the same factor as the width so the relief
    keeps its proportion to the image.
    """
    if plane is None:
        return faces
    z_scale = plane["width"] / local_width
    mapped = []
    for points, colour in faces:
        world = []
        for x, y, z in points:
            point = _add(
                plane["centre"],
                _add(_scale(plane["u"],
                            x / local_width
                            * plane["width"]),
                     _add(_scale(plane["v"],
                                  y / local_depth
                                  * plane["height"]),
                          _scale(plane["normal"],
                                 z * z_scale))))
            world.append(point)
        mapped.append((world, colour))
    return mapped


def _colour_hex(colour):
    return "#%02X%02X%02X" % tuple(
        max(0, min(255, round(channel * 255.0)))
        for channel in colour[:3])


def create_geometry(scene, source, resolution, width,
                    height_scale, base_thickness, invert,
                    threshold=0.5, simplify=0.5,
                    name_hint=None, plane=None,
                    separate_groups=False, max_colours=0,
                    displacement=False, midlevel=0.5,
                    transition="steps",
                    grid_cells=300, contour_levels=8):
    """Build colour-region geometry in the scene.

    ``source`` is an image file path or a captured QImage.
    ``plane`` is a detected image plane (see
    detect_selected_plane); the geometry is placed on it
    at its position, orientation and size. Without a
    plane it lies on the XY plane, centred on the origin.
    With ``separate_groups`` each colour region becomes
    its own Group; otherwise all regions share one Group.
    Returns (groups, face_count, loop_count), where
    ``groups`` is always a list.
    """
    if not CORE_OK:
        raise RuntimeError("IngeTrazo core is not available: %s"
                           % CORE_ERROR)
    if isinstance(source, str):
        samples, cols, rows = sample_image(source, resolution)
        name = (name_hint or os.path.splitext(
            os.path.basename(source))[0] or "Image")
    else:
        samples, cols, rows = sample_qimage(source, resolution)
        name = name_hint or "Viewport"
    grouped_faces, loop_count = build_colour_region_faces(
        samples, cols, rows, width, height_scale,
        base_thickness, tolerance=threshold * 0.5,
        invert=invert, simplify=simplify,
        exclude_background=(
            plane is None
            and not isinstance(source, str)),
        grouped=True, max_colours=max_colours,
        displacement=displacement, midlevel=midlevel,
        transition=transition,
        grid_cells=grid_cells,
        contour_levels=contour_levels)
    if separate_groups:
        units = grouped_faces
    else:
        units = [(None, [face for _colour, region_faces
                         in grouped_faces
                         for face in region_faces])]
    groups = []
    face_count = 0
    for index, (colour, faces) in enumerate(units, 1):
        if plane is not None:
            faces = transform_faces_to_plane(
                faces, plane, width, width * rows / cols)
        output = Mesh()
        for points, face_colour in faces:
            try:
                before = len(output.faces)
            except Exception:
                before = 0
            face = output.add_face(
                [QVector3D(*point) for point in points])
            if face_colour is not None:
                # Paint every face add_face actually made
                # for this polygon - it may split a quad
                # wall into triangles - plus the face it
                # returned, so top, base and every lateral
                # wall keep the colour of their own region
                # instead of a default grey.
                painted = []
                try:
                    painted = list(output.faces[before:])
                except Exception:
                    painted = []
                if face is not None and all(
                        face is not other
                        for other in painted):
                    painted.append(face)
                if not painted and output.faces:
                    painted = [output.faces[-1]]
                colour_tuple = tuple(
                    float(channel)
                    for channel in face_colour[:3])
                for made in painted:
                    try:
                        made.attrs["color"] = colour_tuple
                    except Exception:
                        pass
        if separate_groups:
            group_name = "%s - region %d (%s)" % (
                name, index, _colour_hex(colour))
        else:
            group_name = "%s (colour regions)" % name
        result = Group(output, name=group_name)
        if separate_groups and colour is not None:
            # The whole element also carries its region
            # colour as the group material, so no face -
            # top, base or lateral - falls back to a
            # default colour.
            try:
                result.material = {"color": tuple(
                    float(channel)
                    for channel in colour[:3])}
            except Exception:
                pass
        scene.groups.append(result)
        groups.append(result)
        face_count += len(faces)
    try:
        scene.selection.clear()
        for result in groups:
            scene.selection.add(result)
    except Exception:
        pass
    return groups, face_count, loop_count

# ---------------------------------------------------------------- panel

class ImageToGeometryPanel(QWidget):
    """Pinned panel: image, resolution, scales, create."""

    def __init__(self, app=None, parent=None):
        super().__init__(parent)
        self._app = app
        self._path = None
        self._image = None
        self._plane = None
        self._name_hint = None
        self._last_result = None
        layout = QVBoxLayout(self)

        self.choose_button = QPushButton("Choose image")
        self.choose_button.clicked.connect(self._choose)
        layout.addWidget(self.choose_button)
        self.capture_button = QPushButton(
            "Capture from viewport")
        self.capture_button.clicked.connect(self._capture)
        layout.addWidget(self.capture_button)
        self.path_label = QLabel("No image chosen.")
        self.path_label.setWordWrap(True)
        layout.addWidget(self.path_label)

        form = QFormLayout()
        self.resolution = QSpinBox()
        self.resolution.setRange(2, 1600)
        self.resolution.setSingleStep(50)
        self.resolution.setValue(400)
        self.resolution.setToolTip(
            "Cells along the longer side of the image. "
            "400 is the default and reads the shapes "
            "cleanly; larger values (600, 800 and up to "
            "1600) read finer detail but take longer "
            "and create more faces.")
        form.addRow("Resolution", self.resolution)
        self.width = QDoubleSpinBox()
        self.width.setRange(0.01, 10000.0)
        self.width.setDecimals(2)
        self.width.setValue(10.0)
        form.addRow("Width", self.width)
        self.height_scale = QDoubleSpinBox()
        self.height_scale.setRange(0.0, 10000.0)
        self.height_scale.setDecimals(2)
        self.height_scale.setSingleStep(0.01)
        self.height_scale.setValue(0.10)
        form.addRow("Height scale", self.height_scale)
        self.base_thickness = QDoubleSpinBox()
        self.base_thickness.setRange(0.0, 10000.0)
        self.base_thickness.setDecimals(2)
        self.base_thickness.setValue(0.2)
        form.addRow("Base thickness", self.base_thickness)
        self.midlevel = QDoubleSpinBox()
        self.midlevel.setRange(0.0, 1.0)
        self.midlevel.setDecimals(2)
        self.midlevel.setSingleStep(0.05)
        self.midlevel.setValue(0.5)
        self.midlevel.setToolTip(
            "Neutral point of the brightness span when "
            "\"Displace by brightness\" is on: the "
            "brightest colour present rises a full Height "
            "scale above the neutral top, the darkest "
            "sinks a full Height scale below it, and "
            "colours are differentiated on both sides. "
            "Every wall extends from the common base to "
            "its displaced top, so nothing floats.")
        form.addRow("Midlevel", self.midlevel)
        self.transition = QComboBox()
        self.transition.addItem("Steps (terraces)", "steps")
        self.transition.addItem("TIN (spatial grid)", "tin")
        self.transition.addItem("Loop to loop", "loops")
        self.transition.addItem(
            "Contour curves", "contours")
        self.transition.setToolTip(
            "Steps keeps each colour band as a flat "
            "terrace. TIN reads the image on a regular "
            "spatial grid: every node is a vertex at "
            "the displaced height of its brightness "
            "and each cell is two triangles on the "
            "same diagonal. Loop to loop collapses "
            "every grid cell loop to its centre point "
            "at the cell height (fixed 50% inset, no "
            "flat seam) and joins each apex to its "
            "neighbours. Contour curves skins the "
            "band between successive iso-brightness "
            "contour loops at the chosen number of "
            "levels, rising curve by curve.")
        form.addRow("Displacement transition",
                    self.transition)
        self.grid_cells = QSpinBox()
        self.grid_cells.setRange(2, 400)
        self.grid_cells.setSingleStep(4)
        self.grid_cells.setValue(300)
        self.grid_cells.setToolTip(
            "Grid cells across the image width in TIN, "
            "Loop to loop and Contour curves modes, "
            "300 by default. More cells follow the "
            "gradient closer "
            "and make more faces.")
        self.grid_cells.setEnabled(False)
        form.addRow("TIN / loop / contour grid cells",
                    self.grid_cells)
        self.contour_levels = QSpinBox()
        self.contour_levels.setRange(1, 64)
        self.contour_levels.setSingleStep(1)
        self.contour_levels.setValue(8)
        self.contour_levels.setToolTip(
            "Number of iso-brightness contour curves "
            "between the darkest and brightest colour "
            "present. More levels make the transition "
            "between curves finer and make more faces.")
        self.contour_levels.setEnabled(False)
        form.addRow("Contour levels",
                    self.contour_levels)
        self.transition.currentIndexChanged.connect(
            lambda _i: self._sync_transition_controls())
        self.threshold = QDoubleSpinBox()
        self.threshold.setRange(0.0, 1.0)
        self.threshold.setDecimals(2)
        self.threshold.setSingleStep(0.05)
        self.threshold.setValue(0.5)
        self.threshold_label = QLabel("Colour tolerance")
        form.addRow(self.threshold_label, self.threshold)
        self.colour_count = QSpinBox()
        self.colour_count.setRange(0, 64)
        self.colour_count.setValue(0)
        self.colour_count.setSpecialValueText("Automatic")
        form.addRow("Colour distinctions",
                    self.colour_count)
        self.simplify = QDoubleSpinBox()
        self.simplify.setRange(0.0, 5.0)
        self.simplify.setDecimals(1)
        self.simplify.setSingleStep(0.1)
        self.simplify.setValue(0.5)
        form.addRow("Loop simplify", self.simplify)
        layout.addLayout(form)

        self.displacement = QCheckBox(
            "Displace by brightness")
        self.displacement.setChecked(True)
        self.displacement.setToolTip(
            "Symmetric about the Midlevel, spanning the "
            "full Height scale on each side between the "
            "darkest and brightest colour present: white "
            "rises a full Height scale above the neutral "
            "top and black sinks a full Height scale "
            "below it. Every base stays on the common "
            "datum and the walls extend to the displaced "
            "tops, so the terraces join with no floating "
            "slabs. Unticked, nothing is "
            "displaced: every element has the same "
            "height, base on the datum and top exactly "
            "at the Base thickness, whatever its "
            "brightness and whatever Invert, Height "
            "scale and Midlevel say.")
        self.displacement.toggled.connect(
            self.midlevel.setEnabled)
        self.displacement.toggled.connect(
            lambda on: (
                self.transition.setEnabled(on),
                self._sync_transition_controls()))
        layout.addWidget(self.displacement)
        self.invert = QCheckBox("Invert")
        layout.addWidget(self.invert)
        self.separate_groups = QCheckBox(
            "Save one group per colour region")
        layout.addWidget(self.separate_groups)
        self.place_on_plane = QCheckBox(
            "Place on selected image plane")
        self.place_on_plane.setChecked(True)
        layout.addWidget(self.place_on_plane)

        self.create_button = QPushButton("Create geometry")
        self.create_button.clicked.connect(self._create)
        layout.addWidget(self.create_button)

        self.status = QLabel(
            "Every colour field becomes its own loop "
            "solid, coloured on every face including "
            "the laterals. With Displace by brightness "
            "on, tops step up and down about the Midlevel "
            "over a common base, like joined terrain "
            "terraces; off, every element has the same "
            "height, top at the Base thickness.")
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        layout.addStretch(1)

    def _sync_transition_controls(self):
        mode = self.transition.currentData()
        on = self.displacement.isChecked()
        self.grid_cells.setEnabled(
            on and mode in ("tin", "loops", "contours"))
        self.contour_levels.setEnabled(
            on and mode == "contours")

    def _scene(self):
        app = self._app
        for attr in ("scene", "model"):
            scene = getattr(app, attr, None)
            if scene is not None:
                return scene() if callable(scene) else scene
        window = getattr(app, "window", None)
        if callable(window):
            window = window()
        for attr in ("scene", "model"):
            scene = getattr(window, attr, None)
            if scene is not None:
                return scene() if callable(scene) else scene
        return None

    def _choose(self):
        path, _filter = QFileDialog.getOpenFileName(
            self, "Choose image", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif *.webp);;"
            "All files (*)")
        if path:
            self._path = path
            self._image = None
            self._plane = None
            self._name_hint = None
            self.path_label.setText(os.path.basename(path))

    def _capture(self):
        try:
            scene = self._scene()
            plane = None
            if scene is not None and \
                    self.place_on_plane.isChecked():
                plane = detect_selected_plane(
                    scene, exclude=self._last_result)
            self._plane = plane
            self._name_hint = None
            image = None
            if plane is not None and plane.get("path"):
                # The selected image itself, not a screenshot
                # of it: its pixels register exactly with
                # the plane the geometry will lie on.
                candidate = QImage(str(plane["path"]))
                if not candidate.isNull():
                    image = candidate
                    self._name_hint = plane["label"]
            if image is None:
                image = capture_viewport_image(self._app)
            self._image = image
            self._path = None
            if plane is not None:
                self.path_label.setText(
                    "Selected image plane: %s "
                    "(%.2f x %.2f)"
                    % (plane["label"], plane["width"],
                       plane["height"]))
                self.status.setText(
                    "Geometry will lie on the selected "
                    "image plane, at its position, "
                    "orientation and size.")
            else:
                self.path_label.setText(
                    "Viewport capture %d x %d"
                    % (image.width(), image.height()))
                self.status.setText(
                    "Captured the viewport. No selected "
                    "image plane, so geometry lies on "
                    "the XY plane.")
        except Exception as exc:
            traceback.print_exc()
            QMessageBox.warning(self, PLUGIN_NAME, str(exc))

    def _create(self):
        try:
            source = self._image or self._path
            if source is None:
                raise ValueError(
                    "Choose an image or capture the "
                    "viewport first.")
            scene = self._scene()
            if scene is None:
                raise RuntimeError("No scene is available.")
            start = time.time()
            plane = None
            if self.place_on_plane.isChecked():
                plane = self._plane
                if plane is None:
                    plane = detect_selected_plane(
                        scene, exclude=self._last_result)
            results, count, loop_count = create_geometry(
                scene, source, self.resolution.value(),
                self.width.value(), self.height_scale.value(),
                self.base_thickness.value(),
                self.invert.isChecked(),
                threshold=self.threshold.value(),
                simplify=self.simplify.value(),
                name_hint=self._name_hint, plane=plane,
                separate_groups=(
                    self.separate_groups.isChecked()),
                max_colours=self.colour_count.value(),
                displacement=(
                    self.displacement.isChecked()),
                midlevel=self.midlevel.value(),
                transition=self.transition.currentData(),
                grid_cells=self.grid_cells.value(),
                contour_levels=self.contour_levels.value())
            self._last_result = results
            elapsed = time.time() - start
            try:
                viewport = getattr(self._app, "viewport", None)
                if callable(viewport):
                    viewport = viewport()
                if viewport is not None:
                    viewport.update()
            except Exception:
                pass
            where = ("on the selected image plane"
                     if plane is not None
                     else "on the XY plane")
            if len(results) == 1:
                created = results[0].name
            else:
                created = "%d groups" % len(results)
            self.status.setText(
                "Created %s with %d closed loops, "
                "%d faces %s in %.1f s."
                % (created, loop_count, count,
                   where, elapsed))
        except Exception as exc:
            traceback.print_exc()
            QMessageBox.warning(self, PLUGIN_NAME, str(exc))


_APP = None
_PANEL = None


def setup(app):
    """Pin the panel in the plugins window from the start."""
    global _APP, _PANEL
    _APP = app
    if not CORE_OK:
        return None
    try:
        panel = ImageToGeometryPanel(app)
        _PANEL = panel
        try:
            dock = app.add_panel(PLUGIN_NAME, panel,
                                 name="image_to_geometry")
            panel._dock = dock
        except Exception:
            panel._dock = None
        return panel
    except Exception:
        traceback.print_exc()
        _PANEL = None
        return None


class ImageToGeometryTool(Tool):
    """Extensions menu entry: bring the pinned panel forward."""

    name = PLUGIN_NAME
    description = ("Convert an image or the viewport "
                   "into colour region geometry.")
    uses_snap = False
    allow_inferences = False

    def on_activate(self, viewport):
        global _APP, _PANEL
        if _PANEL is None and ExtensionApp is not None:
            try:
                window = viewport.window()
                app = ExtensionApp(window, "image_to_geometry")
                _APP = app
                setup(app)
            except Exception:
                traceback.print_exc()
        if _PANEL is not None:
            try:
                if _APP is not None and getattr(
                        _PANEL, "_dock", None) is not None:
                    _APP.show_panel(_PANEL._dock)
                _PANEL.show()
                _PANEL.raise_()
            except Exception:
                pass
