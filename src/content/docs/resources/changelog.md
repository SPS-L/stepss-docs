---
title: Changelog
description: What changed in each version of STEPSS
tableOfContents:
  maxHeadingLevel: 2
---

What changed in each version of STEPSS GUI and in the engines it contains, newest first, from version 4.00. The versions before it are in [Changelog 3.x](/resources/changelog-3/). [Updating](/getting-started/updating/) explains how to install the newest version, and [Releases](/resources/releases/) what the version numbers mean.

## 4.7.1

*2026-12-29*

### STEPSS GUI

- Pop-up labels are shown again, with shorter texts. The label on a curve gives the time and the value under the mouse.
- The notice of a new version stays until you dismiss it, and opens the page that explains how to update.
- When Helios refuses a data file and gives the reason, STEPSS shows it.
- Saving an archive of a small-signal analysis reports a missing results file as missing.
- On the Codegen tab, **Display loaded files** is now **Display generated files**.

## 4.7

*2026-12-27*

### STEPSS GUI

- Engine versions are read as whole numbers, so 4.10 is newer than 4.9.

### RAMSES 4.7

RAMSES 4.7 changes the way versions are numbered. **The simulation engine is the same as in 4.06: no model, solver or file format changes, and results do not change.**

**One version number everywhere**

- RAMSES versions are now `MAJOR.MINOR` without leading zeros. The release after 4.06 is 4.7, and 4.10 will come after 4.9.
- PyPI removes leading zeros, so the `stepss` Python package appeared there as 4.6 while the STEPSS GUI and the other packages showed 4.06. From 4.7 on, the number is the same everywhere.
- The earlier releases keep their names: `stepss` 4.0 to 4.6 on PyPI are the releases 4.00 to 4.06.
- The startup banner prints the version as `4.7`.

The numbering is explained at [stepss.sps-lab.org/resources/releases/](/resources/releases/).

## 4.06

*2026-12-27*

### RAMSES 4.06

RAMSES 4.06 corrects faults that gave wrong results, most of them without a message: pauses with the BD method, `VFAULT`, branches open at one end, and `NRTP` branches. **Some results change; the first section says for which cases.**

**Results that change**

- **BD runs with a pause, or with a record that changes nothing.** The step after a pause, a repeated `CONTINUE SOLVER`, a `CONTINUE DISPLAY`, an `LFRESV`, a `JAC` or an `EIG` record moved the states by only about 2/3 of the right amount. This affects `contSim` and `monitor.run` in the `stepss` Python package, which pause the run. On the Kundur system, a pause every 1 s changed the voltages by about 7e-4 pu, and a pause at every step by up to 0.14 pu; a smaller time step did not remove the error. With every pause at the end of a full step and without latency, the run is now identical to the one without pauses.
- **BD runs in which the solver meets a limit cycle and reduces the step.** They contained the same error, also without a pause. In the Nordic example, the voltage collapse moves from 163.14 to 162.90 s.
- **`CONTINUE SOLVER` listed after a disturbance at the same time.** It cancelled the restart of the integration after the disturbance. The restart now always takes place.
- **BD runs with equal minimum and maximum steps.** The Jacobians are now rebuilt when BD takes over after a restart, which can change the results slightly.
- **`VFAULT`.** The voltage is now within 0.5 % of the target at the end of the first step of the fault.
- **`TRANSFO` open at its origin**, with `B2` different from zero and a ratio different from 100 %. `B2` is now divided by the square of the ratio. With `B2` = 3 % on 1000 MVA and a ratio of 110 % the error was 5.1 Mvar. A case that starts in this state also gets a different automatic `M_` load.
- **`NRTP`** whose two transfer admittances differ, or with `GSI` or `GSJ` different from zero. Both directions and the shunt conductances are now used.
- **`$NET_FREQ_UPD T`.** The elements of a branch open at one end follow the speed of the energized end, and an `NRTP` keeps its nominal admittances. With `F`, the default, nothing changes here.
- **A case with a `SUBNET` and a branch open at its origin.** The initial powers are now on the correct base.

If you compare against stored results of an earlier version, expect small differences in the BD cases above and store them again.

**`VFAULT`**

