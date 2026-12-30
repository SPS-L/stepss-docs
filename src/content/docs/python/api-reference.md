---
title: API Reference
description: stepss Python API, complete reference for stepss.cfg, stepss.sim, stepss.extractor, stepss.monitor and stepss.ssa
---

## `stepss.cfg`: Test Case Configuration

The `stepss.cfg` class defines a simulation scenario: data files, disturbance file, output files, and observables.

An `add...` method that names an input file raises `IOError` if the file does not exist. Every `get...` method for a single file returns `''` when none is set.

`RAMSESError`, the error raised by `stepss.cfg`, `stepss.sim` and `stepss.ssa`, is imported with `from stepss.globals import RAMSESError`.

---

### Initializing

Create an empty configuration or load one from a previously saved command file:

```python
import stepss

case = stepss.cfg()             # empty configuration
case = stepss.cfg("cmd.txt")    # load from command file
```

Load multiple cases in a loop:

```python
import stepss

list_of_cases = []
for i in range(12):
    list_of_cases.append(stepss.cfg('cmd' + str(i) + '.txt'))
```

#### `writeCmdFile(userFile=None)`

Save the configuration to a command file, which `stepss.cfg('cmd.txt')` loads again. An existing file is overwritten. Without an argument, the method returns the content as a string and writes no file.

The case must have a data file and a disturbance file, otherwise `RAMSESError` is raised. The output trace file set with `addOut()` is not saved in the command file.

```python
case.writeCmdFile('cmd.txt')
```

Save multiple cases in a loop:

```python
for i in range(12):
    list_of_cases[i].writeCmdFile('cmd' + str(i) + '.txt')
```

---

### Data Files

Data files describe the network topology, dynamic models, and solver settings. At least one must be provided.

#### `addData(datafile)`

Add a data file to the case. Files are read in the order they are added, and a file added twice is kept once.

```python
case.addData('dyn_A.dat')
case.addData('settings1.dat')
```

#### `delData(datafile)`

Remove a specific data file from the case.

```python
case.delData('dyn_A.dat')
```

#### `getData()`

Return the list of currently registered data files.

```python
files = case.getData()
```

#### `clearData()`

Remove all data files from the case.

```python
case.clearData()
```

:::caution
At least one data file must be provided, otherwise `execSim()` raises `RAMSESError`.
:::

---

### Initialization File

The file where RAMSES writes the report of the initialization.

#### `addInit(afile)`

Set the initialization file. An existing file is overwritten.

```python
case.addInit('init.trace')
```

#### `getInit()`

Return the currently registered initialization file path.

```python
path = case.getInit()
```

:::note
This file is optional. Without it, no initialization report is written.
:::

---

### Disturbance File

Describes the disturbances to be simulated (generator trips, faults, parameter changes, etc.). See [Disturbances](/user-guide/disturbances/) for its format.

#### `addDst(dstfile)`

Set the disturbance file. It replaces the one set earlier. A file without a `STOP` record raises `RAMSESError`.

```python
case.addDst('events.dst')
```

#### `getDst()`

Return the currently registered disturbance file path.

```python
path = case.getDst()
```

#### `clearDst()`

Remove the disturbance file from the case.

```python
case.clearDst()
```

:::caution
A disturbance file must be provided, otherwise `execSim()` raises `RAMSESError`.
:::

---

### Trajectory File

The file where the time series of the simulation (trajectories) are saved. `stepss.extractor` reads the results from it.

#### `addTrj(afile)`

Set the trajectory file. An existing file is overwritten.

```python
case.addTrj('output.trj')
```

#### `getTrj()`

Return the currently registered trajectory file path.

```python
path = case.getTrj()
```

:::note
The trajectory file is optional. Without it, no time series are saved and there is nothing for `stepss.extractor` to read. With it, an observables file is required.
:::

---

### Observables File

