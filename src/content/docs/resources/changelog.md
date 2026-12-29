---
title: Changelog
description: What changed in each version of STEPSS GUI and the Python package
tableOfContents:
  maxHeadingLevel: 2
---

STEPSS GUI and the Python package `stepss` have the same version. See [Updating](/getting-started/updating/) to install the newest version. Versions without a change that you would notice are left out.

If you compile your own models, compile them again after every update.

## 4.7.2

*2026-12-29*

### STEPSS GUI

- Open the changelog on the website, and announce each release to it

### Helios 1.7.3

Helios 1.7.3 says why a data file does not load. Results do not change.

- When a data file is refused, the message now names the record and the error after the file name, for example `cannot open data file 'lf.dat': LTC-V 'T1' expected 7 fields, got 9`. Before, it said only that the file could not be opened, as if the file were missing.

## 4.7.1

*2026-12-29*

- Pop-up labels are shown again. The label on a curve gives the time and the value under the mouse.
- The notice of a new version stays until you dismiss it.
- On the Codegen tab, **Display loaded files** is now **Display generated files**.

## 4.7

*2026-12-27*

No change in the simulations. The version after 4.06 is 4.7.

## 4.06

*2026-12-27*

**Results that change**

- Runs with the BD method that are paused, for example with `contSim` in Python, or that contain a record such as `LFRESV`, `JAC` or `EIG`. The step after the pause was wrong.
- Runs with the BD method in which the solver reduces the step because of a limit cycle.
- `CONTINUE SOLVER` at the same time as a disturbance.
- `VFAULT`: the voltage is within 0.5 % of the target from the first step of the fault.
- `TRANSFO` open at its origin, with a nonzero `B2` and a ratio other than 100 %.
- `NRTP` with two different transfer admittances, or with a nonzero `GSI` or `GSJ`.
- Branches open at one end, with `$NET_FREQ_UPD T` or in a `SUBNET`.

**Other changes**

- `VFAULT` reaches targets that used to stop the run, and several can follow each other in one run.
- A `VFAULT` with an unknown bus or a target that is not valid is refused.

## 4.05.1

*2026-12-27*

- Helios ignores the text after the semicolon of a record, as RAMSES does. Put each record on a line of its own: a second record on the same line is not read, and Helios warns about it.

## 4.05

*2026-12-25*

**Results that change**

- `LOAD` with a nonzero `DP` or `DQ`: after the load recovers, its sensitivity to frequency is half of what it was. If you tuned `DP` or `DQ` with an earlier version, check the values.
- `vfd_load` with a nonzero `Vinit`: the load starts in steady state.
- Powers reported for impedance loads with `$NET_FREQ_UPD T`.
- Trips by `line_prot` and `injprot` that split the system.
- `CHGPRM` ramps, when the solver repeats the last step of the ramp.
- Repeated `TRANSFO` records, as in the files that Helios exports.
- Runs with several threads and several discrete controllers.

**Other changes**

- A `LOAD` record accepts four optional values that set the limits of its recovery. See [Load models](/models/injectors/loads/).
- RAMSES warns when the power flow leaves a large unexplained power at a bus, usually because a generator record is missing or wrong.
- A `TRANSFO` record that reuses the name of another branch is refused, and so is a DC bus that nothing feeds.
- `DIST_TRANSFO` is removed. Use `BUS`, `TRANSFO`, `SHUNT` and `LFRESV` records.
- On Windows, compiling your own models uses the MSYS2 UCRT64 packages. See [Installation](/getting-started/installation/).
- Python: `ssa.run()` keeps the state matrix of each analysis. Comparing two analyses could show the matrix of the second for both.

## 4.04.1

*2026-12-25*

- On Windows, CODEGEN could write an empty `.f90` file. If you generated models with an earlier version, check that their `.f90` files are not empty.
- Models compile with MSYS2 UCRT64.

## 4.04

*2026-12-24*

- STEPSS asks before a run replaces a file that was not written in the same session, and extracting curves never overwrites a file.
- A run that stops on wrong data always reports it, with the device or the record and the reason.
- A record type in the wrong letter case, such as `line` for `LINE`, stops the run. It used to be skipped.
- DC buses count towards the 1000-bus limit of the free version.
- A run with more threads than the computer has cores no longer hangs.
- Several `JAC` or `EIG` records in one case each write their own files.

## 4.03

*2026-12-24*

- Flows of the internal links of a `SUBNET` are reported correctly, as zero.
- `getBranchPow` returns MW and Mvar also with your own compiled models.

## 4.02

*2026-12-23*

**Check your Python scripts**

- `getBranchPow` returns MW and Mvar. It used to return per unit, so remove any multiplication by the base power.

**Other changes**

- STEPSS asks before it overwrites any file, and keeps its own files out of the working folder.
- Powers and flows of branches, machines and injectors in a `SUBNET` are reported on the right base. Machine powers could also be wrong in networks of more than 500 buses.
- Reading an observable of a discrete controller that has none no longer closes Python.
- An injector on a bus with zero voltage no longer takes other equipment out of service.
- `INDMACH2` has one more observable, the load torque `Tm`.
- Large cases need much less memory.

## 4.01

*2026-12-23*

**Results that change**

- `INDMACH2`: the inertia `H` of the data was ignored. Every case with this model changes.
- `HVDC_LCC`: the case starts in steady state when the inverter voltage is not 1 pu.

**Other changes**

