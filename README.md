# Two-Layer Atmosphere Teaching Model

This repository contains a teaching model of vertical energy transfer and
temperature in a two-layer graybody atmosphere over a blackbody surface. The
model includes solar absorption, longwave radiation, and prescribed convective
heat fluxes.

## Repository layout

- `original-R/` contains the corrected R/Shiny implementation and its teaching
  documents. It is the authoritative scientific baseline for future ports.
- `python-shiny/` will contain the future Python/Shiny implementation.

The Python version should be checked numerically against the corrected R model
before changes in presentation or behavior are introduced.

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
fluxes and radiative inputs may still be physically infeasible; a future port
should report those combinations clearly rather than displaying invalid
temperatures.

## Deployment history

The `original-R/rsconnect/` metadata is retained as historical provenance for
the earlier shinyapps.io deployment. It does not indicate that the corrected
local baseline has been redeployed.

## License

No license has been selected yet.
