---
title: Changelog
description: What changed in each version of STEPSS GUI and the Python package
tableOfContents:
  maxHeadingLevel: 2
---

STEPSS GUI and the Python package `stepss` have the same version. See [Updating](/getting-started/updating/) to install the newest version. Versions without a change that you would notice are left out.

If you compile your own models, compile them again after every update.

## 4.7.3

*2026-12-29*

- The Python package tells you when there is a new version. The notice appears the first time you use RAMSES or Helios in a Python session, with links to the update instructions and to this page. To turn it off, set the environment variable `STEPSS_NO_UPDATE_CHECK` to `1`.
- STEPSS GUI has no changes in this version.

## 4.7.2

*2026-12-29*

- When Helios refuses a data file, the message names the record at fault and the error. It used to say only that the file could not be opened.
- In STEPSS GUI, **Help**, then **Changelog** opens this page.

## 4.7.1

*2026-12-29*

- STEPSS GUI shows its pop-up help labels again. In a curve window, the label gives the time and the value under the mouse.
- The notice of a new version in STEPSS GUI stays until you dismiss it, and has a button that opens the update instructions.
- On the Codegen tab, the button **Display loaded files** is now called **Display generated files**.

## 4.7

*2026-12-27*

- Simulations give the same results as in 4.06, the version before this one.

## 4.06

*2026-12-27*

**Results that change**

- Simulations with the `BD` integration method gave a wrong step after every pause, for example with `contSim` or `stepss.monitor` in Python. The same happened after a `CONTINUE DISPLAY`, `LFRESV`, `JAC` or `EIG` record, or a repeated `CONTINUE SOLVER`, in the disturbance file. If you have such a case, run it again.
- The same error could occur in a `BD` simulation without a pause, when the solver had to shorten a step because limits or controllers kept switching back and forth. In the Nordic example, the voltage collapse moves from 163.14 s to 162.90 s.
- A `CONTINUE SOLVER` record placed after a disturbance at the same time made the results around that disturbance wrong. The order of the two records no longer matters.
- The `VFAULT` disturbance, a fault defined by the voltage it leaves at the bus, now gives that voltage within 0.5 % at the first step of the fault. Results of earlier runs with `VFAULT` change slightly.
- A transformer (`TRANSFO`) that is open at its first bus had a wrong reactive power when its data have a nonzero `B2` and a ratio other than 100 %.
- A non-reciprocal two-port (`NRTP`) was simulated with the same admittance in both directions, and its shunt conductances `GSI` and `GSJ` were ignored. All its data are now used.
- With `$NET_FREQ_UPD T`, which makes the network reactances follow the frequency, the charging of a line or transformer open at one end was partly computed at nominal frequency. It now follows the frequency too.
- A case with `SUBNET` records (parts of the network with their own base power) could start from wrong powers when a line or transformer was open at its first bus.

**Other changes**

- `VFAULT` works for many voltages that used to stop the simulation, and you can apply several in one simulation, each after the `CLEAR` of the one before.
- A `VFAULT` stops the simulation with a message when the bus does not exist, or when the voltage is missing, negative or not below the present voltage of the bus.

## 4.05.1

*2026-12-27*

- Helios ignores any text after the semicolon that ends a record, as RAMSES does. It used to read a remark there as the start of another record, and could lose the record on the next line.
- A second record on the same line is therefore no longer read, and Helios warns about it. Put each record on a line of its own.

## 4.05

*2026-12-25*

**Results that change**

- The `LOAD` model applied its frequency sensitivities `DP` and `DQ` twice once the load had recovered. The load now gives about half the damping it gave before, so a case that relied on it can become unstable. If you tuned `DP` or `DQ` with an earlier version, tune them again.
- The `vfd_load` model with a nonzero `Vinit` did not start at its power-flow power, so the system moved without any disturbance. It now starts in steady state.
- With `$NET_FREQ_UPD T`, the reported powers of constant-impedance loads left out the effect of frequency. They now agree with the network flows.
- When the protections `line_prot` (lines) or `injprot` (injectors) split the system, all parts kept the same average frequency. Each part now has its own, and equipment left without a source is taken out of service.
- A parameter ramped with `CHGPRM` could jump to its final value near the end of the ramp. It now follows the ramp to the end.
- A second `TRANSFO` record for the same transformer, as in the operating-point files that Helios exports, changed another branch instead. It now updates the transformer it names. Run again any case that loads such a file.
- Operating points exported during a simulation with `LFRESV` lost the `B2` and the open breakers of the transformers. If you start simulations from such a file, export it again.
- Simulations with several threads could stop or give another result when two protections or other discrete controllers acted in the same step. The result no longer depends on the number of threads.