- Targets that used to stop the run, such as `VFAULT BUS 1044 0.5` on the Nordic system, are now reached. If a target cannot be reached, the run stops with the reason.
- A target of at most 0.005 pu is a short circuit at the named bus.
- Several `VFAULT` can follow each other in one run, each after the `CLEAR` of the one before.
- `CLEAR` removes the fault only at the bus it names.
- A `VFAULT` at a bus without voltage has no effect and writes a message.

**Records that are now refused**

- A `VFAULT` at an unknown bus, or with a target that is missing, negative or not below the present voltage.
- A second `VFAULT` before the `CLEAR` of the first.

**Known limitation**

- With latency on (a latency tolerance above 0; it is off by default), a pause can still change the results, because it wakes the latent devices.

**Compiling your own models**

- **Rebuild your own models with the 4.06 kit**, as for every new version.

## 4.05.1

*2026-12-27*

### Helios 1.7.2

Helios 1.7.2 reads the end of a record as RAMSES does, so that both programs read the same data from one file.

**Data that is now read differently**

- Text after the semicolon of a record is ignored, up to the end of the line. Before, Helios read it as the start of another record.
- **A second record on the same line is therefore not read.** Helios warns, with the file name and the line number, when the ignored text contains another semicolon. If you see this warning, put each record on a line of its own.

Files with one record per line give the same results as before.

## 4.05

*2026-12-25*

### RAMSES 4.05

RAMSES 4.05 corrects several cases that gave wrong results without a message, and lets you set the limits of the recovery of a `LOAD`. **Some results change; the first section says for which cases.**

**Results that change**

- **`LOAD` with a nonzero `DP` or `DQ`.** The frequency factor was applied twice, so once the load had recovered, its sensitivity to frequency was about twice `DP` and `DQ`. It is now applied once. The damping these loads give after recovery is about half of what it was, so a case that was stable only because of it can become unstable, and the eigenvalues of such a case change. **If you tuned `DP` or `DQ` on an earlier version against the slow response, about twice the value gives that response again;** the response just after a frequency change is then twice as strong. With `DP` and `DQ` at zero, the results are identical.
- **`vfd_load` with a nonzero `Vinit`.** The load did not start at its load-flow power, so the system moved without any disturbance. It now starts in steady state. With `Vinit` at zero, or equal to the initial voltage of the bus, the results do not change.
- **Impedance loads with `$NET_FREQ_UPD T`.** The reported `P` and `Q` of impedance loads, the automatic `M_` loads included, now include the effect of frequency, as the network solution does; the other results change by rounding only. A load of zero power no longer stops the run. With `F`, the default, the results are identical.
- **Trips by `line_prot` and `injprot`.** The islands are determined again after the trip. Before, when `line_prot` split the system, both parts kept one centre-of-inertia speed; when `injprot` tripped a `THEVEQ`, the island kept its infinite bus. Equipment no longer connected to a synchronous machine, a `THEVEQ` or a DC bus is taken out of service, and listed as opened in the trace. The run stops with a message when no such island is left.
- **`CHGPRM` ramps.** When the solver had to repeat the time step that ends a ramp, the rest of the ramp was applied at once. The parameter now stays on its slope to the end. Results change only in runs where that step was repeated.
- **Repeated `TRANSFO` records**, as in the operating-point files Helios exports. The new values went to another branch and the transformer kept its old ones. They now go to the transformer named in the record.
- **Runs with several threads and several discrete controllers.** Trips in the same time step could crash the run or change its result. The controllers now run in one order for any number of threads.

**New: limits of `LOAD` in the record**

- A `LOAD` record accepts four optional values at its end: `VthP VthQ xPmaxLB xQmaxLB`. Below the voltages `VthP` and `VthQ` (pu), the active and the reactive power stop recovering and the load becomes a constant admittance. `xPmaxLB` and `xQmaxLB` are the lower bounds of the limits `xPmax` and `xQmax`. With an exponent above 2 they set the voltage above which the load becomes a constant admittance: with the default of 1.05, that is 1.05 V0 for an exponent of 3 and about 1.025 V0 for an exponent of 4.
- Give all four or none. Without them the thresholds are 0.7 pu and the bounds 1.05, as in 4.04. A threshold must be greater than 0 and not greater than the initial voltage of the bus, and a bound must be greater than 1.
- The limits are named `xPmin`, `xPmax`, `xQmin` and `xQmax`, so `CHGPRM` can change them during a run. A `CHGPRM` on one of the four optional values has no effect.

**New warning**

