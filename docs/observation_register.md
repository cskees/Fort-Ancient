# Observation Register — Fort Ancient Earthworks LiDAR Terrain Analysis

**Project:** fort-ancient-lidar | **Data:** USGS 3DEP 1 m bare-earth DEM (OH Statewide Phase 3, flown 2021–2022)
**Analysis date:** 2026-10-29 | **CRS:** NAD83 / UTM 17N (EPSG:26917), NAVD88 (m)

This register records terrain features observed in the LiDAR-derived visualizations,
classified by confidence. **Visual correspondence with published archaeology is not
confirmation, dating, or discovery.** No ground-truthing, excavation, or geophysical
survey was performed for this project. Coordinates are approximate (given to ~10 m).

---

## A. Terrain features corresponding to documented, published features

### FA-01 — Embankment walls of the hilltop enclosure
- **Location:** Continuous perimeter of the promontory: North Fort (~39.405–39.415 N,
  -84.092 to -84.082), Middle Fort neck (~39.403–39.405), South Fort (~39.388–39.403).
- **Morphology:** Linear ridges 1–7 m above adjacent ground, 10–40 m wide, following
  the bluff rim above the Little Miami River and its tributary ravines. Visible in
  hillshade, slope, and SLRM (Figs. 2–6).
- **Published correspondence:** The enclosure's ~5.6 km (3.5 mi) of walls, 1.2–7 m
  (4–23 ft) high, enclosing ~100 acres, built by Middle Woodland (Hopewell) people
  in at least three stages
  ([Ohio History Connection](https://www.ohiohistory.org/summer-2010-archaeological-field-schools-at-ohs/);
  [National Historic Landmark file](https://npgallery.nps.gov/GetAsset/6f52b69a-9edc-419f-9b11-1a94d8a0c8b9/);
  [Ancient Ohio Trail](https://www.ancientohiotrail.org/support/pdfs/Fort_Ancient.pdf)).
- **Alternative explanations:** None plausible at this scale — the feature is
  extensively documented and mapped since the 19th century
  ([Wikipedia](https://en.wikipedia.org/wiki/Fort_Ancient,_Ohio)). Modern
  reconstruction/repair of eroded wall segments has occurred, so individual
  cross-sections may partly reflect 20th-century repairs.
- **Confidence:** Documented feature; terrain correspondence expected and found.

### FA-02 — Interior ditch ("moat") parallel to walls
- **Location:** Interior side of wall segments in South Fort and Middle Fort; best
  expressed on the western rim of the South Fort at ~233,200 E, 4,365,500–4,365,600 N.
- **Morphology:** Linear depressions immediately inside (east of) the wall crest,
  visible as blue lineations in the SLRM and quantified in the Figure 7 profile:
  ridge crest ~270.3 m NAVD88 with the adjacent interior depression at ~264.6 m —
  several meters of local relief consistent with a constructed ditch rather than a
  natural drainage line (it runs parallel to and consistently inside the wall, on
  flat interior ground).
- **Published correspondence:** The interior ditch or "moat" is a well-known
  attribute of Fort Ancient ("no fort ever had 67 gateway openings or a moat on
  the inside" —
  [Ancient Ohio Trail](https://www.ancientohiotrail.org/support/pdfs/Fort_Ancient.pdf)).
- **Alternative explanations:** Borrow pits (the source of wall fill) and/or wall
  erosion/runoff channels concentrated inside the line; these hypotheses are not
  mutually exclusive and the DEM alone cannot distinguish them.
- **Confidence:** Terrain pattern consistent with documented feature; attribution of
  each segment (constructed ditch vs. borrow pit vs. erosion) not established.

### FA-03 — Gateway openings (gaps in the walls)
- **Location:** Multiple breaks along all three forts; e.g., the State Route 350
  road entrance passes through a gateway in the North Fort area.
- **Morphology:** Discrete interruptions of the wall ridge line, typically 5–15 m
  wide, some with the ditch also interrupted, others with the ditch continuing.
- **Published correspondence:** Approximately 67–70 openings have been counted by
  various researchers (Ancient Ohio Trail: 67; National Historic Landmark file:
  about 70; an 1890s Ohio Archaeological and Historical Quarterly count: 71).
- **Alternative explanations:** Modern road and trail cuts, erosion, and 19th–20th
  century wall breaches. No attempt was made to enumerate or verify individual
  openings in this project.
- **Confidence:** Mixture; documented gateways certainly exist, but no individual
  gap was verified as prehistoric.

---

## B. Quantified check — no distinct circular terrain feature identified

### FA-04 — Annular-signature check at the published Moorehead Circle location
- **Location:** ~39.4076 N, -84.0880 (outer circle ~60 m diameter), North Fort
  interior (Figure 4 marker).
- **Method:** SLRM residuals sampled inside a 30 m-radius disk at the
  published coordinates (n = 2,827 cells) and in a surrounding 40–70 m
  annulus (n = 10,373 cells); computed by `scripts/04_fa04_check.py`
  (results in `outputs/fa04_check.json`).
- **Measured result:** the 95th percentile of absolute SLRM residuals was
  0.04 m inside the disk (mean ≈ 0.003 m, SD ≈ 0.02 m, minimum −0.09 m)
  versus 0.93 m in the surrounding annulus (SD ≈ 0.41 m), and no distinct
  circular terrain feature was identified visually under these settings.
  These statistics describe residual amplitude, not feature detection; the
  annulus is different terrain, not a calibrated control; and they do not
  test archaeological presence or absence or establish a detection
  threshold.
- **Context:** The Moorehead Circle — a ~60 m diameter triple timber-circle
  ("woodhenge") in the North Fort — was discovered in 2005 by Jarrod Burks through
  magnetic (remote-sensing) survey of the enclosure interior and excavated from
  2006 onward by Robert Riordan (Wright State University)
  ([Ohio History Connection](https://www.ohiohistory.org/moorehead-circle/);
  [Riordan, Miller & Stone 2023](https://doi.org/10.1017/aaq.2023.21)).
  The published record defines the feature geophysically and stratigraphically;
  no terrain identification is claimed or established by this analysis.
- **Status:** **Quantified check, reported with its limits.** The DEM
  neither demonstrates nor refutes the Moorehead Circle; the check shows
  only that no distinct circular terrain feature was identified under this
  workflow's SLRM settings. The existing geophysical and excavation record
  remains the sole evidence for the feature.

---

## C. Modern and non-archaeological features (controls)

### FA-05 — Modern infrastructure inside and around the site
State Route 350 (cuts through the North Fort), the museum and picnic grounds,
trails, I-71, local roads, and buildings are all visible in the derivatives.
These features confirm the DEM records the modern ground surface, including
modifications that post-date the earthworks.

### FA-06 — Agricultural field stripping
Parallel decimeter-scale striping in the SLRM on cultivated fields outside the
enclosure (clearly visible in Figure 1) is plow-zone micro-topography — a useful
demonstration of the SLRM's sensitivity, and a caution: features of this
amplitude cannot be assumed to be ancient.

### FA-07 — Natural landforms
The bluff, ravine heads, colluvial hollows, and river terraces are natural
geomorphology. The walls deliberately follow the ravine rims (documented
construction choice), so wall lines and natural edge features coincide by design.

---

## Register summary

| ID | Feature | Class | Confidence |
|----|---------|-------|------------|
| FA-01 | Enclosure embankment walls | Documented | High (expected correspondence) |
| FA-02 | Interior ditch / borrow zone | Documented (feature class) | Medium (segment-level attribution uncertain) |
| FA-03 | Gateway gaps | Documented (class) | Low–medium per individual gap |
| FA-04 | Annular-signature check at Moorehead Circle | Quantified check | No distinct circular feature identified (p95 residuals 0.04 m vs 0.93 m); statistics are amplitude, not detection |
| FA-05 | Roads, buildings, trails | Modern | N/A (controls) |
| FA-06 | Plow striping | Modern | N/A (controls) |
| FA-07 | Bluffs, ravines, terraces | Natural | N/A |

**Standing caution:** This project analyzed a public dataset of a publicly
managed, UNESCO-inscribed site. No feature should be reported as a "new
discovery" on the basis of this terrain visualization alone, and no coordinates
of undocumented features are being published. Any future field verification at
Fort Ancient requires permission from the Ohio History Connection and,
potentially, consultation with descendant communities.
