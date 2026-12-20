---
title: Eigenanalysis
description: Small-signal stability analysis in RAMSES, computed by the engine itself
---

RAMSES computes small-signal stability analysis internally. It reduces the
linearised differential-algebraic model to a state matrix, solves the dense
eigenproblem, and writes eigenvalues, damping ratios, participation factors and
mode shapes to file. No external tool is involved.

## Watch it

Episode 7 of the [video series](/resources/videos/), *Small Signal Stability and Eigenanalysis*, covers this page.

<div class="video-embed"><iframe src="https://www.youtube-nocookie.com/embed/wEN1N4bCljU" title="STEPSS Episode 7: Small Signal Stability and Eigenanalysis" loading="lazy" allowfullscreen allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture"></iframe></div>

## What is computed

The linearised model is a set of differential-algebraic equations,

$$
\begin{aligned}
\Delta\dot{x} &= f_x\,\Delta x + f_y\,\Delta y \\
0 &= g_x\,\Delta x + g_y\,\Delta y
\end{aligned}
$$

with states $x$ and algebraic variables $y$. Eliminating $\Delta y$ gives the
state matrix

$$A_{sys} = f_x - f_y\,g_y^{-1}\,g_x$$

whose eigenvalues are the system modes. RAMSES assembles the unreduced Jacobian,
factorises $g_y$ once with KLU, forms $A_{sys}$, and solves it with LAPACK.
The elimination exists only if $g_y$ is nonsingular, which is what makes the
model index-1; a singular $g_y$ is reported rather than worked around.

For each eigenvalue $\lambda = \sigma \pm j\omega$:

| Quantity | Definition |
|---|---|
| Frequency | $f = \lvert\omega\rvert / 2\pi$ in Hz |
| Damping ratio | $\zeta = -\sigma / \lvert\lambda\rvert$ |

A mode with $\zeta < 0$ grows rather than decays: the operating point is
small-signal unstable.

## Running an analysis

Add an `EIG` event to the disturbance file:

```
1.000 EIG 'ssa'
```

or drive it from Python, which supplies the two solver settings itself:

```python
import stepss
from stepss import ssa

case = stepss.cfg()
case.addData("lf.dat")
case.addData("dyn.dat")
case.addDst("nothing.dst")
case.addObs("obs.dat")
case.addTrj("out.trj")

res = ssa.run(case, basename="ssa")
res.electromechanical().table()
res.electromechanical().splane()
```

