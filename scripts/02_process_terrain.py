#!/usr/bin/env python3
"""
02_process_terrain.py
=====================
Merge the USGS 3DEP 1 m DEM tiles covering Fort Ancient, clip to the analysis
area, and compute terrain derivatives used in archaeological landscape
visualization:

  1. Analytical hillshade (single illumination, azimuth 315 deg, altitude 45 deg)
  2. Multi-directional hillshade (mean of 4 illumination azimuths)
  3. Slope in degrees (central-difference gradient magnitude)
  4. Simple local relief model (SLRM): DEM minus a mean-filtered DEM.

     The SLRM is a simplified variant of the local relief model family
     introduced for archaeological prospection by Hesse (2010). Here the
     filter is a 21x21-PIXEL SQUARE (boxcar) mean filter with a 10 m
     half-width on 1 m data: SLRM = DEM - mean_filter(DEM). This isolates
     local micro-topography from the regional slope.

Processing-window logic: derivatives are computed on the analysis area
EXPANDED by a 100 m buffer (clamped to the available tile coverage), and the
buffer is then trimmed from the outputs, so filter edge effects do not enter
the delivered rasters. Where the analysis area touches the tile boundary, no
buffer exists on that side; this is recorded in the processing report.

All smoothing/analysis windows are expressed in METERS and converted to pixels
from the actual DEM resolution. NoData cells are excluded from every filter
and computation. No reprojection or resampling is applied to the source
rasters (adjacent tiles, identical CRS); the merged window is only cropped.

Usage:
    python3 scripts/02_process_terrain.py

Inputs:
    data/raw/USGS_1M_17_x23y437_*.tif, data/raw/USGS_1M_17_x24y437_*.tif
Outputs:
    outputs/derivatives/*.tif  (geo-referenced GeoTIFFs, EPSG:26917)
    outputs/processing_report.json
"""

import importlib.metadata as im
import json
import os
import platform
import sys

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.coords import BoundingBox
from rasterio.merge import merge
from rasterio.warp import transform_bounds
from scipy.ndimage import uniform_filter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(HERE, "data", "raw")
OUT_DIR = os.path.join(HERE, "outputs", "derivatives")

# Analysis area (output extent): Fort Ancient Earthworks (33 WA 2) and
# surrounding terrain. WGS84 (west, south, east, north).
AOI_WGS84 = (-84.150, 39.385, -84.040, 39.435)
BUFFER_M = 100.0  # processing buffer trimmed from final outputs

# SLRM parameters
SLRM_RADIUS_M = 10.0  # half-width of the square mean filter


def env_versions():
    v = {"python": platform.python_version()}
    for pkg in ("rasterio", "numpy", "scipy", "pyproj", "matplotlib"):
        try:
            v[pkg] = im.version(pkg)
        except im.PackageNotFoundError:
            v[pkg] = None
    return v


def load_and_merge():
    tiles = sorted(
        f for f in os.listdir(RAW_DIR)
        if f.endswith(".tif") and "_17_x" in f  # UTM zone 17N tiles only
    )
    if len(tiles) < 2:
        raise SystemExit(f"Expected zone-17 tiles, found {tiles}")
    srcs = [rasterio.open(os.path.join(RAW_DIR, t)) for t in tiles]
    arr, transform = merge(srcs)
    crs = srcs[0].crs
    nodata = srcs[0].nodata
    bounds = BoundingBox(
        min(s.bounds.left for s in srcs),
        min(s.bounds.bottom for s in srcs),
        max(s.bounds.right for s in srcs),
        max(s.bounds.top for s in srcs),
    )
    for s in srcs:
        s.close()
    dem = arr[0].astype("float32")
    if nodata is not None:
        dem[dem == nodata] = np.nan
    return dem, transform, crs, bounds, tiles


def window_for_bounds(dem, transform, x0, y0, x1, y1):
    """Return (array_slice, shifted_transform) for a bounds box, clamped."""
    inv = ~transform
    c0, r0 = inv * (x0, y1)  # NW corner
    c1, r1 = inv * (x1, y0)  # SE corner
    c0, c1 = int(np.floor(c0)), int(np.ceil(c1))
    r0, r1 = int(np.floor(r0)), int(np.ceil(r1))
    c0, r0 = max(c0, 0), max(r0, 0)
    c1, r1 = min(c1, dem.shape[1]), min(r1, dem.shape[0])
    return dem[r0:r1, c0:c1], transform * rasterio.Affine.translation(c0, r0), (c0, r0, c1, r1)


def aoi_bounds_crs(crs, tile_bounds):
    """Densified geographic-bounds -> projected rectangle, then clamped."""
    w, s, e, n = AOI_WGS84
    x0, y0, x1, y1 = transform_bounds(
        "EPSG:4326", crs, w, s, e, n, densify_pts=100)
    # Output extent = requested AOI clamped to available tile coverage
    out = (
        max(x0, tile_bounds.left),
        max(y0, tile_bounds.bottom),
        min(x1, tile_bounds.right),
        min(y1, tile_bounds.top),
    )
    return out


