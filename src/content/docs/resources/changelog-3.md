---
title: Changelog 3.x
description: What changed in the versions of STEPSS before 4.00
tableOfContents:
  maxHeadingLevel: 2
---

What changed in the versions of STEPSS GUI before 4.00 and in the engines they contained, newest first. The notes are as they were published with each version. Later versions are in the [Changelog](/resources/changelog/).

## 3.88.1

*2026-12-16*

### STEPSS GUI

- Use stepss@sps-lab.org as the single contact address

### Helios 1.7.1

_No release notes upstream._

## 3.88

*2026-12-14*

### STEPSS GUI

- Leave the reference frame to the case when RAMSES analyses both

### RAMSES 3.88

The damping torque of the synchronous machine no longer depends on the reference frame, and small-signal analysis and the Jacobian export work under both reference frames.

**Damping torque of the synchronous machine.** The damping term of the swing equation is now D*(omega - omega_coi) under both `$OMEGA_REF SYN` and `$OMEGA_REF COI`, where omega_coi is the centre-of-inertia speed of the island of the machine. Up to 3.87 it was D*(omega - 1) under `SYN` and D*(omega - omega_coi) under `COI`, so the same data gave different results in the two frames, and under `SYN` the coefficient D also damped the common motion of all machines, which belongs to the governors and the loads. D stands for the damper windings that are not represented, so it acts on the speed of a machine relative to the rest of its island. In an island with an infinite bus omega_coi is 1 pu and the term is D*(omega - 1), as before. The reference frame still decides the rotor angle equation.

**Small-signal analysis and Jacobian export under both reference frames.** In the linearised model the centre-of-inertia speed of each island is now an algebraic variable with its own equation, under `$OMEGA_REF SYN` and `$OMEGA_REF COI` alike, together with the sensitivity of every device that reads it. As a result:

- The `EIG` disturbance and the `run_ssa` library entry are accepted under `$OMEGA_REF COI`. Up to 3.87 they were refused there (exit code 78), and under `SYN` the analysis held the centre-of-inertia speed constant.
- The two frames give the same spectrum, to the accuracy of the forward differences used for the derivatives: about 1e-4 relative at the default `$FIN_DIFFER` step, and 1e-6 with a tighter step and Newton tolerance (measured on the Kundur two-area and Nordic systems).
- The `JAC` disturbance and the `get_Jac` library entry write their files under `$OMEGA_REF COI` as well. Up to 3.87 a `JAC` record under `COI` logged a warning and wrote nothing.
- The exported matrix is the one the analysis reduces. In both frames it now ends with one extra row and column per island, labelled `COI` in `<name>_eqs.dat` and `<name>_var.dat` (variables `omegaCOI1`, `omegaCOI2`, ...). These equations are algebraic. A program that reads the export must take the matrix order from the files and not assume it equals the number of device and network equations.

`$SCHEME DE` is still required for the analysis. Under `$SCHEME IN` the `EIG` record is refused as before, and the Jacobian export is the older one, without centre-of-inertia equations.

**What changes in results.**

- Time-domain results under `$OMEGA_REF SYN` change for every machine with a damping coefficient D different from zero, whenever the frequency of its island leaves nominal. Results under `$OMEGA_REF COI` are unchanged, and so is any case in which D is zero on all machines. The Nordic baseline is unchanged.
- Eigenvalues change for cases with D different from zero under `SYN`, and for cases with models that read the centre-of-inertia speed, since that speed is no longer held constant. On the Kundur two-area system with D = 0 the spectrum under `SYN` equals the one of 3.87.
- The results files `<name>_modes.dat`, `<name>_pf.dat` and `<name>_ms.dat` keep their format (v2). The count of algebraic variables in the header of the modes file grows by the number of islands.
- Each island has one zero eigenvalue, for its common rotor angle. It is computed more accurately under `COI`; under `SYN` it can appear as a small real number of either sign, which is not an instability.

No data file changes are needed. An `EIG` or `JAC` record written for `$OMEGA_REF SYN` keeps working as it is.

## 3.87

*2026-12-06*

### RAMSES 3.87

The d-axis transient emf observable of synchronous machines is corrected.

**ED observable.** For a machine with a q1 winding, the ED observable was computed as E'd = -(Llq1/Lq1q1)*psi_q1, with the leakage inductance of the q1 winding where the mutual inductance belongs. It is now E'd = -(Mq/Lq1q1)*psi_q1, with Mq saturated like Md, in line with E'q = (Md/Lff)*psi_f. On the Kundur two-area system, G1 gave -0.24350 instead of -0.37900. The corrected value equals the d-axis voltage behind the transient reactance, computed from the bus voltage, P, Q and the rotor angle.

**What changes.** ED is an observable only: nothing in the simulation reads it. Only the ED columns of machines with a q1 winding change. All other trajectories are unchanged, and machines without a q1 winding record zero as before. The Nordic baseline is regenerated. Trajectory files written by earlier versions carry the old values in that column.

No data file changes are needed.

## 3.86.1

*2026-12-06*

### DYNGRAPH 1.4.1

The labels of three machine observables and the bulk-mode menu are corrected. The curves themselves are unchanged.

**SSC is a speed deviation.** SSC was labelled "speed of COI reference (pu)". The curve is the deviation of the COI speed from nominal, so the label now reads "speed deviation of COI reference (pu)". The frequency is fnom*(1+SSC), not fnom*SSC.

**SEQ and SED are the transient emfs.** They were labelled "q-axis internal voltage" and "d-axis internal voltage". They are E'q and E'd, and the labels now read "q-axis transient emf (pu)" and "d-axis transient emf (pu)".

