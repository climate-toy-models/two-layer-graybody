# Two-Layer Atmosphere Teaching Model

This repository contains a teaching model of vertical energy transfer and
temperature in a two-layer graybody atmosphere over a blackbody surface. The
model includes solar absorption, longwave radiation, and prescribed convective
heat fluxes.

## Repository layout

- `original-R/` contains the corrected R/Shiny implementation and its teaching
  documents. It is the authoritative scientific baseline for future ports.
- `python-shiny/` contains the interactive Python/Shiny implementation and its
  framework-independent numerical and plotting modules.

The Python version should be checked numerically against the corrected R model
before changes in presentation or behavior are introduced.

## Run the Python/Shiny model

Create a virtual environment, install the dependencies, and start the app from
the repository root:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r python-shiny/requirements.txt
.venv/bin/shiny run python-shiny/app.py
```

Shiny prints the local URL for the application. The default is
`http://127.0.0.1:8000`.

## Test the Python implementation

The tests cover numerical parity with the corrected R model, physical input
limits, and both Matplotlib views:

```bash
MPLBACKEND=Agg .venv/bin/python -m unittest discover -s python-shiny/tests -v
```

If Matplotlib cannot write to its normal cache location, point it at a temporary
directory:

```bash
MPLCONFIGDIR=/tmp/matplotlib-cache MPLBACKEND=Agg \
  .venv/bin/python -m unittest discover -s python-shiny/tests -v
```

## Run the R/Shiny model

Open `original-R/2layer.Rproj` in RStudio, or start it from an R session with:

```r
shiny::runApp("original-R")
```

The R application uses the `shiny`, `markdown`, `knitr`, and `diagram`
packages.

## Scientific baseline

The energy-budget derivation is in `original-R/doc/physics.md`. The matching
calculation is implemented in `original-R/model/rce.R`.

Atmospheric emissivity controls have a minimum value of 0.01 because a fully
transparent layer has no radiatively determined temperature and makes the
three-temperature matrix singular. Some combinations of prescribed convective
fluxes and radiative inputs are physically infeasible. The interactive controls
therefore enforce the sequential energy-flow limits
`0 <= lower flux <= surface flux <= absorbed solar radiation`; both numerical
implementations validate the same limits rather than displaying invalid
temperatures or radiation fluxes.

## Deployment history

The `original-R/rsconnect/` metadata is retained as historical provenance for
the earlier shinyapps.io deployment. It does not indicate that the corrected
local baseline has been redeployed.

## Licensing

This repository uses separate licenses for software and educational content:

- Original source code is licensed under the
  [BSD 3-Clause License](LICENSE).
- Original educational prose, exercises, equations, diagrams, figures, and
  other teaching materials are licensed under the
  [Creative Commons Attribution-ShareAlike 4.0 International License](LICENSE-CONTENT).

Third-party components retain their own licenses. See [NOTICE.md](NOTICE.md)
for the complete scope and suggested attribution.
