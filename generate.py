#!/usr/bin/env python3
"""FUSHOLIPENT - Fusion av PENTAD och HOLI.

Headless generator (ingen Blender).

Metod:
1. Valj arttyp (taggig/mjuk/hybrid)
2. Skapa 5 Gielis-segment som meshes med varierande z-stretch
3. Positionera med overlap (garanterar kontakt)
4. VOXEL REMESH av alla segment -> en enda kropp (som Blenders voxel remesh)
5. Fraktala utvaxter (samma metod)
6. Boolean bumps for textur
7. Sned tunnel med offset
8. Skala till 80-240mm

Krav: trimesh, manifold3d, scikit-image, scipy, numpy
"""

import sys
import os
import random
import time
import math
import numpy as np
from scipy import ndimage
from scipy.ndimage import (binary_closing, binary_dilation,
                           binary_erosion, binary_fill_holes, label)
from skimage import measure
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SPECIES = {
    'taggig': {
        'm1': (6, 12), 'm2': (4, 10),
        'n1': (0.3, 0.6), 'n2': (0.8, 1.8), 'n3': (0.8, 1.8),
        'n1b': (0.3, 0.7), 'n2b': (0.8, 2.0), 'n3b': (0.8, 2.0),
    },
    'mjuk': {
        'm1': (3, 6), 'm2': (2, 5),
        'n1': (0.7, 1.2), 'n2': (1.0, 2.5), 'n3': (1.0, 2.5),
        'n1b': (0.7, 1.2), 'n2b': (1.0, 2.5), 'n3b': (1.0, 2.5),
    },
    'hybrid': {
        'm1': (3, 12), 'm2': (2, 10),
        'n1': (0.3, 1.2), 'n2': (0.8, 2.5), 'n3': (0.8, 2.5),
        'n1b': (0.3, 1.2), 'n2b': (0.8, 2.5), 'n3b': (0.8, 2.5),
    },
}


def generate_name():
    vowels = 'aeiou'
    consonants = 'bdfgklmnprstvz'
    return ''.join(
        random.choice(consonants if i % 2 == 0 else vowels)
        for i in range(random.randint(3, 5))
    ).upper()


def random_gielis_gene(species='hybrid'):
    s = SPECIES[species]
    return {k: random.randint(*v) if k.startswith('m') else random.uniform(*v)
            for k, v in s.items()}


def gielis_r3d(theta, phi, g):
    """3D Gielis superformel."""
    ah = g['m1'] * theta / 4.0
    n1 = max(0.2, g['n1'])
    base_h = abs(math.cos(ah))**g['n2'] + abs(math.sin(ah))**g['n3']
    rh = base_h ** (-1.0 / n1) if base_h > 1e-10 else 1.0

    av = g['m2'] * phi / 4.0
    n1b = max(0.2, g['n1b'])
    base_v = abs(math.cos(av))**g['n2b'] + abs(math.sin(av))**g['n3b']
    rv = base_v ** (-1.0 / n1b) if base_v > 1e-10 else 1.0

    return max(0.2, min(2.0, rh)) * max(0.5, min(1.5, rv))


def draw_gielis_in_grid(grid, gene, cx, cy, cz, radius, z_stretch=1.0):
    """Rita en Gielis-kropp direkt i en voxelgrid."""
    res = grid.shape[0]
    r_int = int(radius * 2.2) + 2

    min_x = max(0, int(cx - r_int))
    max_x = min(res, int(cx + r_int + 1))
    min_y = max(0, int(cy - r_int))
    max_y = min(res, int(cy + r_int + 1))
    min_z = max(0, int(cz - r_int))
    max_z = min(res, int(cz + r_int + 1))

    for z in range(min_z, max_z):
        for y in range(min_y, max_y):
            for x in range(min_x, max_x):
                dx = (x - cx) / radius
                dy = (y - cy) / radius
                dz = (z - cz) / (radius * z_stretch)
                r = math.sqrt(dx*dx + dy*dy + dz*dz)

                if r < 0.01:
                    grid[z, y, x] = 1.0
                    continue
                if r > 2.2:
                    continue

                theta = math.atan2(dy, dx)
                phi = math.acos(max(-1, min(1, dz / r)))
                gr = gielis_r3d(theta, phi, gene)

                if r < gr:
                    grid[z, y, x] = 1.0


