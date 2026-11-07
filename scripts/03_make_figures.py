#!/usr/bin/env python3
"""
03_make_figures.py
==================
Publication-quality figures for the Fort Ancient LiDAR portfolio project.

Reads the derivative rasters produced by 02_process_terrain.py and renders:
  - Figure 1: regional context map of the analysis area
  - Figure 2: annotated overview of the earthworks enclosure
  - Figure 3: four terrain-derivative panels (hillshade, multi-hillshade,
    slope, simple local relief model)
  - Figures 4-6: zoomed panels on the three "forts"
  - Figure 7: topographic profile across an embankment and interior ditch

All figures include scale bars, north arrows, coordinate grids, and captions
stating data source, CRS, and enhancement parameters.

Usage:
    python3 scripts/03_make_figures.py
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio
from matplotlib.patches import Rectangle
from matplotlib.ticker import MultipleLocator
from pyproj import Transformer

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DERIV = os.path.join(HERE, "outputs", "derivatives")
FIGS = os.path.join(HERE, "outputs", "figures")

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "figure.dpi": 150,
    "savefig.dpi": 150,
    "axes.facecolor": "white",
})

SRC_NOTE = ("Data: USGS 3DEP 1 m bare-earth LiDAR DEM (OH Statewide Phase 3, "
            "flown 2021-2022 by Woolpert). CRS: NAD83 / UTM 17N (EPSG:26917). "
            "NAVD88 elevations in meters.")


def open_raster(name):
    with rasterio.open(os.path.join(DERIV, name)) as src:
        arr = src.read(1)
        b = src.bounds
        extent = [b.left, b.right, b.bottom, b.top]
    return arr, extent


def lonlat_to_utm(lon, lat):
    t = Transformer.from_crs("EPSG:4326", "EPSG:26917", always_xy=True)
    return t.transform(lon, lat)


def scale_bar(ax, length_m, label=None):
    """Draw a scale bar in axes data coordinates (meters)."""
    xlim = ax.get_xlim()
    x0 = xlim[0] + (xlim[1] - xlim[0]) * 0.03
    ylim = ax.get_ylim()
    y0 = ylim[0] + (ylim[1] - ylim[0]) * 0.03
    ax.plot([x0, x0 + length_m], [y0, y0], "w-", lw=3, solid_capstyle="butt")
    ax.plot([x0, x0 + length_m / 2], [y0, y0], "k-", lw=1.5, solid_capstyle="butt")
    ax.plot([x0 + length_m / 2, x0 + length_m], [y0, y0], "w-", lw=1.5,
            solid_capstyle="butt")
    ax.text(x0 + length_m / 2, y0 + (ylim[1] - ylim[0]) * 0.015,
            label or f"{length_m} m", color="k", ha="center", va="bottom",
            fontsize=8,
            bbox=dict(fc="white", ec="none", alpha=0.7, pad=0.5))


def north_arrow(ax):
    xlim = ax.get_xlim()
    ylim = ax.get_ylim()
    x = xlim[1] - (xlim[1] - xlim[0]) * 0.05
    y = ylim[0] + (ylim[1] - ylim[0]) * 0.12
    ax.annotate("", xy=(x, y + (ylim[1] - ylim[0]) * 0.05),
                xytext=(x, y),
                arrowprops=dict(fc="white", ec="black", arrowstyle="-|>", lw=1.2))
    ax.text(x, y + (ylim[1] - ylim[0]) * 0.058, "N", ha="center",
            fontsize=10, fontweight="bold",
            bbox=dict(fc="white", ec="none", alpha=0.7, pad=0.5))


def add_crs_caption(fig, extra=""):
    fig.text(0.01, 0.005, SRC_NOTE + extra, fontsize=6.5, color="0.25")


# ---------------------------------------------------------------- Figure 1
def fig1_context():
    hs, ext = open_raster("multidirectional_hillshade.tif")
    fig, ax = plt.subplots(figsize=(11, 7))
    ax.imshow(hs, cmap="gray", extent=ext, origin="upper")
    ax.set_title("Figure 1. Analysis area: Fort Ancient Earthworks region, "
                 "Little Miami River valley, Ohio", fontsize=12)

    # Earthworks approximate extent box
    ex0, ey0 = lonlat_to_utm(-84.105, 39.390)
    ex1, ey1 = lonlat_to_utm(-84.072, 39.418)
    ax.add_patch(Rectangle((ex0, ey0), ex1 - ex0, ey1 - ey0,
                           fill=False, ec="#d95f02", lw=2))
    ax.text(ex0, ey1 + 250, "Fort Ancient Earthworks (33 WA 2)",
            color="#d95f02", fontsize=10, fontweight="bold")

    # River label
    ax.text(*lonlat_to_utm(-84.142, 39.425), "Little Miami\nRiver",
            color="steelblue", fontsize=9,
            bbox=dict(fc="white", ec="none", alpha=0.7, pad=1.5))
    ax.text(*lonlat_to_utm(-84.125, 39.4295), "I-71", color="0.2", fontsize=8,
            rotation=-38, bbox=dict(fc="white", ec="none", alpha=0.7, pad=1))
    ax.text(*lonlat_to_utm(-84.075, 39.432), "Oregonia", color="0.2", fontsize=8)

    ax.set_xlabel("Easting (m, NAD83 / UTM 17N)")
    ax.set_ylabel("Northing (m)")
    ax.xaxis.set_major_locator(MultipleLocator(2000))
    ax.yaxis.set_major_locator(MultipleLocator(2000))
    scale_bar(ax, 1000)
    north_arrow(ax)
    add_crs_caption(fig)
    fig.tight_layout(rect=(0, 0.025, 1, 1))
    fig.savefig(os.path.join(FIGS, "fig1_context.png"), bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- Figure 2
def fig2_overview():
    hs, ext = open_raster("multidirectional_hillshade.tif")
    fig, ax = plt.subplots(figsize=(11, 8))
    ax.imshow(hs, cmap="gray", extent=ext, origin="upper")

    # Clip view to enclosure
    x0, y0 = lonlat_to_utm(-84.112, 39.386)
    x1, y1 = lonlat_to_utm(-84.068, 39.420)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_title("Figure 2. Fort Ancient hilltop enclosure on 1 m LiDAR "
                 "hillshade (annotated from published descriptions)",
                 fontsize=12)

    labels = {
        "NORTH FORT\n(New Fort)": (-84.0855, 39.4125),
        "MIDDLE FORT": (-84.0815, 39.4045),
        "SOUTH FORT\n(Old Fort)": (-84.0915, 39.3965),
        "Little Miami River": (-84.105, 39.4145),
    }
    for txt, (lon, lat) in labels.items():
        ax.text(*lonlat_to_utm(lon, lat), txt, color="#0072B2", fontsize=9,
                fontweight="bold", ha="center",
                bbox=dict(fc="white", ec="none", alpha=0.55, pad=1.2))

    # Moorehead Circle marker
    mx, my = lonlat_to_utm(-84.0880, 39.40756)
    ax.plot(mx, my, marker="o", ms=10, mfc="none", mec="#D55E00", mew=2)
    ax.annotate("Moorehead Circle\n(geophysics 2005)", (mx, my),
                xytext=(mx + 700, my + 950), color="#D55E00", fontsize=8,
                arrowprops=dict(arrowstyle="-", color="#D55E00", lw=1),
                bbox=dict(fc="white", ec="none", alpha=0.7, pad=1.5))

    ax.set_xlabel("Easting (m, NAD83 / UTM 17N)")
    ax.set_ylabel("Northing (m)")
    ax.xaxis.set_major_locator(MultipleLocator(500))
    ax.yaxis.set_major_locator(MultipleLocator(500))
    scale_bar(ax, 250)
    north_arrow(ax)
    add_crs_caption(fig, " Walls 4-23 ft high; c. 67-70 gateway openings "
                        "(see report for sources).")
    fig.tight_layout(rect=(0, 0.025, 1, 1))
    fig.savefig(os.path.join(FIGS, "fig2_overview.png"), bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- Figure 3
def fig3_derivatives():
    # (filename, title, cmap, vmin, vmax) - SLRM uses a symmetric +/-1.5 m range
    panels = [
        ("hillshade_315.tif", "Analytical hillshade (az. 315, alt. 45)", "gray",
         None, None),
        ("multidirectional_hillshade.tif", "Multi-directional hillshade "
         "(mean of az. 315/270/225/180)", "gray", None, None),
        ("slope_degrees.tif", "Slope (degrees)", "viridis", 0.0, 30.0),
        ("slrm_10m.tif", "Simple local relief model "
         "(21x21 px square mean filter, 10 m half-width)",
         "RdBu_r", -1.5, 1.5),
    ]
    # Site extent for all panels
    x0, y0 = lonlat_to_utm(-84.112, 39.386)
    x1, y1 = lonlat_to_utm(-84.068, 39.420)

    fig, axes = plt.subplots(2, 2, figsize=(13, 10))
    for ax, (fname, title, cmap, vmin, vmax) in zip(axes.flat, panels):
        arr, ext = open_raster(fname)
        im = ax.imshow(arr, cmap=cmap, extent=ext, origin="upper",
                       vmin=vmin, vmax=vmax)
        ax.set_xlim(x0, x1)
        ax.set_ylim(y0, y1)
        ax.set_title(title, fontsize=10)
        if vmax is not None:
            fig.colorbar(im, ax=ax, shrink=0.75)
    fig.suptitle("Figure 3. Terrain derivatives of the Fort Ancient "
                 "enclosure", fontsize=12)
    for ax in axes.flat:
        ax.set_xlabel("Easting (m)")
        ax.set_ylabel("Northing (m)")
        ax.xaxis.set_major_locator(MultipleLocator(1000))
        ax.yaxis.set_major_locator(MultipleLocator(1000))
        scale_bar(ax, 250)
    add_crs_caption(fig, " SLRM clipping range +/-1.5 m; slope clipped at "
                        "30 deg for display.")
    fig.tight_layout(rect=(0, 0.025, 1, 0.97))
    fig.savefig(os.path.join(FIGS, "fig3_derivatives.png"), bbox_inches="tight")
    plt.close(fig)


# --------------------------------------------------- Figures 4-6: zooms
def _zoom(fname, title, lon0, lat0, lon1, lat1, out, cmap="gray",
          vmax=None, vmin=None, labels=None, suptitle=None):
    arr, ext = open_raster(fname)
    fig, ax = plt.subplots(figsize=(9, 8))
    im = ax.imshow(arr, cmap=cmap, extent=ext, origin="upper",
                   vmin=vmin, vmax=vmax)
    x0, y0 = lonlat_to_utm(lon0, lat0)
    x1, y1 = lonlat_to_utm(lon1, lat1)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_title(title, fontsize=11)
    if vmax is not None or vmin is not None:
        fig.colorbar(im, ax=ax, shrink=0.7)
    for txt, lon, lat, dx, dy in (labels or []):
        ax.annotate(txt, lonlat_to_utm(lon, lat),
                    xytext=lonlat_to_utm(lon + dx, lat + dy),
                    fontsize=8, color="#D55E00", fontweight="bold",
                    arrowprops=dict(arrowstyle="-", color="#D55E00", lw=1),
                    ha="center",
                    bbox=dict(fc="white", ec="none", alpha=0.7, pad=1.2))
    ax.set_xlabel("Easting (m, NAD83 / UTM 17N)")
    ax.set_ylabel("Northing (m)")
    ax.xaxis.set_major_locator(MultipleLocator(250))
    ax.yaxis.set_major_locator(MultipleLocator(250))
    scale_bar(ax, 100)
    north_arrow(ax)
    add_crs_caption(fig)
    fig.tight_layout(rect=(0, 0.025, 1, 1))
    fig.savefig(os.path.join(FIGS, out), bbox_inches="tight")
    plt.close(fig)


def figs_456_zooms():
    # North Fort with Moorehead Circle
    _zoom(
        "slrm_10m.tif",
        "Figure 4. North Fort - simple local relief model",
        -84.0985, 39.4025, -84.0770, 39.4185,
        "fig4_north_fort_slrm.png", cmap="RdBu_r", vmin=-1.5, vmax=1.5,
        labels=[("Moorehead Circle\n(2005 geophysics)", -84.0880, 39.40756,
                 0.0012, 0.0016)],
    )
    _zoom(
        "multidirectional_hillshade.tif",
        "Figure 5. Middle Fort - multi-directional hillshade",
        -84.0915, 39.3995, -84.0730, 39.4090,
        "fig5_middle_fort_hillshade.png",
    )
    _zoom(
        "multidirectional_hillshade.tif",
        "Figure 6. South Fort - multi-directional hillshade",
        -84.1105, 39.3875, -84.0855, 39.4010,
        "fig6_south_fort_hillshade.png",
    )


# ---------------------------------------------------------------- Figure 7
def fig7_profile():
    """Topographic profile across the South Fort western rim.

    Line chosen by inspection of the SLRM (fig 6 area): a west-east transect
    at northing 4,365,550 m, placed where the SLRM shows the wall line,
    crossing a ridge crest (~233,150 E) and an interior depression
    (~233,200 E). Correspondence with the documented wall line is from this
    project's own terrain data, not a registered site plan.
    """
    dem, _ = open_raster("dem_aoi.tif")
    with rasterio.open(os.path.join(DERIV, "dem_aoi.tif")) as src:
        transform = src.transform

    y = 4365550.0
    xs = np.arange(233050, 233461, 1.0)
    inv = ~transform
    vals = []
    for x in xs:
        c, r = inv * (x, y)
        r, c = int(r), int(c)
        vals.append(dem[r, c] if (0 <= r < dem.shape[0] and 0 <= c < dem.shape[1])
                    else np.nan)
    vals = np.array(vals)
    dist = xs - xs[0]

    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(dist, vals, "k-", lw=1.2)
    ax.set_xlabel("Distance along profile (m, west to east)")
    ax.set_ylabel("Elevation (m NAVD88)")
    ax.set_title("Figure 7. Topographic profile across the South Fort "
                 "western rim")
    # annotate crest and depression (crest = first major local maximum;
    # depression = local min just east of it). Index arithmetic preserves
    # original array indices via flatnonzero to avoid off-by-one errors.
    crest_candidates = np.flatnonzero((dist > 80) & (dist < 140))
    crest_i = crest_candidates[np.nanargmax(vals[crest_candidates])]
    depression_candidates = np.flatnonzero(
        (dist > dist[crest_i]) & (dist < dist[crest_i] + 60))
    ditch_i = depression_candidates[np.nanargmin(vals[depression_candidates])]
    ax.annotate("ridge crest", (dist[crest_i], vals[crest_i]),
                xytext=(dist[crest_i] - 55, vals[crest_i] - 4),
                fontsize=9, arrowprops=dict(arrowstyle="->", lw=1))
    ax.annotate("interior depression", (dist[ditch_i], vals[ditch_i]),
                xytext=(dist[ditch_i] + 30, vals[ditch_i] - 5),
                fontsize=9, arrowprops=dict(arrowstyle="->", lw=1))
    ax.grid(alpha=0.3)
    add_crs_caption(fig, " Profile line: northing 4365550 m (NAD83/UTM 17N), "
                        "easting 233050-233460 m; 1 m sample spacing.")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(os.path.join(FIGS, "fig7_profile.png"), bbox_inches="tight")
    plt.close(fig)


def main():
    os.makedirs(FIGS, exist_ok=True)
    fig1_context()
    fig2_overview()
    fig3_derivatives()
    figs_456_zooms()
    fig7_profile()
    print("All figures written to", FIGS)


if __name__ == "__main__":
    main()
