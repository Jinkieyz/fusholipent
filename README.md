# FUSHOLIPENT

Headless generator for organic 5-segment 3D creatures, built from the
Gielis superformula. A fusion of two earlier generators, PENTAD (5 segments)
and HOLI (boolean-tunnelled organisms). No Blender required.

Each creature is exported as a watertight STL suitable for 3D printing
or glass casting (lost-PLA).

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install numpy scipy scikit-image trimesh manifold3d

python generate.py            # 10 creatures, resolution 56
python generate.py 3 96       # 3 creatures, resolution 96 (smoother)
```

Arguments: `python generate.py <count> <resolution>`.
STL files are written to `output/gen_<timestamp>/FUSHOLI_<nn>_<NAME>.stl`.

## Method

1. Pick a species profile (taggig / mjuk / hybrid) that biases the gene ranges.
2. Draw 5 Gielis segments directly into one shared voxel grid, placed with
   overlap so they connect.
3. Add fractal outgrowths.
4. **Fuse** into a single solid body: gaussian smoothing, dilation, closing,
   fill-holes, and keep only the largest connected component.
5. Add surface bumps via boolean union of small spheres anchored *on* the
   surface (so they always merge with the body).
6. Drill a tilted, offset tunnel via boolean difference.
7. Keep the largest body as a safety net, then scale to 80-240 mm.

The fusion step and the largest-component checks guarantee every export is
**one connected, watertight mesh** rather than a cluster of loose parts.

## The Gielis superformula

```
r(theta) = ( |cos(m*theta/4)|^n2 + |sin(m*theta/4)|^n3 ) ^ (-1/n1)
```

- `m`  = symmetry (number of "arms")
- `n1` = roundness (low = angular, high = rounded)
- `n2`, `n3` = curvature

Gielis, J. (2003). *A generic geometric transformation that unifies a wide
range of natural and abstract shapes.* American Journal of Botany, 90(3),
333-338.

## Files

```
generate.py   # main generator (voxel build, fusion, bumps, tunnel)
formler.py    # Gielis formula helpers
examples/     # sample STL exports with preview renders
```

## Requirements

numpy, scipy, scikit-image, trimesh, manifold3d (Python 3.10+).

## Contact

Nadeschda Lindgren — [auspekzer@gmail.com](mailto:auspekzer@gmail.com) · [vetroal.se](https://vetroal.se)

## License

MIT
