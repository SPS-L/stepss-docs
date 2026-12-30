---
title: Python API
description: stepss, the Python package that runs RAMSES and Helios
---

**STEPSS in Python** is the `stepss` package on PyPI, one of the platform's [two editions](/getting-started/overview/#two-editions). With it you run RAMSES dynamic simulations and Helios power flows from Python scripts, and plot the results with Matplotlib. RAMSES and Helios are installed with the package.

| Page | Covers |
|------|--------|
| [Installation](/python/installation/) | Installing stepss, choosing a version, platform prerequisites |
| [Examples](/python/examples/) | Worked simulation scripts |
| [API Reference](/python/api-reference/) | Complete reference for `cfg`, `sim`, `extractor`, `monitor` and `ssa` |
| [Helios Power-Flow API](/python/helios/) | Running AC power flows from Python with `HeliosSession` |

## Package-Level Attributes

| Attribute | Description |
|-----------|-------------|
| `stepss.__version__` | Version of the package |
| `stepss.__ramses_version__` | Version of the installed RAMSES |
| `stepss.__helios_version__` | Version of the installed Helios |
| `stepss.__url__` | Documentation URL |

## Main Classes

| Class | Description |
|-------|-------------|
| `stepss.cfg` | Defines a test case: data files, disturbance file, output files, and observables. |
| `stepss.sim` | Runs simulations. It can pause and continue a run, read values during it, and add disturbances. |
| `stepss.extractor` | Reads and plots the time series saved by a simulation. |
| `stepss.monitor` | Plots chosen quantities while a simulation runs, one panel per observable. |
| `stepss.ssa` | Module that runs the small-signal analysis, and reads and plots its results. |
| `stepss.helios.HeliosSession` | Runs AC power flows and contingency screening with Helios, and exports the results. |

Source code: [SPS-L/stepss-python-ui](https://github.com/SPS-L/stepss-python-ui)

## Watch it

Episode 8 of the [video series](/resources/videos/), *Scripting STEPSS in Python*, covers this page.

<div class="video-embed"><iframe src="https://www.youtube-nocookie.com/embed/h0oOgTH0iJE" title="STEPSS Episode 8: Scripting STEPSS in Python" loading="lazy" allowfullscreen allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture"></iframe></div>

## Next Steps

- [Quick Start](/getting-started/quickstart/), a first simulation end to end
- [Test Systems](/test-systems/), ready-to-run networks to try
