---
title: Kundur Two-Area System
description: The classic Kundur two-area four-machine test system for small-signal and transient stability studies
---

The Kundur two-area system is the standard benchmark for inter-area oscillation studies: two symmetric areas connected by a weak tie, each with two 900 MVA synchronous generators (11 buses, 4 machines, 60 Hz). The machine data are those of Kundur's book, with `ST1C` exciters, `PSS1A` stabilizers and `IEEEG1` steam turbine-governors. There are two dynamic data files, with and without power system stabilizers (PSS), to compare the damping of the inter-area mode.

**Repository:** [SPS-L/stepss-Kundur-Two-Area-System](https://github.com/SPS-L/stepss-Kundur-Two-Area-System)

---

## Watch it

Episode 9 of the [video series](/resources/videos/), *Inter-area Oscillations on Kundur Two-Area*, covers this page.

<div class="video-embed"><iframe src="https://www.youtube-nocookie.com/embed/w0xX8qCyXlM" title="STEPSS Episode 9: Inter-area Oscillations on Kundur Two-Area" loading="lazy" allowfullscreen allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture"></iframe></div>

## Quick Start

```python
import stepss

case = stepss.cfg()
case.addData('lf.dat')            # network and power-flow solution
case.addData('dyn.dat')           # dynamic data (dyn_noPSS.dat: without PSS)
case.addData('solveroptions.dat') # solver settings
case.addDst('disturb.dst')        # +0.5 pu load step on L9 at t = 1 s, stops at t = 60 s
case.addObs('obs.dat')            # observables to record
case.addTrj('output.trj')         # results file

sim = stepss.sim()
sim.execSim(case)
```

With `dyn.dat`, the PSS damp the oscillation between the two areas. With `dyn_noPSS.dat`, the PSS gain is zero and the oscillation grows: the run stops at about $t = 36.5$ s, when the voltage at bus 8 falls below 0.6 pu, and `execSim()` raises `RAMSESError`. The results up to that time are in `output.trj`.

The system is also included in STEPSS GUI, under **File**, then **Open Examples**.

---

## Download

The test system files are available in the [stepss-Kundur-Two-Area-System repository](https://github.com/SPS-L/stepss-Kundur-Two-Area-System).

## Citation

If you use this test system in your research, please cite the original source of the system data:

> P. Kundur, *Power System Stability and Control*, McGraw-Hill, 1994 (two-area system, Example 12.6).

## See Also

- [Test Systems](/test-systems/), the other benchmark networks
- [Eigenanalysis](/user-guide/eigenanalysis/), the modes of this system
- [IEEE ST Exciters](/models/exciters/ieee-st/#st1c) and [Stabilizers and Limiters](/models/exciters/stabilizers-limiters/#pss1a), the `ST1C` exciter and `PSS1A` stabilizer used here
- [Steam Turbine Governors](/models/governors/ieee-steam/#ieeeg1), the `IEEEG1` governor
