---
title: Test Systems
description: The five benchmark networks for STEPSS, and which to choose
---

Five benchmark networks are available as ready-to-run RAMSES data sets. If you are new to STEPSS, start with the smallest.

| System | Buses | Machines | Frequency | Best for |
|--------|------:|---------:|-----------|----------|
| [5-Bus](/test-systems/5bus/) | 5 | 1 | 50 Hz | Learning the tools |
| [Kundur Two-Area](/test-systems/kundur/) | 11 | 4 | 60 Hz | Inter-area oscillations, PSS tuning |
| [Nordic](/test-systems/nordic/) | 74 | 20 | 50 Hz | Long-term voltage stability |
| [GB Network](/test-systems/gb-network/) | 87 | 36 | 50 Hz | HVDC, wide-area monitoring |
| [Victorian](/test-systems/victorian/) | 125 | 14 | 50 Hz | Fast frequency response, high renewable shares |

## Bundled with STEPSS GUI

STEPSS GUI includes four test systems. Open them from **File**, then **Open Examples** (see [First Run](/gui/first-run/#start-from-a-bundled-example)). They are the 5-bus, Kundur and Nordic systems above, and a 6-bus microgrid.

The [6-bus microgrid](https://github.com/SPS-L/stepss-6-bus-MG) (6 buses, 2 generators, 6/11 kV) is a power-flow-only case: two lines, four transformers, loads at buses D and E, and generators at A (slack) and F. It has no dynamic data. **Run power flow** also draws its [one-line diagram](/user-guide/power-flow/#annotated-one-line-diagram) with the solved values.

## Which One to Start With

- **New to STEPSS**: the [5-bus system](/test-systems/5bus/) has one
  generator and is the quickest to run and plot.
- **Small-signal and damping studies**: the
  [Kundur two-area system](/test-systems/kundur/) has dynamic data with and
  without power system stabilizers (PSS), to compare the damping of the inter-area
  mode. See also [Eigenanalysis](/user-guide/eigenanalysis/).
- **Voltage stability and long-term dynamics**: the
  [Nordic system](/test-systems/nordic/) is a benchmark of the IEEE PES-TR19
  report. It has several operating points, one of which leads to a voltage collapse
  after a line trip.
- **Converter-dominated and HVDC studies**: the
  [GB network](/test-systems/gb-network/) has five HVDC links.
- **Frequency response with high renewable shares**: the
  [Victorian system](/test-systems/victorian/) has 23 wind and solar plants
  beside thermal and hydro units. Its scripts create further operating points.

## Power-Flow Benchmarks

**MatACDC cases.** The four DC test cases published with MatACDC 1.0 (J. Beerten, KU Leuven), solved with the Helios [AC/DC converter](/user-guide/power-flow/#acdc-converters-acdc) model. They have no dynamic data. The MatACDC licence does not allow the converted files to be distributed. To create them yourself, convert the MatACDC case files as described in [Importing MatACDC Cases](/user-guide/power-flow/#importing-matacdc-cases), and compare your results with the ones below.

| Case | AC system | DC system | DC control |
|---|---|---|---|
| `case5_ptp` | 5-bus Stagg and El-Abiad | Point-to-point link | C1 fixed P and Q; C2 holds the DC voltage and the voltage of AC bus 3 |
| `case5_mtdc_slack` | 5-bus Stagg and El-Abiad | Three-terminal meshed grid | C2 is the DC slack |
| `case5_mtdc_droop` | 5-bus Stagg and El-Abiad | The same three-terminal grid | All three converters on DC voltage droop, zero deadband |
| `case24_mtdc` | IEEE RTS-96, three zones | A three-terminal grid joining the zones and a four-terminal meshed grid joining zones 1 and 2 | One DC slack per DC grid |

The Helios results agree with those of MatACDC to within $10^{-6}$ for every bus voltage and converter quantity:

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

## Running Any of Them

Download the repository of the system, then add its files to a `stepss.cfg` case. For
the Kundur system:

```python
import stepss

case = stepss.cfg()
case.addData('dyn.dat')            # dynamic data
case.addData('lf.dat')             # network and power-flow solution
case.addData('solveroptions.dat')  # solver settings
case.addDst('disturb.dst')         # disturbance scenario
case.addObs('obs.dat')             # observables to record
case.addTrj('output.trj')          # results file

sim = stepss.sim()
sim.execSim(case)
```

The file names differ for each system and are given on its page. To install stepss, see
[Installation](/python/installation/).

## Next Steps

- [Python API Examples](/python/examples/), complete scripts, with plots of the results
- [Disturbances](/user-guide/disturbances/), write your own scenarios
- [Model Reference](/models/), the dynamic models used in these systems
