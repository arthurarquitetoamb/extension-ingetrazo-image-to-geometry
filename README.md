<img width="1800" height="560" alt="polygon1" src="https://github.com/user-attachments/assets/2790a973-0abf-4386-988c-031d6cc5ff89" />

# Image to Geometry

An IngeTrazo plugin that converts an image into editable 3D geometry.
The image is read by colour regions: every colour field becomes its
own extruded solid, painted in its own colour on every face,
including the lateral walls. A white field, the dark disc inside it
and the red square inside that are three regions, each with its own
loops. Islands and holes follow the nesting, so a region inside
another region's hole is a solid again. For gradients, photographs
and terrain images, the displacement can instead follow the
brightness as terraces, as an error-decimated TIN, or as a uniform
quad grid quantized into contour-curve bands.

<img width="1408" height="1760" alt="Geometria clássica plana" src="https://github.com/user-attachments/assets/715bbde4-5601-47b3-9320-73a2d25b40e0" />

Tested in IngeTrazo 0.6.6.

## Why vectorize a document into geometry?

Much of the working material of engineering, architecture and design
still arrives as flat images: a scanned drawing, a site plan exported
from another program, a logo, a diagram, a photograph of a pattern, a
terrain image. As pixels, none of it can be measured, sectioned,
extruded, printed or edited as an object. Vectorizing the document
inside the modeller, instead of in a separate tracing program,
shortens that path to one step: the shapes become solids that can be
moved, scaled, cut, combined with the rest of the model and sent to
fabrication like any other geometry.

Practical cases:

- **Engineering.** A scanned profile, gasket outline, plate pattern or
  schematic symbol becomes a solid that can be checked against the
  assembly, given thickness and used as a reference for real parts.
  A grayscale terrain image, such as an SRTM elevation rendering,
  becomes a relief: brightness is read as height, so valleys and
  ridges can be studied, sectioned and presented as a physical model.
- **Architecture.** A site plan, floor plan diagram, facade study or
  paving pattern drawn in 2D becomes massing geometry. Colour fields
  turn into volumes, so zoning diagrams, land-use maps and landscape
  areas can be raised, compared and rendered in context instead of
  staying as flat overlays. Placed on the plane of an inserted image,
  the geometry registers with the drawing it came from.
- **Design.** Logos, lettering, icons, signage and surface patterns
  become reliefs ready for engraving, embossing, laser cutting
  studies or 3D printing. A gradient can be split into a chosen
  number of colour bands, each band a terrace, which is a direct way
  to turn tonal artwork into layered material.

The value is speed of interpretation, not replacement of precise
drafting. A traced image carries the accuracy of its source: line
weights, scan distortion and anti-aliasing all limit how exact the
result can be. For production dimensions, redraw or constrain the
critical measures afterwards. For study, presentation, reference
geometry and fabrication of graphic shapes, the traced solid is
usually the fastest honest starting point, and it stays editable.

## How the tracing reads the image

- **Colour regions are the standard.** There is no mode switch: the
  image is segmented by colour and every field is extruded. Colour
  tolerance controls how readily close shades merge into one region.
  Colour distinctions, set above zero, instead quantizes the image to
  at most that many colours, so a gradient becomes exactly that many
  bands; zero leaves the count automatic.
- **Anti-aliasing is calculated.** An edge pixel is a blend of the
  colours it separates, in proportion to the area each colour covers.
  Boundary samples are unmixed back into colour coverages and the
  boundary is placed where the coverages tie, at subpixel position.
  A straight edge in the image therefore comes out straight, not as a
  pixel staircase, and a curved edge comes out as a smooth curve.
- **Tangency is respected at meetings.** Junctions are seated where
  the tangents of the chains meeting there cross, so a line keeps its
  direction through a crossing instead of arriving abruptly notched,
  and no intermediate tooth is left between pieces.
