# Terrain Visualization of the Fort Ancient Earthworks (33 WA 2) from Open LiDAR Data

## A reproducible digital archaeology portfolio project

**Author:** Christopher Skees | **Date:** 2026-10-29
**Data:** USGS 3DEP 1 m bare-earth LiDAR DEM — Ohio Statewide Phase 3 (flown 2021–2022)
**Code license:** MIT (see LICENSE) | **Data:** U.S. public domain

---

## Executive summary

This project builds a fully reproducible terrain-visualization workflow for
archaeological landscape analysis and applies it to the Fort Ancient Earthworks
(33 WA 2), a Middle Woodland (Hopewell) hilltop enclosure in Warren County, Ohio.
Using only free, open, well-documented data — the USGS 3DEP 1 m bare-earth
digital elevation model — the workflow produces hillshade, multi-directional
hillshade, slope, and simple local relief model (SLRM) rasters, annotated
publication figures, and a topographic profile across an embankment and its
interior ditch.

The terrain derivatives clearly display the documented enclosure walls, gateway
gaps, and interior ditch of the earthworks, matching the published
archaeological record. A quantified check for an annular terrain signature
at the published location of the Moorehead Circle woodhenge found no distinct
circular feature: the 95th percentile of absolute SLRM residuals was 0.04 m
inside a 30 m-radius disk at the published coordinates, versus 0.93 m in a
surrounding 40–70 m annulus (script `04_fa04_check.py`, results in
`outputs/fa04_check.json`). These statistics describe residual amplitude,
not feature detection, and do not test archaeological presence or absence —
an instructive result for a feature that is defined in the scholarly record
by magnetometry and excavation, not topography. All observations,
alternative explanations, and confidence levels are captured in an
observation register. The project demonstrates the
complete pipeline a digital archaeology portfolio needs: site and dataset
selection, licensing and provenance verification, scholarly context, code,
figures, and honest limits of interpretation.

---

## 1. Study area and archaeological context

