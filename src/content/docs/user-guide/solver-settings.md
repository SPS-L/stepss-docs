---
title: Solver Settings
description: Configuration parameters for the RAMSES solver
---

Solver settings control the behavior of the RAMSES simulation engine. They are specified as records starting with `$` in the data files.

A setting that is not in the data files has its default value. When you run several
cases in one Python session, the settings of one case do not affect the next.

## Watch it

Episode 4 of the [video series](/resources/videos/), *Solvers, Tolerances and Parallelism*, covers this page.

<div class="video-embed"><iframe src="https://www.youtube-nocookie.com/embed/D5n5mvveT3c" title="STEPSS Episode 4: Solvers, Tolerances and Parallelism" loading="lazy" allowfullscreen allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture"></iframe></div>

## Sampling and Output

### Plot Step

Sampling time for observed variables:

```
$PLOT_STEP time(s) ;
```

Default: 0.01 s.

### Display Profiling

Write to the log, at the end of the simulation, how much computing time each part of it took:

```
$DISP_PROF T/F ;
```

Default: `F`.

### Run-Time Refresh Rate

How often the curves displayed during a simulation are updated, in seconds of real
time:

```
$GP_REFRESH_RATE time_interval(s) ;
```

Default: 1 s.

### Gnuplot Invocation

This record has no effect and can be removed from your files.

```
$CALL_GP T/F ;
```

### Gnuplot Output Mode

During a simulation with run-time curves, RAMSES also writes the Gnuplot script
`temp_display.plt`. This record selects whether the script draws on the screen
(`term`) or to a PNG file (`png`). It has no effect on the curves that STEPSS
displays:

```
$GP_MODE term/png ;
```

Default: `term`.

### Observable Buffer Size

Largest amount of memory used to store observables during a simulation:

```
$OBS_BUFFER_SIZE size(GB) ;
```

Default: 8 GB. Set this to less than half of your available RAM for large simulations.

## System Parameters

### Base Power

Sets the global base power of the system:

```
$S_BASE BASE(MVA) ;
```