- **Potrace-style tracing.** Following the approach Inkscape uses to
  trace a bitmap, an optimal polygon is chosen first (the fewest
  segments that keep every traced point within the simplify
  tolerance), corners are then seated at the intersection of their
  fitted side lines so a rectangle corner or an angle cut stays exact
  instead of being chamfered, and curved runs between corners are
  fitted with tangent-continuous cubic Bezier segments, so an arc
  reads as an arc.
- **Intersections come from the image itself.** No meeting shape is
  invented and no form is completed through a crossing: a stroke
  interrupted by another shape ends at their interface, exactly as
  drawn, and an angle cut in the reference, on an outer or an inner
  contour, stays an angle cut in the result.
- **Loose line ends close cleanly.** Where the two parallel sides of
  a line end free, the cap is a single closing segment perpendicular
  to those parallel lines, instead of a notched heading with small
  deviations.

## Displacement

With **Displace by brightness** on (the default), the tops form a
connected relief. Displacement is symmetric about the Midlevel (0.50
by default), the neutral point of the span between the darkest and
the brightest colour present: white rises a full Height scale (0.10
by default) above the neutral top, black sinks a full Height scale
below it, and darker colours are differentiated below the Midlevel
just as brighter ones are above it, neither side clipped or
compressed. Every element keeps its base on the same common datum
and its lateral walls extend from that base up to its displaced top,
so nothing floats and there is no gap under a raised terrace.
**Invert** reverses the reading. With the option off, no
displacement happens at all: every element has the same height, base
on the datum and top exactly at the Base thickness, whatever its
brightness and whatever Invert, Height scale and Midlevel say.

### Displacement transition: Steps, TIN and Contour curves

**Displacement transition** chooses how the displaced top passes
from one brightness level to the next:

- **Steps (terraces)** - the standard colour-region reading. Each
  colour band keeps a flat top at its own level, and the change of
  level happens in the lateral wall between bands, like terrain
  terraces or layered material. Colour distinctions sets how many
  terraces a gradient is split into.
- **TIN (error-decimated)** - a continuous triangulated skin. The
  height field is read on a dense candidate grid and a Delaunay
  triangulation grows by inserting, at every step, the candidate
  point the current triangles predict worst (height error plus a
  share of colour error). Triangles stay large where the field is
  smooth and shrink only where it bends - silhouette, hand,
  highlights - so the face budget buys detail where the image needs
  it. Every vertex is shared by its neighbours; there are no
  T-junctions, loose cells or quadtree, and the skin is closed with
  boundary walls and a base inside the same budget.
- **Contour curves** - one uniform subdivided quad grid displaced
  the way Blender's Displace modifier does, every vertex by
  (texture value - Midlevel) times Strength, sampled bilinearly,
  with the brightness field first quantized to the chosen number of
  levels. The regular quads therefore rise in contour bands, like
  the level curves of a terrain map. Height scale is half the
  Strength: the neutral top sits one Height scale above the base
  thickness, and a field value of 1 at the default Midlevel rises one
  Height scale above it. **Contour levels** sets the number of
  bands, 8 by default, from 1 to 64.

Both spatial transitions create **one group holding one mesh**,
selected after creation, so the figure moves as a whole. Face colour
is the mean of the vertex colours, the flat-face approximation of
vertex colour. Face attributes carry colour only - there is no
smooth-shading face attribute in the host, so softness comes from
geometry and colour.

<img width="3840" height="3068" alt="Rod" src="https://github.com/user-attachments/assets/cdf6e59c-d5ae-45dd-8edd-92a2e4cca935" />


### Smaller cells: grid and Face budget together

**TIN detail / contour grid cells** asks for density (800 by
default, 2 to 1600); **Face budget** caps how many faces may be
inserted, walls and base included (16,000 by default, 500 to
64,000). The effective cell is whichever request binds first, so
raising only the grid changes nothing once the budget binds, and
raising only the budget adds no detail the grid did not ask for. To
make each grid cell smaller, raise both together. Halving the linear
cell size needs four times the faces; cells one quarter of the
linear size need sixteen times the faces - for example, from a
400-grid / 4,000-budget result, set grid 1600 and Face budget 64000.

## The first-start cache time, and the announced wait