def hillshade(dem, pixel_m, azimuth=315.0, altitude=45.0):
    """Analytical hillshade, NaN-safe. Gradients in m/m.

    slope  = steepest-descent angle from the horizontal
    aspect = azimuth (deg from north, clockwise) of the DOWNHILL direction
    hs = sin(alt) * cos(slope) + cos(alt) * sin(slope) * cos(az - aspect)
    Flat ground returns sin(altitude) for every azimuth.
    """
    az, alt = np.deg2rad(azimuth), np.deg2rad(altitude)
    valid = np.isfinite(dem)
    d = np.where(valid, dem, 0.0)
    dzdx = np.gradient(d, pixel_m, axis=1)        # east
    dzdy_row = np.gradient(d, pixel_m, axis=0)     # along rows (toward south)
    dzdy_north = -dzdy_row
    slope = np.arctan(np.hypot(dzdx, dzdy_north))
    # downhill vector = (-dzdx, -dzdy_north) = (-dzdx, dzdy_row)
    aspect = np.arctan2(-dzdx, dzdy_row)
    hs = (
        np.sin(alt) * np.cos(slope)
        + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
    )
    hs = np.clip(hs, 0.0, 1.0)
    hs[~valid] = np.nan
    return hs


def slope_degrees(dem, pixel_m):
    valid = np.isfinite(dem)
    d = np.where(valid, dem, 0.0)
    dzdx = np.gradient(d, pixel_m, axis=1)
    dzdy_row = np.gradient(d, pixel_m, axis=0)
    sl = np.degrees(np.arctan(np.hypot(dzdx, -dzdy_row)))
    sl[~valid] = np.nan
    return sl


def slrm(dem, radius_m, pixel_m):
    """Simple Local Relief Model: dem - mean_filter(dem), NaN-aware.

    The filter is a square (boxcar) mean with half-width radius_m converted
    to pixels; on 1 m data a 10 m half-width gives a 21x21 pixel window.
    """
    half_px = int(round(radius_m / pixel_m))
    win = 2 * half_px + 1
    valid = np.isfinite(dem)
    d = np.where(valid, dem, 0.0)
    v = valid.astype("float32")
    num = uniform_filter(d, size=win, mode="nearest")
    den = uniform_filter(v, size=win, mode="nearest")
    mean = np.where(den > 0, num / np.maximum(den, 1e-9), np.nan)
    out = dem - mean
    out[~valid] = np.nan
    return out, win


def run_self_tests():
    """Analytical checks for the hillshade implementation."""
    px = 1.0
    n = 50
    flat = np.zeros((n, n), dtype="float32")
    results = {}
    # flat ground -> sin(altitude) for every azimuth
    for az in (315.0, 90.0, 180.0):
        hs = hillshade(flat, px, azimuth=az, altitude=45.0)
        assert np.allclose(hs, np.sin(np.deg2rad(45.0)), atol=1e-6), az
    results["flat_dem_returns_sin_altitude"] = True
    # plane rising to the east: downhill faces WEST (azimuth 270)
    xx = np.arange(n, dtype="float32")
    plane = np.tile(xx, (n, 1))  # +1 m per +1 m east; slope 45 deg
    hs_west_light = hillshade(plane, px, azimuth=270.0, altitude=45.0)
    hs_east_light = hillshade(plane, px, azimuth=90.0, altitude=45.0)
    # west-facing slope fully lit from the west, unlit from the east
    exp_lit = np.sin(np.deg2rad(45 + 45))   # alt + slope
    exp_unlit = np.sin(np.deg2rad(45 - 45))  # |alt - slope| = 0
    assert np.allclose(hs_west_light, exp_lit, atol=1e-6)
    assert np.allclose(hs_east_light, exp_unlit, atol=1e-6)
    results["east_rising_plane_illumination"] = True
    # plane rising to the north: rows increase southward, so elevation must
    # DECREASE with row index. Downhill faces SOUTH (azimuth 180).
    yy = np.arange(n, dtype="float32")
    plane_n = np.tile((n - yy).reshape(-1, 1), (1, n))  # +1 m per +1 m north; 45 deg
    hs_south_light = hillshade(plane_n, px, azimuth=180.0, altitude=45.0)
    hs_north_light = hillshade(plane_n, px, azimuth=0.0, altitude=45.0)
    assert np.allclose(hs_south_light, exp_lit, atol=1e-6)
    assert np.allclose(hs_north_light, exp_unlit, atol=1e-6)
    results["north_rising_plane_illumination"] = True
    return results


