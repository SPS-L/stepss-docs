---
title: Python API
description: stepss, the Python package that scripts RAMSES and Helios from Python
---

**STEPSS in Python** is the `stepss` package on PyPI, one of the platform's [two editions](/getting-started/overview/#two-editions). It scripts the RAMSES dynamic simulator and the Helios power flow, whose binaries it carries, and plots trajectories with Matplotlib.

| Page | Covers |
|------|--------|
| [Installation](/python/installation/) | Installing stepss, choosing a version, platform prerequisites |
| [Examples](/python/examples/) | Worked simulation scripts |
| [API Reference](/python/api-reference/) | Complete reference for `cfg`, `sim`, `extractor` and `monitor` |
| [Helios Power-Flow API](/python/helios/) | Running AC power flows from Python with `HeliosSession` |

## Package-Level Attributes

| Attribute | Description |
|-----------|-------------|
| `stepss.__version__` | Current version string |
| `stepss.__ramses_version__` | Version of the bundled RAMSES library |
| `stepss.__helios_version__` | Version of the bundled Helios library |
| `stepss.__url__` | Documentation URL |

## Main Classes

| Class | Description |
|-------|-------------|
| `stepss.cfg` | Defines a test case: data files, disturbance file, output files, observables, and runtime options. |
| `stepss.sim` | Runs simulations. Supports start/pause/continue, runtime queries, and disturbance injection. |
| `stepss.extractor` | Extracts and visualises time-series results from trajectory files produced by a simulation. |
| `stepss.monitor` | Plots chosen quantities while a simulation runs, one panel per observable. |
| `stepss.helios.HeliosSession` | Runs AC power flows with the Helios engine: load, modify with redispatch, solve, contingency screening, and file exports. |

Source code: [SPS-L/stepss-python-ui](https://github.com/SPS-L/stepss-python-ui)

## Watch it

Episode 8 of the [video series](/resources/videos/), *Scripting STEPSS in Python*, covers this page.

<div class="video-embed"><iframe src="https://www.youtube-nocookie.com/embed/h0oOgTH0iJE" title="STEPSS Episode 8: Scripting STEPSS in Python" loading="lazy" allowfullscreen allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture"></iframe></div>

## Next Steps

- [Quick Start](/getting-started/quickstart/), a first simulation end to end
- [Test Systems](/test-systems/), ready-to-run networks to try stepss against