**Other changes**

- A `LOAD` record accepts four optional values that set the limits of its recovery. Records without them work as before. See [Load models](/models/injectors/loads/).
- RAMSES warns when a bus has a large power that no device explains. This usually means that a generator record is missing or wrong.
- A `TRANSFO` record that reuses the name of another branch stops the simulation with a message, and so does a DC bus that nothing feeds.
- The `DIST_TRANSFO` record is removed. Use `BUS`, `TRANSFO`, `SHUNT` and `LFRESV` records instead.
- To compile your own models on a new Windows computer, install the MSYS2 UCRT64 packages. See [Installation](/getting-started/installation/).
- In Python, comparing two analyses made with `ssa.run()` could show the state matrix of the second for both. Each result now keeps its own.

## 4.04.1

*2026-12-25*

- On Windows, CODEGEN could write an empty `.f90` file without an error. If you generated models with an earlier version, check that their `.f90` files are not empty.
- On Windows, STEPSS GUI compiles your own models with the MSYS2 UCRT64 packages. An existing MINGW64 installation still works.

## 4.04

*2026-12-24*

- STEPSS GUI asks before a simulation replaces results that it did not write since you opened it. Extracting curves never overwrites an earlier file.
- A simulation that stops because of wrong data always says so, and names the device or the record and the reason. Before, it could look successful.
- A record type written in the wrong letter case, such as `line` for `LINE`, stops the simulation with a message. RAMSES used to skip the record without telling you.
- If one of your own models stops with a message about its observables, it writes more of them than it declares. Correct the number in the model.
- DC buses now count towards the 1000-bus limit of the free version.
- A simulation with more threads than the computer has cores no longer hangs.
- When a disturbance file has several `JAC` or `EIG` records at the same time, each writes its own files. Before, only the last name was used.

## 4.03

*2026-12-24*

- A `SUBNET` connected to the rest of the network at several buses gets internal links between them, which carry no power. Their reported flows were meaningless and are now zero.
- `getBranchPow` in Python returns MW and Mvar also when you use a library with your own compiled models. Remove any multiplication by the base power from your scripts.

## 4.02

*2026-12-23*

**Check your Python scripts**

- `getBranchPow` returns the branch flows in MW and Mvar. It used to return per unit, so remove any multiplication by the base power from your scripts.

**Other changes**

- In cases with `SUBNET` records, powers read from Python during a simulation or shown in the run-time curves could be scaled wrongly. The recorded trajectories were right.
- In networks of more than 500 buses, machine powers read from Python during a simulation could be wrong, also without a `SUBNET`.
- Recording the motor model `INDMACH2` replaced the first value of the next recorded device. If you recorded such motors, run the case again. The model also has a new observable, the load torque `Tm`.
- An injector at a bus whose initial voltage is zero could take another machine or injector out of service. Only the injector itself is now disconnected.
- Reading an observable from a discrete controller that has none, such as a tap changer, no longer closes Python. It gives an error.
- STEPSS GUI asks before it overwrites any file, and no longer writes its own working files next to your data.
- Large cases need much less memory.

## 4.01

*2026-12-23*

**Results that change**

- The motor model `INDMACH2` ignored the inertia `H` in its data and used a value close to zero. Run again every case with this model.
- The HVDC link model `HVDC_LCC` did not start in steady state when the voltage at its inverter was not 1 pu. It now does.

**Other changes**

- The setting `$SCHEME IN` is removed and stops the simulation. Delete the line or write `$SCHEME DE`. Results with `DE` do not change.
- A disturbance that cannot be applied stops the simulation, with its time, the record and the reason.
- A branch that joins two `SUBNET`s, or a bus listed in two of them, is refused when the data are read.
- `CHGPRM` now has the right effect on the saturation data of the exciter `GENERIC2` and on the rating `SNOM` of the motors `INDMACH1` and `INDMACH2`.
- STEPSS GUI refuses a power flow or a small-signal analysis that would replace one of the loaded files.
- In Python, `endSim()` no longer raises an error when no simulation is paused.

## 4.00.2

*2026-12-23*

- On macOS, your own models compile also when you start STEPSS from Finder. It used to report that the compiler was not found.
- After a simulation that fails, STEPSS GUI no longer offers the curves of the previous one.
- A comment with the word `%data` in a CODEGEN model shifted all its parameters without a message. If one of your models has such a comment, generate and compile it again.

## 4.00.1

*2026-12-18*

