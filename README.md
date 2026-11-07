# fort-ancient-lidar

Reproducible digital archaeology portfolio project: terrain visualization of the
Fort Ancient Earthworks (33 WA 2), Ohio, from open USGS 3DEP LiDAR data.

**Full report:** `docs/report.md` · **Observation register:**
`docs/observation_register.md` · **Web portfolio:** `website/index.html`
(not deployed; open locally in a browser).

## Preview the website

Open `website/index.html` in your browser (on Windows, double-click the file).
Keep the `website/assets/` folder beside it so the figures display correctly.
If downloading from GitHub, choose **Code → Download ZIP**, extract the ZIP,
then open `website/index.html` from the extracted folder.

GitHub's file view displays the HTML source; use the local file to preview the page.

## What this project does

1. Downloads the USGS 3DEP 1 m bare-earth DEM tiles covering Fort Ancient
   (public domain, provenance documented in `docs/report.md`).
2. Merges, clips, and derives: analytical hillshade, multi-directional
   hillshade, slope, and a simple local relief model (SLRM).
3. Produces publication figures with scale bars, north arrows, and honest
   captions.
4. Documents observed terrain features in an observation register that
   distinguishes documented features, ambiguous anomalies, and modern/natural
   controls — with no claims of discovery.

## Quick start

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/01_download_data.py     # ~640 MB of GeoTIFFs + SHA-256 checksums
python3 scripts/02_process_terrain.py   # merged AOI DEM + 4 derivatives
python3 scripts/03_make_figures.py      # 7 PNG figures in outputs/figures/
python3 scripts/04_fa04_check.py      # Moorehead Circle check -> outputs/fa04_check.json
```

## Repository layout

```
fort-ancient-lidar/
├── data/
│   ├── raw/                     # USGS 3DEP tiles (not in git; re-download)
│   ├── checksums_sha256.txt     # integrity record
│   └── metadata/                # vendor DEM metadata XML (work unit 6)
├── docs/
│   ├── report.md                # main project report
│   ├── observation_register.md  # features, confidence, alternatives
│   └── metadata/
├── scripts/
│   ├── 01_download_data.py
│   ├── 02_process_terrain.py
│   └── 03_make_figures.py
├── outputs/
│   ├── derivatives/             # GeoTIFF rasters (regenerable)
│   ├── figures/                 # figure PNGs (regenerable)
│   ├── processing_report.json   # parameters + stats
│   └── fa04_check.json          # Moorehead Circle check statistics
├── website/                     # web-ready portfolio page (not deployed)
├── requirements.txt
├── LICENSE                      # MIT (code only; data is US public domain)
└── README.md
```

## Key parameters

| Parameter | Value |
|-----------|-------|
| Analysis area | WGS84 −84.150…−84.040 E, 39.385…39.435 N |
| CRS / datum | NAD83 / UTM 17N (EPSG:26917); NAVD88 meters |
| Pixel size | 1.000 m |
| SLRM mean-filter radius | 10 m (21×21 px) |
| Processing buffer | 100 m (stripped from outputs) |
| Hillshade | az 315°, alt 45°; multi-directional 315/270/225/180° |

## Data and license

- DEM: USGS 3DEP 1 m product, Ohio Statewide Phase 3 (Woolpert, flown
  2021-12-26 to 2022-04-20). Public domain; "available free of charge and
  without use restrictions" per the USGS.
- Code: MIT license (see `LICENSE`).
- Figures in this repository: CC BY 4.0 attribution requested
  ("Christopher Skees, data: USGS 3DEP").

## Important cautions

- The Moorehead Circle check (register FA-04) found no distinct circular
  terrain feature at the published location (quantified in
  `outputs/fa04_check.json`); it is not a discovery claim, and the feature
  remains defined by magnetometry and excavation in the published record.
- Fort Ancient is a UNESCO World Heritage component property. Any fieldwork
  requires Ohio History Connection permission and tribal consultation.
