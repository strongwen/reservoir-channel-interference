# River Mass Atlas

[Open the interactive atlas](https://strongwen.github.io/reservoir-channel-interference/) · [Basin results](Basin_summary.csv) · [Reach results](Reach_summary.csv) · [Source index](source_index.csv)

Seasonal surface water storage and its gravity signature in 13 regulated river systems, January 2023 to December 2025. The atlas is a standalone English HTML page. Opening [index.html](index.html) locally after downloading the repository requires no server, external libraries or network access.

The study covers 109 reservoirs and 102 channel objects. Of 125 mapped reaches, 87 have both components, 22 have only a reservoir estimate and 15 have only a channel estimate. Angara 01 is unestimated. The maps cover selected main-stem objects, not all surface water in each basin.

## Explore the study

* Select a basin or sort the comparison table. Adding channel storage increases the annual amplitude in eight systems and decreases it in five.
* Compare phase and amplitude in 87 paired reaches. Restrict the scatterplot to 61 pairs with higher coverage. The Tocantins case contrasts neighbouring reaches 05 and 06.
* Inspect the modelled gravity response along each route, the fitted annual cycle of matched mass and the signed projection onto basin-wide terrestrial water storage (TWS).
* Export basin, reach, profile, cycle and case data from the browser.

## Reproduce the paper figures

Use Python 3.11 or newer. The tested environment used Python 3.14, NumPy 2.6, Matplotlib 3.11, Pillow 13 and pandas 3.1. Arial or Liberation Sans is recommended. Poppler adds PDF text checks and a merged PDF.

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 run.py figures
python3 run.py sources
```

The first command after installation regenerates the five main figures, Fig. S2, the alternate reach-level Fig. 1, source tables and the atlas in `work/paper/`. The main Fig. 1b uses **13 basin totals** on log axes. The second command restores the historical directory tree under `work/source/` and verifies each source file against its SHA-256 digest. Use `--work PATH` for a separate output directory. Use `python3 run.py atlas` to rebuild only the website.

The public release includes the derived figure tables, processed profile amplitudes and map layers in `figure_data.zip`. It does not redistribute the full station archive, monthly input water levels, raw imagery, original GRACE grids, credentials or manuscript files. Figure reproduction starts from the plotted products. Rebuilding all underlying observations requires independent product access and intermediate inputs. See [the workflow and sources](WORKFLOW.md).

## Code by stage

| Package | Contents |
| --- | --- |
| [01 Download](01_download.zip) | 38 acquisition and catalogue scripts plus the archived request manifest |
| [02 Processing](02_processing.zip) | 103 scripts for geographic masks, station alignment, altimetry, gap filling and volume reconstruction |
| [03 Analysis](03_analysis.zip) | 28 scripts for annual harmonics, interference, redistribution, scenario comparisons and gravity modelling |
| [04 Figures](04_figures.zip) | 152 map, profile, plot and historical layout scripts |
| [05 Checks](05_checks.zip) | 38 coverage, consistency, sensitivity and packaging scripts |
| [Source index](source_index.csv) | 359 original research scripts with path, scope, size and SHA-256. The archive preserves previous experiments separately from the current entry points. |

Use [run.py](run.py) as the entry point. [download.py](download.py) and [prepare_ons.py](prepare_ons.py) support selected source requests and the operational record check. [compute.py](compute.py) computes the main analysis, [validate.py](validate.py) checks the results and [build_atlas.py](build_atlas.py) builds the atlas from [template.html](template.html), [atlas.js](atlas.js) and [atlas.css](atlas.css).

## Interpretation

Annual amplitudes are harmonic semi-amplitudes. Form the sum of the complex annual coefficients before taking its magnitude. A negative interference term does not necessarily imply a smaller amplitude after channels are included. Temporal cancellation across reaches, spatial interference of filtered fields and projection onto TWS address different questions. The projection is signed and does not represent a fraction of variance explained. All results are point estimates for the indicated interval.
