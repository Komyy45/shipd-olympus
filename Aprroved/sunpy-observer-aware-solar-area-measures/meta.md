---
Repository: https://github.com/sunpy/sunpy
Issue: N/A
Commit: 62a0fbf83f8eedb5020f4633cb90dfe3e713265c
Language: python
Title: Add observer-aware solar area measures to maps
---
# Add observer-aware solar area measures to maps

Add five functions importable from `sunpy.map`, each called with the map as its first argument rather than as a method on it: `pixel_solid_angles`, `pixel_surface_areas` and `pixel_visibility_fractions` for per-pixel arrays, and `observed_area` and `corrected_area` for a whole region. Add `solar_disc_solid_angle` and `solar_visible_surface_area` to `sunpy.coordinates.utils`.

The observed area of a region is the angular area it subtends at the observer. It therefore counts every selected pixel at its full angular size, whether or not that pixel sees any Sun at all.

The corrected area is the region's footprint area on the solar surface, which grows towards the limb as the surface tilts away. A pixel is bounded by the great circles through its four corners, and its footprint is the part of that region whose lines of sight reach the Sun, carried onto the surface.

A map may carry its two world axes in either order, and every measure reads the same whichever order it finds. Whichever frame the work is done in, the observer's position has to stay consistent with it.

The Sun is opaque and the observer a finite distance away, so the visible surface is the cap bounded by the grazing lines of sight, strictly smaller than a hemisphere. How much smaller depends on that distance, so a formula written for an observer infinitely far away is close but never right.

A pixel the limb crosses contributes only the part of itself that reaches the Sun, which `pixel_visibility_fractions` reports as a share of its angular area. A pixel whose lines of sight all miss the Sun contributes exactly zero surface area, while still subtending its full angle.

Neighbouring pixels share corners, so footprints tile without gaps. Two closures follow on any map holding the whole disc, and both are exact rather than approximate: the per-pixel surface areas sum to `solar_visible_surface_area`, and the visibility fractions weighted by the pixel solid angles sum to `solar_disc_solid_angle`. Between them they pin down area counted twice, area lost at a shared edge, and a limb cut in the wrong place.

A region is a boolean array shaped like the data, true for the pixels to include, defaulting to all. Anything else raises `ValueError`, including a sequence that is not an array, an array of another shape, and an array of another dtype. Pixels the map's own mask marks are never counted.

A map in any frame other than helioprojective raises `ValueError`, as does an observer inside the Sun or a coordinate utility given an observer with no observation time.