def build_organism_grid(genes, species, res=56):
    """Bygg hela organismen i en enda voxelgrid.

    Alla segment ritas direkt i samma grid = garanterad sammankoppling.
    """
    grid = np.zeros((res, res, res), dtype=np.float32)
    center = res // 2

    base_radius = res * 0.22

    segment_scales = [
        random.uniform(0.9, 1.1),
        random.uniform(0.55, 0.85),
        random.uniform(0.45, 0.75),
        random.uniform(0.40, 0.65),
        random.uniform(0.35, 0.60),
    ]
    z_stretches = [random.uniform(0.6, 1.8) for _ in range(5)]

    offsets = [(0, 0, 0)]
    for i in range(1, 5):
        angle = (i - 1) * (2 * math.pi / 4) + random.uniform(-0.6, 0.6)
        seg_scale = segment_scales[i]
        overlap = 0.45  # tatare placering -> segmenten overlappar palitligt
        dist = base_radius * (1.0 + seg_scale) * (1.0 - overlap)
        z_off = random.uniform(-base_radius * 0.4, base_radius * 0.4)
        offsets.append((
            dist * math.cos(angle),
            dist * math.sin(angle),
            z_off
        ))

    seg_info = []
    for i, (gene, (ox, oy, oz), scale, zs) in enumerate(
            zip(genes, offsets, segment_scales, z_stretches)):
        seg_r = base_radius * scale
        cx = center + ox
        cy = center + oy
        cz = center + oz

        draw_gielis_in_grid(grid, gene, cx, cy, cz, seg_r, zs)

        seg_info.append(f"    Seg {i+1}: m={gene['m1']}/{gene['m2']} "
                        f"n1={gene['n1']:.2f} zs={zs:.1f} "
                        f"r={seg_r:.0f} ({ox:.0f},{oy:.0f},{oz:.0f})")

    for line in seg_info:
        print(line)

    fractal_levels = random.randint(1, 2)
    fractal_children = random.randint(2, 4)
    print(f"    Utvaxter: {fractal_levels}x{fractal_children}")

    for level in range(fractal_levels):
        growth_scale = random.uniform(0.15, 0.30) * (0.6 ** level)
        for i in range(fractal_children):
            theta = (i / fractal_children) * 2 * math.pi + random.uniform(-0.5, 0.5)
            phi = random.uniform(0.4, 2.7)
            dist = base_radius * random.uniform(0.7, 1.0)  # narmare kroppen

            gx = center + dist * math.sin(phi) * math.cos(theta)
            gy = center + dist * math.sin(phi) * math.sin(theta)
            gz = center + dist * math.cos(phi)
            gr = base_radius * growth_scale

            gene = random_gielis_gene(species)
            zs = random.uniform(0.6, 1.8)
            draw_gielis_in_grid(grid, gene, gx, gy, gz, max(3, gr), zs)

    # --- FUSION (inspirerad av generate_fused_organism.py) ---
    # Smalt ihop segmenten morfologiskt sa de blir EN sammanhangande kropp.
    grid = ndimage.gaussian_filter(grid, sigma=1.2)
    grid = (grid > 0.35).astype(np.float32)
    grid = binary_dilation(grid, iterations=2).astype(np.float32)   # brygga glapp
    grid = binary_closing(grid, iterations=3).astype(np.float32)    # fyll springor
    grid = binary_erosion(grid, iterations=1).astype(np.float32)    # ater till ratt volym
    grid = binary_fill_holes(grid).astype(np.float32)               # inga inre hal

    # Behall ENBART storsta sammanhangande komponenten -> garanterat en kropp.
    labeled, num = label(grid)
    if num > 1:
        sizes = ndimage.sum(grid, labeled, range(1, num + 1))
        largest = int(np.argmax(sizes)) + 1
        grid = (labeled == largest).astype(np.float32)
        print(f"    Fusion: {num} delar -> behaller storsta (kastar {num-1} losa)")
    else:
        print(f"    Fusion: redan EN sammanhangande kropp")

    filled = int(np.sum(grid))
    print(f"    Voxels: {filled} ({filled/res**3*100:.1f}%)")

    return grid