- RAMSES models the power that no device accounts for at a bus as an impedance load named `M_` and the bus name. It now warns when such a load generates more than 0.1 pu of active power, on the base of its bus, or has more than 0.1 pu of active or reactive power at a bus with a `GENER` record. The usual cause is a missing or wrong generator record. The executable prints the warning on the screen; the library writes it to the trace and returns it with `get_last_err_log`. The results and the exit status do not change. If you model generation this way on purpose, the warning appears at every run and can be ignored.

**Records that are now refused**

- A `TRANSFO` record that repeats a name with other buses, or the name of a branch that is not a transformer.
- A DC bus that nothing feeds, with a message that names it.
- `DIST_TRANSFO`, an undocumented record. Use `BUS`, `TRANSFO`, `SHUNT` and `LFRESV` records instead. A `SHUNT` name may now start with `D_`.

**Other fixes**

- An operating point exported during a run (`LFRESV`) now holds the second shunt susceptance, the breaker status at both ends and the full rating of each transformer. It still leaves out the status of lines and switches and the state of shunts. The records have one breaker field for each end; Helios reads only the first, so it takes a transformer open at one end only as closed when the first field is 1, and as fully open when it is 0.
- `get_load_cplx_data` (C interface) returns code 1 with a reason when the bus voltage is zero. It used to return success with values that are not finite. The variables of the caller are left unchanged.
- Devices on a bus without a source are reported as out of service in the trajectory file, the run-time curves and the C interface, and `injprot` no longer trips them.
- The message for an injector record with the wrong number of data now gives the numbers accepted, and the library returns it with `get_last_err_log`.

**Compiling your own models on Windows**

- RAMSES and its model kit are now built with MSYS2 UCRT64, because MSYS2 no longer provides gfortran and OpenBLAS for MINGW64. For a new installation, run `pacman -S mingw-w64-ucrt-x86_64-gcc-fortran mingw-w64-ucrt-x86_64-openblas make` in an MSYS2 shell. An existing MINGW64 installation with gfortran 16 still works.
- **Rebuild your own models with the 4.05 kit**, as for every new version.
- A simulator built with your own models starts without the MSYS2 files on the search path of Windows.

## 4.04.1

*2026-12-25*

### STEPSS GUI

- Models compile with MSYS2 UCRT64, also when STEPSS is not started from an MSYS2 shell.

### CODEGEN 5.8

CODEGEN 5.8 fixes model generation on Windows when CODEGEN is started outside an MSYS2 shell. The generated code is the same as with 5.7.

**No more empty `.f90` files on Windows.** CODEGEN joined its scratch files with the Unix commands `cat` and `rm`. Started from the STEPSS interface or from a command prompt, where these commands do not exist, it left an empty `.f90` and still ended with status 0. It now reads, writes and deletes its files itself and needs no other program. **If you generated models on Windows with an earlier version, check that their `.f90` files are not empty.**

**A file that cannot be written stops the run.** If the `.f90` cannot be replaced or written, CODEGEN gives the name of the file and ends with status 1.

**Other `.tmp` files are left alone.** CODEGEN used to delete every `.tmp` file in the working folder at the end of a run. It now deletes only its own six scratch files.

**The Windows executable is built with MSYS2 UCRT64**, because MSYS2 no longer provides gfortran for MINGW64. It still runs on its own, with nothing else to install.

## 4.04

*2026-12-24*

### STEPSS GUI

- STEPSS asks before a run replaces a file that was not written in the same session.
- Extracting curves never overwrites an existing `.cur` or `.plt` file.

### RAMSES 4.04

RAMSES 4.04 makes failures visible: a run that stops on bad data now always reports it and says why. It also corrects the units of two library functions and removes several hangs and crashes.

**If you call the library directly (C, MATLAB, `ctypes`)**

The `stepss` Python package does not use these two functions, so scripts written with it are not affected.

- `get_sync_real_data` returns `P`, `Q`, `MVA` and `MBASE` in MW, Mvar and MVA. The values used to be wrong by a factor that depends on the machine rating: machine G1 of the Kundur system gave 63 instead of 700 MW.
- `get_load_cplx_data` returns the power of a `GFOR` converter in MW and Mvar. Other models are unchanged.
- **Remove any correction factor your code applies to these values.**

**Runs that now stop with a message**

