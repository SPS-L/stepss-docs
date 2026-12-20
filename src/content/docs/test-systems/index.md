---
title: Test Systems
description: The five benchmark networks distributed for STEPSS, and which to pick
---

Five benchmark networks ship as ready-to-run RAMSES data sets, each in its own
repository. They are ordered here from smallest to largest, which is also the
order in which they are worth meeting.

| System | Buses | Machines | Frequency | Best for |
|--------|------:|---------:|-----------|----------|
| [5-Bus](/test-systems/5bus/) | 5 | 1 | 50 Hz | Learning the tools |
| [Kundur Two-Area](/test-systems/kundur/) | 11 | 4 | 60 Hz | Inter-area oscillations, PSS tuning |
| [Nordic](/test-systems/nordic/) | 74 | 20 | 50 Hz | Long-term voltage stability |
| [GB Network](/test-systems/gb-network/) | 87 | 36 | 50 Hz | HVDC, wide-area monitoring |
| [Victorian](/test-systems/victorian/) | 125 | 14 | 50 Hz | Fast frequency response, high renewable shares |

## Bundled with STEPSS GUI

STEPSS GUI carries four test systems, opened from **File**, then **Open Examples** (see [First Run](/gui/first-run/#start-from-a-bundled-example)): the 5-bus, Kundur and Nordic systems above, and a 6-bus microgrid.

The [6-bus microgrid](https://github.com/SPS-L/stepss-6-bus-MG) (6 buses, 2 generators, 6/11 kV) is a power-flow-only case: two lines, four transformers, loads at buses D and E, and generators at A (slack) and F. It carries no dynamic data, so it runs on **Power Flow Simulation** only. Its `6bus.svg` is the template of the [annotated one-line diagram](/user-guide/power-flow/#annotated-one-line-diagram), filled in with the solved values by every **Run power flow**.

## Which One to Start With

- **New to STEPSS**: the [5-bus system](/test-systems/5bus/) is small enough to
  trace every computation by hand while still exercising the whole workflow, from
  power flow through disturbance to trajectory extraction.
- **Small-signal and damping studies**: the
  [Kundur two-area system](/test-systems/kundur/) ships two dynamic data variants,
  with and without PSS, so the inter-area mode can be compared directly. Pair it
  with [Eigenanalysis](/user-guide/eigenanalysis/).
- **Voltage stability and long-term dynamics**: the
  [Nordic system](/test-systems/nordic/) is the IEEE PES-TR19 benchmark, with
  several operating points and a Jupyter tutorial that walks through a voltage
  collapse.
- **Converter-dominated and HVDC studies**: the
  [GB network](/test-systems/gb-network/) models its interconnections as two-port
  converters and carries ready-made disturbance templates.
- **Frequency response with high renewable shares**: the
  [Victorian system](/test-systems/victorian/) pairs 23 wind and solar plants with
  thermal and hydro units, and its scripts generate operating points across a day
  and three levels of heating electrification.

## Power-Flow Benchmarks

**MatACDC cases.** The four DC test cases published with MatACDC 1.0 (J. Beerten, KU Leuven), converted for the Helios [AC/DC converter](/user-guide/power-flow/#acdc-converters-acdc) model. Each case was converted as published, with converter stations, quadratic losses and droop, and as a lossless twin. They are power-flow cases only, with no dynamic data. MatACDC's licence forbids redistributing works derived from it without permission, so the converted case files are not distributed; the results of the published variants are listed below.

| Case | AC system | DC system | DC control |
|---|---|---|---|
| `case5_ptp` | 5-bus Stagg and El-Abiad | Point-to-point link | C1 fixed P and Q; C2 holds the DC voltage and the voltage of AC bus 3 |
| `case5_mtdc_slack` | 5-bus Stagg and El-Abiad | Three-terminal meshed grid | C2 is the DC slack |
| `case5_mtdc_droop` | 5-bus Stagg and El-Abiad | The same three-terminal grid | All three converters on DC voltage droop, zero deadband |
| `case24_mtdc` | IEEE RTS-96, three zones | A three-terminal grid joining the zones and a four-terminal meshed grid joining zones 1 and 2 | One DC slack per DC grid |

Helios reproduces MatACDC's own solution of all eight variants, published and lossless, to within $10^{-6}$ on every bus voltage and converter quantity. The converters of the published variants solve to:

| Case | Converter | PAC (MW) | QAC (Mvar) | PDC (MW) | Loss (MW) |
|---|---|---:|---:|---:|---:|
| `case5_ptp` | C1 | 60.00 | -40.00 | 58.63 | 1.29 |
| `case5_ptp` | C2 | -56.50 | 0.00 | -57.76 | 1.21 |
| `case5_mtdc_slack` | C1 | 60.00 | -40.00 | 58.63 | 1.29 |
| `case5_mtdc_slack` | C2 | -20.76 | 7.14 | -21.90 | 1.14 |
| `case5_mtdc_slack` | C3 | -35.00 | 5.00 | -36.19 | 1.17 |
| `case5_mtdc_droop` | C1 | 60.00 | -40.00 | 58.62 | 1.29 |
| `case5_mtdc_droop` | C2 | -20.76 | 7.14 | -21.90 | 1.14 |
| `case5_mtdc_droop` | C3 | -35.00 | 5.00 | -36.18 | 1.17 |
| `case24_mtdc` | C1 | -57.03 | 50.00 | -58.68 | 1.58 |
| `case24_mtdc` | C2 | -75.30 | -20.85 | -77.09 | 1.73 |
| `case24_mtdc` | C3 | 141.90 | 130.00 | 137.43 | 4.10 |
| `case24_mtdc` | C4 | -123.38 | 75.90 | -126.47 | 2.97 |
| `case24_mtdc` | C5 | 61.70 | 0.00 | 60.21 | 1.45 |
| `case24_mtdc` | C6 | 123.40 | 0.00 | 120.37 | 2.95 |
| `case24_mtdc` | C7 | -50.00 | 20.00 | -51.38 | 1.35 |

`PAC` is the active power drawn from the AC bus, `QAC` the reactive power injected into it and `PDC` the power delivered into the DC bus, as in the `ACDC` record; the loss is that of the converter itself.

To reproduce these results, convert MatACDC's own case files with the field-by-field mapping in [Importing MatACDC Cases](/user-guide/power-flow/#importing-matacdc-cases).

## Running Any of Them

All five follow the same pattern: clone the repository, then point a stepss
`cfg` at its data files.

```python
import stepss

case = stepss.cfg()
case.addData('dyn.dat')            # dynamic data
case.addData('lf.dat')             # power-flow solution
case.addData('solveroptions.dat')  # solver settings
case.addDst('disturb.dst')         # disturbance scenario
case.addObs('obs.dat')             # observables to record

sim = stepss.sim()
sim.execSim(case)
```

The exact file names differ per system; each page lists them. See
[Python API Examples](/python/examples/) for complete worked scripts, and
[Installation](/python/installation/) if stepss is not set up yet.

## Next Steps

- [Python API Examples](/python/examples/), full simulation workflows
- [Disturbances](/user-guide/disturbances/), write your own scenarios
- [Model Reference](/models/), the models these systems use
