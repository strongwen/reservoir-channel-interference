# Workflow and source data

## Reproducibility levels

| Command | Starting point | Output |
| --- | --- | --- |
| `python3 run.py atlas` | Public figure tables and processed map layers | Standalone English atlas, basin and reach summaries |
| `python3 run.py figures` | Same public inputs | PDF, SVG, 600 dpi PNG and previews, plus the atlas |
| `python3 run.py sources` | Five numbered source archives | Reassembled source tree and integrity check |
| `python3 run.py reconstruct` | Additional local reconstruction.zip | Rebuilt 36-month series, dynamic areas, volume anomalies and comparison scenarios |
| `python3 run.py analysis` | Additional local analysis_inputs.zip | Refit, spatial modelling, annual indices, sensitivity checks and figures |
| `python3 run.py all` | Both additional local archives | Pass reconstructed monthly objects and mass series into the analysis, run checks, build figures and the atlas |

The last three commands require separate project inputs. The local reconstruction starts with screened station-level summaries, effective areas, hypsometries and spatial weights. It includes model-filled months. Geometry, basin masks, JPL intersections and water-level screenings are held fixed. It does not reproduce the entire raw archive from network calls. Historical processing scripts retain project-relative paths, temporary caches and version-specific assumptions. Keep them separate from the released default pipeline. Many are alternatives and should not be run sequentially.

## Source inventory and selective downloads

```bash
python3 download.py
python3 download.py --match Toc/ons --limit 3
python3 download.py --match Toc/ons --limit 3 --fetch
python3 prepare_ons.py
```

The first two commands are offline. Explicit retrieval requires curl. The third obtains three daily ONS files. The last aggregates 1,096 daily records per reservoir and checks the 72 reservoir-months of levels, inflows and total outflows used in Fig. 3. Spill is included in total outflow. The request inventory has 13,005 rows covering archived searches, geographic subsets, repeated acquisitions, partial byte ranges and alternative data sources. It is neither a count of observations nor an exhaustive record of every external product. Some older provider URLs may no longer resolve. Use the provider's own terms and login procedure. NASA requests may use a locally configured netrc. Never commit credentials. Downloads are saved under the selected destination, with absolute temporary paths redirected into its cache folder. Check source versions, file sizes, formats and coverage before reprocessing.

In the restored tree, use `Global/Basins/Grace/Joint/` as the following path prefix unless otherwise noted.

1. **Geography.** Begin at `Global/Basins/delineate.py`, `inventory.py`, `mask.py`, `patch.py`, `main.py` and `join.py`. Inspect the screened geometry in `Masks13/`. The dam at a reach's downstream end defines its associated reservoir. Exclude known reservoir surfaces and buffered backwater masks from channel estimates. Static polygons cannot track all seasonal inundation.
2. **Heights and areas.** Inspect `Coverage2019/`, `ATL2019/`, `Nature125/`, `Annual748/Full36/` and `Annual748/Reservoir36/`. The latest reconstruction is `Annual748/Joint211/`. Its prep and heights scripts use the original station and GIS caches. Its fill, volume, stats and check modules form the local reconstruction. Additional historical requirements include GDAL, Shapely, SciPy, h5py, curl and access to the original raster and station products.
3. **Statistics.** Annual coefficients are fitted to monthly anomalies with an intercept, a trend, and annual and semiannual sine and cosine terms. The 7,596 object-months include 5,775 accepted altimetry months, 55 inverse estimates from area, and 1,766 model or datum months. A higher-coverage pair requires both components to have at least 12 direct months, at least eight calendar months represented, two or more direct months per year and a design matrix condition number of at most 15.
4. **Figures.** The final study code is in `Paper/Main211/`. Use the root wrapper to select the basin version of Fig. 1. The alternate reach-level plot has its own output name. Fig. 3 uses Mt. In Fig. 5 the profiles are modelled responses per 0.5° cell, shown in 10⁻³ Gt with degree 60 and 300 km Gaussian smoothing. The independently scaled GRACE-FO TWS line is the entire basin amplitude in Gt. The same grid cell may be visited more than once.
5. **Tests.** The local analysis calls `Results/check_results.py` and `Methods/Checks/reproduce.py`. Tocantins sensitivity checks substitute ONS levels or restrict the fit to overlapping direct months. Basin checks use stored scenario summaries. The reconstruction also regenerates the scenario tables. These comparisons are not uncertainty bounds or independent validation of operating rules.