- `$SCHEME IN` is removed. Use `$SCHEME DE`, which gives the same results as before.
- A disturbance that is refused stops the run, with the time, the record and the reason.
- A branch that joins two `SUBNET`s, or a bus in two of them, is refused.
- `CHGPRM` works on the saturation data of `GENERIC2` and on the rating of `INDMACH1` and `INDMACH2`.
- The Hydro-Québec models are removed.
- A power flow or small-signal run that would replace a loaded file is refused.
- Python: `endSim()` no longer raises an error when no simulation is paused.

## 4.00.2

*2026-12-23*

- On macOS, models compile when STEPSS is started from Finder.
- A comment that contains `%data` no longer breaks a CODEGEN model. If your model has such a comment, generate it again.

## 4.00.1

*2026-12-18*

- Your own stabilizer and limiter models (`pss`, `oel`, `uel`, `scl`) can be compiled.

## 4.00

*2026-12-18*

**Convert your data files**

- Many exciter and governor models are replaced by the models of IEEE Std 421.5-2016 and the IEEE PES-TR1 report. RAMSES refuses the old names and says what to use instead. See [Migrating to 4.00](/resources/migrating-4-00/).

**New**

- [Exciters](/models/exciters/): `DC1C` to `DC4C`, `AC1C` to `AC11C` and `ST1C` to `ST10C`.
- [Stabilizers and limiters](/models/exciters/stabilizers-limiters/) as separate models, on the `PSS`, `OEL`, `UEL` and `SCL` lines of a `SYNC_MACH` record.
- [Governors](/models/governors/) for steam, gas and hydro units.
- CODEGEN has new model types for stabilizers and limiters, and [new blocks](/developer/codegen-blocks/): `washout`, `tf1p1zlim`, `pidlim`, `pidlim2`, `backlash` and `pwlin3` to `pwlin10`.
- The Kundur, Nordic and 5-bus examples use the new models.

**Results that change**

- Machines with a converted model change very little. So does any model with limits, near its limits.

**Other changes**

- `GENERIC1` and `AVR_DG` start in steady state when the stabilizer gain is zero.
- Small-signal analysis no longer refuses some correct cases with fast exciters.
- The CODEGEN block `pictlieee` is removed. Use `pidlim` or `pictllim`.

## 3.88

*2026-12-14*

- The damping coefficient `D` of the synchronous machine acts on its speed relative to its island, in both reference frames. Results with `$OMEGA_REF SYN` change when `D` is not zero.
- Small-signal analysis and `JAC` work with both `$OMEGA_REF SYN` and `$OMEGA_REF COI`.
- Python: `ssa.run()` keeps the reference frame of the case.

## 3.87

*2026-12-06*

- The observable `ED` of synchronous machines with a q1 winding is corrected.
- Python: `getSync` gives the curves `EQ` and `ED`.

## 3.86.1

*2026-12-06*

- The labels of the curves `SSC`, `SEQ` and `SED` are corrected.

## 3.86

*2026-12-03*

- Simulations run faster on network drives.
- A `LINE` between two DC buses uses only its resistance.

## 3.85.2

*2026-11-23*

- Python: `HeliosSession` gives the results of AC/DC converters and DC buses.

## 3.85

*2026-11-20*

- A simulation that stops early because it diverges is reported as failed, not as finished. In Python it raises an error.
- `HVDC_LCC` links start in steady state.

## 3.84

*2026-11-09*

- With `$NET_FREQ_UPD T`, line and transformer reactances follow the frequency in the right direction, and branch flows match the network solution. Results with this setting change.
- `WT3` and `WT4` start in steady state and run through a solid fault.
- `$PLOT_STEP 0` no longer crashes the simulation.

## 3.83.1

*2026-11-02*

- CODEGEN models that use `tf1p2lim` or `tf1p2limr` compile again.

## 3.83

*2026-09-29*

- `GFOL` converters at zero reactive power no longer slow down the simulation after a disturbance.

## 3.82

*2026-09-22*

- The macOS application is signed and notarized.

## 3.81.1

*2026-08-25*

- Python: `stepss.ssa` runs, plots, saves and opens small-signal analyses.

## 3.80.1

*2026-08-22*

- The eigenvalue plot has an adjustable damping line.

## 3.80

*2026-08-22*

- Small-signal analysis accepts models with a time constant of zero, such as `TR = 0` in an exciter.

## 3.79

*2026-08-21*

- An `EIG` record takes only a name. Remove any other values from your disturbance files.
- Small-signal results contain every mode, and you choose which ones to see in the results window.

## 3.78

*2026-08-20*

- A run whose disturbance file has no end is refused before it starts.
- Every example has a one-line diagram.

## 3.77.1

*2026-08-20*

- Python: `stepss.monitor` plots a running simulation.

## 3.77

*2026-08-19*

- STEPSS draws its own curves, during and after a simulation. Gnuplot is no longer needed.

## 3.76

*2026-08-18*

- New models: the `AVR_DG` exciter and the `HYDRO_DG` governor.

## 3.75

*2026-08-17*

- `$BASE_MDL` is removed. Delete this line from your settings files.
- Python: `load_MDL`, `unload_MDL` and `get_MDL_no` are removed.

## 3.74.14

*2026-08-16*

- **File**, then **Open Examples** opens the examples that come with STEPSS.

## 3.74.13

*2026-08-16*

- A small-signal analysis can be saved to one file and opened later.

## 3.74.8

*2026-08-15*

- STEPSS has installers for Windows, macOS, and Debian and Ubuntu.

## 3.59

*2026-08-12*

- The Python package is installed with `pip install stepss`.

## 3.58

*2026-08-11*

- The exciters `GENERIC3` and `GENERIC4` are replaced by one model.
