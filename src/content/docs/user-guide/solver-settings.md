---
title: Solver Settings
description: Configuration parameters for the RAMSES solver
---

Solver settings control the behavior of the RAMSES simulation engine. They are specified as records starting with `$` in the data files.

Every setting starts from its default for each case. A setting written for one
case does not carry over to the next when several cases run one after another
in one Python process.

## Watch it

Episode 4 of the [video series](/resources/videos/), *Solvers, Tolerances and Parallelism*, covers this page.

<div class="video-embed"><iframe src="https://www.youtube-nocookie.com/embed/D5n5mvveT3c" title="STEPSS Episode 4: Solvers, Tolerances and Parallelism" loading="lazy" allowfullscreen allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture"></iframe></div>

## Sampling and Output

### Plot Step

Sampling time for observed variables:

```
$PLOT_STEP time(s) ;
```

### Display Profiling

Display profiling results after simulation:

```
$DISP_PROF T/F ;
```

### Run-Time Refresh Rate

How often the engine flushes the run-time observable file, in seconds. A reader
watching that file, such as STEPSS GUI's run-time curve window, polls at this
rate, so it is also how often those curves advance:

```
$GP_REFRESH_RATE time_interval(s) ;
```

### Gnuplot Invocation

Accepted for compatibility, with no effect: the STEPSS interfaces draw the curves themselves.

```
$CALL_GP T/F ;
```

### Gnuplot Output Mode

Which terminal the `.plt` script names, for opening that script in Gnuplot. It
has no effect on the curves STEPSS draws:

```
$GP_MODE term/png ;
```

Default: `term`.

### Observable Buffer Size

Internal memory reserved for storing observables during simulation:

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

### Nominal Frequency

```
FNOM Frequency(Hz) ;
```

### Reference Frame

```
$OMEGA_REF SYN/COI ;
```

- `SYN`: Synchronous reference frame (suitable for short-term simulations)
- `COI`: Center of inertia reference (suitable for long-term simulations)

See [Reference Frames](/user-guide/reference-frames/) for details.

## Numerical Parameters

### Newton Tolerance

```
$NEWTON_TOLER NETWORK_TOLERANCE INJ_ABSOLUTE_TOLERANCE INJ_RELATIVE_TOLERANCE ;
```

Default values: `1e-03`, `5e-04`, `5e-04`.

### Finite Difference Values

Values used to compute Jacobian matrices of injectors numerically:

```
$FIN_DIFFER proportional_value absolute_value ;
```

### Full Jacobian Update

Disable partial Jacobian updates (force full update at every step):

```
$FULL_UPDATE T/F ;
```

### Skip Converged Blocks

Activate/deactivate skipping of converged injectors in Newton iterations:

```
$SKIP_CONV T/F ;
```

### Maximum Fault Value

```
$MAX_FAULT value ;
```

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

RAMSES solves the network and the injectors with the decomposed scheme, which is
the only one, so this record can be left out. Any other value is refused when the
settings are read, and the simulation does not start.

### Small-Signal Analysis Size Limit

Largest state count accepted by [small-signal analysis](/user-guide/eigenanalysis/):

```
$EIG_MAX_STATES Number ;
```

Default: `5000`. The reduced state matrix is solved densely, so the peak
workspace is roughly $10N_x^2$ doubles, about 2.0 GB at the default. Above the
limit the analysis refuses to run.

### Participation Factor Floor

Floor below which a participation entry is not written to `<name>_pf.dat` by
[small-signal analysis](/user-guide/eigenanalysis/#name_pfdat):

```
$PF_THRES Number ;
```

Default: `1e-3`. Its effect on the file is described under [`<name>_pf.dat`](/user-guide/eigenanalysis/#name_pfdat).

### Latency Settings

```
$LATENCY OBS_TIME_WINDOW(s) EARLY_STOP(T/F) ;
```

### Subnetwork Latency

Apply the latency technique at the subnetwork level: subnetworks whose currents change less than the latency tolerance are not recomputed at each step. Only active when subnetworks exist:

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

Default: `F`. With `F`, every admittance is computed once at the nominal frequency $f_N$, which is the usual quasi-static phasor assumption. With `T`, each network element is rescaled at every time step with the per-unit center-of-inertia speed of its island,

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

The branch flows reported as observables, shown in the run-time display, and read by discrete controllers, and the reported powers of impedance loads, are computed with the same rescaling. They use the island speed at the end of the time step, while the network solution of that step is computed with the speed known before it, so the two differ slightly while the speed changes. The network Jacobian keeps the nominal admittances; this affects the Newton iterations only, not the converged solution.

## Parallel Computing

### Number of Threads

```
$NB_THREADS Number ;
```

The free version is limited in the number of threads; see [License](/getting-started/license/#ramses-solver-license).

### Thread Distribution Strategy

```
$OMP STA/DYN/GUI chunk ;
```

| Option | Description |
|--------|-------------|
| `STA` | Static assignment (better for NUMA architectures) |
| `DYN` | Dynamic assignment (better for UMA architectures) |
| `GUI` | Guided assignment |

`chunk` is the number of consecutive injectors assigned to each thread.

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