See the [`stepss.ssa` reference](/python/api-reference/#stepssssa-small-signal-stability-analysis)
for the filters, the participation and mode-shape accessors, and the archive
both interfaces exchange.

Results are computed at the instant the event fires, so where you pause
determines what you get. Small-signal results are only meaningful at an
operating point: pausing mid-swing linearises about a non-equilibrium.

### Analysis time

That instant is the **Analysis time t [s]** field on the GUI's
[Analysis tab](/gui/interface/#analysis), and the `t` argument of `ssa.run`.
The run simulates from the initial operating point, with no disturbances, up
to t and linearises about the point reached there. For `ssa.run` this holds
when the case has no disturbance file of its own; with one, its events fire on
the way and t must fall before its `STOP` record. For example:

- **t = 0.001**, the default, analyses the initial operating point.
  It is the earliest value accepted, because the engine needs one time step
  before it can act on an event.
- **t = 10** first runs a 10 s simulation with no disturbances, then analyses
  the point reached at 10 s. Use it when the model does not initialise
  cleanly and needs a moment to settle.

A case that initialises in steady state gives the same spectrum at both times.
The Kundur case of the [worked example](#worked-example) does: at 0.001 and at
10 it gives the same inter-area mode, 0.6237 Hz at $\zeta = 0.1087$. When the
two disagree, the initial point was not an equilibrium. Pick a t by which the
transient has died out.

### Reference frame

The analysis runs under `$OMEGA_REF SYN` and `$OMEGA_REF COI` alike, and the two
give the same spectrum, as they must: a reference frame is a choice of
coordinates. The linearised model carries the centre-of-inertia speed
$\omega_{coi}$ of each island as an algebraic variable with its own equation in
both frames, together with the sensitivity of every device that reads it: the
machine damping torque $D(\omega - \omega_{coi})$, and the injector and two-port
models that use $\omega_{coi}$ as the system frequency. In the time-domain
simulation this speed is taken from the previous step; in the linearised model
it cannot be, so it is solved with the other algebraic variables. An island
with an infinite bus has $\omega_{coi} = 1$.

The two spectra agree to the accuracy of the derivatives, which RAMSES takes by
forward differences with the [`$FIN_DIFFER`](/user-guide/solver-settings/) step:
about $10^{-4}$ relative at the default step, and $10^{-6}$ with a tighter step
and Newton tolerance. Each island has one zero eigenvalue, for the common
rotor angle. It is computed more accurately under `COI`, where the angles stay
bounded; under `SYN` it can appear as a small real number of either sign, which
is not an instability.

One optional setting, [`$PF_THRES`](/user-guide/solver-settings/), sets the floor below which a participation entry is not written; see [`<name>_pf.dat`](#name_pfdat) below.

Neither `ssa.run()` nor the GUI changes the reference frame of the case.

## Output files

Three files per analysis, named from the basename given to `EIG`, each starting
with a `#` comment header. `<name>_modes.dat` is numeric throughout, so
`numpy.loadtxt` reads it directly. `<name>_pf.dat` and `<name>_ms.dat` also
carry a device name, which may contain blanks, so read them by fixed column
offset; `stepss.ssa` does this for you.

All three carry every mode, and both interfaces filter the modes for display.

### `<name>_modes.dat`

One line per mode, every mode written.

| Column | Meaning |
|---|---|
| `index` | Mode number, 1-based |
| `re`, `im` | Real and imaginary parts of $\lambda$ |
| `zeta` | Damping ratio |
| `freq_hz` | Frequency in Hz |
| `smp` | 1 if the eigenvalue is simple, 0 if degenerate |

The header records `nstates`, `nalg`, the time, `gap_tol`, and `pf_floor`, the
participation floor the run applied.

### `<name>_pf.dat`

Participation factors, one line per mode and state:
`mode`, `state`, `pf`, `family`, `device`, `variable`. The `pf` column is the
participation factor itself.

The participation of state $k$ in mode $i$ is $p_{ki} = \lvert w_{ki}\,v_{ki}\rvert$,
built from the left and right eigenvectors and normalised so each mode's largest
entry is 1.

Written for every mode, and for every entry above
[`$PF_THRES`](/user-guide/solver-settings/), so a state that is absent is below
that floor rather than exactly zero. Without the floor, a system at the `$EIG_MAX_STATES` ceiling of 5000 states would write 25 million rows. No mode is emptied by the floor, because normalisation puts one entry at exactly 1 in every mode. Raise it to bound the file on a large system; lower it to see smaller entries.

### `<name>_ms.dat`

Mode shapes, one line per mode and machine:
`mode`, `state`, `magnitude`, `angle_deg`, `device`.

Rotor-speed components for every mode, normalised so the largest magnitude in
each mode is 1, with **angles relative to that largest entry**, because an
eigenvector's absolute phase is arbitrary. No floor applies.

## Saving a run as one archive

The three files above are only useful together, and a spectrum is only worth
much beside the matrix it was reduced from. **STEPSS GUI** writes all of
them, plus the Jacobian that the [`JAC`
disturbance](/user-guide/disturbances/#export-jacobian-matrix) dumped at the
same instant, into a single `.zip` or `.tar.gz`: **Save dynamic Jacobian...** on
the Analysis tab, with the format chosen in the dialog. **Load dynamic
Jacobian...** beside it opens one back into a results window of its own, leaving
any window already up alone, so an archived run and a fresh one can be read side
by side.

| In the archive | |
|---|---|
| `stepss-ssa.txt` | The manifest: the basename, the engine version and `t` |
| `<name>_modes.dat`, `<name>_pf.dat`, `<name>_ms.dat` | The results above |
| `<name>_eqs.dat`, `<name>_var.dat`, `<name>_val.dat`, `<name>_struc.dat` | The unreduced Jacobian |

**An archive is a record of a result, not an input that reproduces one.** The
data files, the solver settings and the disturbance that produced the run are
not in it. It is something to hand to a colleague, attach to an issue, or come
back to in a year and still be able to read; re-running the analysis needs the
case, which is a separate thing to keep.

When it opens an archive, STEPSS names the engine version recorded in the manifest, and says so when it differs from the engine now in use. An archive carrying no manifest is refused with a reason.

Both formats are ordinary archives that `unzip` and `tar xzf` read, and
everything sits under one directory named for the run. Results sitting loose in a directory are read by `ssa.load()` in Python; STEPSS GUI opens a run either by producing it or by loading an archive.

## Degenerate modes, and why the `smp` column matters

Identical machine models with identical parameters produce identical poles, so
power system spectra are heavily degenerate. In the Kundur two-area system, 20
of 70 modes share an eigenvalue with another mode.

**In a degenerate eigenspace the individual eigenvectors are not unique.** The
participation factors and mode shape of such a mode are therefore
basis-dependent: real numbers that carry no physical meaning and that would come
out differently on another LAPACK build.

The `smp` column is 1 when the gap from this eigenvalue to every other exceeds
`gap_tol` (default `1e-6`, recorded in the header), and 0 otherwise. **Do not
interpret participation factors or mode shapes for a mode flagged 0.**

## When no results are produced

Some cases have no spectrum that can be trusted. RAMSES then stops at the
`EIG` event instead of writing results that would look normal but be wrong.
When that happens:

- none of the three results files is written;
- the simulation ends at the `EIG` event, so nothing after it in the
  disturbance file runs;
- the reason is the last message the engine prints.

Where that message reaches you depends on how you ran the analysis:

| You ran it from | What you see |
|---|---|
| STEPSS GUI | A warning above the tabs saying no results were produced. The engine's reason is at the end of the run output below it |
| `ssa.run()` in Python | A `RAMSESError` carrying the engine's reason, which [`getLastErr()`](/python/api-reference/) also returns |
| A case of your own | The reason at the end of the log |

The message names the cause. The ones you can meet, and what to do about each:

| The message says | What it means | What to do |
|---|---|---|
| the system has *N* states, above the `$EIG_MAX_STATES` limit | The system is too large for the dense eigensolver at the current limit, 5000 states by default | Raise [`$EIG_MAX_STATES`](/user-guide/solver-settings/#small-signal-analysis-size-limit) if the machine has the memory, or compute selected modes with `scipy.sparse.linalg.eigs` from the descriptor matrices that [`getJac()`](/python/api-reference/#getjac) returns |
| the system has no differential states to analyse | The case has no dynamic models with states | Check that the dynamic data file is loaded |
| the algebraic block gy could not be factorized | The network and algebraic equations cannot be solved for the algebraic variables at this operating point, so no state matrix exists | Check that the case starts from a converged power flow in steady state, and that the operating point is not at a voltage stability limit |
| `EIG`: takes a basename only | The `EIG` record carries more than a basename | Write it as `EIG 'name'`. The participation floor is set with [`$PF_THRES`](/user-guide/solver-settings/) |

Any other message comes from the eigensolver itself failing on the state
matrix. That is not something a setting fixes; report it with the case.

## Worked example

The [Kundur two-area system](/test-systems/kundur/) is the standard inter-area
oscillation benchmark, and the `stepss` package ships an annotated notebook for
it under `examples/eigenanalysis/`. Analysed with and without its power system
stabilisers:

| | inter-area | area 1 local | area 2 local |
|---|---|---|---|
| **without PSS** | 0.625 Hz, $\zeta$ = **-0.0233** | 1.085 Hz, $\zeta$ = 0.099 | 1.116 Hz, $\zeta$ = 0.097 |
| **with PSS** | 0.624 Hz, $\zeta$ = **+0.1087** | 1.242 Hz, $\zeta$ = 0.288 | 1.295 Hz, $\zeta$ = 0.287 |

The inter-area damping ratio flips sign with the stabilisers: without them the
0.62 Hz oscillation between the two areas grows and the operating point is
small-signal unstable. This reproduces Kundur, *Power System Stability and
Control*, Example 12.6.

Participation factors separate the two local modes without any prior knowledge
of the topology: the 1.085 Hz mode lists only G1 and G2, the 1.116 Hz mode only
G3 and G4, and the inter-area mode lists all four.

In STEPSS GUI the same run is read from the small-signal results window, which
**Run small-signal stability analysis** on the
[Analysis tab](/gui/interface/#analysis) opens on the run it just made:

<img src="/images/screenshots/gui-ssa-results-light.png"
     alt="The small-signal results window for the Kundur case. Above the table are an electromechanical only tick, a real part above tick with a value beside it and a damping ray zeta box set to 0.05, and a participation factor at least field, with a count of how many modes are shown. The table lists the electromechanical modes with frequency, damping ratio and real and imaginary parts; the 0.6237 Hz inter-area mode at a damping ratio of 0.1087 is selected. An s-plane plot on the right places every mode against a stability boundary at the imaginary axis and a dashed constant-damping ray, with the origin in view and Reset zoom and Save plot buttons beneath it. Below, the Participation panel lists the selected mode's largest contributions, the machines' speed and angle states, and a polar mode-shape plot shows the machines of one area swinging opposite to the other."
     class="dark:sl-hidden" />
<img src="/images/screenshots/gui-ssa-results-dark.png"
     alt="The small-signal results window for the Kundur case. Above the table are an electromechanical only tick, a real part above tick with a value beside it and a damping ray zeta box set to 0.05, and a participation factor at least field, with a count of how many modes are shown. The table lists the electromechanical modes with frequency, damping ratio and real and imaginary parts; the 0.6237 Hz inter-area mode at a damping ratio of 0.1087 is selected. An s-plane plot on the right places every mode against a stability boundary at the imaginary axis and a dashed constant-damping ray, with the origin in view and Reset zoom and Save plot buttons beneath it. Below, the Participation panel lists the selected mode's largest contributions, the machines' speed and angle states, and a polar mode-shape plot shows the machines of one area swinging opposite to the other."
     class="light:sl-hidden" />

Reading that window across is the whole method in one view. The table gives the
frequency and damping of each mode; the s-plane shows how much margin each one
has, with the boundary drawn at the imaginary axis, so a mode crossing it is the
instability. Every mode is one circle there, crimson if it is unstable and
filled if it is the one selected. The dashed line beside the boundary is a
constant-damping ray, described [below](#the-damping-ray). The
**Participation** panel answers which machines make up that mode, its last
column giving the participation factor, normalised so the largest in each mode
is 1. The mode shape answers how those machines move relative to each other:
here G1 and G2 swing against G3 and G4, which is what makes 0.62 Hz the
inter-area mode rather than a local one.

### Filtering and zooming

Four controls sit above the table, and all of them act on results already in
hand. None requires the analysis to be run again.

| Control | What it does |
|---|---|
| **electromechanical only** | Restricts to the 0.1 to 2.5 Hz band, where rotor-angle modes live. On by default |
| **real part above** | Hides modes at or below the value beside it. Off by default |
| **damping ray $\zeta$** | Moves the dashed ray on the s-plane to another damping ratio. A display option: it hides nothing |
| **participation factor at least** | Trims the Participation panel to entries at or above the value beside it |

The count underneath says how many modes are shown.

**real part above** is worth reaching for on a full spectrum: this case is 70 states, most
of them fast controller and network dynamics that no rotor participates in, and
a handful of them sit far enough to the left to stretch the s-plane's real axis
until everything worth reading is squashed against the boundary. The plot refits
its axes whenever the filter changes, so hiding those modes closes the plane in
around what is left.

The fitted window always contains the **origin**, whatever the modes do, so the
imaginary axis and the foot of the damping ray are in every picture and two
runs of different systems can be compared by eye.

For a closer look than a filter gives, **drag a rectangle on the s-plane** to
zoom into it. A zoom is yours and is not widened back to the origin.
**Reset zoom**, beside **Save plot...**, goes back to the fitted window, and
double-clicking the plot does the same. A zoomed plot exports zoomed:
**Save plot...** writes what is on screen, not the whole plane.

### The damping ray

The dashed line running up beside the stability boundary is a line of constant
damping ratio. It leaves the origin at $\arcsin\zeta$ from the imaginary axis,
so a mode to the **left** of it is better damped than that $\zeta$ and a mode to
the right is worse. Because $\zeta$ is a ratio rather than a distance, the real
part a mode is allowed grows with its frequency, which is exactly what the slant
encodes: a 1.7 Hz mode has to sit further left than a 0.35 Hz one to reach the
same damping.

It is drawn at **0.05** by default, the usual planning criterion, and the box
beside **real part above** moves it. Type any value from 0 up to (but not
including) 1; anything else is refused and the box returns to what it was. A plot saved with **Save plot...** is drawn on white whatever theme is in use.

## See Also

- [Export Jacobian Matrix](/user-guide/disturbances/#export-jacobian-matrix), the
  `JAC` disturbance, for exporting the matrices instead of analysing them
- [`getJac()`](/python/api-reference/#getjac), the descriptor matrices as SciPy
  sparse objects, for driving your own solver
- [Kundur Two-Area System](/test-systems/kundur/)