- A record type written in the wrong letter case, such as `line` for `LINE`. RAMSES used to skip it, while Helios reads it. A record type that neither program knows is still skipped, now with a warning.
- A model that writes more observables than it declares. **If your own model stops with this message, correct the number of observables it declares** (`nbobs` in a CODEGEN model).
- `JAC` and `EIG` records with an empty file name.
- DC buses count towards the 1000-bus limit of the free version.

**Errors are reported**

- Invalid model data ends the run with an error status and a message that names the device and the reason. Before, the run could look successful, and a Python session could close.
- A faulty disturbance file is refused with the reason and, where there is one, the record at fault.
- When a parameter change makes an `INDMACH1`, `INDMACH2` or `GENERIC2` model invalid, the message gives the time of the refused value.

**Fixes**

- A run with more threads than the computer has cores no longer hangs.
- On Linux, a run started from the library after a case that was refused could hang or crash.
- Several `JAC` or `EIG` records in one case each write their own files. Small-signal analysis from Python works on a case that has its own `EIG` record.
- The run-time curve `bqe` is written, and an unknown curve type is reported.
- Load-flow files written during a run give the correct rating of transformers inside a `SUBNET`.

## 4.03

*2026-12-24*

### RAMSES 4.03

RAMSES 4.03 brings the library fixes of 4.02 to the libraries you build with URAMSES, and corrects the flows reported for internal links in cases with `SUBNET` records.

**URAMSES: your own libraries now have the same interface as the released one**