def grid_to_mesh(grid, res):
    """Marching cubes fran voxelgrid, reparera till watertight."""
    spacing = (1.0/res,) * 3
    verts, faces, _, _ = measure.marching_cubes(grid, level=0.5, spacing=spacing)
    verts -= 0.5

    mesh = trimesh.Trimesh(vertices=verts, faces=faces)
    mesh.merge_vertices()
    mesh.update_faces(mesh.nondegenerate_faces())
    mesh.fix_normals()

    if not mesh.is_watertight:
        mesh.fill_holes()

    if not mesh.is_watertight:
        try:
            import manifold3d
            m = manifold3d.Manifold.from_trimesh(mesh)
            mesh = m.to_trimesh()
        except:
            pass

    return mesh


def add_boolean_bumps(body_mesh, count=8):
    """Ytstruktur via boolean UNION av sma sfarer."""
    if not body_mesh.is_watertight:
        return body_mesh

    result = body_mesh
    body_size = body_mesh.extents.max()
    added = 0

    # Sampla punkter PA ytan -> varje bump centreras pa kroppen och
    # overlappar den garanterat (halva sfaren inne), sa unionen kopplas ihop.
    surface_pts, _ = trimesh.sample.sample_surface(body_mesh, count)

    for pos in surface_pts:
        bump_r = body_size * random.uniform(0.04, 0.10)

        bump = trimesh.creation.icosphere(subdivisions=1, radius=bump_r)
        bump.apply_translation(pos)

        try:
            candidate = trimesh.boolean.union([result, bump], engine='manifold')
            if candidate.is_watertight:
                result = candidate
                added += 1
        except:
            pass

    if added > 0:
        print(f"    Bumps: {added}/{count}")
    return result


def create_tunnel(body_mesh):
    """Sned tunnel med offset genom kroppen."""
    if not body_mesh.is_watertight:
        body_mesh.fill_holes()
        if not body_mesh.is_watertight:
            print(f"    Tunnel skip: ej watertight")
            return body_mesh

    bounds = body_mesh.bounds
    bbox_size = bounds[1] - bounds[0]
    bbox_center = (bounds[0] + bounds[1]) / 2
    min_dim = min(bbox_size)

    tunnel_radius = min_dim * random.uniform(0.08, 0.15)
    tunnel_radius = max(tunnel_radius, min_dim * 0.05)
    tunnel_radius = min(tunnel_radius, min_dim * 0.18)
    tunnel_length = max(bbox_size) * 1.8

    tilt_a = random.uniform(-0.4, 0.4)
    tilt_b = random.uniform(-0.4, 0.4)
    direction = np.array([
        math.cos(tilt_a) * math.cos(tilt_b),
        math.sin(tilt_a),
        math.sin(tilt_b)
    ])
    direction /= np.linalg.norm(direction)

    offset = np.array([
        random.uniform(-0.12, 0.12) * bbox_size[0],
        random.uniform(-0.12, 0.12) * bbox_size[1],
        random.uniform(-0.12, 0.12) * bbox_size[2],
    ])
    tunnel_center = bbox_center + offset

    print(f"    Tunnel: r={tunnel_radius:.3f} tilt=({tilt_a:.2f},{tilt_b:.2f})")

    cylinder = trimesh.creation.cylinder(
        radius=tunnel_radius, height=tunnel_length, sections=32
    )

    z_axis = np.array([0, 0, 1.0])
    if np.allclose(direction, z_axis) or np.allclose(direction, -z_axis):
        rot_angle = 0 if direction[2] > 0 else math.pi
        rot_axis = np.array([1, 0, 0])
    else:
        rot_axis = np.cross(z_axis, direction)
        rot_axis /= np.linalg.norm(rot_axis)
        rot_angle = math.acos(np.clip(np.dot(z_axis, direction), -1, 1))

    rot = trimesh.transformations.rotation_matrix(rot_angle, rot_axis)
    cylinder.apply_transform(rot)
    cylinder.apply_translation(tunnel_center)

    try:
        result = trimesh.boolean.difference([body_mesh, cylinder], engine='manifold')
        return result
    except Exception as e:
        print(f"    Tunnel misslyckades: {e}")
        return body_mesh