Defines which components and quantities are recorded in the trajectory file. See [Observables File](/user-guide/file-formats/#observables-file) for its format.

#### `addObs(ofile)`

Set the observables file.

```python
case.addObs('obs.dat')
```

#### `getObs()`

Return the currently registered observables file path.

```python
path = case.getObs()
```

:::note
The observables file is required when a trajectory file is set. Without a trajectory file it has no effect: nothing is recorded.
:::

---

### Output/Trace Files

#### `addOut(afile)`

Set the output trace file, the log of the simulation. New runs are appended to an existing file. Without it, `execSim()` writes the log to a new file in the working directory, named `output`, the date and the time, with the extension `.trace`.

```python
case.addOut('output.trace')
```

#### `getOut()`

Return the currently registered output trace file path.

```python
path = case.getOut()
```

#### `addCont(afile)`

Set the continuous trace file. It records how the Newton iterations converge at each time step, and slows down the simulation.

```python
case.addCont('cont.trace')
```

#### `getCont()`

Return the currently registered continuous trace file path.

```python
path = case.getCont()
```

#### `addDisc(afile)`

Set the discrete trace file. It records the discrete events: the disturbances, the actions of the discrete controllers, and the changes of discrete variables in the exciter, governor, injector and two-port models.

```python
case.addDisc('disc.trace')
```

#### `getDisc()`

Return the currently registered discrete trace file path.

```python
path = case.getDisc()
```

#### `clearDisc()`

Remove the discrete trace file from the case.

```python
case.clearDisc()
```

:::note
All output/trace files are optional.
:::

---

### Runtime Observables

Runtime observables are quantities that RAMSES writes to the text file `temp_display.cur` in the working directory while the simulation runs. The lines at the top that start with `#` list the observables. The first column is the time in seconds, and each observable has the next column, in the order they were added. To plot quantities during a run from Python, use [`stepss.monitor`](#stepssmonitor-live-plotting).

#### `addRunObs(runobs)`

Add a runtime observable. An unknown name is skipped, with a message in the output trace. The following types are supported:

**`BV BUSNAME`**: voltage magnitude of a bus:

```python
case.addRunObs('BV 1041')
```

**`MS MACHINE_NAME`**: rotor speed of a synchronous machine:

```python
case.addRunObs('MS g1')
```

**`BPE / BQE / BPO / BQO BRANCH_NAME`**: active (P) or reactive (Q) power at the origin (O) or extremity (E) of a branch:

```python
case.addRunObs('BPO 1041-1043')   # active power at origin of branch 1041-1043
case.addRunObs('BQO 1041-1043')   # reactive power at origin
case.addRunObs('BPE 1041-1043')   # active power at extremity
case.addRunObs('BQE 1041-1043')   # reactive power at extremity
```

**`ON INJECTOR_NAME OBSERVABLE_NAME`**: named observable from an injector model:

```python
case.addRunObs('ON WT1a Pw')    # observable Pw from injector WT1a
```

**`TO TWOP_NAME OBSERVABLE_NAME`**: named observable from a two-port model:

```python
case.addRunObs('TO hvdc1 P1')   # observable P1 from two-port hvdc1
```

**`RT RT`**: elapsed real time in seconds, which shows how fast the simulation runs:

```python
case.addRunObs('RT RT')
```

#### `clearRunObs()`

Remove all runtime observables.

```python
case.clearRunObs()
```

---

## `stepss.sim`: Simulation Control

The `stepss.sim` class runs simulations with RAMSES. It can start, pause and continue a run, read values while it is paused, and add disturbances to it.

A method that fails, for example because a component name is unknown, raises `RAMSESError`.

---

### Initializing

```python
import stepss

ram = stepss.sim()                        # use the RAMSES library of the package
ram = stepss.sim(custLibDir='/path/to/')  # use a RAMSES library in another folder
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `custLibDir` | `str` or `None` | Folder that holds another RAMSES library, for example one with your own models. Default: the library installed with the package. |

---

### Running Simulations

#### `execSim(case)`: run to completion

Run the case until the time of the `STOP` record of its disturbance file, and return `0`. `case` is a `stepss.cfg` object.

If the simulation stops earlier, `RAMSESError` is raised with the reason. This happens, for example, when the solution diverges or a voltage monitor stops the run. The results up to that time are in the trajectory file.

```python
ram.execSim(case)
```

#### `execSim(case, t)`: start and pause at time t

Start the simulation and pause at a specific time (in seconds):

```python
ram.execSim(case, 10.0)    # start and pause at t = 10 s
```

With `t = 0.0` the case is only initialized. Calling `execSim()` while another case is paused ends the paused case first.

#### `contSim(t)`: continue to time t

Resume a paused simulation until time `t`, in seconds. Errors are raised as for `execSim(case)`.

```python
ram.contSim(20.0)                     # resume until t = 20 s
ram.contSim(ram.getSimTime() + 60.0)  # advance by 60 s from current time
ram.contSim(ram.getInfTime())         # run until the STOP time
```

#### `endSim()`: terminate early

End a paused simulation before its `STOP` time. If no simulation is paused, the method does nothing.

```python
ram.endSim()
```

#### `pauseSim(t_pause)`: schedule a pause

Set the simulated time, in seconds, at which the next `execSim(case)` or `contSim()` call pauses:

```python
ram.pauseSim(10.0)
ram.execSim(case)   # will pause at t = 10 s
```

#### `getEndSim()`

Return `1` once the simulation has ended, and `0` otherwise:

```python
if ram.getEndSim():
    print('simulation finished')
```

#### `getLastErr()`

Return the last message issued by RAMSES, as a string:

```python
msg = ram.getLastErr()
```

---

### Querying State

The following methods return values of a paused simulation, at the time of the pause.

#### `getSimTime()`

Return the current simulation time in seconds.

```python
t = ram.getSimTime()
```

#### `getInfTime()`

Return a very large time. Pass it to `contSim()` to run until the `STOP` time.

```python
t_inf = ram.getInfTime()
ram.contSim(ram.getInfTime())
```

#### `getAllCompNames(comp_type)`

Return a list of all component names of the given type.

```python
buses    = ram.getAllCompNames('BUS')     # list of all bus names
gens     = ram.getAllCompNames('SYNC')    # list of all generator names
injs     = ram.getAllCompNames('INJ')     # list of all injector names
dctls    = ram.getAllCompNames('DCTL')    # list of all discrete controller names
branches = ram.getAllCompNames('BRANCH')  # list of all branch names
twops    = ram.getAllCompNames('TWOP')    # list of all two-port names
shunts   = ram.getAllCompNames('SHUNT')   # list of all shunt names
loads    = ram.getAllCompNames('LOAD')    # list of all impedance load names
```

Supported component types: `BUS`, `SYNC`, `INJ`, `DCTL`, `BRANCH`, `TWOP`, `SHUNT`, `LOAD`. `LOAD` covers the impedance loads. Loads entered with an `INJEC` record are under `INJ`.

#### `getCompName(comp_type, num)`

Return the name of the `num`-th component (1-based) of the given type. Accepts the same component types as `getAllCompNames()`.

```python
first_bus = ram.getCompName('BUS', 1)   # e.g. 'B1'
```

#### `getBusVolt(busNames)`

Return the voltage magnitudes (pu) of a list of buses. Pass a list also for a single bus.

```python
ram.execSim(case, 10.0)
bus_names = ['g1', 'g2', '4032']
voltages = ram.getBusVolt(bus_names)
```

#### `getBusPha(busNames)`

Return the voltage phase angles (degrees) of a list of buses. Pass a list also for a single bus.

```python
phases = ram.getBusPha(bus_names)
```

#### `getBranchPow(branchName)`

Return the power flows of a list of branches. Pass a list also for a single branch. Each entry is `[P_from, Q_from, P_to, Q_to]` in MW and Mvar.

```python
powers = ram.getBranchPow(['1041-1043'])
# powers[0] == [P_from, Q_from, P_to, Q_to]
```

#### `getBranchCur(names)`

Return the currents of a list of branches. Pass a list also for a single branch. Each entry holds the x and y components of the current at the two ends of the branch: `[ix_orig, iy_orig, ix_extr, iy_extr]`, in per unit on the system base power and the nominal voltage of the bus at that end.

```python
currents = ram.getBranchCur(['1011-1013', '1012-1014'])
```

#### `getObs(comp_type, comp_name, obs_name)`

Return a list with the present value of one observable of each component. The three lists must have the same length. For a single component, plain strings can be passed; the result is still a list.

```python
comp_type = ['INJ', 'EXC', 'TOR']
comp_name = ['L_11', 'g2',  'g3']
obs_name  = ['P',    'vf',  'Pm']
obs = ram.getObs(comp_type, comp_name, obs_name)
```

Supported component types: `EXC` (exciter), `TOR` (governor), `INJ` (injector), `TWOP` (two-port), `DCTL` (discrete controller), `SYN` (synchronous machine). Exciters and governors are identified by the name of their machine.

The observables of a model are listed on its page in the [Model Reference](/models/). Those of `SYN` are:

| Name | Quantity |
|------|----------|
| `P` | Active power (MW) |
| `Q` | Reactive power (Mvar) |
| `S` | Apparent power (MVA) |
| `Omega` | Rotor speed (pu) |
| `SNOM` | Nominal apparent power (MVA) |
| `PNOM` | Nominal active power (MW) |

#### `getPrm(comp_type, comp_name, prm_name)`

Return the value of one model parameter of each component. The three lists must have the same length. The result is a list, or a single number when there is only one component. The component types are `EXC`, `PSS`, `OEL`, `UEL`, `SCL`, `TOR`, `INJ`, `TWOP` and `DCTL`.

```python
comp_type = ['EXC', 'EXC']
comp_name = ['g1',  'g2']
prm_name  = ['V0',  'KPSS']
prms = ram.getPrm(comp_type, comp_name, prm_name)
```

#### `getPrmNames(comp_type, comp_name)`

Return the list of parameter names of the model of a component. With two lists of the same length, the result is a list of such lists. The component types are those of `getPrm()`.

```python
names = ram.getPrmNames('EXC', 'g1')   # list of parameter names of g1's exciter
```

---

### Runtime Observable Recording

The quantities to record in a trajectory file can also be chosen from Python instead of with `addTrj()` and `addObs()`. Start the case with `execSim(case, 0.0)`, then call the three methods below in this order.

#### `initObserv(traj_filenm)`

Set the trajectory file to write.

#### `addObserv(string)`

Add one line of an [observables file](/user-guide/file-formats/#observables-file), for example `'BUS *'` or `'SYNC g1'`. Call it once for each line.

#### `finalObserv()`

End the selection. Recording starts when the simulation continues.

```python
ram.execSim(case, 0.0)
ram.initObserv('obs.trj')
ram.addObserv('BUS *')      # record all bus voltages
ram.addObserv('SYNC g1')    # record machine g1
ram.finalObserv()
ram.contSim(ram.getInfTime())
```

---

### Subsystems

A subsystem is a group of buses, identified by a number. It is used to list the buses and the transformers of a part of the network.

#### `defineSS(ssID, filter1, filter2, filter3)`

Define subsystem number `ssID` with three filters: nominal voltages in kV, [zones](/user-guide/network/#zones), and bus names. A bus belongs to the subsystem if it passes all three. Each filter is a list of strings, and an empty list accepts every bus.

```python
ram.defineSS(1, ['400'], [], [])   # subsystem 1 = all 400 kV buses
```

#### `getSS(ssID)`

Return the names of the buses of a subsystem. The names are `bytes` objects; `name.decode()` gives a string.

```python
buses = [name.decode() for name in ram.getSS(1)]
```

#### `getTrfoSS(ssID, location, in_service, rettype)`

Return one quantity of the transformers of a subsystem, as a list.

| Argument | Values |
|----------|--------|
| `location` | `1`: transformers with both ends in the subsystem; `2`: transformers with one end in it; `3`: both groups |
| `in_service` | `1`: only transformers in service; `2`: all |
| `rettype` | The quantity to return, see below |

| `rettype` | Quantity |
|-----------|----------|
| `NAME`, `From`, `To` | Names of the transformer, its FROM bus and its TO bus, as `bytes` |
| `Status` | `1` if in service, `0` if not |
| `Currentf`, `Currentt` | Current at the FROM and the TO end (kA) |
| `Pf`, `Qf` | Active (MW) and reactive (Mvar) power at the FROM end |
| `Pt`, `Qt` | Active (MW) and reactive (Mvar) power at the TO end |

```python
status = ram.getTrfoSS(1, 3, 2, 'Status')
```

---

### Runtime Disturbances

Disturbances can be added while the simulation is paused.

#### `addDisturb(t_dist, disturb)`

Add a disturbance at simulated time `t_dist`, in seconds. `disturb` is the rest of the record, as written in a disturbance file. See [Disturbances](/user-guide/disturbances/) for all records.

```python
ram.execSim(case, 80.0)

# Trip generator g7 at t = 90 s
ram.addDisturb(90.0, 'BREAKER SYNC_MACH g7 0')

# Step change in an LTC setpoint
ram.addDisturb(100.0, 'CHGPRM DCTL 1-1041 Vsetpt -0.05 0')

# Apply a 3-phase fault at bus 4032 and clear it 100 ms later
ram.addDisturb(120.0, 'FAULT BUS 4032 0. 0.')
ram.addDisturb(120.1, 'CLEAR BUS 4032')

ram.contSim(ram.getInfTime())
```

:::caution
Add disturbances in order of time. Each one must come at the same time as, or later than, all disturbances already in the disturbance file or added before, and before `STOP`. A disturbance added before a later one overwrites it, and the run then stops with an error.
:::

A voltage monitor in the case can stop the run during a fault. For how to avoid this, see [Adding Disturbances at Runtime](/python/examples/#adding-disturbances-at-runtime).

---

### Jacobian Export

#### `getJac()`

Return the linearised model $E\,\Delta\dot{x} = A\,\Delta x$ of a paused simulation, as a tuple `(A, E)` of `scipy.sparse.csc_matrix` objects. `A` is the Jacobian. The rows of `E` that belong to algebraic equations are empty.

```python
ram.execSim(case, 10.0)
A, E = ram.getJac()
```

The method also writes these files to the working directory:

| File | Contents |
|------|----------|
| `py_val.dat` | Values of `A` |
| `py_eqs.dat` | Equations, one per row |
| `py_var.dat` | Variables, one per column |
| `py_struc.dat` | Structure of `A` |

The last rows and columns are the centre-of-inertia speed equations, one for each island, with the label `COI` in `py_eqs.dat` and `py_var.dat`. They are algebraic.

Use `getJac()` to analyse the matrices with your own tools, for instance the sparse eigenvalue solvers of `scipy.sparse.linalg` for a large system. To let RAMSES compute the eigenvalues, use [`stepss.ssa`](#stepssssa-small-signal-stability-analysis).

---

## `stepss.extractor`: Result Extraction

The `stepss.extractor` class reads and plots the time series saved in a trajectory file.

---

### Initializing

Pass the path of the trajectory file. A missing file raises `FileNotFoundError`.

```python
import stepss

case = stepss.cfg('cmd.txt')
# ... run simulation ...
ext = stepss.extractor(case.getTrj())
```

Or provide the file path directly:

```python
ext = stepss.extractor('output.trj')
```

---

### Curve Objects

All extraction methods return objects whose attributes are **curve objects** (`stepss.cur` named tuples). Every curve object has:

| Attribute | Type | Description |
|-----------|------|-------------|
| `time` | `numpy.ndarray` | Time values in seconds |
| `value` | `numpy.ndarray` | Observable values |
| `msg` | `str` | Description string (used as plot legend label) |

#### `.plot()`

Display the curve using Matplotlib:

```python
bus = ext.getBus('4044')
bus.mag.plot()
```

---

### Extraction Methods

Each method returns the results of one component. If the component does not exist, or is not in the observables file, the method prints a warning and returns `None`.

#### `getBus(name)`

Voltage of a bus:

| Attribute | Description |
|-----------|-------------|
| `.mag` | Voltage magnitude (pu) |
| `.pha` | Voltage phase angle (deg) |

```python
bus = ext.getBus('4044')
bus.mag.plot()   # voltage magnitude (pu)
bus.pha.plot()   # voltage phase angle (deg)
```

---

#### `getSync(name)`

Results of a synchronous machine:

| Attribute | Description |
|-----------|-------------|
| `.P` | Active power (MW) |
| `.Q` | Reactive power (Mvar) |
| `.S` | Rotor speed (pu; 1 = nominal) |
| `.A` | Rotor angle w.r.t. COI (deg) |
| `.FV` | Field voltage (pu) |
| `.FC` | Field current (pu) |
| `.T` | Mechanical torque (pu) |
| `.ET` | Electromagnetic torque (pu) |
| `.FW` | Field winding flux (pu) |
| `.DD` | d1 damper flux (pu) |
| `.QD` | q1 damper flux (pu) |
| `.QW` | q2 winding flux (pu) |
| `.EQ` | q-axis transient e.m.f. (pu) |
| `.ED` | d-axis transient e.m.f. (pu) |
| `.SC` | COI speed **deviation** (pu; 0 = nominal) |

:::note
`.S` is the rotor speed (1 = nominal), while `.SC` is the deviation of the centre-of-inertia
(COI) speed from nominal (0 = nominal). The system frequency in Hz is
`fnom * (1 + SC)` or, per machine, `fnom * S`.
:::

```python
gen = ext.getSync('g1')
gen.P.plot()    # active power (MW)
gen.Q.plot()    # reactive power (Mvar)
gen.S.plot()    # rotor speed (pu)
gen.A.plot()    # rotor angle w.r.t. COI (deg)
gen.FV.plot()   # field voltage (pu)
gen.FC.plot()   # field current (pu)
gen.T.plot()    # mechanical torque (pu)
gen.ET.plot()   # electromagnetic torque (pu)
```

---

#### `getExc(name)`

Observables of the exciter of machine `name`. They depend on the exciter model.

| Attribute | Description |
|-----------|-------------|
| `.obsdict` | `dict` whose keys are the names of the available observables |
| *(model-dependent)* | Access by observable name, e.g. `.vf` |

```python
exc = ext.getExc('g1')
print(list(exc.obsdict))   # list available observables for this model
exc.vf.plot()        # field voltage (model-dependent name)
```

---

#### `getTor(name)`

Observables of the governor of machine `name`. They depend on the governor model.

| Attribute | Description |
|-----------|-------------|
| `.obsdict` | `dict` whose keys are the names of the available observables |
| *(model-dependent)* | Access by observable name, e.g. `.Pm` |

```python
gov = ext.getTor('g1')
print(list(gov.obsdict))   # list available observables for this model
gov.Pm.plot()        # mechanical power (pu)
```

---

#### `getInj(name)`

Observables of an injector: wind, PV or battery unit, load, or other component connected to one bus. They depend on the injector model.

| Attribute | Description |
|-----------|-------------|
| `.obsdict` | `dict` whose keys are the names of the available observables |
| *(model-dependent)* | Access by observable name, e.g. `.Pw` |

```python
inj = ext.getInj('WT1a')
print(list(inj.obsdict))   # list available observables
inj.Pw.plot()        # wind power (model-dependent name)
```

---

#### `getTwop(name)`

Observables of a two-port, for example an HVDC link. They depend on the two-port model.

| Attribute | Description |
|-----------|-------------|
| `.obsdict` | `dict` whose keys are the names of the available observables |
| *(model-dependent)* | Access by observable name, e.g. `.P1`, `.P2` |

```python
twop = ext.getTwop('hvdc1')
print(list(twop.obsdict))  # list available observables
twop.P1.plot()       # active power at terminal 1
twop.P2.plot()       # active power at terminal 2
```

---

#### `getDctl(name)`

Observables of a discrete controller, for example a load tap changer, a phase shifter or under-voltage load shedding. They depend on the controller model.

| Attribute | Description |
|-----------|-------------|
| `.obsdict` | `dict` whose keys are the names of the available observables |
| *(model-dependent)* | Access by observable name, e.g. `.ratio` |

```python
dctl = ext.getDctl('1-1041')
print(list(dctl.obsdict))  # list available observables
dctl.ratio.plot()          # transformer ratio (model-dependent name)
```

---

#### `getBranch(name)`

Power flows of a branch (line or transformer), and the ratio of a transformer. Powers are positive when they enter the branch.

| Attribute | Description |
|-----------|-------------|
| `.PF` | Active power at FROM end (MW) |
| `.QF` | Reactive power at FROM end (Mvar) |
| `.PT` | Active power at TO end (MW) |
| `.QT` | Reactive power at TO end (Mvar) |
| `.RM` | Transformer ratio magnitude |
| `.RA` | Transformer phase angle (deg) |

```python
branch = ext.getBranch('1041-1043')
branch.PF.plot()   # active power at FROM end (MW)
branch.QF.plot()   # reactive power at FROM end (Mvar)
branch.PT.plot()   # active power at TO end (MW)
branch.QT.plot()   # reactive power at TO end (Mvar)
branch.RM.plot()   # transformer ratio magnitude
branch.RA.plot()   # transformer phase angle (deg)
```

---

#### `getShunt(name)`

Reactive power of a shunt.

| Attribute | Description |
|-----------|-------------|
| `.Q` | Reactive power produced (Mvar) |

```python
ext.getShunt('SH1041').Q.plot()
```

---

#### `getLoad(name)`

Power of an impedance load, recorded with `IMPLOAD` in the observables file. For a load entered with an `INJEC` record, use `getInj()`.

| Attribute | Description |
|-----------|-------------|
| `.P` | Active power consumed (MW) |
| `.Q` | Reactive power consumed (Mvar) |

```python
ext.getLoad('M_1012').P.plot()
```

---

### Multi-Curve Plotting

#### `stepss.curplot(curves)`

Plot a list of curve objects on the same axes. The `msg` text of each curve is its legend label.

```python
import stepss

ext = stepss.extractor(case.getTrj())

curves = [
    ext.getSync('g1').S,
    ext.getSync('g2').S,
    ext.getSync('g3').S,
]
stepss.curplot(curves)
```

---

## `stepss.monitor`: Live Plotting

`monitor` plots chosen quantities while a simulation runs. The figure has one panel for each quantity, all with the same time axis.

First start the case with `execSim()` and a pause time, then create the monitor and call `run()`:

```python
import stepss

ram = stepss.sim()
case = stepss.cfg('cmd.txt')
ram.execSim(case, 0.0)                    # initialise, paused at t = 0

mon = stepss.monitor(ram, ['BV 4044', 'MS g6', 'RT RT'], title='Nordic')
curves = mon.run(step=0.5)                # run until the STOP time
```

### `monitor(ram, observables, title=None, refresh=0.2, show=True)`

| Argument | Description |
|-----------|-------------|
| `ram` | The `stepss.sim` object with the paused simulation. |
| `observables` | What to plot: a list of descriptors (see below), functions, or `(label, function)` pairs. A single observable can be given without a list. |
| `title` | Figure title. |
| `refresh` | Shortest real time between two redraws of the figure, in seconds. `0` redraws at every sample. It does not change which samples are kept. |
| `show` | `False` collects the samples without a figure. |

### Observable descriptors

| Descriptor | Quantity | Unit |
|-----------|-------------|------|
| `BV BUSNAME` | Voltage magnitude of a bus | pu |
| `BA BUSNAME` | Voltage phase of a bus | deg |
| `MS MACHINE_NAME` | Rotor speed of a synchronous machine | pu |
| `BPO / BQO / BPE / BQE BRANCH_NAME` | Active or reactive power at the origin or extremity of a branch | MW, Mvar |
| `ON INJECTOR_NAME OBSERVABLE_NAME` | Named observable of an injector model | set by the model |
| `TO TWOP_NAME OBSERVABLE_NAME` | Named observable of a two-port model | set by the model |
| `OBS TYPE NAME OBSERVABLE_NAME` | Named observable of a component; `TYPE` is a component type of [`getObs()`](#getobscomp_type-comp_name-obs_name) | set by the model |
| `RT RT` | Elapsed real time, which shows how fast the simulation runs | s |

For any other quantity, give a function that takes the `stepss.sim` object and returns one number:

```python
mon = stepss.monitor(ram, [
    'BV 4044',
    ('g6 reactive power (Mvar)', lambda r: r.getObs('SYN', 'g6', 'Q')[0]),
])
```

### `run(step=1.0, until=None)`

Continue the simulation, reading the observables and updating the figure every `step` seconds of simulated time. The run ends at `until`, or at the `STOP` time if `until` is not given. The method returns one [curve object](#curve-objects) for each observable.

```python
curves = mon.run(step=0.1, until=30.0)    # 30 s of simulated time, sampled every 0.1 s
```

Each sample is taken at the first time step at or after a multiple of `step`.

If the simulation fails, `RAMSESError` is raised. The samples taken up to that time are still available from `curves()`:

```python
from stepss.globals import RAMSESError

try:
    mon.run(step=1.0)
except RAMSESError:
    stepss.curplot(mon.curves())          # everything up to the failure
```

### `curves()`

Return the samples taken so far, as one [curve object](#curve-objects) for each observable, in the order the observables were given. Plot them with `curplot`, like the curves of `stepss.extractor`.

### `sample()`

Read every observable once, at the current simulated time. Use it instead of `run()` when you continue the simulation yourself:

```python
mon = stepss.monitor(ram, ['BV 4044'])
for target in [10.0, 20.0, 30.0]:
    ram.contSim(target)
    ram.addDisturb(target + 1.0, 'CHGPRM DCTL 1-1041 Vsetpt -0.01 0')
    mon.sample()
    mon.refresh()
```

### `refresh(force=False)`

Redraw the figure with the samples taken so far. The redraw is skipped if the last one was less than `refresh` seconds ago, unless `force=True`.

### `savefig(fname, **kwargs)`

Redraw the figure and save it to the file `fname`. Other arguments are passed to matplotlib's `savefig`. With `show=False` there is no figure, and `RuntimeError` is raised.

### `close()`

Close the figure. The samples are kept and `curves()` still returns them.

:::note
In Jupyter's inline mode, and with matplotlib backends that only write files, such as `Agg`, the figure is not updated during the run. Save it with `savefig` when the run ends. Closing the window during a run stops the redraws, not the simulation.
:::

---

## `stepss.ssa`: Small-Signal Stability Analysis

`stepss.ssa` runs the small-signal analysis of RAMSES and gives its results as Python objects: the modes, their participation factors and their mode shapes. See [Eigenanalysis](/user-guide/eigenanalysis/) for what the analysis computes. Functions that cannot do their work raise `RAMSESError`.

---

### Running

#### `ssa.run(case, basename='ssa', t=None, workdir=None, jacobian=False, ram=None, keep_open=False)`

Run one analysis and return its results.

| Argument | Description |
|----------|-------------|
| `case` | The `stepss.cfg` object to analyse. It is not changed. |
| `basename` | First part of the names of the results files. It may contain letters, digits, dots, underscores and hyphens. Results of an earlier analysis with the same `basename` in the same folder are deleted. |
| `t` | The [analysis time](/user-guide/eigenanalysis/#analysis-time): the simulated time, in seconds, at which RAMSES computes the modes. The case is simulated until `t` first. Default and minimum: 0.001 s, which gives the modes of the initial operating point. |
| `workdir` | Folder for the results files. It is created if it does not exist. Default: the working directory. |
| `jacobian` | `True` also writes the [Jacobian matrix](/user-guide/disturbances/#export-jacobian-matrix) at time `t`, in four more files. |
| `ram` | A `stepss.sim` object to use. Default: a new one. |
| `keep_open` | `True` leaves the new simulation paused after the analysis. It is then available as `res.ram`; end it with `res.ram.endSim()`. |

The case does not need a disturbance file. If it has one, its disturbances before `t` are applied, and its `STOP` time must be later than `t`. With `jacobian=True`, `STOP` must be more than 0.01 s after `t`, and the file must have no disturbance after `t`, otherwise the run fails.

Do not run two analyses at the same time in threads of one Python process, because one can write its files in the folder of the other.

```python
import stepss
from stepss import ssa

case = stepss.cfg('cmd.txt')
res = ssa.run(case, basename='ssa', workdir='run1')
res.summary()
```

`res.summary()` prints the number of states and modes and the analysis time. `res.modes` is a NumPy array with one row for each mode:

| Field | Description |
|-------|-------------|
| `index` | Number of the mode, starting at 1 |
| `re`, `im` | Real part (1/s) and imaginary part (rad/s) of the eigenvalue |
| `zeta` | Damping ratio |
| `freq` | Frequency (Hz) |
| `simple` | `False` if the eigenvalue is repeated |

The results also have the attributes `nstates` (number of states), `time` (analysis time in seconds), `directory` and `basename`.

#### `ssa.load(directory, basename)` and `ssa.basenames(directory)`

`ssa.load` reads the results files with the given `basename` in `directory`, whether they come from Python or from a disturbance file with an `EIG` record. `ssa.basenames` returns the list of the basenames that have results in `directory`.

```python
print(ssa.basenames('run1'))     # ['ssa']
res = ssa.load('run1', 'ssa')
```

#### `ssa.load_archive(path, into=None)`

Open a `.ssa` archive saved from Python or from STEPSS GUI, in `.zip` or `.tar.gz` format. It returns `(results, manifest)`. The manifest has the attributes `basename`, `engine_version` (the RAMSES version), `time` (the analysis time) and `saved_by`. An archive not written by STEPSS is refused.

`into` is the folder where the files are unpacked. Without it, a temporary folder is used. Keep this folder as long as you use the results.

#### `ssa.save_archive(results, path, saved_by=None)`

Save the results of one analysis to a `.ssa` archive. STEPSS GUI opens it with **Load dynamic Jacobian**. `res.save(path)` does the same.

```python
absent = res.save('kundur.ssa.zip')                 # as a method
absent = ssa.save_archive(res, 'kundur.ssa.zip')    # or as a function
```

The file name sets the format: `.tar.gz` or `.tgz` for a compressed tar file, anything else for a zip file. A `basename` of 45 characters or more can only be saved as a zip file.

The method returns the names of the files that the analysis did not write and are therefore missing from the archive. Without `jacobian=True`, these are the four files of the Jacobian matrix.

---

### Filtering

#### `res.electromechanical(lo=0.1, hi=2.5)`

The oscillatory modes with a frequency between `lo` and `hi` (Hz), sorted by frequency. The default range is that of the rotor-angle modes. Each complex pair of eigenvalues is listed once, with its positive imaginary part.

#### `res.dominant(real_limit=-1.0)`

The modes with a real part greater than `real_limit` (1/s).

Both methods return a selection of modes, on which they can be called again. `res.view()` returns all modes as a selection. A selection has:

| Member | Description |
|--------|-------------|
| `.rows` | The modes, with the fields of `res.modes` |
| `.lam` | The eigenvalues, as complex numbers |
| `.table()` | Prints one line for each mode |
| `.to_frame()` | Returns a pandas `DataFrame`; pandas must be installed |
| `.splane()` | Plots the modes, see [Plotting](#plotting) |

```python
res.electromechanical().dominant(-1.0).table()
```

---

### Reading one mode

In the methods below, `mode` is the `index` of a mode or one row of a selection, for example `res.electromechanical()[0]`.

#### `res.participation(mode, floor=0.05, allow_degenerate=False)`

Return the participation factors of a mode, largest first. The largest factor in each mode is 1, and factors below `floor` are left out. RAMSES writes only the factors above the [`$PF_THRES`](/user-guide/solver-settings/) setting of the case, so a `floor` below that setting shows nothing more.

Each entry has the attributes `pf` (the factor), `device` (name of the component), `variable` (name of the state), `family` (type of the component), `state` and `mode`.

#### `res.mode_shape(mode, allow_degenerate=False)`

Return the mode shape: how the rotor speeds of the machines move relative to each other. Each entry has the attributes `device` (the machine), `magnitude` and `angle_deg`. The largest magnitude is 1, and the angles are relative to that machine.

Both methods raise `RAMSESError` for a repeated eigenvalue (`simple` is `False`), because its participation factors and mode shape are not unique. `allow_degenerate=True` returns them anyway.

---

### Plotting

#### `view.splane(ax=None, zeta=0.05, annotate=True, interactive=None)`

Plot the modes of a selection on the complex plane. `res.splane()` plots all modes.

| Argument | Description |
|----------|-------------|
| `ax` | The matplotlib `Axes` to draw in. Default: a new figure. |
| `zeta` | Damping ratio of the dashed line of constant damping. |
| `annotate` | `True` writes the frequency beside each mode. |
| `interactive` | `True` or `False` turns the mouse actions on or off. By default they are on when the figure is in a window or in `%matplotlib widget` mode. |

With the mouse actions on, click a mode to print it, drag a rectangle to zoom in, and double-click to zoom out.

#### `res.mode_shape_plot(mode, ax=None, allow_degenerate=False)` and `res.participation_plot(mode, floor=0.05, ax=None, allow_degenerate=False)`

Plot the mode shape on a polar diagram, and the participation factors as a bar chart. To draw in a figure of your own, pass its `Axes` as `ax`; for `mode_shape_plot` it must be a polar one. All plot methods return the `Axes`.

---

### The state matrix

#### `res.state_matrix`

The state matrix of the analysis, as an `(nstates, nstates)` array. It is not saved in the results files, so it is available only for results that come from `ssa.run()`. Results read with `ssa.load()` or `ssa.load_archive()` raise `RAMSESError`.

#### `sim.runSsa(basename, t=None)` and `sim.getStateMatrix()`

Use these methods of `stepss.sim` to run the analysis during a simulation that you control yourself:

```python
ram.execSim(case, 10.0)              # simulate and pause at t = 10 s
ram.runSsa('ssa', ram.getSimTime())  # analyse the operating point of the pause
matrix = ram.getStateMatrix()
res = ssa.load('.', 'ssa')
```

`runSsa` needs a paused simulation. It continues the simulation to time `t` if `t` is later, writes the results files to the working directory, and returns `basename`. A `t` earlier than the present simulated time raises `RAMSESError`, and the default is 0.001 s. After a later pause, give `ram.getSimTime()` as in the example. The simulation can continue afterwards.

`getStateMatrix` returns the state matrix of the last analysis, whichever `sim` object ran it.

---

## Complete Example

This script uses the files of the [Nordic test system](/test-systems/nordic/).

```python
import stepss

# --- Build test case ---
case = stepss.cfg()
case.addData('lf_A.dat')
case.addData('dyn_A.dat')
case.addData('settings1.dat')
case.addInit('init.trace')
case.addDst('nothing.dst')
case.addTrj('output.trj')
case.addObs('obs.dat')
case.addOut('output.trace')
case.addCont('cont.trace')
case.addDisc('disc.trace')

# Runtime observables, written to temp_display.cur during the run
case.addRunObs('BV 1041')
case.addRunObs('MS g1')
case.addRunObs('RT RT')

# Save configuration
case.writeCmdFile('cmd.txt')

# --- Run simulation ---
ram = stepss.sim()

# Start and pause at t = 80 s
ram.execSim(case, 80.0)

# Trip generator g7 at t = 100 s
ram.addDisturb(100.0, 'BREAKER SYNC_MACH g7 0')

# Jacobian at this operating point
A, E = ram.getJac()

# Run until the STOP time
ram.contSim(ram.getInfTime())

# --- Extract results ---
ext = stepss.extractor(case.getTrj())

# Bus voltages
ext.getBus('4044').mag.plot()

# Generator observables
gen = ext.getSync('g1')
gen.S.plot()    # rotor speed
gen.A.plot()    # rotor angle

# Branch flows
ext.getBranch('1041-1043').PF.plot()

# Plot multiple rotor speeds together
stepss.curplot([
    ext.getSync('g1').S,
    ext.getSync('g2').S,
    ext.getSync('g3').S,
])
```

## Next Steps

- [Examples](/python/examples/), practical simulation examples and workflows
- [Test Systems](/test-systems/), ready-to-run benchmark systems
