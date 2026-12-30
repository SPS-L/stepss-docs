---
title: Eigenanalysis
description: Small-signal stability analysis with RAMSES, from running it to reading the results
---

RAMSES performs small-signal stability analysis. It linearises the model of the
system at one instant of a simulation, computes all the eigenvalues, and writes
the modes with their damping ratios, participation factors and mode shapes to
files.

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

whose eigenvalues are the system modes. The state matrix exists only if $g_y$ is
nonsingular. If it is singular, the analysis stops with a message.

For each eigenvalue $\lambda = \sigma \pm j\omega$:

| Quantity | Definition |
|---|---|
| Frequency | $f = \lvert\omega\rvert / 2\pi$ in Hz |
| Damping ratio | $\zeta = -\sigma / \lvert\lambda\rvert$ |

A mode with $\zeta < 0$ grows rather than decays: the operating point is
small-signal unstable.

## Running an analysis

An analysis needs a time, at which the model is linearised, and a basename, which
is the first part of the names of the results files. There are three ways to run
one.

**In STEPSS GUI**, fill in the results directory, the basename and the analysis
time on the [Analysis tab](/gui/interface/#analysis), and press **Run
small-signal stability analysis**.

**In Python**, call `ssa.run()`:

```python
import stepss
from stepss import ssa

case = stepss.cfg()
case.addData("lf.dat")
case.addData("dyn.dat")

res = ssa.run(case, basename="ssa")
res.electromechanical().table()
res.electromechanical().splane()
```

See the [`stepss.ssa` reference](/python/api-reference/#stepssssa-small-signal-stability-analysis)
for its other arguments and for the functions that filter and plot the results.

**In a simulation of your own**, add an `EIG` record to the disturbance file. This
one runs the analysis at 1 s with the basename `ssa`:

```
1.000 EIG 'ssa'
```

### Analysis time

The analysis time is the simulated time at which RAMSES linearises the model and
computes the eigenvalues. Set it in **Analysis time t [s]** on the Analysis tab of
STEPSS GUI, or with the `t` argument of `ssa.run()` in Python. In a disturbance
file it is the time at the start of the `EIG` record.

RAMSES first simulates the case from 0 s to the analysis time, and then analyses
the operating point it has reached:

- **0.001 s** analyses the initial operating point. This is the default, and the
  smallest value that the GUI and `ssa.run()` accept.
- **A later time**, for example 10 s, analyses the point reached after 10 s of
  simulation. Use it when the case does not start in steady state and needs time
  to settle.

The results are meaningful only if the system is in steady state at the analysis
time. To check, run the analysis at 0.001 s and at a later time. If the
eigenvalues differ, the case did not start in steady state: choose a time after
the transient has died out.

The GUI simulates without disturbances up to the analysis time. `ssa.run()` does
the same when the case has no disturbance file. When the case has one, its
disturbances are applied, and the analysis time must be earlier than its `STOP`
record.

### Reference frame

The analysis uses the reference frame set in the case with
[`$OMEGA_REF`](/user-guide/solver-settings/#reference-frame). `SYN` and `COI` give
the same eigenvalues, except for small numerical differences: about $10^{-4}$
relative with the default [`$FIN_DIFFER`](/user-guide/solver-settings/#finite-difference-values)
values.

Each island has one zero eigenvalue, for the common rotor angle. Under `SYN` it
can appear as a small real number of either sign. A small positive value of this
eigenvalue is not an instability.

In both frames, the speed of the centre of inertia of each island,
$\omega_{coi}$, is an algebraic variable of the linearised model. The model
includes the effect of $\omega_{coi}$ on the damping torque of the machines,
$D(\omega - \omega_{coi})$, and on the injector and two-port models that use it as
the system frequency. In an island with an infinite bus, $\omega_{coi} = 1$.

## Output files

Each analysis writes three text files. `<name>` in the file names is the basename.
Each file starts with a header of `#` comment lines, and all three contain every
mode.

`ssa.run()` and `ssa.load()` read the files in Python. To read them with your own
code, note that `<name>_modes.dat` has only numeric columns, so `numpy.loadtxt`
reads it. The other two contain device names, which can include blanks: read them
by fixed column positions.

### `<name>_modes.dat`

One line per mode.

| Column | Meaning |
|---|---|
| `index` | Mode number, 1-based |
| `re`, `im` | Real and imaginary parts of $\lambda$ |
| `zeta` | Damping ratio |
| `freq_hz` | Frequency in Hz |
| `smp` | 1 if the eigenvalue is distinct from all others, 0 if it is repeated; see [Degenerate modes](#degenerate-modes-and-why-the-smp-column-matters) |

The header gives the number of states (`nstates`) and of algebraic variables
(`nalg`), the analysis time, the tolerance used for `smp` (`gap_tol`), and the
smallest participation factor written to `<name>_pf.dat` (`pf_floor`).

### `<name>_pf.dat`

Participation factors, one line per mode and state:
`mode`, `state`, `pf`, `family`, `device`, `variable`. The `pf` column is the
participation factor.

The participation of state $k$ in mode $i$ is $p_{ki} = \lvert w_{ki}\,v_{ki}\rvert$,
built from the left and right eigenvectors and normalised so each mode's largest
entry is 1.

Only participation factors above
[`$PF_THRES`](/user-guide/solver-settings/#participation-factor-floor), `1e-3` by
default, are written. A state that is missing for a mode has a smaller
participation factor, not necessarily zero. Raise `$PF_THRES` to make the file of a
large system smaller, or lower it to see smaller entries.

### `<name>_ms.dat`

Mode shapes, one line per mode and machine:
`mode`, `state`, `magnitude`, `angle_deg`, `device`.

The mode shape is the rotor-speed part of the right eigenvector. In each mode the
largest magnitude is 1, and the angles are relative to the machine with that
magnitude.

## Saving a run as one archive

STEPSS GUI can save an analysis as one `.zip` or `.tar.gz` file, together with the
Jacobian matrix it was computed from. Press **Save dynamic Jacobian...** on the
Analysis tab and choose the format in the dialog. **Load dynamic Jacobian...**
opens a saved archive in a new results window, so you can compare it with other
runs. In Python, use
[`ssa.save_archive()` and `ssa.load_archive()`](/python/api-reference/#stepssssa-small-signal-stability-analysis).

| In the archive | Content |
|---|---|
| `stepss-ssa.txt` | The basename, the engine version and the analysis time |
| `<name>_modes.dat`, `<name>_pf.dat`, `<name>_ms.dat` | The results files described above |
| `<name>_eqs.dat`, `<name>_var.dat`, `<name>_val.dat`, `<name>_struc.dat` | The Jacobian matrix, as written by the [`JAC` disturbance](/user-guide/disturbances/#export-jacobian-matrix) |

The archive does not contain the data files, the solver settings or the
disturbance file. Keep the case as well if you want to run the analysis again.

STEPSS GUI cannot open an archive without `stepss-ssa.txt`, or results files that
are not in an archive. To read results files from a directory, use `ssa.load()` in
Python.

## Degenerate modes, and why the `smp` column matters

Machines with the same model and the same parameters give repeated eigenvalues,
also called degenerate modes. In the Kundur two-area system, 20 of the 70 modes
share their eigenvalue with another mode.

The eigenvectors of a repeated eigenvalue are not unique, so its participation
factors and mode shape have no physical meaning. **Do not interpret the
participation factors or the mode shape of a mode with `smp` = 0.**

`smp` is 1 when the eigenvalue differs from every other by more than `gap_tol`
(`1e-6`), and 0 otherwise.

## When no results are produced

When RAMSES cannot compute the eigenvalues:

- it writes none of the three results files;
- the simulation ends at the analysis time, so later disturbances are not applied;
- it gives the reason in a message.

Where you find the message depends on how you ran the analysis:

| You ran it from | Where the message is |
|---|---|
| STEPSS GUI | At the end of the run output on the Analysis tab. A warning above the tabs says that no results were produced |
| `ssa.run()` in Python | In the `RAMSESError` that is raised, and in [`getLastErr()`](/python/api-reference/) |
| An `EIG` record in your disturbance file | At the end of the simulation log |

These are the messages and what to do about each:

| The message says | What it means | What to do |
|---|---|---|
| the system has *N* states, above the `$EIG_MAX_STATES` limit | The system has more states than the limit, 5000 by default | Raise [`$EIG_MAX_STATES`](/user-guide/solver-settings/#small-signal-analysis-size-limit) if the machine has the memory, or compute selected modes with `scipy.sparse.linalg.eigs` from the descriptor matrices that [`getJac()`](/python/api-reference/#getjac) returns |
| the system has no differential states to analyse | The case has no dynamic models with states | Check that the dynamic data file is loaded |
| the algebraic block gy could not be factorized | The network and algebraic equations cannot be solved for the algebraic variables at this operating point, so no state matrix exists | Check that the case starts from a converged power flow in steady state, and that the operating point is not at a voltage stability limit |
| `EIG`: takes a basename only | The `EIG` record carries more than a basename | Write it as `EIG 'name'`. The participation floor is set with [`$PF_THRES`](/user-guide/solver-settings/) |

Any other message means that the eigenvalue computation failed.
[Report it](/resources/mailing-list/#questions-and-problem-reports) with the case.

## Worked example

The [Kundur two-area system](/test-systems/kundur/) is the standard inter-area
oscillation benchmark. The `stepss` package has a notebook for it in
`examples/eigenanalysis/`. The electromechanical modes with and without power
system stabilisers (PSS) are:

| | inter-area | area 1 local | area 2 local |
|---|---|---|---|
| **without PSS** | 0.625 Hz, $\zeta$ = **-0.0233** | 1.085 Hz, $\zeta$ = 0.099 | 1.116 Hz, $\zeta$ = 0.097 |
| **with PSS** | 0.624 Hz, $\zeta$ = **+0.1087** | 1.242 Hz, $\zeta$ = 0.288 | 1.295 Hz, $\zeta$ = 0.287 |

Without the stabilisers, the inter-area damping ratio is negative: the 0.62 Hz
oscillation between the two areas grows, and the operating point is small-signal
unstable. With them, the damping ratio is positive. The results reproduce Kundur,
*Power System Stability and Control*, Example 12.6.

The participation factors show which machines take part in each mode. With factors
below 0.05 left out, the 1.085 Hz mode lists only G1 and G2, the 1.116 Hz mode only
G3 and G4, and the inter-area mode all four.

In STEPSS GUI, the results window opens when the analysis ends. This is the window
for the case with stabilisers:

<img src="/images/screenshots/gui-ssa-results-light.png"
     alt="The small-signal results window for the Kundur case. Above the table are an electromechanical only tick, a real part above tick with a value beside it and a damping ray zeta box set to 0.05, and a participation factor at least field, with a count of how many modes are shown. The table lists the electromechanical modes with frequency, damping ratio and real and imaginary parts; the 0.6237 Hz inter-area mode at a damping ratio of 0.1087 is selected. An s-plane plot on the right places every mode against a stability boundary at the imaginary axis and a dashed constant-damping ray, with the origin in view and Reset zoom and Save plot buttons beneath it. Below, the Participation panel lists the selected mode's largest contributions, the machines' speed and angle states, and a polar mode-shape plot shows the machines of one area swinging opposite to the other."
     class="dark:sl-hidden" />
<img src="/images/screenshots/gui-ssa-results-dark.png"
     alt="The small-signal results window for the Kundur case. Above the table are an electromechanical only tick, a real part above tick with a value beside it and a damping ray zeta box set to 0.05, and a participation factor at least field, with a count of how many modes are shown. The table lists the electromechanical modes with frequency, damping ratio and real and imaginary parts; the 0.6237 Hz inter-area mode at a damping ratio of 0.1087 is selected. An s-plane plot on the right places every mode against a stability boundary at the imaginary axis and a dashed constant-damping ray, with the origin in view and Reset zoom and Save plot buttons beneath it. Below, the Participation panel lists the selected mode's largest contributions, the machines' speed and angle states, and a polar mode-shape plot shows the machines of one area swinging opposite to the other."
     class="light:sl-hidden" />

The window has four parts:

- The **table** gives the frequency, the damping ratio, and the real and imaginary
  parts of each mode. Select a mode here to see its details.
- The **s-plane** shows each mode as a circle, crimson if the mode is unstable and
  filled if it is selected. The stability boundary is the imaginary axis. The
  dashed line is the [damping ray](#the-damping-ray).
- The **Participation** panel lists the states that take part in the selected mode,
  with their participation factors in the last column. The largest factor in each
  mode is 1.
- The **mode shape** shows how the machines move relative to each other. Here G1
  and G2 swing against G3 and G4, so the 0.62 Hz mode is the inter-area mode.

### Filtering and zooming

Four controls above the table change what is displayed. The analysis does not have
to run again.

| Control | What it does |
|---|---|
| **electromechanical only** | Shows only the modes from 0.1 to 2.5 Hz, the range of the rotor-angle modes. On by default |
| **real part above** | Shows only the modes with a real part above the value beside it. Off by default |
| **damping ray $\zeta$** | Sets the damping ratio of the dashed line on the s-plane. It hides no modes |
| **participation factor at least** | Shows only the entries of the Participation panel at or above the value beside it |

The count below the controls says how many modes are shown.

Use **real part above** when you display the full spectrum. Fast modes far to the
left stretch the real axis and squeeze the other modes against the stability
boundary. The s-plane adjusts its axes to the modes that remain, and always
includes the origin.

To zoom in, drag a rectangle on the s-plane. To zoom out, press **Reset zoom** or
double-click the plot. **Save plot...** saves the s-plane as it is on
screen, zoomed or not, as an SVG file with a white background.

### The damping ray

The dashed line on the s-plane is a line of constant damping ratio $\zeta$. It
starts at the origin, at an angle of $\arcsin\zeta$ from the imaginary axis. A mode
to the left of the line has a higher damping ratio than $\zeta$, and a mode to the
right a lower one.

The default is $\zeta$ = 0.05, the usual planning criterion. To change it, type a
value from 0 up to, but not including, 1 in the **damping ray $\zeta$** box.

## See Also

- [Export Jacobian Matrix](/user-guide/disturbances/#export-jacobian-matrix), the
  `JAC` disturbance, to export the matrices
- [`getJac()`](/python/api-reference/#getjac), the matrices as SciPy sparse
  objects, for use with your own solver
- [Kundur Two-Area System](/test-systems/kundur/)