Creating a dense relief is not the slow part users feel. The freeze
reported with large results happens at the **first gesture after
creation** - the first move, the first touch on a face centre, the
first opening of the console, the first drag of the reference image.
That first gesture pays for rebuilding the host's inference and
texture caches for the new scene state: the cache built for the
previous state does not serve the new one, so the host indexes the
new mesh and uploads the texture before it can answer. Once that
rebuild is paid, the same gestures run fluid - which is why the
second move never freezes, and why the cost grows with the face
count without being a limit of the geometry itself. A larger Face
budget therefore does not break manipulation; it makes the
first-start rebuild costlier.

So the plugin pays that cost itself, announced, instead of leaving
it to the first gesture. After creation it runs an **indexing wait
with a frame count** in the panel status line - "Indexing frame
n/N: warming the inference cache..." - sweeping the mesh in blocks,
updating the viewport and processing interface events frame by
frame, so the window keeps answering while the cache is rebuilt.
The status closes with "Indexing done: N frames, X s" and the phase
times (sample, decimate/build, insert). Wait for the count to
finish before the first move: the first gesture then starts fluid.
The same announced wait covers showing and hiding the reference
image, below.

## The reference image: manipulate it through the plugin

When the geometry is placed on a selected image plane, that plane is
a large textured object, and manipulating it **outside the plugin**
has host limitations the plugin cannot remove:

- **Moving the reference image** can freeze the host on the first
  drag while it redraws the texture and re-runs inference over it.
  From the second drag on it is fluid - the same first-start cache
  rebuild described above.
- **Toggling its layer** (deactivating or reactivating the image
  layer in the layers panel) can freeze the host by itself, while
  the visible scene is rebuilt for the new visibility state.
- **Hiding or showing it by hand** pays the same visibility rebuild
  on the next gesture, as an unannounced freeze.

The plugin therefore manages the reference plane for you:

- **Hide reference image after creation** (on by default) hides and
  locks the plane **inside** the announced frame count: the count
  includes dedicated visibility-rebuild frames, the toggle happens on
  the first of them, and the following frames let the host rebuild
  before your first gesture. The geometry is independent of the
  plane; hiding it does not affect the result. During the count the
  reference image layer itself is locked, with a warning in the
  panel, so it cannot be toggled mid-count; it is restored to its
  previous state when the count finishes.
- **Show reference image** brings the plane back the same way: it
  unhides and unlocks it inside an announced frame count, selects it,
  and only when those frames finish - the status says "You can move
  it now" - is the image ready to move. The visibility rebuild and
  the texture warm-up are paid in the count, not on the first drag.

In short: do not toggle the image layer or drag the reference plane
by hand right after creation. Use the plugin's Hide/Show path, wait
for the frame count, and then move freely. If you do manipulate the
image outside the plugin, expect one slow first gesture while the
cache rebuilds, then fluid movement.

## Image sources and placement

- **Choose image** loads a file (PNG, JPG and other formats Qt can
  read). Transparent areas are empty, so lines on a transparent
  background trace as lines.
- **Capture from viewport** grabs exactly what the IngeTrazo viewport
  shows at that moment. Without a selected plane, the dominant border
  colour is treated as background and cropped away.
- **Place on selected image plane** (on by default): when an inserted
  image, its group or a face is selected, the geometry is placed on
  that plane, at its position, orientation and size, rising along its
  normal; the image file of a selected image plane is used directly
  when available. With no selected plane, the geometry lies on the
  XY plane.

## Controls

- **Resolution** - cells along the longer side of the image, 400 by
  default (2 to 1600). Larger values read finer detail but take
  longer and create more faces; 400 to 800 is the practical range
  for most documents.
- **Width** - width of the resulting geometry, in model units,
  10.00 by default; the height follows the image aspect ratio.
- **Height scale** - relief depth on each side of the Midlevel,
  0.10 by default. The gentler relief reads best; raise it for a
  deeper relief.
- **Base thickness** - 0.20 by default. Thickness of the elements,
  and the top height of every element when displacement is off.
