#!/usr/bin/env python3
"""
01_download_data.py
==================
Download the USGS 3DEP 1-meter bare-earth DEM tiles that cover the Fort Ancient
Earthworks (33 WA 2), Warren County, Ohio, from the USGS The National Map
staged-products S3 bucket.

Provenance (verified 2026-10-29):
- Product: USGS 3DEP 1 Meter DEM (LiDAR-derived, hydro-flattened bare earth)
- Source project: OH_Statewide_Phase3_2021_B21 (USGS/Ohio statewide phase 3)
- Vendor work unit covering the site: OH_StatewideP3_6_B21, Project ID 222528,
  WU300169, acquired by Woolpert Inc., LiDAR flown 2021-12-26 to 2022-04-20
  (no snow on ground), Class 2 (ground) points + hydro breaklines -> TIN ->
  1.25 US-ft hydro-flattened bare-earth DEM; required vertical accuracy
  19.6 cm NVA; NAVD88 (GEOID18) vertical datum. The vendor delivered a
  1.25-US-foot product in EPSG:6551; the USGS staged product analyzed here is
  the 1 m, UTM (meters) regridded version served by The National Map.
- Licensing: "All 3DEP products are available free of charge and without use
  restrictions." (USGS 3D Elevation Program page, retrieved 2026-10-29)

Usage:
    python3 scripts/01_download_data.py

Writes:
    data/raw/*.tif  (two ~300 MB GeoTIFF tiles)
    data/checksums_sha256.txt  (checksums for every tile present in data/raw)
"""

import hashlib
import json
import os
import time
import urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(HERE, "data", "raw")
CHECKSUM_FILE = os.path.join(HERE, "data", "checksums_sha256.txt")

# Bounding box (W, S, E, N) around the Fort Ancient Earthworks and surrounding
# valley. The site lies just WEST of the UTM 16/17 zone boundary (84 deg W);
# the zone-17 tiles that cover it are used so the analysis runs in one CRS.
BBOX = "-84.16,39.38,-84.02,39.45"
TNM_API = (
    "https://tnmaccess.nationalmap.gov/api/v1/products"
    f"?bbox={BBOX}&maxResultsPerDataset=50&outputFormat=JSON"
)

# Exact basenames of the tiles this project needs (UTM zone 17N tiles covering
# the site). Catalog titles contain spaces ("17 x23y437"); URLs use underscores,
# so we match on the download URL basename.
NEEDED_BASENAMES = [
    "USGS_1M_17_x23y437_OH_Statewide_Phase3_2021_B21.tif",
    "USGS_1M_17_x24y437_OH_Statewide_Phase3_2021_B21.tif",
]

# Pinned integrity manifest: SHA-256 of the tiles as retrieved and verified
# on 2026-10-29. Existing local files are validated against these values and
# the script aborts on mismatch (rather than silently accepting any file).
PINNED_SHA256 = {
    "USGS_1M_17_x23y437_OH_Statewide_Phase3_2021_B21.tif":
        "252610025c4130ceef765180aa1b360c58398c3cac018b62f1b90a4302fcc388",
    "USGS_1M_17_x24y437_OH_Statewide_Phase3_2021_B21.tif":
        "8dc18ee7c7251e11609eb26fa2f5adf5e2eba1bf127ebce1482ccad41a1e5706",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    os.makedirs(RAW_DIR, exist_ok=True)

    print("Querying USGS The National Map product API ...")
    with urllib.request.urlopen(TNM_API, timeout=60) as r:
        catalog = json.load(r)

    products = []
    for p in catalog["items"]:
        if not p.get("title", "").startswith("USGS 1 Meter"):
            continue
        if os.path.basename(p.get("downloadURL", "")) in NEEDED_BASENAMES:
            products.append(p)
    if len(products) != len(NEEDED_BASENAMES):
        found = [os.path.basename(p.get("downloadURL", "?")) for p in products]
        raise SystemExit(
            f"Expected {len(NEEDED_BASENAMES)} tiles, matched {found} - "
            "check the API response."
        )

    for p in products:
        url = p["downloadURL"]
        fname = os.path.basename(url)
        dest = os.path.join(RAW_DIR, fname)
        if not (os.path.exists(dest) and os.path.getsize(dest) > 0):
            print(f"Downloading {fname} ...")
            t0 = time.time()
            urllib.request.urlretrieve(url, dest)
            print(f"  done in {time.time() - t0:.0f}s")
        else:
            print(f"{fname} already present, skipping download.")
        print(f"  sha256 = {sha256(dest)}")

    # Validate every tile against the pinned integrity manifest
    entries = []
    for fname in NEEDED_BASENAMES:
        dest = os.path.join(RAW_DIR, fname)
        digest = sha256(dest)
        if digest != PINNED_SHA256[fname]:
            raise SystemExit(
                f"SHA-256 mismatch for {fname}:\n  expected {PINNED_SHA256[fname]}\n"
                f"  got      {digest}\nDelete the file to re-download."
            )
        entries.append((digest, fname))
        print(f"  validated: {fname}")

    # Manifest covers exactly the tiles this workflow uses
    with open(CHECKSUM_FILE, "w") as f:
        for digest, fname in entries:
            f.write(f"{digest}  {fname}\n")
    print(f"Wrote {CHECKSUM_FILE}")


if __name__ == "__main__":
    main()