**Bulk-mode menu (`-p`).** Three entries described something other than what they export:

- `B` exports bus voltage magnitudes (pu) and phase angles (deg), not cartesian coordinates.
- `R` exports transformer ratio magnitudes (pu).
- `C` exports branch P and Q at origin and extremity (MW, Mvar), not currents.

The same labels appear in the `--list` index, so a program that matches on the label text of SSC, SEQ or SED needs the new wording. The observable codes, the file formats and every asset name are as they were in v1.4.0.

## 3.86

*2026-12-03*

### STEPSS GUI

- Merge pull request #28 from SPS-L/stop-signal

### RAMSES 3.86

RAMSES no longer asks the file system anything during the time loop, and a running simulation is now stopped through its standard input or a signal.

**No file look-up per time step.** At every time step, RAMSES checked the working directory for a file named `.kill_RAMSES`, which the STEPSS interface created when Stop was pressed. The check ran in the executable and in the shared library alike. On a cluster with a network home directory, one 24-core node running parallel cases sent about 5000 requests per second to the file server. The file is no longer read, and nothing replaces it inside the time loop.

**Stopping the executable.** A run can be ended early in two ways. In both, the time step in progress is completed, the output files are written and closed, and the exit code is 0.

- A signal. Ctrl-C (`SIGINT`) and `SIGTERM` end the run cleanly, so a batch scheduler that sends `SIGTERM` before the wall-time limit leaves usable results. A signal that arrives after a stop has already been requested ends the process at once, with exit code 128 plus the signal number.
- A line on standard input, for a program that launches RAMSES. Started with `-t<command file> --stop-on-stdin`, RAMSES writes the line `RAMSES: stop listener active` to its output and ends the run when the line `stop` arrives on its standard input. End of input is not a stop request, so a job with an empty or closed standard input runs to its STOP time. Without `-t` the option is ignored with a warning.

**Ctrl-C menu removed.** Ctrl-C used to pause the run and open a menu on the terminal (continue, dump the operating point, stop). It now ends the run as described above. To write the operating point to a file during a run, schedule an `LFRESV` disturbance.

**Shared library.** The library installs no signal handler and reads no standard input, so Ctrl-C in a Python session stays with Python. `endSim()` in stepss works as before.

**STEPSS interface.** The Stop button of interface versions released before this one relied on `.kill_RAMSES` and cannot stop this engine cleanly. The interface release that bundles RAMSES 3.86 uses the standard input instead.

**Models built with URAMSES.** The module `simul_interrupt_mod` no longer exists. No model used it. The Intel kit (`modules_wi`) is refreshed by hand and keeps the earlier behaviour until it is rebuilt.

**DC lines.** A `LINE` between two DC buses was built with the AC pi-model formulas, so a non-zero `X` lowered the DC conductance and `WC2` added a susceptance to the DC bus equations. RAMSES then started away from the power-flow result of Helios, which uses 1/R. A DC line is now built from its resistance alone, and the log says when `X` or `WC2` is set and ignored. AC lines are unchanged.

Trajectories are otherwise unchanged. No data file changes are needed.

## 3.85.2

*2026-11-23*

### Helios 1.7.0

_No release notes upstream._

## 3.85.1

*2026-11-23*

### Helios 1.6.0

_No release notes upstream._

## 3.85

*2026-11-20*

### STEPSS GUI

- Report a run the engine stopped early instead of "Simulation finished"

### RAMSES 3.85

A simulation that RAMSES stops before the STOP time of its disturbance file now ends with an error status, so the scripts and interfaces that run it can tell it from a completed run.

**Divergence.** When the Newton iterations failed at the minimum time step, RAMSES wrote `Divergence. Simulation stopped` to the log and ended the run with the same status as a run that reached STOP: exit code 0 for the executable, and 0 from `ramses()` for the shared library. A script, notebook or interface checking that status took the run as finished, with a trajectory that simply ended at the divergence. The run now ends with -1 (exit code 255 on Linux and macOS), under both solution schemes, and stepss returns the message from `getLastErr()`.

**Integrated scheme.** With `$SCHEME IN`, three more cases ended with status 0 and now end with -1:

- a model stopping the simulation itself, such as the `sim_minmaxvolt` voltage guard (with `$SCHEME DE` this already returned -1);
- a NaN in the network mismatch or in the Newton correction, which was printed to the standard output only and is now written to the log;
- a failed factorisation or solution of the Jacobian.

With `$SCHEME DE`, a numerical failure at the minimum time step already ended with -1; `getLastErr()` now names it instead of returning an older message.

Runs that end early on purpose still end with 0: a stop requested from the STEPSS interface, `endSim()` in stepss, and `$LATENCY` early stopping when all equipment is latent.

**HVDC_LCC.** The inverter overlap-angle equation of the `HVDC_LCC` two-port model used the rectifier transformer voltage `Er` where it needs the inverter voltage `Ei`. The initial value already used `Ei`, so whenever the two differed the model started away from its own equilibrium. On a network with three LCC links, the DC power drifted by up to 2.4 MW over 10 s with no disturbance, and now by 0.1 MW. Links with `Er` equal to `Ei` give the same trajectories as before.

Trajectories are otherwise unchanged. No data file changes are needed.

## 3.84

*2026-11-09*

### RAMSES 3.84

With `$NET_FREQ_UPD T`, line and transformer reactances now follow the network frequency in the right direction, and reported branch flows match the network solution.