URAMSES compiled its own, older copy of the library interface, so the 4.02 corrections did not reach a library built with it. That copy is gone: the interface now comes from the RAMSES module kit. **Rebuild your library with this release to get them.** The main one to check your scripts for: `getBranchPow` (`get_line_pow`) returns MW and Mvar, also with your own library. **A script that multiplies the result by the base power must drop that step.** The [4.02 release notes](https://github.com/SPS-L/stepss-uramses/releases/tag/v4.02) list the other corrections.

The build now also stops with a message if a function of the interface is missing from the library.

`custom_models/` no longer contains `inj_AIR_COND1_mod.f90`, which no model used. The folder is there for your own models.

**Fix for cases with `SUBNET`**

- A `SUBNET` connected to the transmission network at two or more buses gets internal links between those buses, named after the `SUBNET`. Their flows were read outside the array bounds when they were recorded with `BRANCH *` or read through the library or Python. They now report zero, which is the correct value: these links carry no power. Other branches and two-ports are unchanged.

**Documentation**

- The units of `getBranchPow` and `getBranchCur` are stated in the Python help and on the [documentation site]([stepss.sps-lab.org/python/api-reference/](/python/api-reference/)).
- Currents recorded with `BRANCH-CUR` are per unit on the base power of the `SUBNET` when both ends of the branch are in the same one, and on the system base power otherwise. `getBranchCur` always uses the system base power.

## 4.02

*2026-12-23*

### STEPSS GUI

- STEPSS asks before it overwrites any file, and keeps its own files out of the working folder.
- **Run Codegen** is available only when nothing else is using its folder.

### RAMSES 4.02

RAMSES 4.02 corrects values returned through the shared library and Python, fixes a crash when reading discrete controllers, corrects results in cases with `SUBNET` records, and cuts the memory used by large cases.

**Check your scripts: `getBranchPow` now returns MW and Mvar**

`get_line_pow`, which Python calls through `getBranchPow`, returned per unit although it is documented in MW and Mvar. It now returns MW and Mvar. For line 6-7 of the Kundur system it gives 1387.7 where it gave 13.877. **A script that multiplies the result by the base power must drop that step.** `get_line_cur` stays in per unit, now always on the system base, so it changes only for branches inside a `SUBNET`.

**Libraries built with URAMSES are not covered yet.** URAMSES compiles its own, older copy of the library interface, so a library you build with it still returns `getBranchPow` in per unit. The corrections below to `get_load_cplx_data`, to machine and injector powers under `SUBNET`, and to branch flows read through the library do not reach it either. The library in the Python package and the RAMSES downloads have all of them.

**Fixes for the library and Python**

- Reading an observable of a discrete controller that has none (`LTC`, `OLTC2`, `LTCINV`, `PST`, `MAIS`, `UVLS`, `UVPROT`, `LOSPROT`) no longer ends the host process. It returns an error, and the false "model not found" warnings are gone.
- `get_load_cplx_data` no longer applies the base power twice to a `THEVEQ`, and returns an error for an injector that is tripped or has no P or Q, instead of reporting success.
- A case saved with `set_to_backup` restores correctly. Restored runs could stop with a numerical exception, and the command file stayed open.

**Fixes for cases with `SUBNET`**

- Flows on a branch that joins a subnetwork to the transmission network are reported on the right base.
- Machine and injector powers read during a run, and the `ON` display curve, use the base of the subnetwork of their own bus. In networks of more than 500 buses, machine powers could also be wrong without any `SUBNET`.

**Model fixes**

- An injector on a bus with zero voltage opens its own breaker only. It could take an unrelated machine or injector out of service.
- `inj_indmach2`: the load torque `Tm` is a fifth observable. The model wrote five values but declared four, which overwrote the first value of the next record in the trajectory. **Each observed INDMACH2 therefore has one more trajectory column.**
- `inj_indmach1` and `inj_indmach2`: the run stops with a message when the motor rating is not positive.

**Memory**

- The Jacobian arrays are sized to the case, so there is no fixed limit on the number of entries any more.
- The observables buffer takes memory only for the rows it uses. On the Nordic system the peak falls from 4324 to 520 MiB.

## 4.01

*2026-12-23*

### STEPSS GUI

- CODEGEN runs in a folder of its own.
- A power flow or small-signal run that would replace a loaded file is refused.

### RAMSES 4.01

RAMSES 4.01 fixes model and error-handling faults found after 4.00, removes the integrated solution scheme and the Hydro-Québec models, and adds a release gate for the shared library's C API.

**Behaviour changes**

- `$SCHEME` accepts only `DE`. The integrated scheme (`$SCHEME IN`) is removed, and a settings file that names it is refused before the first time step with a message that asks for `DE`. Results with `DE` are unchanged.
- A disturbance that the engine refuses now fails the run: the program exits with a non-zero status, and the library entries (`ramses`, `continue_simul`, `get_Jac`, `run_ssa`) return -1. The message names the time, the reason and the refused record, and both interfaces show it.
- The resume entries return -2 when no simulation is paused, instead of acting on a run that has ended.
- A branch joining two `SUBNET`s, or a bus listed in two `SUBNET`s, is refused at load time with a message, instead of failing at the first step.
- The Hydro-Québec models are removed. None of them was in the 4.00 build.
- The log no longer carries the line "Using fully decomposed Scheme", which said nothing now that it is the only scheme.

**Model fixes**

- `HVDC_LCC`: the inverter shunt conductance `G2` is divided by the squared voltage. It was divided by the voltage, which left a residual at the initial point whenever the inverter voltage differed from 1 pu, so the inverter bus moved at t = 0+ in a run with no disturbance.
- `exc_generic2`: the saturation coefficients are formed from the current data, so a `CHGPRM` on the saturation points takes effect.
- `inj_indmach1`: `SNOM` is kept as read, so `get_named_prm` returns it in MVA and a `CHGPRM` on it acts in MVA. The rating derived from the power flow when `SNOM` is 0 goes to a new parameter, `SNOMLF`.
- `inj_indmach2`: the data entries are kept as read. The model used to overwrite `SNOM`, the impedances and `H` at initialisation, and a name clash set `H` to 1e-6 s for every motor, whatever the data said. **Every INDMACH2 trajectory changes**, because `H` now takes its data value. As in `inj_indmach1`, a new parameter `SNOMLF` holds the rating derived from the power flow. `BSH` and `TM0` are kept on the machine base, so `get_named_prm` and `CHGPRM` see the values of the data file.
- `exc_generic2`: a `CHGPRM` that leaves the saturation data invalid, even briefly, now stops the run with a message that names the machine and the values. It used to give NaN or run on a wrong saturation curve. Values that must move together have to change at the same instant, and with the same duration if they are ramped.

**Build and testing**

- `make -j` works from a clean tree: the Fortran module dependencies are generated from the sources.
- The sources compile cleanly under the strict warning flags, and a CI check keeps them that way.
- A new release gate exercises the shared library's C API.

## 4.00.2

*2026-12-23*

### STEPSS GUI

- On macOS, models compile when STEPSS is started from Finder.
- The trajectory of the previous run is deleted when a new simulation starts.
- The Kundur small-signal example uses the RAMSES 4.00 models.

### CODEGEN 5.7

CODEGEN 5.7 makes a failed run visible to the program that called it, and generates models that import only what they use.

**A failed run exits with status 1.** Every error used to end the program with status 0, so a script or interface could only tell a failure by the missing `.f90`. Every error now ends with status 1, and a successful run still ends with 0. A read error in a `-l` file list now stops the run instead of looping.

**No scratch files are left behind.** A run that stops on an error now deletes `com.tmp`, `head.tmp`, `init.tmp`, `obs.tmp`, `evalf.tmp` and `updz.tmp`, as a successful run always did.

**A section marker in a comment no longer starts a section.** A header comment such as `! this revision has no %data change` was taken as the `%data` marker. The real `%data` line then became a datum, every parameter index after it shifted, and the model still generated, compiled and ran with nothing reported. A marker now counts only at the start of a line (SPS-L/stepss-cg-studio#6).

**Generated models import only the names they use.** The `use ..., only :` lines of a generated model list only the names its equations refer to, and a line left with none is dropped. A model compiled with `-Wall -Werror=unused-variable` no longer fails on an import it does not need. The generated equations are unchanged.

**What changes for existing models.** Regenerating a model with 5.7 changes at most its `use` lines. Its behaviour is the same as with 5.6.

## 4.00.1

*2026-12-18*

### STEPSS GUI

- Stabilizer and limiter models (`pss`, `oel`, `uel`, `scl`) can be compiled.

## 4.00

*2026-12-18*

### STEPSS GUI

- The Kundur, Nordic and 5-bus examples use the IEEE 421.5-2016 and PES-TR1 models.

### RAMSES 4.00

RAMSES 4.00 moves its excitation systems and turbine-governors onto the models of IEEE Std 421.5-2016 and the IEEE PES-TR1 report (2013), and removes the models they replace. **Data files that name a removed model must be converted**: RAMSES 4.00 refuses them at load time, and the message says what to use instead.

**New exciter models (IEEE Std 421.5-2016).**

- DC exciters: `DC1C`, `DC2C`, `DC4C`, and `DC3A` with its data renamed to `EFD1`, `SEEFD1`, `EFD2`, `SEEFD2`.
- AC exciters: `AC1C` to `AC11C`.
- Static exciters: `ST1C` to `ST10C`.

**Stabilizers and limiters as separate models.** A `SYNC_MACH` record can now carry four optional lines between `EXC` and `TOR`, one per slot:

```
EXC ST1C ...
PSS PSS1A ...
OEL OEL2C ...
UEL UEL2C ...
SCL SCL1C ...
TOR IEEEG1 ... ;
```

- `PSS`: `PSS1A`, `PSS2C` to `PSS7C`.
- `OEL`: `OEL2C`, `OEL3C`, `OEL4C`.
- `UEL`: `UEL1`, `UEL2C`.
- `SCL`: `SCL1C`, `SCL2C`.

Each slot is optional, and a slot left out contributes nothing. Where each signal enters the exciter is set by the exciter's own data, through the selectors `PSS_LOC`, `OEL_LOC`, `UEL_LOC` and `SCL_LOC`, following the summing point and take-over gates of the standard. `CHGPRM` and the library API accept the component types `PSS`, `OEL`, `UEL` and `SCL`. `EXC` now covers the exciter's own parameters only.

**New governor models (IEEE PES-TR1).**

- Steam: `IEEEG1`, `IEEEG1_LCFB1`, `IEESGO`; `TGOV1` is rewritten after the report.
- Gas: `GGOV1`, `GT1`, `CIGRE_GT`, and the single-shaft combined-cycle plant `CIGRE_CCPP`; `GAST` is rewritten after the report.
- Hydro: `HYGOV` rewritten, and `HGOV_MH`, `HGOV_PID`, `HGOV_DD`, `HGOV_LL` and `HGOV_PID_KAPLAN`, each a governor of the report with its gate servo, water column and an optional gate-to-power curve.

**Removed models.** These names are refused, with a message naming the replacement and the page that gives the settings reproducing the old model:

- Exciters: `ST1A` and its variants, `ST2A`, `AC1A` and its variants, `AC4A`, `AC8B` and its variants, `IEEET5`, `SEXS` and its variants, `EXPIC1` and its variants, `ENTSOE_simp`, `kundur`, `GENERIC` and the built-in `1ST_ORDER` exciter.
- Governors: `ENTSOE_simp`, `THERMAL_GENERIC1`, `HYDRO_GENERIC1`, `GASTURBM`, `GOVCLASM`, `GOVHYDR` and `GOVNUC`.

The full list with each replacement is at [stepss.sps-lab.org/models/#names-removed-in-400](/models/#names-removed-in-400). Most old models are reproduced exactly by their replacement, with the stabilizer or limiter moved into its slot: on the converted test systems the two agree within 1e-5 pu. `AC1A_RETRO` and `EXPIC1` have no IEEE counterpart; the message names the nearest model.

The models that are kept are unchanged in name and data: the exciters `CONSTANT`, `GENERIC1`, `GENERIC2` and `AVR_DG`, and the governors `CONSTANT`, `1ST_ORDER`, `HYDRO_DG` and `DEGOV1`.

**Fixes.**

- `GENERIC1` and `AVR_DG` with a stabilizer gain of zero started off steady state; `GENERIC2` divided by zero with `W = 1` and `Kpss = 0`.
- The torque setpoint of the `1ST_ORDER` governor has a name, `P0`, so it can be read and changed by name.
- Small-signal analysis refused some correct spectra of fast exciters with a high regulator gain (`ST1C`, `AC4C` with `KA = 200`): the eigenpair residuals are now checked on the balanced matrix the eigensolver works on.
- On some cases with a dense algebraic Jacobian, small-signal analysis reported a singular matrix because entries were lost while the sparse matrix was assembled. This is fixed.
- The Jacobian export wrote values below 1e-99 without their exponent letter, so they could not be read back; exponents now have three digits.

**What changes in results.** Results change for every machine that uses a converted model, within the agreement given above, and slightly for every model generated with CODEGEN that has limits: a limit is now entered exactly when the output reaches it and released once the input has turned back inside by the solver tolerance. A first-order lag with limits (`tf1plim`) takes a limit only if its output still passes it once the step is solved again with the limits the other blocks entered, so it no longer locks onto a limit reached on an intermediate pass. An integrator with variable limits (`invlim`) releases a limit that moves away from the output held on it, and its output then integrates from where it was held. Cases that use only kept models and no limited blocks are unchanged.

**User models.** Models written for the URAMSES kit keep working. A URAMSES model list (`usr_exc_models.f90`, `usr_tor_models.f90`) that still names a removed model must drop it, since the 4.00 kit no longer contains it.

### CODEGEN 5.6

CODEGEN 5.6 adds the blocks needed by the IEEE Std 421.5-2016 excitation models and the IEEE PES-TR1 governors in RAMSES 4.00, and gives every limiter block one switching rule.

**New model types.** `pss`, `oel`, `uel` and `scl` describe a stabilizer, an over-excitation limiter, an under-excitation limiter and a stator current limiter. An `exc` model can read their outputs as inputs, which is how RAMSES 4.00 attaches them to an exciter.

**New blocks.**

- `washout`: sT/(1+sT), bypassed when T is zero.
- `tf1p1zlim`: lead-lag with non-windup limits.
- `pidlim` and `pidlim2`: PID controllers with non-windup limits.
- `backlash`: play of width DB followed by a servo lag.
- `pwlin3` to `pwlin10`: piecewise linear functions of up to 10 points.

**Limit switching.** Every limiter block enters a limit exactly when its output reaches it, and releases it once the deciding quantity is back inside by the solver tolerance, so a limit no longer chatters across a time step. `tf1plim` takes a limit only if its output still passes it when the step is solved again with the limits the other blocks entered. `invlim` releases a limit that moves away from the output held on it, and its output then integrates from where it was held. A block can now declare parameters of its own, which `invlim` uses to keep its state at the start of the step.

**Other changes.**

- `tf2p2z` stays second order for any positive coefficient of s squared.
- `tf1p1z` uses its lagged-input form below Tp = 0.005.
- `tf1p2lim` and `tf1p2limr` refuse limits that are not parameters.
- Parameter expressions that contain `*` or `/` are parenthesised.
- Input lines and expressions may be up to 1000 characters.
- The lines above `%data` are carried into the generated file.

**Removed.** The `pictlieee` block. Use `pidlim` or `pictllim`.

**What changes for existing models.** A model that uses a limiter block behaves slightly differently near its limits after regeneration. Regenerate it with 5.6 and compare it against the previous result before relying on it.