Fort Ancient (Smithsonian trinomial 33 WA 2) is a Native American earthworks
complex in Washington Township, Warren County, Ohio, on a bluff above the
east side of the Little Miami River ([Wikipedia](https://en.wikipedia.org/wiki/Fort_Ancient,_Ohio)).
The enclosure consists of nearly 3.5 miles (~5.6 km) of earthen walls, generally
1.2–7 m (4–23 ft) high, enclosing roughly 100 acres on a promontory ~80 m above
the river ([Ohio History Connection](https://www.ohiohistory.org/summer-2010-archaeological-field-schools-at-ohs/);
[National Historic Landmark file](https://npgallery.nps.gov/GetAsset/6f52b69a-9edc-419f-9b11-1a94d8a0c8b9/)).
The walls contain on the order of 67–70 openings ("gateways") and are
accompanied in places by a ditch on the inside of the wall line
([Ancient Ohio Trail](https://www.ancientohiotrail.org/support/pdfs/Fort_Ancient.pdf)).

Key facts from the scholarly and heritage record used in this report:

- **Cultural attribution and chronology.** The earthworks were built by people
  of the Hopewell tradition (Middle Woodland period). The property is part of
  the UNESCO World Heritage inscription "Hopewell Ceremonial Earthworks"
  (2023), whose eight component enclosures were built 2,000–1,600 years ago by
  dispersed, non-hierarchical groups who gathered periodically to build and use
  the monumental landscapes ([UNESCO World Heritage Centre](https://whc.unesco.org/en/list/1689/)).
  The site is the namesake of the later **Fort Ancient culture**, whose
  villagers lived at the site long after construction — the earthworks
  themselves are Hopewellian ([Wikipedia](https://en.wikipedia.org/wiki/Fort_Ancient,_Ohio)).
  Wikipedia's summary of staged construction ("at least three stages over an
  estimated 400-year period") reflects the long-running research consensus
  that the enclosure grew incrementally rather than as one project.
- **Early research.** Warren K. Moorehead excavated at the site in 1887 and
  published in 1891 (*Fort Ancient: Great Prehistoric Warren County Ohio*);
  the North/South "New Fort"/"Old Fort" terminology dates to 19th-century
  accounts ([Wikipedia](https://en.wikipedia.org/wiki/Fort_Ancient,_Ohio)).
- **Modern research.** The Moorehead Circle, a ~60 m diameter triple
  timber-circle ("woodhenge") in the North Fort, was discovered in 2005 by
  Jarrod Burks through magnetic survey of the enclosure interior and
  excavated from 2006 onward by Robert Riordan (Wright State University)
  ([Ohio History Connection](https://www.ohiohistory.org/moorehead-circle/);
  [Riordan, Miller & Stone 2023](https://doi.org/10.1017/aaq.2023.21)).
  The 2023 *American Antiquity* paper integrates protein residue, lithic
  use-wear, and faunal evidence to show ceremonial craft production (bear and
  canid bone/teeth modification) inside the circle ([Riordan, Miller & Stone
  2023](https://doi.org/10.1017/aaq.2023.21)) — a useful reminder that the
  richest evidence at Fort Ancient is subsurface and micro-scale, exactly the
  scale at which DEM analysis is weakest.
- **Interpretation.** Despite the name, the enclosure is not regarded as a
  defensive fortification; it is understood as a ceremonial landscape
  ([Ohio History Connection](https://www.ohiohistory.org/moorehead-circle/);
  [Ancient Ohio Trail](https://www.ancientohiotrail.org/support/pdfs/Fort_Ancient.pdf)).

**Why this site suits a portfolio project:** it is publicly owned and publicly
documented (so there is no site-protection conflict in visualizing it), its
walls are large enough to be unambiguous in 1 m LiDAR, and its best-known
recent feature (the Moorehead Circle) shows no distinct circular terrain
feature under this workflow's SLRM settings (Section 5) — providing an
instructive case study in the limits of DEM-based interpretation.

---

## 2. Data, licensing, and provenance

### 2.1 Product and licensing

The analysis uses the **USGS 3DEP 1 Meter DEM** (a LiDAR-derived,
hydro-flattened bare-earth raster, not the raw point cloud). The USGS states
that "[a]ll 3DEP products are available free of charge and without use
restrictions" ([USGS 3D Elevation Program](https://www.usgs.gov/3d-elevation-program)),
and The National Map's terms likewise place map data in the public domain
([USGS FAQs](https://www.usgs.gov/science/faqs/maps-and-mapping?page=3)).
This is a gridded product: the project is therefore an analysis of a
**LiDAR-derived bare-earth DEM**, not of raw point-cloud data, and that is
stated throughout.

### 2.2 Provenance chain (recorded 2026-10-29)

| Item | Value |
|------|-------|
| Product | USGS 3DEP 1 m DEM (GeoTIFF), The National Map staged products |
| Source project | OH_Statewide_Phase3_2021_B21 (Ohio statewide phase 3, USGS/Ohio partnership) |
| Acquisition vendor | Woolpert Inc. (contract G16PC00022, task order 140G0221F0254) |
| Work unit covering site | OH_StatewideP3_6_B21, Project ID 222528, WU300169 |
| LiDAR flown | 2021-12-26 through 2022-04-20, no snow on ground ([vendor metadata XML](https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/metadata/OH_Statewide_Phase3_2021_B21/OH_StatewideP3_6_B21/reports/vendor_provided_xml/OH_StatewideP3_6_B21_DEM_Metadata.xml), archived in `docs/metadata/`) |
| DEM production | Class 2 (ground) points + hydro breaklines → TIN → hydro-flattened bare-earth DEM |
| Required vertical accuracy | 19.6 cm NVA (non-vegetated vertical accuracy) |
| Vertical datum | NAVD88 (GEOID18); vendor delivery in US feet, USGS 1 m product in meters |
| Downloaded | 2026-10-29 via The National Map Access API (`https://tnmaccess.nationalmap.gov/api/v1/products`) |

**Tiles used (UTM zone 17N, EPSG:26917), with SHA-256 checksums recorded in
`data/checksums_sha256.txt`:**

| Tile | SHA-256 (first 16 chars) |
|------|--------------------------|
| USGS_1M_17_x23y437_OH_Statewide_Phase3_2021_B21.tif | 252610025c4130ce |
| USGS_1M_17_x24y437_OH_Statewide_Phase3_2021_B21.tif | 8dc18ee7c7251e11 |

The site lies just **west** of the UTM zone 16/17 boundary at 84° W; zone 17
tiles were selected so the analysis runs in a single CRS with no
reprojection. A zone-16 tile covering the same ground was retrieved during
dataset verification but not retained (the download script re-fetches data
on demand).

**Provenance bridge (vendor vs. staged product).** The vendor work-unit
metadata describes Woolpert's deliverable (a 1.25 US-foot DEM in Ohio State
Plane EPSG:6551); the tiles analyzed here are the USGS staged 1 m product,
regridded by USGS to metric UTM tiles. The official product record states
that "all bare earth elevation values are in meters and are referenced to the
North American Vertical Datum of 1988 (NAVD88)", that "USGS standard
one-meter DEMs are produced exclusively from high resolution light detection
and ranging (lidar) source data", and that CONUS tiles use "Universal
Transverse Mercator (UTM) in units of meters ... NAD83"
([USGS data catalog metadata](https://data.usgs.gov/datacatalog/metadata/USGS.77ae0551-c61e-4979-aedd-d797abdcde0e.xml);
see also the [1-Meter DEM Specification, USGS TM 11-B7](https://pubs.usgs.gov/tm/11/b07/tm11-b7.pdf)).
The link between the staged tiles and the vendor work unit (WU300169) rests
on the shared project identifier (OH_Statewide_Phase3_2021_B21) and the work
unit's footprint covering the site; the staged tiles do not embed the
work-unit ID, so the tile-to-work-unit lineage is inferred from project
identity and spatial overlap and is not independently confirmed.

---

## 3. Methods

### 3.1 Workflow

Three Python scripts (in `scripts/`), runnable in order:

1. **`01_download_data.py`** — queries The National Map Access API for the
   bounding box around the site, downloads the two 1 m DEM tiles, and records
   SHA-256 checksums.
2. **`02_process_terrain.py`** — merges the tiles, clips to the analysis area
   (WGS84 −84.150…−84.040 E, 39.385…39.435 N), and computes derivatives.
3. **`03_make_figures.py`** — renders all figures with scale bars, north
   arrows, CRS captions, and annotations.

### 3.2 Derivatives and parameters

| Derivative | Definition | Parameters |
|------------|-----------|------------|
| Hillshade | Analytical hillshade | azimuth 315°, altitude 45° |
| Multi-directional hillshade | Mean of hillshades at 4 azimuths | 315°, 270°, 225°, 180° |
| Slope | Gradient magnitude (central differences) | degrees |
| Simple local relief model (SLRM) | DEM minus a mean-filtered DEM; square (boxcar) mean filter, 21×21 px window (10 m half-width) | 10 m half-width |

The SLRM follows the "simple local relief model" family of techniques: a
mean filter is applied to the DEM and subtracted, isolating micro-topography
from regional slope. This is a deliberately simplified variant of the local
relief model introduced for archaeological prospection by Hesse (2010)
([Archaeological Prospection](https://onlinelibrary.wiley.com/doi/abs/10.1002/arp.374)),
and is among the standard visualization techniques compared in recent
LiDAR-archaeology method reviews ([Corbo et al. 2025](https://iris.uniroma1.it/retrieve/613fb4c1-266a-4002-b075-ae52ed451424/Corbo_LiDAR-data-visualization_2025.pdf)).
The choice of a 10 m filter radius is a compromise: large enough to suppress
the regional bluff slope, small enough to keep the multi-meter earthwork
walls. All window sizes are expressed in meters and converted to pixels from
the actual 1.000 m cell size (recorded in `outputs/processing_report.json`).

### 3.2 Implementation checks

The hillshade implementation is verified by analytical self-tests run at the
start of every processing pass (results recorded in
`outputs/processing_report.json`): a flat DEM must return sin(altitude) for
every illumination azimuth, and an east-rising 45° plane must receive maximum
illumination from the west and zero from the east.

### 3.3 Assumptions

- The bare-earth DEM faithfully represents the ground surface; in forested
  areas, ground classification residuals can leave decimeter-scale artifacts
  (see FA-04 and FA-06 in the register).
- NoData handling: NoData cells are masked from all filters (NaN-aware mean
  filter); the analysis area has 0% NoData.
- Edge effects: derivatives are computed on the analysis area expanded by a
  100 m buffer and the buffer is trimmed from the outputs. On the west side
  the requested analysis area extends beyond the available tile coverage, so
  the output edge coincides with the tile boundary and no buffer exists
  there (recorded in `outputs/processing_report.json` under
  `buffer_available_sides`); the earthworks are far from that edge.
- No reprojection, resampling, or CRS change is applied to the source
  rasters beyond the merge (adjacent tiles, same CRS) and windowing.

---

## 4. Results

All figures are in `outputs/figures/` (also embedded below and in the
website build).

![Figure 1. Analysis area context map](../outputs/figures/fig1_context.png)

- **Figure 1 — Context map.** The analysis area (the UTM rectangle
  containing the requested WGS84 box, ~8.4 × 5.9 km, clamped to tile
  coverage) with the enclosure outlined: the Little Miami valley, I-71,
  Oregonia, and the plowed uplands. The AOI DEM spans 196.7–306.4 m
  NAVD88 (valley floor to upland plateau), consistent with the documented
  ~80 m bluff.

![Figure 2. Annotated overview of the enclosure](../outputs/figures/fig2_overview.png)

- **Figure 2 — Annotated overview.** The three components of the enclosure
  (North Fort/"New Fort", Middle Fort, South Fort/"Old Fort") on the
  multi-directional hillshade, with the published Moorehead Circle location
  marked.

![Figure 3. Terrain derivative comparison](../outputs/figures/fig3_derivatives.png)

- **Figure 3 — Derivative comparison.** Single-illumination hillshade,
  multi-directional hillshade, slope (0–30° display range), and SLRM
  (symmetric ±1.5 m display range) side by side. Slope cleanly separates the
  steep ravine flanks from the enclosed plateau; the SLRM highlights the wall
  lines and interior ditch with minimal dependence on illumination direction.

![Figure 4. North Fort local relief model](../outputs/figures/fig4_north_fort_slrm.png)

![Figure 5. Middle Fort hillshade](../outputs/figures/fig5_middle_fort_hillshade.png)

![Figure 6. South Fort hillshade](../outputs/figures/fig6_south_fort_hillshade.png)

- **Figures 4–6 — Zooms.** North Fort SLRM (with the FA-04 check location
  marked), Middle Fort and South Fort hillshades showing walls, gateways,
  and ditch segments.

![Figure 7. Topographic profile across the South Fort western rim](../outputs/figures/fig7_profile.png)

- **Figure 7 — Profile.** A 410 m west–east topographic profile across the
  South Fort western rim (northing 4,365,550 m), placed where the SLRM
  shows the wall line: a ridge crest at ~270.3 m with an interior
  depression (~264.6 m) immediately east of it, on otherwise flat interior
  ground. The relief is consistent with published descriptions of the
  wall-and-ditch form, but the correspondence with the documented wall line
  was made from the project's own terrain data, not by registration against
  a published site plan, and segment-level attribution (constructed ditch
  vs. borrow pit vs. erosion) cannot be established from the DEM alone.

---

## 5. Observations (summary)

The full register with coordinates, alternative explanations, and confidence
levels is in `docs/observation_register.md`. In brief:

- **Documented features confirmed in terrain data:** the enclosure walls
  (FA-01), interior ditch segments (FA-02), and gateway gaps (FA-03) are
  plainly visible and correspond to the published record.
- **One quantified check (FA-04):** the SLRM was sampled inside a 30 m-radius
  disk at the published Moorehead Circle coordinates (39.40756 N,
  −84.08800) and in a surrounding 40–70 m annulus (`04_fa04_check.py`). The
  95th percentile of absolute SLRM residuals was 0.04 m inside the disk
  (mean ≈ 0.003 m, minimum −0.09 m) versus 0.93 m in the annulus, and no
  distinct circular terrain feature was identified visually under these
  settings. These statistics describe residual amplitude, not feature
  detection; the surrounding annulus is different terrain, not a calibrated
  control; and they do not test archaeological presence or absence. The
  published record defines the Moorehead Circle geophysically and
  stratigraphically — it was discovered through magnetic survey in 2005 and
  excavated from 2006
  ([Ohio History Connection](https://www.ohiohistory.org/moorehead-circle/);
  [Riordan, Miller & Stone 2023](https://doi.org/10.1017/aaq.2023.21)) — and
  this analysis neither claims nor establishes any terrain identification of
  the feature.
- **Controls (FA-05–07):** modern roads, plow striping, and natural
  landforms demonstrate both the sensitivity of the SLRM and the need for
  caution at decimeter amplitudes.

---

## 6. Limitations

1. **Gridded product, not raw LiDAR.** Classification and TIN interpolation
   decisions by the vendor are baked in; a point-cloud workflow (PDAL/laspy)
   could examine ground-class quality directly.
2. **No subsurface information.** DEM analysis sees only surviving
   topography. The Moorehead Circle — arguably the site's most important
   recent archaeology — shows no distinct circular terrain feature under
   this workflow's settings (Section 5), the strongest caution in this
   report.
3. **Modern modification.** Wall repairs, roads, trails, and groundskeeping
   modify the surface; some "gateways" may be modern breaches.
4. **Display sensitivity.** SLRM residual amplitude depends on the filter
   radius and color stretch; the FA-04 statistics were computed at the
   workflow's fixed settings (10 m half-width, ±1.5 m display) and other
   settings could yield different impressions.
5. **No field verification** was performed or attempted; the site is a
   protected UNESCO property requiring permission and tribal consultation for
   any ground-disturbing work.
6. **Chronology and attribution** are taken from published literature, not
   re-derived here; counts of gateways vary across published sources (67–71).

---

## 7. Ethics and site sensitivity

Fort Ancient is a UNESCO World Heritage component, an Ohio History Connection
property, and a place of significance to descendant communities. This project
accordingly (a) analyzes only publicly released data, (b) makes no claims of
discovery, (c) publishes no locations for undocumented features, and (d)
frames all observations as hypotheses requiring formal archaeological
verification. The name "Fort Ancient" is retained as the standard site name
with the explicit note that the enclosure is ceremonial, not defensive.

---

## 8. Reproducibility

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/01_download_data.py     # ~640 MB download + checksums
python3 scripts/02_process_terrain.py   # derivatives (GeoTIFF, ~590 MB)
python3 scripts/03_make_figures.py     # figures/ PNGs
```

Environment used: Python 3.14.8 with rasterio 1.5.2, numpy 2.5.4, scipy
1.18.1, pyproj 3.8.0, matplotlib 3.11.2 (pinned in `requirements.txt`; also
recorded in `outputs/processing_report.json` under `environment`).
Reproducibility was tested by deleting the outputs directory and rerunning
scripts 02–04: all derivative GeoTIFFs, figures, the processing report, and
the FA-04 check output were regenerated with identical SHA-256 hashes
(bit-for-bit, given identical library versions). The download script's
catalog query, tile matching, and integrity validation were also re-tested
end to end against the live TNM Access API.

---

## 9. References

1. USGS, *3D Elevation Program* — https://www.usgs.gov/3d-elevation-program
2. USGS, *Maps and Mapping FAQs (terms of use)* — https://www.usgs.gov/science/faqs/maps-and-mapping?page=3
3. Woolpert Inc., *OH_StatewideP3_6_B21 DEM metadata (vendor XML)* — https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/metadata/OH_Statewide_Phase3_2021_B21/OH_StatewideP3_6_B21/reports/vendor_provided_xml/OH_StatewideP3_6_B21_DEM_Metadata.xml
4. USGS The National Map Access API — https://tnmaccess.nationalmap.gov/api/v1/products
5. *Fort Ancient (Lebanon, Ohio)*, Wikipedia — https://en.wikipedia.org/wiki/Fort_Ancient,_Ohio
6. *Fort Ancient Earthworks & Nature Preserve*, Ohio History Connection — https://www.ohiohistory.org/visit/browse-historical-sites/fort-ancient-earthworks/
7. *Summer 2010 Archaeological Field Schools at OHS*, Ohio History Connection — https://www.ohiohistory.org/summer-2010-archaeological-field-schools-at-ohs/
8. *Fort Ancient Earthworks*, Ancient Ohio Trail (PDF) — https://www.ancientohiotrail.org/support/pdfs/Fort_Ancient.pdf
9. Fort Ancient NHL file, NPS National Register gallery — https://npgallery.nps.gov/GetAsset/6f52b69a-9edc-419f-9b11-1a94d8a0c8b9/
10. *Hopewell Ceremonial Earthworks*, UNESCO World Heritage List No. 1689 — https://whc.unesco.org/en/list/1689/
11. *Moorehead Circle*, Ohio History Connection — https://www.ohiohistory.org/moorehead-circle/
12. *Moorehead Circle*, Wikipedia — https://en.wikipedia.org/wiki/Moorehead_Circle
13. Riordan, R.V., G.L. Miller & A.C. Stone (2023). Bladelets, Blood, and Bones: Integrating Protein Residue, Lithic Use-Wear, and Faunal Data from the Moorehead Circle, Fort Ancient. *American Antiquity* 88(2): 227–251. https://doi.org/10.1017/aaq.2023.21
14. Hesse, R. (2010). LiDAR-derived Local Relief Models — a new tool for archaeological prospection. *Archaeological Prospection* 17(2): 67–72. https://onlinelibrary.wiley.com/doi/abs/10.1002/arp.374
15. Corbo et al. (2025). LiDAR data visualization techniques for archaeological research: a review. https://iris.uniroma1.it/retrieve/613fb4c1-266a-4002-b075-ae52ed451424/Corbo_LiDAR-data-visualization_2025.pdf
16. Squier, E.G. & E.H. Davis (1848). *Ancient Monuments of the Mississippi Valley*. Smithsonian Contributions to Knowledge (early documentation of Ohio earthworks, including Fort Ancient).
