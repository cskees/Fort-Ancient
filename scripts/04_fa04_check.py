#!/usr/bin/env python3
"""
04_fa04_check.py
================
Quantified check for an annular terrain signature at the published location
of the Moorehead Circle, Fort Ancient (39.40756 N, -84.08800; outer circle
~60 m diameter).

Method: sample the 10 m SLRM (21x21-cell mean-filter residual) inside a
30 m-radius disk at the published coordinates and in a surrounding 40-70 m
annulus, and report residual-amplitude statistics.

Interpretation limits (important):
- These statistics describe SLRM RESIDUAL AMPLITUDE, not annular-feature
  detection. No shape, ring, or pattern test is performed.
- The surrounding annulus is different terrain, not a calibrated detection
  control; it is reported for context only.
- The statistics do not test archaeological presence or absence and do not
  establish a detection threshold for this dataset.

Usage:
    python3 scripts/04_fa04_check.py

Writes:
    outputs/fa04_check.json
"""

import json
import os

import numpy as np
import rasterio
from pyproj import Transformer

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLRM = os.path.join(HERE, "outputs", "derivatives", "slrm_10m.tif")
OUT = os.path.join(HERE, "outputs", "fa04_check.json")

# Published Moorehead Circle location (Wikipedia, from the site record)
LON, LAT = -84.08800, 39.40756
DISK_R = 30.0       # half of the ~60 m outer circle diameter
ANNULUS = (40.0, 70.0)


def stats(v):
    v = v[np.isfinite(v)]
    return {
        "n_cells": int(v.size),
        "mean_m": round(float(np.mean(v)), 4),
        "std_m": round(float(np.std(v)), 4),
        "min_m": round(float(np.min(v)), 4),
        "max_m": round(float(np.max(v)), 4),
        "abs_p95_m": round(float(np.percentile(np.abs(v), 95)), 4),
    }


def main():
    t = Transformer.from_crs("EPSG:4326", "EPSG:26917", always_xy=True)
    cx, cy = t.transform(LON, LAT)

    with rasterio.open(SLRM) as src:
        arr = src.read(1)
        tr = src.transform
    rows, cols = np.mgrid[0:arr.shape[0], 0:arr.shape[1]]
    xs = tr.c + (cols + 0.5) * tr.a
    ys = tr.f + (rows + 0.5) * tr.e
    d = np.hypot(xs - cx, ys - cy)

    disk = arr[d <= DISK_R]
    annulus = arr[(d >= ANNULUS[0]) & (d <= ANNULUS[1])]

    result = {
        "feature": "FA-04 annular-signature check at the published "
                   "Moorehead Circle location",
        "published_location_wgs84": [LON, LAT],
        "slrm": "10 m half-width, 21x21-cell square mean-filter residual",
        "sample_regions": {
            "disk_r_le_30m": stats(disk),
            "annulus_40_70m": stats(annulus),
        },
        "interpretation_limits": [
            "Statistics describe SLRM residual amplitude, not annular-feature "
            "detection; no shape or ring test is performed.",
            "The surrounding annulus is different terrain, not a calibrated "
            "detection control; reported for context only.",
            "These statistics do not test archaeological presence or absence "
            "and do not establish a detection threshold.",
        ],
    }
    with open(OUT, "w") as f:
        json.dump(result, f, indent=2)
    print(json.dumps(result, indent=2))
    print(f"\nWrote {OUT}")


if __name__ == "__main__":
    main()