- STEPSS GUI can compile your own stabilizer and limiter models (types `pss`, `oel`, `uel` and `scl`).

## 4.00

*2026-12-18*

**Change your data files**

- Many exciter and governor models are replaced by the models of IEEE Std 421.5-2016 and the IEEE PES-TR1 report. RAMSES refuses the old names and says what to use instead. See [Migrating to 4.00](/resources/migrating-4-00/).
- The exciter `DC3A` keeps its name, but its data have a new order and one value less, so a line written for an earlier version no longer works. Rewrite it as shown in [Migrating to 4.00](/resources/migrating-4-00/#dc3a).
- The CODEGEN block `pictlieee` is removed. Use `pidlim` or `pictllim` in your own models.

**New**

- [Exciters](/models/exciters/) of IEEE Std 421.5-2016: `DC1C`, `DC2C`, `DC4C`, `AC1C` to `AC11C` and `ST1C` to `ST10C`.
- [Stabilizers and limiters](/models/exciters/stabilizers-limiters/) are models of their own, which you add to a machine with the `PSS`, `OEL`, `UEL` and `SCL` lines of its `SYNC_MACH` record.
- [Governors](/models/governors/) of the PES-TR1 report for steam, gas and hydro units.
- CODEGEN can generate stabilizer and limiter models, and has [new blocks](/developer/codegen-blocks/): `washout`, `tf1p1zlim`, `pidlim`, `pidlim2`, `backlash` and `pwlin3` to `pwlin10`.
- The Kundur, Nordic and 5-bus examples use the new models.

**Results that change**

- A machine converted to the new models, with the data given in the migration page, behaves almost as before. Models with limits can behave slightly differently when a limit is reached.
- The hydro governor `HYGOV` follows the PES-TR1 report. Its turbine damping `Dturb` had the wrong sign and reduced the damping instead of adding to it.
- The diesel governor `DEGOV1` gave a wrong response when both `T1` and `T2` are nonzero.
- The undervoltage protection `UVPROT` could trip another device instead of the machine in its record.
- The injector protection `injprot` waited 1 s before a trip, whatever delay its record gave. It now uses the delay `T_trip`.
- The phase-shifting transformer control `PST` always controlled the flow in the transformer itself. It now controls the branch named in its record.
- The exciters `GENERIC1` and `AVR_DG` with a stabilizer gain of zero, and `GENERIC2` with a speed stabilizer, did not start in steady state. They now do.

**Other changes**

- Small-signal analysis no longer refuses some correct cases with fast exciters.
- In Python, `execSim()` with a new case while another one is paused runs the new case. It used to continue the paused one.

## 3.88.1

*2026-12-16*

- The data file that Helios exports after a power flow, for example with `write_dump` in Python, turned generators with constant reactive power into voltage-controlled ones. If you use such a file as input, export it again.

## 3.88

*2026-12-14*

- With `$OMEGA_REF SYN`, the damping coefficient `D` of a synchronous machine now acts on its speed relative to the average speed of its island, as it already did with `$OMEGA_REF COI`. Results with `SYN` change when `D` is not zero.
- Small-signal analysis and the export of the Jacobian matrix (`JAC`) work with both reference frames. They used to need `$OMEGA_REF SYN`.
- In Python, `ssa.run()` uses the reference frame set in your case. It used to switch the analysis to `SYN`.
- The exported Jacobian matrix has one more row and column for each island. If you read these files with a script, take the size of the matrix from the files.

## 3.87

*2026-12-06*

- The observable `ED` of a synchronous machine, its d-axis transient emf, had a wrong value when the machine has a q1 winding. Run the case again if you use this curve; the other results do not change.
- In Python, `getSync` also gives the curves `EQ` and `ED`, the transient emfs of the machine.

## 3.86.1

*2026-12-06*

- The curve `SSC` was labelled as a speed, but it is the deviation of the average speed of the system from nominal, in pu. The frequency is the nominal frequency times (1 + `SSC`).
- The curves `SEQ` and `SED` are now labelled as what they are, the transient emfs of the machine. The values of the curves do not change.

## 3.86

*2026-12-03*

- Simulations no longer check the working folder at every step, so they run faster on a network drive.
- A `LINE` between two DC buses uses only its resistance. A nonzero `X` or `WC2` in its record used to change the DC flows, so results change for such lines.

## 3.85.2

*2026-11-23*

- In Python, `HeliosSession` gives the power-flow results of [AC/DC converters](/python/helios/#acdc-converters) and DC buses.

## 3.85.1

*2026-11-23*

- Helios solves power flows of networks with DC grids. Declare the DC buses with `BUSDC` records and the converters with [`ACDC` records](/user-guide/power-flow/#acdc-converters-acdc).

## 3.85

*2026-11-20*

- A simulation that stops early because it diverges is reported as failed. It used to be reported as finished. In Python, `execSim` and `contSim` raise an error.
- The HVDC link model `HVDC_LCC` could drift slowly without any disturbance. It now starts in steady state.

## 3.84

*2026-11-09*

- With `$NET_FREQ_UPD T`, the reactances of lines and transformers changed in the wrong direction when the frequency moved, and the reported branch flows did not match the network. Run again the cases that use this setting.
- The wind turbine models `WT3` and `WT4` start in steady state, and a simulation with them no longer stops at a solid short-circuit.
- The setting `$PLOT_STEP 0`, which records every time step, could crash the simulation on Windows and Linux. It now works.

## 3.83.1

*2026-11-02*

- CODEGEN models that use the blocks `tf1p2lim` or `tf1p2limr` can be generated and compiled again.

## 3.83

*2026-09-29*

- Grid-following converters (`GFOL`) at zero reactive power made the simulation very slow after a disturbance. They no longer do.
- A `GFOL` converter with `Trlim` below 0.001 s, which turns off its rate limiter, no longer stops the simulation at the start.

## 3.82

*2026-09-22*

- The macOS application is signed and notarized by Apple.
- Valid licence keys given with `$LICENSE` were rejected, so the 1000-bus limit stayed in force. They are now accepted.

## 3.81.2

*2026-08-23*

- STEPSS GUI no longer opens small-signal archives (`.ssa`) saved with a version before 3.79. Run the analysis again to see its results.

## 3.81.1

*2026-08-25*

- The new Python module `stepss.ssa` runs small-signal analyses, plots their results, and saves and opens them.

## 3.80.1

*2026-08-22*

- The eigenvalue plot of STEPSS GUI has one damping line, and you can set its damping ratio.

## 3.80

*2026-08-22*

- Small-signal analysis works with models that have a time constant of zero, such as `TR = 0` in an exciter. It used to fail with these data.

## 3.79

*2026-08-21*

- The `EIG` record, which runs a small-signal analysis, takes only a name. Remove any other values from it in your disturbance files, or the simulation stops.
- Small-signal results contain every mode. You choose which ones to see in the results window, without running the analysis again.

## 3.78

*2026-08-20*

- A simulation whose disturbance file has no `STOP` record is refused before it starts, with a message.
- Every example has a one-line diagram.

## 3.77.1

*2026-08-20*

- In Python, `stepss.monitor` plots the quantities you choose while a simulation runs.

## 3.77

*2026-08-19*

- STEPSS GUI draws the curves itself, during and after a simulation. You no longer need Gnuplot.

## 3.76

*2026-08-18*

- Two new models for distributed generation: the exciter `AVR_DG`, which also controls reactive power, and the hydro governor `HYDRO_DG`, which holds the active power constant.

## 3.75.2

*2026-08-18*

- STEPSS GUI can show the results of a power flow on a [one-line diagram](/user-guide/power-flow/#annotated-one-line-diagram) of your network.

## 3.75

*2026-08-17*

- The setting `$BASE_MDL`, which loaded models from a separate library, is removed. Delete this line from your settings files, because a long path in it stops the simulation. Compile your own models into STEPSS instead.
- In Python, the methods `load_MDL`, `unload_MDL` and `get_MDL_no` are removed.

## 3.74.14

*2026-08-16*

- **File**, then **Open Examples** in STEPSS GUI opens the example systems that come with it.

## 3.74.13

*2026-08-16*

- STEPSS GUI can save a small-signal analysis to one file and open it later.

## 3.74.8

*2026-08-15*

- STEPSS GUI has installers for Windows, macOS, and Debian and Ubuntu.

## 3.73

*2026-08-13*

- STEPSS GUI shows the results of a small-signal analysis in a window of its own.

## 3.72

*2026-08-13*

- RAMSES performs [small-signal analysis](/user-guide/eigenanalysis/), which gives the eigenvalues of the system at a chosen time. Run it from STEPSS GUI, or with an `EIG` record in the disturbance file.

## 3.59

*2026-08-12*

- The Python package is now called `stepss`. Install it with `pip install stepss`.

## 3.58

*2026-08-11*

- The exciters `GENERIC3` and `GENERIC4` were the same model and are now called `GENERIC`. Change the name in your data files; the data stay the same. Version 4.00 replaces `GENERIC` too, see [Migrating to 4.00](/resources/migrating-4-00/).