## Reading the tables

Join the summaries on ID. Reach numbers start at 1 in each river. The global seg key is zero-based. Coverage values RC, R, C and NA retain missing components. Only paired reaches have a phase difference, amplitude matching coefficient K and interference estimate. The table records system totals in reservoirs_Gt, channels_Gt and combined_Gt. R_Gt, C_Gt and RC_Gt in the **basin** table are instead the JPL-mascon-weighted amplitudes. The same R_Gt and C_Gt column labels in the **reach** table describe unfiltered reach components.

* ΔA = |R+C| − |R| for annual complex phasors. K = 2|R||C|/(|R|²+|C|²). Paired interference is 100 K cos φ, where φ is the smaller phase difference.
* CT_pct = 100(1 − |ΣZⱼ|/Σ|Zⱼ|). For each cyclic month-to-month difference of the fitted annual term, matched mass H is the smaller total of gains and absolute losses. D is the 3D centroid separation. The first moment is the mean of H D, in Gt km. Months without matching mass count as zero moment and are excluded from mean distance. This is not measured water transport.
* IT_pct uses the normalized reservoir–channel cross term in the unfiltered totals. IG_pct uses the global inner product of the two filtered fields. Within-reach and between-reach interference use separate denominators. Neither can be added to the other.
* G_Gt is the basin TWS annual amplitude. For the JPL-weighted surface water phasor S and TWS phasor G, Amplitude_ratio_pct = 100 |S/G| and Projection_pct = 100 Re(S/G). No gain factor or second Gaussian filter is applied in this comparison.

## Data credits and access

The underlying products remain subject to the terms of their respective providers. The results are derived study estimates. The mapping layers use processed basin outlines, selected river routes and a Natural Earth background.

- [HydroBASINS](https://www.hydrosheds.org/products/hydrobasins), Lehner & Grill (2013), v1c level 6, aggregated along upstream connections. [Natural Earth](https://www.naturalearthdata.com/), 1:50m geography. [Global Dam Watch v1](https://doi.org/10.6084/m9.figshare.25988293), Lehner et al. (2024), CC BY 4.0.
- [DAHITI](https://dahiti.dgfi.tum.de/en/products/water-level-altimetry/), [SWOT World](https://doi.org/10.63253/hdfim3z4), [ICESat-2 ATL13 v007](https://doi.org/10.5067/ATLAS/ATL13.007), [SWOT-River-Volume v3](https://zenodo.org/records/18344109).
- [JRC Global Surface Water](https://global-surface-water.appspot.com/download), 2024 seasonality. [Copernicus Sentinel-2](https://sentiwiki.copernicus.eu/web/s2-products), L2A scene classifications. [SRTM v3](https://lpdaac.usgs.gov/documents/179/SRTM_User_Guide_V3.pdf) and [Global Water Watch archive](https://github.com/jaapschellekens/GWW_archive).
- [Jiang and Xin](https://zenodo.org/records/17567416), [SAGE](https://zenodo.org/records/22113597), [3D-LAKES](https://zenodo.org/records/13107867) and [GERD stage–area data](https://www.sciencedirect.com/science/article/pii/S2667010025002306#tbl5).
- [Brazilian ONS](https://dados.ons.org.br/dataset/dados-hidrologicos-res) for Lajeado and Estreito. [NASA JPL GRACE/GRACE-FO RL06.3 v04 CRI mascons](https://podaac.jpl.nasa.gov/dataset/TELLUS_GRAC-GRFO_MASCON_CRI_GRID_RL06.3_V4), Jan 2023 to Dec 2025 within the April 2026 release. For raw-product checks, set the path in the local JPL/path.txt and use month selection in Annual748/Joint211/check.py rather than fixed file offsets from older exploratory scripts.