This option rescales the network admittances at every time step with the per-unit centre-of-inertia speed ν of each island. The series reactance of lines and transformers was rescaled the wrong way: an inductive branch received X/ν instead of νX, and a series capacitor νX instead of X/ν. The network therefore became stiffer during an over-frequency and weaker during an under-frequency, the reverse of the physical effect. Shunt susceptances and impedance loads were already rescaled correctly.

Series reactances now scale as νX when inductive and X/ν when capacitive, with the resistance unchanged. On the Kundur two-area system, after the trip of one generator leaves the frequency 2 % below nominal, the final frequency moved by +0.046 Hz with the previous rule and moves by −0.020 Hz now, relative to a run without the option, and the inter-area angle now decreases, as a stiffer network should make it, instead of increasing.

Branch flows reported as observables, shown in the run-time display, or read by discrete controllers (phase-shifting transformer and line protection) did not take the option into account, and differed from the network solution by about 2|ν−1| of their value: 16 MW on a transformer carrying 813 MW in the case above. They are now computed with the same rescaled admittances as the network solution.

Simulations with `$NET_FREQ_UPD F`, the default, are unchanged and give the same trajectories as 3.83. The rescaling rules are described under [Network Frequency Update]([stepss.sps-lab.org/user-guide/solver-settings/#network-frequency-update](/user-guide/solver-settings/#network-frequency-update)).

**WECC wind turbine models.** `WT3` and `WT4` now start in steady state and run through a solid fault. Their REEC_A reactive-power and voltage control chain left several signals inconsistent at t = 0, so RAMSES reported the injectors as not in steady state and a limiter switched on and off from the first time step; a zero-impedance fault then produced a NaN in the network mismatch. All four QFlag/vFlag combinations and PFFlag = 1 now initialise without residual. Setting `Tiq`, `Tpord` or `Tg` below 0.005 s now passes the signal through, where it previously halved it, or with `Tg` below 0.001 s held the active current at zero. An out-of-range REEC_A limit now ends the run with a message naming the injector, instead of stopping the host process.

**Plot step of zero.** `$PLOT_STEP 0`, which records the observables at every time step, could crash a simulation on Linux and Windows, typically with a segmentation fault shortly after the first disturbance. The observables buffer was sized by dividing by the plot step, and on those platforms the result became a negative size. The buffer is now sized correctly for any plot step, and `$PLOT_STEP 0` runs normally on all three platforms.

No data file changes are needed.

## 3.83.1

*2026-11-02*

### STEPSS GUI

- Release: quote the secrets check with the pattern that matches digits
- Release: make the package-manager comments true again
- Release: tell the Homebrew tap about a published .dmg

### CODEGEN 5.5

Fixes a missing comma in the rate-limit format of tf1p2lim and tf1p2limr. With GCC 16's libgfortran CODEGEN aborted with 'Missing comma between descriptors' and wrote no .f90; with older runtimes it silently dropped ')then', producing a model that did not compile. Adds exc_TF1P2LIM as a golden example covering both blocks. Reported in SPS-L/stepss-cg-studio#5.

## 3.83

*2026-09-29*

### RAMSES 3.83

Grid-following converters (`INJEC GFOL`) dispatched at zero reactive power no longer stall the simulation after a disturbance.

The limit on the direct-axis current, `Idmax`, took the converter's maximum current `Imax` as its upper bound. Its input is `sqrt(Imax² − iq²)`, which equals `Imax` exactly when the converter carries no reactive current, so at unity power factor the signal rested on its own bound. The limiter then switched in and out on every time step, driven by solver noise alone. On a network with many such converters this produced hundreds of thousands of discrete events, very short time steps, and a trajectory that changed with the Newton tolerance.

The bound now sits one convergence tolerance above `Imax`. It still catches a genuine numerical overshoot, but noise can no longer trip it. On the European WAMCES test system (500 grid-following converters at zero dispatch), a 2.4 s run with a 1000 MW load step goes from 844 time steps and 80 s to 124 time steps and 2.6 s, with no limiter events, and gives the same trajectory at Newton tolerances of 1e-4 and 1e-6.

Setting the rate-limiter time constant `Trlim` below 0.001 s, which is meant to disable that limiter, now works. It previously overwrote `Imax` itself with the largest representable number, so the saturation-circle calculation overflowed and the run stopped before its first time step.

No data file changes are needed, and no other model is affected.

## 3.82

*2026-09-22*

### STEPSS GUI

- Sign the Mach-O binaries that travel inside the jars
- Keep the signing keychain alive for the length of the build
- Pin the mac bundle identifier at the value the field already carries
- Release: sign the app image and notarize the .dmg
- Record the jpackage macOS signing options on the JDK 21 runner
- Re-pin the Kundur example at v1.3.0

## 3.81.2

*2026-08-23*

### STEPSS GUI

- Clean break: no legacy support anywhere
- Re-pin kundur v1.2.1; note that LEGACY_CFG is now the only copy

## 3.81.1

*2026-08-23*

### STEPSS GUI

- record.dump becomes record.init; Open Examples loads the shipped .cfg

## 3.81

*2026-08-22*

### RAMSES 3.81

**Small-signal analysis: a clearer answer when the eigensolve refuses**

A message-only release. Nothing about the engine's numerical behaviour
changes, no results file changes, and no data file needs editing.

`solve_state_matrix` reported both kinds of LAPACK failure with one sentence:

```
the dense eigensolve failed, dgeev returned info =  -4
(positive: the QR iteration did not converge)
```

The parenthetical is true only when `info` is positive, and negative is the
case a reader is more likely to meet. The two are now reported separately.

**Positive** keeps the convergence wording and names the eigenvalues affected,
rather than leaving you to look up what `info` means.

**Negative** says LAPACK rejected an argument, spells out which one, and
points at the `XERBLA` lines LAPACK has already printed above, which name the
internal routine that refused. It also names the cause you would otherwise
never guess: a `NaN` or `Inf` anywhere in the state matrix surfaces through
the illegal-argument channel and never mentions a `NaN`. A single bad entry in
a 4x4 matrix produces the whole cascade:

```
** On entry to DGEBAL parameter number  3 had an illegal value
** On entry to DGEHRD parameter number  2 had an illegal value
** On entry to DORGHR parameter number  2 had an illegal value
** On entry to DHSEQR parameter number  4 had an illegal value
dgeev info: -4
```

`DGEBAL` finds the non-finite entry while balancing and refuses through
`XERBLA`. It leaves `ILO` and `IHI` unset when it does, so the three routines
after it each fail on those instead: four messages, one cause.

This is the other half of the zero-time-constant fix in 3.80. Since that
release the engine no longer produces a non-finite state matrix, so nothing
in it can reach this path today; the next case that does deserves better than
a wrong sentence.

## 3.80.1

*2026-08-22*

### STEPSS GUI

- SSA plot: one adjustable damping ray, and the origin always in view

## 3.80

*2026-08-22*

### RAMSES 3.80

**Small-signal analysis: a zero time constant is a constraint, not a state**

Device equations are held in the form `tc * dx/dt = f(x, y)`. A `tc` of exactly
zero makes that the algebraic constraint `f(x, y) = 0`, with no state behind
it. `TR = 0` in an AVR record is how a great deal of real AVR data is written,
so this is ordinary input rather than an edge case.

Small-signal analysis used to decide that such a row was differential and then
divide it by its own time constant, which put `Inf` and `NaN` across the whole
row. LAPACK refused the state matrix and reported the `NaN` through the only
channel it has for it:

```
** On entry to DGEBAL parameter number  3 had an illegal value
```

That reads like a calling bug and is not one: argument 3 is the matrix itself.
`DGEBAL` also leaves `ILO` and `IHI` unset when it bails out, so `DGEHRD`,
`DORGHR` and `DHSEQR` each fail after it, and all four messages have a single
cause.

Such an equation is now treated as the algebraic constraint it is, which is
what the time-domain solver has always done with it: the solver multiplies by
the time constant when it algebraizes, so a zero one simply drops the
derivative term.

**What changes for you**

- **Cases that failed the eigensolve with the `DGEBAL` message now run.**
- **The state count can be smaller than the number of equations that name a
  state**, and each analysis says so once, for example:

  ```
  Small-signal analysis: 7 equation(s) carry a zero time constant and are treated
  as algebraic constraints, as the time-domain solver treats them; 280 states
  remain.
  ```

  Those variables were never states. They are algebraically slaved to their
  inputs, and the modes that vanish with them are modes the system does not
  have.
- In `<basename>_eqs.dat`, an affected row is now labelled `a` rather than `d`
  with a state column of `0`. That file and the state count now agree with each
  other, which they did not before.
- A time constant that is small but nonzero is unaffected. It remains an
  ordinary fast state and stays in the spectrum. The test is against exactly
  zero, because that is where the solver's own behaviour changes.

**No time-domain change**

The row scaling this corrects is reached only from the Jacobian assembly that
the `JAC` and `EIG` paths use, so no simulated trajectory moves. The Nordic
regression trajectory is bit-identical to the previous release.

**Results file formats**

Unchanged. All three small-signal files keep their `v2` banners and still carry
every mode.

## 3.79.1

*2026-08-21*

### STEPSS GUI

- Start every launch empty, and never show an earlier run's modes
- Put the banner's message on one line with the spaces still in it

## 3.79

*2026-08-21*

### STEPSS GUI

- SSA results: filter and zoom the run you already have (#21)

### RAMSES 3.79

**Breaking: `EIG` takes a basename and nothing else**

`EIG` used to accept an optional `real_limit` and `pf_threshold` pair. **Both are gone, and a record still carrying either is refused** (exit 78) rather than having it ignored. The values changed what the previous engine wrote, so accepting one silently would produce a results set that looks entirely normal and answers a different question.

```text
1.000 EIG 'ssa'                 # the whole grammar
1.000 EIG 'ssa' -1.0 0.05       # refused
```

Existing `.dst` files need the parameters removed. A run that wants the old participation floor writes `$PF_THRES 0.05 ;` in its solver settings.

**Why**

`real_limit` did two contradictory jobs: it gated `<base>_pf.dat` and `<base>_ms.dat`, and it labelled rows in `<base>_modes.dat`. So a mode a reader could see in the modes file had no participation behind it and no mode shape, and no way to obtain either short of running the case again. Reported by Thierry Van Cutsem against the interface (SPS-L/stepss-java-ui#21); the inconsistency underneath it is the reason.

**All three files now carry every mode.** Which of them are worth reading is decided when the results are read, and both interfaces filter live against the full set, so changing a limit re-filters what is already on screen.

**New: `$PF_THRES`**

```text
$PF_THRES 0.001 ;
```

Floor below which a participation entry is not written, default `1e-3`. It sits with the solver settings beside `$EIG_MAX_STATES` because it is the same kind of thing: a guard on what the analysis costs, not a parameter of it. Participation is the one output quadratic in the state count (one row per mode-state pair, so 25 million rows and roughly 2 GB at the `$EIG_MAX_STATES` ceiling unfloored). **No mode can be emptied by it** for any value below 1, because each mode's column is normalised so its largest entry is exactly 1. Recorded as `pf_floor` in the modes header.

**File format v2**

All three banners move to v2.

| | v1 | v2 |
|---|---|---|
| `_modes.dat` columns | `index re im zeta freq_hz dom smp` | `index re im zeta freq_hz smp` |
| `_modes.dat` header | `real_limit`, `pf_threshold` | `pf_floor` |
| `_pf.dat` | dominant modes only | every mode |
| `_ms.dat` | dominant modes only | every mode |

**Check the banner if you read these positionally.** The retired `dom` column sat exactly where `smp` sits now, at the same width, so reading a v2 file as a v1 does not fail: it reports the simplicity flag as the dominance flag and reads `smp` off the end of the line.

**Also**

The banner no longer calls itself a "Full" or "Limited" version. That word was chosen from `mxbus`, a compile-time array bound that is 50000 in every build, so it always said "Full" whether or not a `$LICENSE` record was present, and it could not have been fixed in place either since `print_info` runs before any settings have been read. Enforcement is unchanged.

The Kundur physics is unchanged: zeta -0.0233 without PSS, +0.1087 with.

## 3.78.5

*2026-08-21*

### CODEGEN 5.3

No change to the code generator. This release normalises the version scheme and
wires CODEGEN into the two things that redistribute it.

**Versions are now `vX.Y`, two components.** v5.1.0 and v5.2.0 were `X.Y.Z`;
this matches stepss-ramses, whose releases have always been `vX.Y`.
`tools/check_version_tag.sh` rejects a three-component tag rather than assuming
one, because the number is a contract with a downstream that appends to it.

**A release now reaches CODEGEN Studio as well as STEPSS.** `notify-cg-studio`
joins `notify-java-ui`: `stepss-cg-studio` bundles these executables for all
three platforms in its PyPI wheel, so `pip install stepss-cg-studio` can run
the generator on a fresh install, and it derives its own version from this one.
CODEGEN 5.3 makes the next CODEGEN Studio release 5.3.0, and a change on its
Python side after that 5.3.1. A third component here would have produced a
four-component wheel.

The two notify jobs both depend on `publish` and deliberately not on each
other, so one downstream failing cannot silently skip the other.

Also in this release: the Hydro-Quebec exciters are dropped from the examples,
and STEPSS is told about a release rather than polling for one on a schedule.

## 3.78.4

*2026-08-20*

No change that affects users.

## 3.78.3

*2026-08-20*

### STEPSS GUI

- Spell out participation factor wherever the interface says PF
- Mark unstable and selected modes on the circle they already have
- Build the update check's URL through URI, not the deprecated constructor

## 3.78.2

*2026-08-20*

No change that affects users.

## 3.78.1

*2026-08-20*

### STEPSS GUI

- Wait for the engine to exit before the run-time plot's last read

## 3.78

*2026-08-20*

### STEPSS GUI

- Pin the Nordic v1.2.0: one file set drives both tabs
- Ship the one-line diagram of every example, not just the 6-bus
- Refuse a run whose disturbance file cannot end it
- Describe the current behaviour in the README, not what changed

### RAMSES 3.78

Version-only release. The engine is v3.77: no solver change, no data-format change, no interface change. The binaries differ from v3.77 in the version banner alone.

It exists to move the platform's minor version, which the STEPSS interfaces and the `stepss` Python package follow. The user-visible change of this cycle is in the test systems and the interfaces:

- **The IEEE Nordic runs in both engines from one file set** ([v1.2.0](https://github.com/SPS-L/stepss-IEEE-Nordic-Test-system/releases/tag/v1.2.0)). Its dynamic files no longer declare the network a second time, so `lf_A.dat` and `dyn_A.dat` load together and the same three files drive a dynamic simulation and a power flow. Verified bit for bit across 17 case pairs.
- **Every bundled example ships its annotated one-line diagram.** Kundur, the Nordic and the 5-bus each gained one; only the 6-bus had one before.
- **A run is refused up front when its disturbance file cannot end it**, in both the Java interface and the Python package, rather than failing inside the engine after the whole network has been read.
- **`stepss.monitor`** plots chosen quantities of a running simulation with matplotlib, the Python counterpart of the interface's run-time curve window.

**The `$CALL_GP` fallback**

Unchanged and still available. `$CALL_GP T` restores the gnuplot pipe; the default remains `F`, which writes the observable file and the `.plt` script and calls nothing. The removal of `libgnup` is tracked in issue #8 and has not happened.

Property of the University of Liège. Free for non-commercial use, capped at 1000 buses and 2 cores.

## 3.77.2

*2026-08-20*

### STEPSS GUI

- feat: give the live curve window a Reset zoom button

## 3.77.1

*2026-08-20*

### STEPSS GUI

- fix: tick labels must distinguish adjacent ticks

## 3.77

*2026-08-19*

### STEPSS GUI

- Merge step 4: native run-time curves, and gnuplot's removal
- Merge step 2: native post-analysis curve viewer

### RAMSES 3.77

Publishes the run-time observable column map, so an interface can read `temp_display.cur` without recomputing the layout, and stands the gnuplot pipe down.

**The .cur header**

`setup_runtime_observables` now writes a short header at the top of
`temp_display.cur` and flushes it, so a reader can learn the column layout
before any data row exists. Every line starts with `#`, gnuplot's comment
character, so a `.plt` pointed at the file still plots it exactly as before.

```
**stepss-cur 1**
**tstop      240.000**
**refresh        1.000**
**ncol 5**
**obs 1 2 1 BV 1041**
**obs 2 3 2 o-d g6**
**obs 3 5 1 MS g6**
```

The per-observable column count is the point: the stride is not uniform, since
`LAT`, `o-d` and `P-d` occupy two columns and every other display type one.
Publishing it here replaces the same arithmetic being reimplemented in each
interface.

**\$CALL_GP now defaults to false**

The engine no longer drives gnuplot through a pipe unless asked. It writes the
`.cur` and the `.plt` and calls nothing. `$CALL_GP T` still restores the old
behaviour for this release cycle. The setting keeps parsing either way, because
real settings files set it.

**Two fixes found while doing it**

- A `SOL` observable wrote its integer column with no trailing space, so a
  following negative value ran into it and the pair parsed as one field.
- The gnuplot script's `xrange` was emitted outside its own guard, so a
  phase-plane observable alongside a time series could take the wrong range.

**Consumers**

stepss-java-ui's run-time curve viewer requires this release: against 3.76 it
reports that the engine publishes no column map rather than guessing which
column is which observable.

## 3.76.2

*2026-08-18*

No change that affects users.

## 3.76.1

*2026-08-18*

No change that affects users.

## 3.76

*2026-08-18*

### RAMSES 3.76

Two dispersed-generation models join the engine: the **`AVR_DG`** exciter and the
**`HYDRO_DG`** governor. Both were previously supplied as runtime-loaded shared
libraries, and neither survived the removal of that loader in v3.75. They are now
compiled in and registered, which is the only way a data file can reach a model.

**AVR_DG**

An AVR with an overexcitation limiter, a power system stabiliser, and a
**reactive-power PI controller**. It takes 27 parameters.

Parameters 1 to 23 are those of `GENERIC1`, in the same positions and with the same
meanings, so the two share the same first ten observables. The last four are new:
`KQP` and `KQI`, the proportional and integral gains of the reactive-power loop, and
`L5` and `L6`, its output limits. The loop drives the summing junction through a new
observable `deltavq`, against a setpoint `Qset` captured at initialisation.

This is not a renamed `GENERIC1`. Setting `KQP` and `KQI` to zero leaves the loop
dormant and the model reduces to `GENERIC1`, but the test systems that use it drive
it with non-zero gains, which no registered exciter could reproduce.

```
EXC AVR_DG  IFLIM d fc S K1 K2 L1 L2 G Ta Tb Te L3 L4
            SPEEDIN Kpss Tw T1 T2 T3 T4 DVMIN DVMAX
            KQP KQI L5 L6
```

**HYDRO_DG**

A hydro governor for a unit that holds an active-power setpoint and does **not**
provide primary frequency response. It takes 6 parameters:
`Qv`, `Kp`, `Ki`, `TSM`, `LIMZDOT`, `TW`.

The control law is a PI regulator on power error alone, driving a gate servo with a
rate limit, ahead of the usual water-time-constant turbine model. Its six parameters
are exactly parameters 3 to 8 of `HYDRO_GENERIC1`, in the same order, but the two are
different controllers: `HYDRO_GENERIC1` is a speed governor whose error signal carries
an unconditional frequency term, so no choice of its `SIGMA` and `Tmes` reproduces
`HYDRO_DG`. Observables are `z`, `Q`, `H`, `Pm` and `Pset`.

```
TOR HYDRO_DG  Qv Kp Ki TSM LIMZDOT TW
```

**Why they are here**

They are what the SPS-L dispersed-generation test systems are built on: the 32-bus
CIRED voltage-control cases, the 75-bus PowerTech and TSG cases, and the fourteen
EMERG combined transmission and distribution cases. Those had been unrunnable since
the loader was removed.

**Validation**

Checked on the 32-bus dispersed-generation system. The case initialises, and on a run
with no disturbance every state sits still, with the governor holding
`|Pm - Pset|` at 3e-15. Under a fault the field voltage rises to its 5.0 pu ceiling
and recovers, `deltavq` swings 0.04 pu and returns, and the governor drives the
mechanical power back to setpoint. Both models also read correctly at scale: 540
machines and 15,560 exciter parameters across the 3,114-bus EMERG model.

**Upgrading**

Nothing to do, and nothing changes for existing data. Both models are additions, and
no registered model's behaviour or parameter list is touched.

## 3.75.2

*2026-08-18*

No change that affects users.

## 3.75.1

*2026-08-18*

No change that affects users.

## 3.75

*2026-08-17*

### STEPSS GUI

- Delete RXTextUtilities, and put the search caret next to its caller

### RAMSES 3.75

The runtime user-model DLL loader has been removed. Custom models reach the
engine by being compiled into it, through cg-studio and the codegen/gfortran
URAMSES toolchain, rather than by being loaded from a shared library while the
simulation runs.

**What went**

Four entry points leave the exported C API:

- `c_load_MDL`
- `c_unload_MDL`
- `c_get_MDL_no`
- `c_get_MDL_names`

The `$BASE_MDL` settings record goes with them, as does the DLL-first branch in
the five model routers (`usr_exc_models`, `usr_tor_models`, `usr_inj_models`,
`usr_twop_models`, `usr_dctl_models`), which now resolve a model name through
their built-in table alone.

**Nothing loses working functionality**

The loader was only ever compiled under Intel Fortran on Windows:

```text
#if defined __INTEL_COMPILER && (defined _WIN64 || defined _WIN32)
```

Every binary distributed from this project is a gfortran build, so the four
entries were already absent from the shipped `ramses.so` and `ramses.dll` on
all three platforms, and `$BASE_MDL` was parsed and then ignored. This release
removes code that no distributed engine could run.

The Python interface drops the matching `sim.load_MDL`, `sim.unload_MDL` and
`sim.get_MDL_no` methods, which raised `AttributeError` against any released
library for the same reason. Nothing ever bound `c_get_MDL_names`.

**`$BASE_MDL` in an existing settings file**

A leftover `$BASE_MDL` line is now reported as an unrecognised record:

```text
***Warning: Record of type $BASE_MDL is not valid, thus skipped***
```

and the run continues. One caveat is worth knowing. The record used to be
exempt from the 20-character field limit that applies to every other record,
so it could carry a full path. That exemption is gone with it, so a
`$BASE_MDL` line whose path is longer than 20 characters now stops the run
while the data files are being read:

```text
fields with more than 20 characters in the following record: ...
```

Delete the line rather than shortening it.

**Custom models**

Build them into the engine with cg-studio, or against the URAMSES kit for your
platform. URAMSES drops its MDL Visual Studio project in the matching release:
it produced `ramsesmdl.dll`, which only this loader could consume. Add custom
models to `dllramses` or `exeramses` instead.

## 3.74.22

*2026-08-17*

### STEPSS GUI

- Save and load a scenario again, without walking the widget tree

## 3.74.21

*2026-08-17*

### STEPSS GUI

- Drop View results, and cascade the windows a run opens

## 3.74.20

*2026-08-17*

### STEPSS GUI

- Let the small-signal plots follow the theme, but not the saved figure
- Stop the Initialization handlers writing the simulation's backup file

## 3.74.19

*2026-08-17*

### STEPSS GUI

- Put the four recording checkboxes on one line

## 3.74.18

*2026-08-17*

### STEPSS GUI

- Address the release by id, never by a tag that does not exist
- Discard only when a platform actually failed
- Publish a release only when all three platforms built

## 3.74.17

*2026-08-17*

### STEPSS GUI

- Drop the plot refresh interval field, which did nothing

## 3.74.16

*2026-08-17*

### STEPSS GUI

- Fix six more copy-paste bugs found auditing for the last one
- Spell the observable types correctly, from one list

## 3.74.15

*2026-08-16*

### STEPSS GUI

- Give the app-image build the token the jar build has
- Fix MSI upgrades, publish a portable zip, and find Scoop's MSYS2

## 3.74.14

*2026-08-16*

### STEPSS GUI

- Merge: bundled example test systems, opened from File > Open Examples

## 3.74.13

*2026-08-16*

### STEPSS GUI

- Merge: a small-signal run as one archive, saved and loaded

## 3.74.12

*2026-08-16*

### STEPSS GUI

- Merge origin/main (Release v3.74.11)
- Merge: a .deb an APT archive can serve

## 3.74.11

*2026-08-16*

### STEPSS GUI

- Merge: startup splash, update check and licence dialog
- Plan: startup splash, startup update check, rebuilt licence dialog
- Spec revision: rename both preference names, and fix the splash on bundles
- Spec: startup splash, startup update check, and a rebuilt licence dialog
- Merge: stage-payloads init
- Merge: uramses marker check

## 3.74.10

*2026-08-15*

### STEPSS GUI

- Merge: dock icon

## 3.74.9

*2026-08-15*

### STEPSS GUI

- Name the installer type instead of assuming the default

## 3.74.8

*2026-08-15*

### STEPSS GUI

- Merge: native bundles

## 3.74.7

*2026-08-15*

### STEPSS GUI

- Merge: post-rename tidy
- Merge: package rename

## 3.74.6

*2026-08-15*

### STEPSS GUI

- Merge: drop the edition claim
- Merge: open on System Data

## 3.74.5

*2026-08-15*

### STEPSS GUI

- Merge: banner lifetime

## 3.74.4

*2026-08-15*

### STEPSS GUI

- Merge: dialog pass

## 3.74.3

*2026-08-15*

### STEPSS GUI

- Merge: status and state

## 3.74.2

*2026-08-15*

### STEPSS GUI

- Merge: tab layout
- Say what changed here, not only what changed upstream

## 3.74.1

*2026-08-15*

### STEPSS GUI

- Merge: look and feel
- Record that the deferred EIG parameters landed

## 3.74

*2026-08-14*

### RAMSES 3.74

Small-signal analysis driven from a disturbance file can now choose its own
thresholds. Previously only the `run_ssa` C entry point could, so anything
driving the engine as a subprocess was stuck with the defaults.

**`EIG` accepts `real_limit` and `pf_threshold`**

The `EIG` record takes two optional parameters:

```text
time EIG basename
time EIG basename real_limit pf_threshold
```

- `real_limit` is the dominance threshold on `Re(lambda)`, in 1/s, default
  `-1.0`. A mode is flagged dominant, and so appears in `basename_pf.dat` and
  `basename_ms.dat`, when `Re(lambda) > real_limit`.
- `pf_threshold` is the participation factor floor, default `0.05`.
  Participation rows below it are not written, so absence means "below
  threshold" and never "zero".

Both are recorded verbatim in the header of `basename_modes.dat`, so a set of
results always carries the thresholds that produced it.

The defaults are unchanged, so an existing disturbance file produces exactly
the results it did before.

**The pair is given together, or not at all**

Unlike every other record in the format, `EIG` does not quietly ignore
trailing text. These are all refused, with the process exiting 78 and writing
no results files:

| Record | Refused because |
|---|---|
| `EIG 'ssa' -0.5` | only one of the pair was given |
| `EIG 'ssa' abc 0.10` | a parameter is not a number |
| `EIG 'ssa' -0.5 0.10 junk` | more than the two parameters |

The reason for refusing rather than falling back is that the alternative is
invisible. A record read as two items and silently truncated produces a
complete, entirely normal-looking results set computed with thresholds nobody
asked for, and nothing in the output would say so.

That same property is worth knowing when using this against an older engine.
RAMSES reads these records list-directed, so a release before 3.74 accepts a
record carrying the two parameters without any error and analyses with its own
defaults. Tools that write these parameters should check the engine version
first; the engine cannot report the mismatch.

**Documentation fix**

`docs/INPUT_FORMAT.md` stated that `EIG` under `$OMEGA_REF COI` logs a warning
and skips the event, as `JAC` does. It does not: it refuses. The `omegaCOI`
equations and the device sensitivities to them are not part of the assembled
Jacobian, so the reduction would silently hold the centre-of-inertia speed
constant. Since `COI` is the default reference frame, this is reached by
writing no `$OMEGA_REF` record at all.

## 3.73

*2026-08-13*

### RAMSES 3.73

Maintenance release. No engine changes: the sources are identical to v3.72
apart from the version constant.

There are no functional differences from v3.72 for any consumer. Upgrading is
optional and carries no behaviour change.

**Carried over from v3.71**

v3.71 fixed a silent loss of a Jacobian contribution in the sparse-matrix
assembly, affecting Windows builds. If you are upgrading from v3.70 or
earlier on Windows, see the v3.71 notes.

## 3.72

*2026-08-13*

### RAMSES 3.72

Maintenance release. No engine changes: the sources are identical to v3.71
apart from the version constant. This release exists to exercise the release
pipeline end to end, including a new notification to stepss-java-ui.

**Release automation**

Publishing a RAMSES release now also notifies **stepss-java-ui**, alongside
the existing notifications to stepss-uramses and stepss-python-ui. The Java
interface pins a RAMSES release and bundles its standalone executables; it
previously discovered new releases by polling once a day, so a release took up
to 24 hours to reach a STEPSS build. It now hears immediately.

Because the Java interface pins both RAMSES and URAMSES, and URAMSES publishes
its matching release a few minutes after this one, its workflow waits for that
tag before re-pinning. Both pins therefore always move together.

**Carried over from v3.71**

v3.71 fixed a silent loss of a Jacobian contribution in the sparse-matrix
assembly, affecting Windows builds. If you are upgrading from v3.70 or
earlier on Windows, see the v3.71 notes.

## 3.60

*2026-08-13*

### RAMSES 3.60

Infrastructure release. **No solver changes:** the simulation results of 3.60 are those of 3.59, and the Nordic voltage-collapse regression gate reproduces the 3.59 baseline on Linux, Windows and macOS.

**Release assets renamed**

The shared-library bundles are now published as:

- `ramses-libs-linux-v3.60.zip` (`ramses.so`)
- `ramses-libs-windows-v3.60.zip` (`ramses.dll`)
- `ramses-libs-macos-arm64-v3.60.zip` (`ramses.so`)

They were previously published under a name carrying the Python package's former branding. These archives hold only the RAMSES shared library, so they are named after the engine. The module kits (`uramses-modules_*`) and the standalone executables (`ramses-*-x86_64`, `ramses-macos-arm64`) keep their names.

If you consume these archives from a script, update the names. Anything pinning an earlier tag is unaffected: the previous names remain on the releases that published them.

**No action for most users**

The `stepss` Python package and URAMSES both pick this release up through their own automation. Nothing to do if you install through either.

## 3.59

*2026-08-12*

### RAMSES 3.59

Version bump to 3.59. Binaries are rebuilt and published by the release workflow, which then dispatches to stepss-uramses and stepss-python-ui.

## 3.58

*2026-08-11*

### RAMSES 3.58

Maintenance release. No functional change to the simulator: the version constant moves to 3.58 and the binaries are rebuilt.

3.57 collapsed `exc_GENERIC3` and `exc_GENERIC4` into a single `exc_GENERIC` and removed both old names. If a data file still names either, change it to `exc_GENERIC`; the 20 data parameters and their order are unchanged. See the v3.57 notes.

**Verification**

- Nordic regression gate passes against `tests/baselines/nordic_baseline.npz` with `max |diff| = 0.0`.

**Downstream**

URAMSES and the `stepss` Python package pick this up automatically. From this release on, the version number of the `stepss` Python package tracks the RAMSES it bundles, so the wheel that carries these binaries is `3.58`.

## 3.56

*2026-08-10*

### RAMSES 3.56

Minor release. No change to simulation behaviour: everything here is build, CI and repository housekeeping.

* CI actions moved off Node 20 and on to the current stable majors (checkout v7, setup-python v7, upload-artifact v7, download-artifact v8). GitHub had been force-running the old ones on Node 24 and warning on every run.
* The root Makefile shim and the checked-in VS Code settings are gone.
* README punctuation.

### DYNGRAPH 1.3.0

Minor release. No functional change to DYNGRAPH: this release carries the CI update and nothing else.

* CI actions moved off Node 20 and on to the current stable majors (checkout v7, upload-artifact v7, download-artifact v8). GitHub had been force-running the old ones on Node 24 and warning on every run.

### CODEGEN 5.2.0

Minor release. No functional change to the code generator: build, CI and repository housekeeping only.

* CI actions moved off Node 20 and on to the current stable majors (checkout v7, upload-artifact v7, download-artifact v8).
* Authorship corrected: CODEGEN is Thierry Van Cutsem's work.
* README punctuation.

## 3.55.3

*2026-08-09*

No change that affects users.

## 3.55.2

*2026-08-09*

No change that affects users.

## 3.55.1

*2026-08-09*

No change that affects users.

## 3.55

*2026-08-08*

No change that affects users.
