# Image to Geometry

An IngeTrazo plugin that converts an image into editable 3D geometry.
The image is read by colour regions: every colour field becomes its
own extruded solid, painted in its own colour on every face,
including the lateral walls. A white field, the dark disc inside it
and the red square inside that are three regions, each with its own
loops. Islands and holes follow the nesting, so a region inside
another region's hole is a solid again. For gradients and terrain
images, the displacement can instead follow the brightness as
terraces, as a spatial TIN grid, loop to loop inside that grid,
or as a skin between successive contour curves.

<img width="3840" height="2716" alt="im_ge" src="https://github.com/user-attachments/assets/6b406dad-8c6a-4910-b3df-e46e5d480b99" />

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
  becomes a stepped relief: brightness is read as height, so valleys
  and ridges can be studied, sectioned and presented as a physical
  model.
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
connected stepped relief, like terrain terraces. Displacement is
symmetric about the Midlevel (0.5 by default), the neutral point of
the span between the darkest and the brightest colour present: white
rises a full Height scale (0.10 by default) above the neutral top,
black sinks a full Height scale below it, and darker colours are
differentiated below the Midlevel just as brighter ones are above
it, neither side clipped or compressed. Every element keeps its
base on the same common datum and its lateral walls extend from that
base up to its displaced top, so nothing floats and there is no gap
under a raised terrace. **Invert** reverses the reading.

### Displacement transition: Steps, TIN, Loop to loop and Contour curves

**Displacement transition** chooses how the displaced top passes
from one brightness level to the next:

- **Steps (terraces)** - the standard reading above. Each colour
  band keeps a flat top at its own level, and the change of level
  happens in the lateral wall between bands, like terrain terraces
  or layered material. Colour distinctions sets how many terraces
  a gradient is split into.
- **TIN (spatial grid)** - the image is read on a regular spatial
  grid instead of by colour bands. Every grid node is a vertex at
  the displaced height of the brightness read at that node, and
  each grid cell is two triangles on the same diagonal, with
  neighbouring cells sharing their vertices. The result is one
  continuous triangulated surface - a triangulated irregular
  network in the terrain sense, here on a regular grid - with no
  flat plateau and no inset. It suits smooth gradients and
  elevation images where the surface should slope rather than step.
- **Loop to loop** - the same spatial grid, read loop by loop
  inside each cell. Every cell loop is fixed at a 50% inset, which
  collapses the loop to the cell centre point at the displaced
  height of the cell brightness: the flat top of the cell shrinks
  to that point, so the flat seam between cells disappears and
  each cell becomes a pyramid apex joined to its neighbours in one
  continuous, seam-free grid skin. There is no inset control to
  set - 50% is the value at which the seam vanishes, so it is
  fixed. Compared with the TIN, whose vertices sit on the grid
  nodes, Loop to loop puts one apex per cell, so the surface
  carries the cell reading instead of the node reading.
- **Contour curves** - the relief is read as iso-brightness
  contour curves, like the level curves of a terrain map. The
  curves are located on the same spatial grid at the chosen
  number of levels, spread over the brightness range present,
  and each band between two successive contour loops is skinned
  with faces whose vertices on a curve stand exactly at that
  level's displaced height. The relief therefore rises curve by
  curve, with no terrace step and no gap between bands; the
  highest band caps the top and the outer walls drop to the
  common base. **Contour levels** sets how many curves are read,
  8 by default, from 1 to 64: more levels make the transition
  between curves finer and create more faces.

**TIN / loop / contour grid cells** sets the grid density for
the TIN, Loop to loop and Contour curves transitions: cells
across the image width, 300 by default, from 2 to 400. More
cells follow the gradient closer and create more faces; fewer
cells read the relief in larger facets, which is worth trying
if creation takes long at 300, above all in Contour curves.
The control is enabled only in those three transitions, and
**Contour levels** only in Contour curves. Height scale, Base
thickness, Midlevel and Invert mean the same in all four
transitions, and every face keeps its reference colour.

With the option off, no displacement happens at all: every element
has the same height, base on the datum and top exactly at the Base
thickness, whatever its brightness.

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

- **Resolution** - cells along the longer side of the image. It
  starts at 400, which reads the shapes cleanly. Larger values, up
  to 1600, read finer detail but take longer and create more faces;
  400 to 800 is the practical range for most documents.
- **Width** - width of the resulting geometry, in model units; the
  height follows the image aspect ratio.
- **Height scale** - displacement range on each side of the neutral
  top. Starts at 0.10.
- **Base thickness** - thickness of the elements, and the top height
  of every element when displacement is off.
- **Midlevel** - neutral point of the brightness span.
- **Colour tolerance** - how readily close shades merge into one
  region.
- **Colour distinctions** - automatic, or a fixed maximum number of
  colours for gradients and tonal images.
- **Loop simplify** - how much the traced boundary points are thinned.
- **Displace by brightness** and **Invert** - see Displacement above.
- **Displacement transition** - Steps (terraces), TIN (spatial
  grid), Loop to loop or Contour curves; see Displacement above.
  The Loop to loop inset is fixed at 50%, so no seam remains and
  no inset control appears.
- **TIN / loop / contour grid cells** - grid cells across the
  image width in the TIN, Loop to loop and Contour curves
  transitions, 300 by default (2 to 400).
- **Contour levels** - number of iso-brightness contour curves
  in the Contour curves transition, 8 by default (1 to 64).
- **Save one group per colour region** - creates a separate group for
  each colour region instead of one group holding them all, which
  makes regions easy to select, hide, recolour or move apart.
- **Place on selected image plane** - see placement above.

## Usage

1. Click **Choose image**, or frame the model in the viewport and
   click **Capture from viewport**. To register the result with an
   inserted image, select that image first.
2. Set the resolution, width, height scale, base thickness and
   colour controls. For a gradient or terrain, set Colour
   distinctions to the number of bands wanted, and choose the
   Displacement transition: Steps for terraces, TIN for a
   triangulated spatial grid surface, Loop to loop for the
   seam-free grid skin of cell apexes, or Contour curves for a
   relief skinned between successive iso-brightness level
   curves. In the TIN, Loop to loop and Contour curves
   transitions, set TIN / loop / contour grid cells to the grid
   density wanted (300 by default); in Contour curves, also set
   Contour levels to the number of level curves wanted.
3. Click **Create geometry**. The result can be printed, sectioned
   or edited like any other object.

## Tips for clean documents

- Flat colour artwork, line drawings and diagrams trace best.
  Photographs work as tonal reliefs when Colour distinctions limits
  the bands.
- Start at resolution 400. Raise it only when fine lines or small
  lettering are being lost, and expect more faces in exchange.
- If two shades that should be one field split apart, raise Colour
  tolerance; if distinct fields merge, lower it.
- For terrain, a grayscale elevation image reads most directly:
  white high, black low, with displacement on. Steps gives
  terraces, TIN gives a sloped triangulated surface, Loop to
  loop gives a seam-free skin with one apex per grid cell, and
  Contour curves skins the relief between level curves, curve
  by curve. The grid starts at 300 cells across; lower TIN /
  loop / contour grid cells if creation takes long, or raise
  Contour levels for a finer transition between curves.

## Installation

Copy `image_to_geometry.py` into the IngeTrazo plugins folder and
restart IngeTrazo. The panel appears in the plugins window.

## License

GPL-3.0-or-later. This program is free software: you can
redistribute it and/or modify it under the terms of the GNU General
Public License as published by the Free Software Foundation, either
version 3 of the License, or (at your option) any later version.