def save(path, arr, transform, crs):
    h, w = arr.shape
    profile = {
        "driver": "GTiff", "height": h, "width": w, "count": 1,
        "dtype": "float32", "crs": crs, "transform": transform,
        "compress": "deflate", "nodata": "nan",
    }
    with rasterio.open(path, "w", **profile) as dst:
        dst.write(arr.astype("float32"), 1)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    tests = run_self_tests()
    print("Self-tests:", tests)

    dem_full, t_full, crs, tile_bounds, tiles = load_and_merge()
    pixel_m = abs(t_full.a)

    # Output extent (requested AOI clamped to tile coverage)
    ox0, oy0, ox1, oy1 = aoi_bounds_crs(crs, tile_bounds)
    # Processing extent: expanded by buffer, clamped to tile coverage
    px0 = max(ox0 - BUFFER_M, tile_bounds.left)
    py0 = max(oy0 - BUFFER_M, tile_bounds.bottom)
    px1 = min(ox1 + BUFFER_M, tile_bounds.right)
    py1 = min(oy1 + BUFFER_M, tile_bounds.top)

    dem_p, t_proc, proc_slice = window_for_bounds(dem_full, t_full, px0, py0, px1, py1)
    # Indices of the output extent within the processing window
    inv = ~t_proc
    oc0, or0 = inv * (ox0, oy1)
    oc1, or1 = inv * (ox1, oy0)
    oc0, or0 = int(round(oc0)), int(round(or0))
    oc1, or1 = int(round(oc1)), int(round(or1))

    # Compute derivatives on the buffered window
    hs_p = hillshade(dem_p, pixel_m, azimuth=315.0, altitude=45.0)
    mhs_p = np.nanmean(
        [hillshade(dem_p, pixel_m, az, 45.0) for az in (315.0, 270.0, 225.0, 180.0)],
        axis=0,
    )
    slp_p = slope_degrees(dem_p, pixel_m)
    lrm_p, slrm_win = slrm(dem_p, SLRM_RADIUS_M, pixel_m)

    # Trim buffer: keep only the output extent
    dem = dem_p[or0:or1, oc0:oc1]
    hs = hs_p[or0:or1, oc0:oc1]
    mhs = mhs_p[or0:or1, oc0:oc1]
    slp = slp_p[or0:or1, oc0:oc1]
    lrm = lrm_p[or0:or1, oc0:oc1]
    t_out = t_proc * rasterio.Affine.translation(oc0, or0)

    print(f"Merged tiles: {tiles}")
    print(f"Output DEM: {dem.shape[1]} x {dem.shape[0]} px @ {pixel_m:.4f} m, CRS {crs}")
    print(f"Output bounds: x {ox0:.0f}-{ox1:.0f}, y {oy0:.0f}-{oy1:.0f}")
    print(f"Elevation range: {np.nanmin(dem):.1f} - {np.nanmax(dem):.1f} m")
    print(f"NoData fraction: {np.isnan(dem).mean():.4f}")

    save(os.path.join(OUT_DIR, "dem_aoi.tif"), dem, t_out, crs)
    save(os.path.join(OUT_DIR, "hillshade_315.tif"), hs, t_out, crs)
    save(os.path.join(OUT_DIR, "multidirectional_hillshade.tif"), mhs, t_out, crs)
    save(os.path.join(OUT_DIR, "slope_degrees.tif"), slp, t_out, crs)
    save(os.path.join(OUT_DIR, "slrm_10m.tif"), lrm, t_out, crs)

    # Where was the buffer actually available? (sides touching tile bounds)
    buffer_sides = {
        "west": px0 > tile_bounds.left + 1,
        "east": px1 < tile_bounds.right - 1,
        "south": py0 > tile_bounds.bottom + 1,
        "north": py1 < tile_bounds.top - 1,
    }

    report = {
        "tiles": tiles,
        "crs": str(crs),
        "pixel_size_m": round(pixel_m, 4),
        "aoi_wgs84_requested": AOI_WGS84,
        "output_bounds_crs": [round(v, 1) for v in (ox0, oy0, ox1, oy1)],
        "output_shape_rows_cols": list(dem.shape),
        "buffer_m": BUFFER_M,
        "buffer_available_sides": buffer_sides,
        "slrm_filter": {
            "half_width_m": SLRM_RADIUS_M,
            "window_pixels": slrm_win,
            "shape": "square (boxcar) mean filter",
        },
        "hillshade": {"azimuth": 315.0, "altitude": 45.0},
        "multidirectional_azimuths": [315.0, 270.0, 225.0, 180.0],
        "slope_method": "central-difference gradient magnitude",
        "elevation_min_m": round(float(np.nanmin(dem)), 2),
        "elevation_max_m": round(float(np.nanmax(dem)), 2),
        "elevation_mean_m": round(float(np.nanmean(dem)), 2),
        "nodata_fraction": round(float(np.isnan(dem).mean()), 5),
        "self_tests": tests,
        "environment": env_versions(),
    }
    with open(os.path.join(HERE, "outputs", "processing_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print("Wrote outputs/processing_report.json and 5 derivative rasters.")


if __name__ == "__main__":
    main()