- **Midlevel** - neutral point of the brightness span, 0.50 by
  default.
- **Displacement transition** - Steps (terraces), TIN
  (error-decimated) or Contour curves; see Displacement above.
- **TIN detail / contour grid cells** - detail across the image
  width in the spatial transitions, 800 by default (2 to 1600).
  Enabled only in TIN and Contour curves.
- **Face budget** - maximum inserted faces in the spatial
  transitions, walls and base included, 16,000 by default (500 to
  64,000). Raise it together with the grid cells for smaller cells;
  a larger budget makes the announced first-start wait longer.
- **Contour levels** - number of contour bands in Contour curves,
  8 by default (1 to 64). Enabled only in that transition.
- **Contrast** - contrast of the spatial relief, 1.00 by default
  (0 to 3.00). At 1.00 brightness is stretched between its 2nd and
  98th percentiles with a gamma lift and face colours are lifted so
  dark subjects stay readable; toward 2.00 the black ground and the
  highlights clip harder and the tones spread widest; 3.00 is the
  original contrast - exact sampled face colours, no lightening, no
  colour averaging or quantization. Even then the viewport lights
  each face by its angle, so inclined faces read darker or lighter
  than the photograph.
- **Colour tolerance** - how readily close shades merge into one
  region, 0.50 by default.
- **Colour distinctions** - Automatic by default, or a fixed maximum
  number of colours (up to 64) for gradients and tonal images.
- **Boundary simplify** - how much the traced boundary points are
  thinned in Steps, 0.5 by default.
- **Displace by brightness** (on by default) and **Invert** - see
  Displacement above.
- **Save one group per colour region** - creates a separate group for
  each colour region instead of one group holding them all, which
  makes regions easy to select, hide, recolour or move apart.
- **Place on selected image plane** (on by default) - see placement
  above.
- **Hide reference image after creation** (on by default) and
  **Show reference image** - see the reference image section above.
  The frame count is shown in the panel status line.

## Usage

1. Click **Choose image**, or frame the model in the viewport and
   click **Capture from viewport**. To register the result with an
   inserted image, select that image first.
2. Set the resolution, width, height scale, base thickness and
   colour controls. For a gradient, photograph or terrain, choose
   the Displacement transition: Steps for terraces, TIN for a
   continuous error-decimated skin, or Contour curves for a uniform
   quad grid in contour bands. In the spatial transitions, set the
   grid cells and the Face budget together for the cell size wanted.
3. Click **Create geometry** and wait for the announced indexing
   frame count in the status line to finish. The result is one
   selected group, ready to move, print, section or edit like any
   other object. Bring the reference image back, when needed, with
   **Show reference image**, and move it only after its frame count
   finishes.

## Tips for clean documents

- Flat colour artwork, line drawings and diagrams trace best.
  Photographs work as tonal reliefs in TIN or Contour curves, or as
  terraces when Colour distinctions limits the bands.
- Start at resolution 400. Raise it only when fine lines or small
  lettering are being lost, and expect more faces in exchange.
- If two shades that should be one field split apart, raise Colour
  tolerance; if distinct fields merge, lower it.
- For terrain, a grayscale elevation image reads most directly:
  white high, black low, with displacement on.
- For a dark subject on a dark ground, raise Contrast toward 2.00
  to spread the tones; use 3.00 when the exact sampled colours
  matter more than readability.
- Do not accumulate old reliefs visibly in the scene while testing
  new ones: every visible figure joins the host's inference sweep.
- For exact placement, type the move distance instead of dragging
  across face centres.

## Installation

Copy `image_to_geometry.py` into the IngeTrazo plugins folder and
restart IngeTrazo. The panel appears in the plugins window. Keep only
one copy of the file installed: if an older copy sits in another
plugins folder, both load and compete for the panel.

## License

GPL-3.0-or-later. This program is free software: you can
redistribute it and/or modify it under the terms of the GNU General
Public License as published by the Free Software Foundation, either
version 3 of the License, or (at your option) any later version.
