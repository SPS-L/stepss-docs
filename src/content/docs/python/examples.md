---
title: Examples
description: Practical examples using stepss
---

Unless stated otherwise, the examples use the files of the [Nordic test system](/test-systems/nordic/). Run them from the folder that holds these files.

## Running a Basic Simulation

Define the test case, run the simulation, and extract results:

```python
import stepss

case = stepss.cfg()
case.addData('lf_B.dat')         # network and power-flow solution
case.addData('dyn_B.dat')        # dynamic models
case.addData('settings1.dat')    # solver settings
case.addDst('short_trip_branch.dst')
case.addInit('init.trace')
case.addTrj('output.trj')        # save trajectories for post-processing
case.addObs('obs.dat')           # define which observables to record
case.addCont('cont.trace')
case.addDisc('disc.trace')
case.writeCmdFile('my_case.txt') # save the case, to load it again

ram = stepss.sim()
ram.execSim(case)                # run to completion

ext = stepss.extractor(case.getTrj())
ext.getBus('1041').mag.plot()    # voltage magnitude at bus 1041
```

:::note
Set `$NB_THREADS 0 ;` in the solver settings file to use all available CPU cores
for parallel simulation. Without a license, at most **2 cores** are used. See
[License](/getting-started/license/).
:::

## Pause and Continue

Pause the simulation to read values or add disturbances, then continue it:

```python
ram = stepss.sim()
ram.execSim(case, 0.0)                        # initialise, paused at t=0
ram.contSim(10.0)                             # simulate to t=10 s
ram.contSim(ram.getSimTime() + 60.0)          # advance 60 s from current time
ram.contSim(ram.getInfTime())                 # run until the STOP time
```

## Querying System State

Query bus voltages, branch flows, observables, and parameters while paused:

```python
ram.execSim(case, 10.0)

# Bus voltages
busNames = ['g1', 'g2', 'g3']
voltages = ram.getBusVolt(busNames)   # list of voltage magnitudes (pu)
phases   = ram.getBusPha(busNames)    # list of phase angles (deg)

# Branch power flows
branch_pq = ram.getBranchPow(['1041-1043'])  # [[P_from, Q_from, P_to, Q_to]]

# Component observables: P of injector L_11, vf of exciter g2, Pm of governor g3
comp_type = ['INJ',  'EXC', 'TOR']
comp_name = ['L_11', 'g2',  'g3']
obs_name  = ['P',    'vf',  'Pm']
obs = ram.getObs(comp_type, comp_name, obs_name)

# Component parameters: V0 of exciter g1, KPSS of exciter g2
comp_type = ['EXC', 'EXC']
comp_name = ['g1',  'g2']
prm_name  = ['V0',  'KPSS']
prms = ram.getPrm(comp_type, comp_name, prm_name)

# All component names of a type
all_buses = ram.getAllCompNames('BUS')
all_gens  = ram.getAllCompNames('SYNC')
```

## Adding Disturbances at Runtime

Pause the simulation and add disturbances or parameter changes. The disturbance file here is `nothing.dst`, which has no disturbances and stops at $t = 150$ s:

```python
case.addDst('nothing.dst')
ram.execSim(case, 80.0)

# Generator trip
ram.addDisturb(90.0, 'BREAKER SYNC_MACH g7 0')

# Step change in the voltage setpoint of five LTCs
for i in range(1, 6):
    ram.addDisturb(100.0, f'CHGPRM DCTL {i}-104{i} Vsetpt -0.05 0')

# Move the start of the voltage monitor from 1.3 s to 120.5 s, after the fault
ram.addDisturb(100.0, 'CHGPRM DCTL Voltages DEADTIME 119.2 0')

# Fault, clearance and line trip
ram.addDisturb(120.0, 'FAULT BUS 4032 0. 0.')          # 3-phase short circuit
ram.addDisturb(120.1, 'CLEAR BUS 4032')                # clear fault
ram.addDisturb(120.1, 'BREAKER BRANCH 4032-4044 0 0')  # trip line

ram.contSim(ram.getInfTime())
```

Add the disturbances in order of time, otherwise the run stops with an error.