def keep_largest_body(mesh):
    """Skyddsnat: behall storsta sammanhangande kroppen efter boolean-ops.

    Veld forst ihop sammanfallande horn sa att splitten ser samma topologi
    som STL-exporten -> inga falska 'bryggor' overlever round-trip.
    """
    mesh.merge_vertices()
    parts = mesh.split(only_watertight=False)
    if len(parts) <= 1:
        return mesh
    largest = max(parts, key=lambda p: abs(p.volume))
    largest.merge_vertices()
    largest.fix_normals()
    print(f"    Rensar losa delar: {len(parts)} -> 1 (behaller storsta)")
    return largest


def scale_to_mm(mesh, target_max_mm=240):
    """Skala till 80-240mm."""
    current_max = mesh.extents.max()
    if current_max < 1e-6:
        return mesh, 0
    target = random.uniform(80, target_max_mm)
    mesh.apply_scale(target / current_max)
    return mesh, target


def generate_organism(res=56):
    """Genererar en FUSHOLIPENT-organism."""
    name = generate_name()
    species = random.choice(['taggig', 'mjuk', 'hybrid'])
    print(f"\n  [FUSHOLIPENT] {name} ({species})")

    genes = [random_gielis_gene(species) for _ in range(5)]

    t0 = time.time()
    grid = build_organism_grid(genes, species, res)

    body = grid_to_mesh(grid, res)
    print(f"    Mesh: {len(body.vertices)}v wt={body.is_watertight} ({time.time()-t0:.1f}s)")

    bump_count = random.randint(4, 10)
    body = add_boolean_bumps(body, count=bump_count)

    print(f"    Borrar tunnel...")
    result = create_tunnel(body)

    # Skyddsnat: efter alla boolean-ops, garantera EN kropp
    result = keep_largest_body(result)

    result, size_mm = scale_to_mm(result, 240)

    euler = len(result.vertices) - len(result.edges_unique) + len(result.faces)
    genus = (2 - euler) // 2

    print(f"    KLAR: {len(result.vertices)}v genus={genus} "
          f"wt={result.is_watertight} {size_mm:.0f}mm ({time.time()-t0:.1f}s)")

    return name, result, {
        'species': species,
        'genes': [g['m1'] for g in genes],
        'genus': genus,
        'watertight': result.is_watertight,
        'vertices': len(result.vertices),
        'size_mm': size_mm,
    }


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    res = int(sys.argv[2]) if len(sys.argv) > 2 else 56

    timestamp = time.strftime("%Y%m%d_%H%M%S")
    output_dir = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "output", f"gen_{timestamp}"
    )
    os.makedirs(output_dir, exist_ok=True)

    print("=" * 60)
    print(f"[FUSHOLIPENT] {count} organismer, res={res}")
    print(f"Output: {output_dir}")
    print("=" * 60)

    generated = []

    for i in range(count):
        print(f"\n{'='*60}")
        print(f"  ORGANISM {i+1}/{count}")
        print(f"{'='*60}")

        try:
            name, mesh, info = generate_organism(res)
            path = os.path.join(output_dir, f"FUSHOLI_{i+1:02d}_{name}.stl")
            mesh.export(path)
            info['name'] = name
            generated.append(info)
            print(f"    SPARAD: {os.path.basename(path)}")
        except Exception as e:
            print(f"    FEL: {e}")
            import traceback
            traceback.print_exc()

    print(f"\n{'='*60}")
    print("SAMMANFATTNING")
    print("="*60)
    mc = sum(1 for g in generated if g['watertight'])
    for g in generated:
        s = "OK" if g['watertight'] else "FEL"
        m = ','.join(str(x) for x in g['genes'])
        print(f"  {g['name']}: {g['species']} {g['genus']}g "
              f"{g['vertices']}v {g['size_mm']:.0f}mm m=[{m}] {s}")
    print(f"Manifold: {mc}/{len(generated)}")
    print(f"Output: {output_dir}")

    return output_dir


if __name__ == '__main__':
    main()