Default: 100 MVA. The power flow has its own record, [`$SBASE`](/user-guide/power-flow/#computation-control-parameters).

### Nominal Frequency

```
FNOM Frequency(Hz) ;
```

Default: 50 Hz.

### Reference Frame

```
$OMEGA_REF SYN/COI ;
```

- `SYN`: Synchronous reference frame (suitable for short-term simulations)
- `COI`: Center of inertia reference (suitable for long-term simulations). This is the default

See [Reference Frames](/user-guide/reference-frames/) for details.

## Numerical Parameters

### Newton Tolerance

Convergence tolerances of the Newton iterations: the largest mismatch of the network equations (pu), and the absolute and relative tolerances of the injectors:

```
$NEWTON_TOLER NETWORK_TOLERANCE INJ_ABSOLUTE_TOLERANCE INJ_RELATIVE_TOLERANCE ;
```

Default values: `1e-03`, `5e-04`, `5e-04`.

### Finite Difference Values

RAMSES computes the Jacobian matrices of the injectors numerically, by changing each variable $x$ by a small step. The step is the larger of `proportional_value` $\times\, |x|$ and `absolute_value`:

```
$FIN_DIFFER proportional_value absolute_value ;
```

Default values: `1e-05`, `1e-05`.

### Full Jacobian Update

With `T`, RAMSES updates the whole Jacobian each time an update is needed. With `F`, it updates only the parts that need it:

```
$FULL_UPDATE T/F ;
```

Default: `F`.

### Skip Converged Blocks

With `T`, injectors that have converged are not solved again in the remaining Newton iterations of the time step:

```
$SKIP_CONV T/F ;
```

Default: `F`.

### Maximum Fault Value

Largest admittance of a [fault](/user-guide/disturbances/#three-phase-short-circuit-impedance), in pu. A fault with a larger admittance is applied with zero impedance:

```
$MAX_FAULT value ;
```

Default: `1e05`.

### Minimum Branch Impedance

Branches whose series impedance magnitude is below this threshold have their resistance/reactance floored to it, to avoid a singular network admittance matrix:

```
$ZMIN value(pu) ;
```

Default: `1e-05`.

## Advanced Solver Options

### Solution Scheme

```
$SCHEME DE ;
```

`DE` is the only value, and this record can be left out. With any other value, the
simulation does not start.

### Small-Signal Analysis Size Limit

Largest number of states accepted by [small-signal analysis](/user-guide/eigenanalysis/):

```
$EIG_MAX_STATES Number ;
```

Default: `5000`. A system with more states is not analysed. The memory needed grows
with the square of the number of states: about 2 GB for 5000 states, and 8 GB for
10000.

### Participation Factor Floor

[Small-signal analysis](/user-guide/eigenanalysis/#name_pfdat) writes to
`<name>_pf.dat` only the participation factors above this value:

```
$PF_THRES Number ;
```

Default: `1e-3`.

### Latency Settings

With latency, machines and injectors whose power varies very little are not solved at every time step. It is active when the latency tolerance in the [`CONTINUE SOLVER`](/user-guide/disturbances/#continue-solver) record is larger than zero.

```
$LATENCY OBS_TIME_WINDOW(s) EARLY_STOP(T/F) ;
```

- `OBS_TIME_WINDOW`: time window over which the variation of the power is evaluated. Default: 5 s.
- `EARLY_STOP`: with `T`, the simulation stops when all equipment is latent. Default: `F`.

### Subnetwork Latency

Apply latency also to the [subnetworks](/user-guide/network/#subnetworks) of the case. A subnetwork that varies by less than the latency tolerance is not solved at every time step:

```
$LAT_SUBNETS T/F ;
```

Default: `F`.

### Load Restoration Time Constant

```
$T_LOAD_REST time(s) ;
```

Default: 0.1 s. This is the recovery time constant $T_r$ of every [`LOAD`](/models/injectors/loads/#load-exponential-recovery-load) injector. `RESTLD` has its own time constant in its record.

### Network Frequency Update

Rescale the network admittances with the frequency of the island they belong to:

```
$NET_FREQ_UPD T/F ;
```

Default: `F`. With `F`, every admittance is computed once at the nominal frequency $f_N$. With `T`, each network element is rescaled at every time step with the per-unit center-of-inertia speed of its island,

$$
\nu = \frac{\omega_{COI}}{\omega_N},
$$

taken from the previous time step. The rescaling applies under both reference frames, `$OMEGA_REF SYN` and `$OMEGA_REF COI`. An inductive reactance $X = \omega L$ and a capacitive susceptance $B = \omega C$ grow with frequency, a capacitive reactance $X = -1/(\omega C)$ and an inductive susceptance $B = -1/(\omega L)$ shrink with it, and resistances are unchanged:

| Element | Nominal value | Value at speed $\nu$ |
|---|---|---|
| Series reactance of a line or transformer, inductive ($X > 0$) | $X$ | $\nu X$ |
| Series reactance of a line or transformer, capacitive ($X < 0$) | $X$ | $X/\nu$ |
| Shunt susceptance of a branch end or a `SHUNT`, capacitive ($B > 0$) | $B$ | $\nu B$ |
| Shunt susceptance of a branch end or a `SHUNT`, inductive ($B < 0$) | $B$ | $B/\nu$ |
| Reactance of an impedance load (`IMPLOAD` or `M_`), inductive ($X > 0$) | $X$ | $\nu X$ |
| Reactance of an impedance load (`IMPLOAD` or `M_`), capacitive ($X < 0$) | $X$ | $X/\nu$ |

A series admittance $g + jb$ is converted to $R + jX$ with $R = g/(g^2+b^2)$ and $X = -b/(g^2+b^2)$, its reactance is rescaled, and the result is converted back, so the resistance of a branch stays at its nominal value. The origin side of a branch uses the speed of the island of its origin bus, and the extremity side that of its extremity bus. All elements of a branch open at one end use the speed of the island of the closed end. A [non-reciprocal two-port](/user-guide/network/#non-reciprocal-two-ports) (`NRTP`) keeps its nominal admittances, because its record does not give the resistances, reactances and susceptances behind them.

The branch flows reported as observables, shown in the run-time display, and read by discrete controllers, and the reported powers of impedance loads, are computed with the same rescaling. They use the island speed at the end of the time step, and the network solution uses the speed at the previous step, so the two differ slightly while the speed changes.

## Parallel Computing

### Number of Threads

```
$NB_THREADS Number ;
```

Default: `0`, which uses all the processors of the computer. `1` switches parallel computing off.

The free version is limited in the number of threads; see [License](/getting-started/license/#ramses-solver-license).

### Thread Distribution Strategy

```
$OMP STA/DYN/GUI chunk ;
```

| Option | Description |
|--------|-------------|
| `STA` | Static assignment (better for NUMA computers, such as those with several processor sockets) |
| `DYN` | Dynamic assignment (better for other computers). This is the default |
| `GUI` | Guided assignment |

`chunk` is the number of consecutive injectors assigned to a thread at a time. With `0`, RAMSES chooses it.

## License

Provide the licensee e-mail and the 64-character license key. A valid key lifts the limits of the free version; [License](/getting-started/license/#requesting-a-commercial-license) says how to obtain one:

```
$LICENSE email license_key ;
```

## Typical Configuration

```
# System base
$S_BASE 100. ;
FNOM 50. ;

# Reference frame (COI for long-term)
$OMEGA_REF COI ;

# Solver tolerances
$NEWTON_TOLER 1e-03 5e-04 5e-04 ;

# Plotting
$PLOT_STEP 0.01 ;

# Parallel computing
$NB_THREADS 2 ;
$OMP DYN 50 ;

# Acceleration features
$SKIP_CONV T ;
$FULL_UPDATE F ;
```

## Next Steps

- [Python API](/python/api-reference/), Run simulations programmatically from Python
- [Test Systems](/test-systems/), Try one of the benchmark systems