The settings file of the Nordic system has a voltage monitor, `Voltages`, that stops the run when a bus voltage falls below 0.5 pu. The `DEADTIME` change moves the start of the monitoring after the fault, so that the fault does not stop the run. See [`SIM_MINMAXVOLT`](/models/discrete-controllers/monitoring/#sim_minmaxvolt-voltage-monitoring-minmax).

For full disturbance syntax, see the [Disturbances reference](/user-guide/disturbances/).

## Plotting Results

Extract and plot time-series results after the simulation:

```python
import stepss
ext = stepss.extractor('output.trj')

# Single curve
ext.getSync('g5').S.plot()       # rotor speed of generator g5
ext.getBus('4044').mag.plot()    # voltage magnitude at bus 4044

# Multiple curves on the same plot
curves = [ext.getSync(f'g{i}').S for i in range(1, 5)]
stepss.curplot(curves)

# Exciter and governor outputs
ext.getExc('g1').vf.plot()       # field voltage
ext.getTor('g1').Pm.plot()       # mechanical power

# Branch power flows
ext.getBranch('1041-1043').PF.plot()

# Load, entered as an injector
ext.getInj('L_11').P.plot()
```

Each `plot()` or `curplot()` call opens a matplotlib figure. The figures below
are from the [Kundur two-area system](/test-systems/kundur/), where load `L9`
increases at `t = 1 s`.

`ext.getSync('G1').P.plot()`, one curve:

<img src="/images/screenshots/py-plot-single-light.png"
     alt="Active power produced by generator G1 against time, in megawatts over 60 seconds. It sits at 700 MW until the load step at t equals 1 second, overshoots to 710, oscillates with a decaying amplitude for about ten seconds and then creeps up to settle near 709 MW."
     class="dark:sl-hidden" />
<img src="/images/screenshots/py-plot-single-dark.png"
     alt="Active power produced by generator G1 against time, in megawatts over 60 seconds. It sits at 700 MW until the load step at t equals 1 second, overshoots to 710, oscillates with a decaying amplitude for about ten seconds and then creeps up to settle near 709 MW."
     class="light:sl-hidden" />

`stepss.curplot([...])`, the active power of the four machines on the same axes:

<img src="/images/screenshots/py-plot-multi-light.png"
     alt="Active power produced by generators G1 to G4 against time, four curves on one set of axes with a legend below them. G3 runs alone near 719 MW and settles at 728; G1, G2 and G4 start together at 700 MW and settle together near 709. All four oscillate for about ten seconds after the load step at t equals 1 second."
     class="dark:sl-hidden" />
<img src="/images/screenshots/py-plot-multi-dark.png"
     alt="Active power produced by generators G1 to G4 against time, four curves on one set of axes with a legend below them. G3 runs alone near 719 MW and settles at 728; G1, G2 and G4 start together at 700 MW and settle together near 709. All four oscillate for about ten seconds after the load step at t equals 1 second."
     class="light:sl-hidden" />

`ext.getBus('9').mag.plot()`, the voltage magnitude at bus 9:

<img src="/images/screenshots/py-plot-bus-light.png"
     alt="Voltage magnitude at bus 9 against time, in per unit over 60 seconds. It holds at 0.9714 until the load step at t equals 1 second, drops sharply to 0.957, oscillates briefly and then recovers slowly, reaching about 0.9645 by the end of the run."
     class="dark:sl-hidden" />
<img src="/images/screenshots/py-plot-bus-dark.png"
     alt="Voltage magnitude at bus 9 against time, in per unit over 60 seconds. It holds at 0.9714 until the load step at t equals 1 second, drops sharply to 0.957, oscillates briefly and then recovers slowly, reaching about 0.9645 by the end of the run."
     class="light:sl-hidden" />

Use the matplotlib functions to style or save these figures.

## Live Plotting

Plot chosen quantities while the simulation runs, one panel for each:

```python
import stepss

ram = stepss.sim()
ram.execSim(case, 0.0)                   # initialise, paused at t = 0

mon = stepss.monitor(ram, [
    'BV 4044',                           # voltage magnitude of bus 4044
    'MS g6',                             # rotor speed of machine g6
    'BPO 4041-4044',                     # active power at the branch origin
    'RT RT',                             # elapsed real time (s)
], title='Nordic')

curves = mon.run(step=0.1)               # run until the STOP time
mon.savefig('live.png')
```

`RT RT` shows how fast the simulation runs: the steeper the line, the slower the
simulation. The figure below is from the Kundur two-area system:

<img src="/images/screenshots/py-monitor-light.png"
     alt="A live monitor figure titled Kundur two-area, four panels stacked on a shared time axis running to 60 seconds. From the top: the speed of machine G1 in per unit, the voltage magnitude of bus 9 in per unit, the active power at the origin of branch 7-8 number 1 in megawatts, and the elapsed real time in seconds, which rises as a straight line to about 0.26 seconds."
     class="dark:sl-hidden" />
<img src="/images/screenshots/py-monitor-dark.png"
     alt="A live monitor figure titled Kundur two-area, four panels stacked on a shared time axis running to 60 seconds. From the top: the speed of machine G1 in per unit, the voltage magnitude of bus 9 in per unit, the active power at the origin of branch 7-8 number 1 in megawatts, and the elapsed real time in seconds, which rises as a straight line to about 0.26 seconds."
     class="light:sl-hidden" />

`run` returns one curve for each quantity. Plot them again with `curplot`:

```python
stepss.curplot(curves)
```

To add disturbances while you plot, continue the simulation yourself and call
`sample()` and `refresh()` at each pause:

```python
ram.execSim(case, 0.0)
mon = stepss.monitor(ram, ['BV 4044', 'BV 1041'])
for target in range(10, 160, 10):
    ram.contSim(float(target))
    mon.sample()
    mon.refresh()
    if target == 100:
        ram.addDisturb(105.0, 'CHGPRM DCTL 1-1041 Vsetpt -0.05 0')
```

## Parameter Sweep

Run several simulations with a different value each time and collect the results. Here the time of a generator trip changes. The command file `cmd.txt` must name a disturbance file without disturbances, such as `nothing.dst`:

```python
import stepss
import numpy as np

results = {}
for disturbance_time in [5.0, 10.0, 20.0]:
    case = stepss.cfg('cmd.txt')
    trj_file = f'output_{disturbance_time:.0f}.trj'
    case.addTrj(trj_file)
    case.addObs('obs.dat')

    ram = stepss.sim()
    ram.execSim(case, 0.0)
    ram.addDisturb(disturbance_time, 'BREAKER SYNC_MACH g7 0')
    ram.contSim(ram.getInfTime())
    ram.endSim()

    ext = stepss.extractor(trj_file)
    min_speed = np.min(ext.getSync('g5').S.value)
    results[disturbance_time] = min_speed
    print(f't_dist={disturbance_time:5.1f}s  min_speed={min_speed:.5f} pu')
```

## Eigenanalysis Workflow

`stepss.ssa` runs the [small-signal analysis](/user-guide/eigenanalysis/) of
RAMSES, reads its results and plots them. This example uses the
[Kundur two-area system](/test-systems/kundur/) and analyses its initial operating
point:

```python
import stepss
from stepss import ssa

case = stepss.cfg()
case.addData('lf.dat')
case.addData('dyn.dat')
case.addData('solveroptions.dat')

res = ssa.run(case, basename='ssa', workdir='run1')
res.summary()
```

The results files are written to the folder `run1`. Results of an earlier analysis
with the same basename in that folder are deleted.

Select the modes to show:

```python
em = res.electromechanical()      # rotor-angle modes, 0.1 to 2.5 Hz
em.table()                        # index, frequency, damping ratio, eigenvalue

res.dominant(-1.0).table()        # modes with a real part above -1 1/s
```

Read one mode, and plot:

```python
mode = res.electromechanical(0.4, 0.9)[0]        # the inter-area mode
print('%.4f Hz, zeta = %+.4f' % (mode['freq'], mode['zeta']))

for row in res.participation(mode, floor=0.05):  # which states take part
    print('  %-8s %-8s %.3f' % (row.device.strip(), row.variable, row.pf))

em.splane()                                      # modes on the complex plane
res.mode_shape_plot(mode)                        # how the machines swing against each other
```

A complete notebook, with its data files, is in
[`examples/eigenanalysis/`](https://github.com/SPS-L/stepss-python-ui/tree/master/examples/eigenanalysis)
of the package repository.

Results on disk, and `.ssa` archives saved from STEPSS GUI, are read with:

```python
res = ssa.load('run1', 'ssa')                    # results files in the folder run1
res, manifest = ssa.load_archive('kundur.ssa.zip')
```

**To use your own solver**, get the matrices of the linearised model with `getJac()`,
as SciPy sparse matrices. Use this for systems with more states than the
[`$EIG_MAX_STATES`](/user-guide/solver-settings/#small-signal-analysis-size-limit)
limit:

```python
ram = stepss.sim()
case.addDst('disturb.dst')
ram.execSim(case, 0.0)
A, E = ram.getJac()   # scipy.sparse.csc_matrix
ram.endSim()
```

For all functions and arguments, see the
[`stepss.ssa` reference](/python/api-reference/#stepssssa-small-signal-stability-analysis).

## Test System Examples

For the descriptions and data files of the systems, see [Test Systems](/test-systems/).

### Nordic Test System: Generator Trip

Trips generator g7 at $t = 10$ s at operating point A and simulates until $t = 150$ s. The voltage at bus 1041 falls from 1.01 to 0.87 pu. See the [Nordic Test System](/test-systems/nordic/) page for the system and its files.

```python
import stepss
import os

case = stepss.cfg()
case.addData('lf_A.dat')
case.addData('dyn_A.dat')
case.addData('settings1.dat')
case.addDst('nothing.dst')
case.addObs('obs.dat')
case.addTrj('output.trj')

for f in os.listdir('.'):
    if f.endswith('.trj') or f.endswith('.trace'):
        os.remove(f)

ram = stepss.sim()
ram.execSim(case, 0.0)
ram.addDisturb(10.0, 'BREAKER SYNC_MACH g7 0')
ram.contSim(150.0)
ram.endSim()

ext = stepss.extractor(case.getTrj())
ext.getSync('g6').S.plot()     # rotor speed
ext.getBus('1041').mag.plot()  # voltage at central bus
```

### 5-Bus System: Exciter Parameter Change

Applies a step change to the exciter voltage setpoint at $t = 1$ s and plots the generator response. See the [5-Bus Test System](/test-systems/5bus/) page for details.

```python
import stepss
import os

case = stepss.cfg()
case.addData('dyn.dat')
case.addData('lf1solv.dat')
case.addData('solveroptions.dat')
case.addDst('nothing.dst')
case.addObs('obs.dat')
case.addTrj('output.trj')

for f in os.listdir('.'):
    if f.endswith('.trj') or f.endswith('.trace'):
        os.remove(f)

ram = stepss.sim()
ram.execSim(case, 0.0)
ram.addDisturb(1.0, 'CHGPRM EXC G VREF 0.05 2')
ram.contSim(60.0)
ram.endSim()

ext = stepss.extractor(case.getTrj())
ext.getSync('G').P.plot()
ext.getSync('G').Q.plot()
```

The setpoint rises by 0.05 pu. The active power stays at 450 MW, and the reactive
power rises from 68 to about 120 Mvar:

<img src="/images/screenshots/py-five-bus-exciter-light.png"
     alt="Active and reactive power produced by the 5-bus system's single generator against time, over 60 seconds. Active power is flat at 450 MW throughout. Reactive power starts at 68 Mvar, rises after the exciter set-point step at t equals 1 second, overshoots slightly past 120 Mvar around t equals 4 seconds and settles just under 120."
     class="dark:sl-hidden" />
<img src="/images/screenshots/py-five-bus-exciter-dark.png"
     alt="Active and reactive power produced by the 5-bus system's single generator against time, over 60 seconds. Active power is flat at 450 MW throughout. Reactive power starts at 68 Mvar, rises after the exciter set-point step at t equals 1 second, overshoots slightly past 120 Mvar around t equals 4 seconds and settles just under 120."
     class="light:sl-hidden" />
