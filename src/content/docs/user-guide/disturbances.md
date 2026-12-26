---
title: Disturbances
description: Specifying disturbances and actions in dynamic simulations
---

Disturbances define the sequence of events during a dynamic simulation, listed in order of increasing time. All disturbance commands follow the format:

```
time(s) COMMAND parameters
```

:::note[Exact time of a disturbance]
A disturbance, `STOP` included, is applied at the end of the time step that reaches its time. Because the simulation time is a sum of time steps, rounding can add one step of `min_h`, the smallest time step in the `CONTINUE SOLVER` record. A disturbance can therefore take effect up to `min_h` later than specified: with `min_h` = 0.001 s, one given at 2.000 s may be applied at 2.001 s. The discrete-event trace shows the time at which each disturbance was applied. If this delay matters, reduce `min_h`.
:::

## Continue Solver

Defines solver settings. **Must be the first line** of the disturbance file:

```
time(s) CONTINUE SOLVER disc_meth max_h(s) min_h(s) latency(pu) upd_over
```

**Discretization method** (`disc_meth`):
- `TR`: Trapezoidal
- `BE`: Backward Euler
- `BD`: BDF2

**Jacobian update override** (`upd_over`):
- `ALL`: Force a full Jacobian refactorisation
- `NET`: Force a refactorisation of the network Jacobian
- `ABL`: Force an update of the injector Jacobian at every bus
- `IBL`: Force nothing in addition, but keep the bus Jacobian updates already requested by the other disturbances applied at this time instant
- `NOT`: Override, discarding even those; the bus Jacobian flags are restored to their values on entry

**Example**:
```
0.000 CONTINUE SOLVER BD 0.0200 0.001 0. ALL
```

## Continue Display

Changes the sampling time step used for the output of observed variables from that point of the simulation onwards:

```
time(s) CONTINUE DISPLAY new_plot_step(s)
```

**Example**, reducing the output sampling to one point per second after $t = 20$ s:
```
20.000 CONTINUE DISPLAY 1.0
```

## Stop

Signals the end of the simulation. **Must be the last line**:

```
time(s) STOP
```

**Example**:
```
100.000 STOP
```

## Trip Line (BREAKER BRANCH)

Open or close breakers of a line:

```
time(s) BREAKER BRANCH name_of_line orig_break(0/1) extrem_break(0/1)
```

**Example**, opening both ends of a line at $t = 10$ s:
```
10.000 BREAKER BRANCH 1044-4032 0 0
```

## Trip Machine / Injector

Open or close the breaker of a synchronous machine or injector:

```
time(s) BREAKER SYNC_MACH name_of_machine breaker(0/1)
time(s) BREAKER INJ name_of_injector breaker(0/1)
```

**Example**:
```
10.000 BREAKER INJ L_11 0
```

## Trip Two-Port

Disconnect a two-port component (e.g. an HVDC link) at both ends. Only opening is supported, so the breaker status must be `0`:

```
time(s) BREAKER TWOP name_of_twoport 0
```

**Example**:
```
10.000 BREAKER TWOP hvdc1 0
```

## Three-Phase Short-Circuit (Impedance)

Apply a three-phase fault with specified impedance to ground. This requires two commands, one to apply the fault and one to clear it.

```
time(s) FAULT BUS name_of_bus rfault [xfault]
time(s) CLEAR BUS name_of_bus
```

The fault has an impedance of `rfault + j*xfault` to ground:
- `rfault` and `xfault` are in Ω
- If `xfault` is omitted, a fully resistive fault is assumed

**Example**, 100 ms bolted fault:
```
10.000 FAULT BUS 1044 0. 0.
10.100 CLEAR BUS 1044
```

## Three-Phase Short-Circuit (Voltage)

Apply a fault through a reactance that brings the voltage of the bus to a given value. RAMSES connects a shunt susceptance $B_{fault}$ (pu) at the bus, with the currents $i_x = -B_{fault}\, v_y$ and $i_y = B_{fault}\, v_x$, and searches its value. The device that applies the fault is added automatically; there is no record to write for it.

```
time(s) VFAULT BUS name_of_bus Voltage_after_fault(pu)
time(s) CLEAR BUS name_of_bus
```

**Example**, 100 ms fault with 0.5 pu residual voltage:
```
10.000 VFAULT BUS 1044 0.5
10.100 CLEAR BUS 1044
```

RAMSES solves the first time step of the fault with a value of $B_{fault}$, corrects the value by interpolation on the inverse of the voltage, and solves the same step again from its start, until the voltage at the end of that step is within 0.5 % of the target. If 12 values are not enough, the simulation stops with a message. $B_{fault}$ then stays constant until `CLEAR`, so the voltage moves away from the target as the machines and loads respond. Without a latency tolerance, the run is the same as with a `FAULT BUS` of zero resistance and a reactance of $1/B_{fault}$ pu (converted to Ω).

- A target of at most 0.005 pu is applied as a `FAULT BUS` with zero impedance.
- The simulation stops with a message if the bus is unknown, the target is missing or negative, or the target is not below the voltage that the bus has without the fault.
- One `VFAULT` can be applied at a time. A second one before the `CLEAR` of the first stops the simulation.
- A `VFAULT` at a bus that is not energized has no effect, and RAMSES writes a message.
- `CLEAR` removes the fault only at the bus it names.

## Change Parameters (CHGPRM)

Modify model parameters during the simulation.

### Branch Parameters

```
time(s) CHGPRM BRANCH name_of_line MAGN/PHAN ±increment
```

### Shunt Parameters

```
time(s) CHGPRM SHUNT name_of_shunt QNOM ±increment
```

The increment is in Mvar and is per-unitized internally by RAMSES.

### Exciter Parameters

```
time(s) CHGPRM EXC name_of_equipment name_of_parameter ±increment [MVAR/%] duration(s)
```

**Units** (in capitals): No unit = absolute, `MVAR` = per-unitized by $S_{nom}$, `%` = percentage of original.

**Duration**: `0` = step change, `> 0` = ramp over given duration.

**Example**, ramp voltage setpoint by +10% over 10 seconds:
```
10.000 CHGPRM EXC g1 V0 +10 % 10
```

This means the parameter V0 of the exciter of synchronous machine g1 is ramped by +10% between 10 and 20 seconds.

### Torque Controller Parameters

```
time(s) CHGPRM TOR name_of_equipment name_of_parameter ±increment [MW/%] duration(s)
```

**Units** (in capitals): No unit = absolute, `MW` = per-unitized by $P_{nom}$ of the machine, `%` = percentage of original value.

**Duration**: `0` = step change, `> 0` = ramp over given duration.

**Example**, ramp active power setpoint by +1 MW over 10 seconds:
```
10.000 CHGPRM TOR g1 P0 +1 MW 10
```

This means the parameter P0 of the torque controller of synchronous machine g1 is ramped by +1 MW between 10 and 20 seconds.

### Injector / Two-Port / Discrete Controller Parameters

```
time(s) CHGPRM INJ/TWOP name_of_equipment name_of_parameter ±increment [MW/MVAR/%/SETP] duration(s)
time(s) CHGPRM DCTL name_of_equipment name_of_parameter ±increment [MW/MVAR/%] duration(s)
```

**Units** (in capitals): No unit = absolute, `MW` or `MVAR` = per-unitized using the system's $S_{base}$, `%` = percentage of original value, `SETP` = the increment is the new setpoint value (`INJ` and `TWOP` only; with `DCTL` the run stops with an error).

**Duration**: `0` = step change, `> 0` = ramp over given duration.

**Example**, load increase of 50% active and 30% reactive over 60 seconds:
```
10.000 CHGPRM INJ L_11 P0 +50 % 60
10.000 CHGPRM INJ L_11 Q0 +30 % 60
```

This means the parameter P0 (resp. Q0) of the injector L\_11 is ramped by +50% (resp. 30%) between 10 and 70 seconds. If L\_11 is a load model, this simulates a load increase.

## Export Jacobian Matrix

```
time(s) JAC 'name_of_filename'
```

The export works in both reference frames, and the matrix
written is exactly the linearised model that [`EIG`](#run-small-signal-analysis)
reduces. Its last rows and columns are the centre-of-inertia speed equations,
one per island, labelled `COI` in `<name>_eqs.dat` and `<name>_var.dat`
(variable `omegaCOI1`, `omegaCOI2`, ...); see [Reference frame](/user-guide/eigenanalysis/#reference-frame).

It writes four files: `<name>_val.dat`, `<name>_eqs.dat`, `<name>_var.dat` and
`<name>_struc.dat`.

Several `JAC` and `EIG` records may be given for the same time. Each writes its files under its own name.

These files are the raw matrices. To have RAMSES analyse them instead, use `EIG`
below. A run that does both keeps the matrices and the analysis together if you
[save it as one archive](/user-guide/eigenanalysis/#saving-a-run-as-one-archive).

## Run Small-Signal Analysis

```
time(s) EIG 'name_of_filename'
```

Reduces the linearised model to a state matrix, solves the eigenproblem, and
writes `<name>_modes.dat`, `<name>_pf.dat` and `<name>_ms.dat`, all three
carrying every mode.

The record takes a basename and nothing else. [Eigenanalysis](/user-guide/eigenanalysis/) describes the output files, the reference frames and the conditions under which the analysis refuses to run.

## Export Load Flow Snapshot

Takes a snapshot and exports the load flow at a specific time:

```
time(s) LFRESV 'name_of_filename'
```

The file contains:

- an [`LFRESV`](/user-guide/power-flow/#bus-voltages-initial-values-and-results-lfresv) record for each bus, with its voltage magnitude (pu) and angle (radians);
- a [`TRANSFO`](/user-guide/network/#data-format-full-model-transfo) record for each transformer, with all its data at that time: $R$, $X$, $B_1$, $B_2$, ratio, phase angle, rating and breaker status. The record ends with [two breaker fields](/user-guide/network/#branches-open-at-one-end), the first for the FROMBUS end and the second for the TOBUS end.

To start a simulation from the snapshot, load the file after the network file. Its records replace the initial voltages and the data of the transformers of the same name.

The file holds nothing else. It does not contain the status of lines, switches and non-reciprocal two-ports (`NRTP`), the susceptance and status of shunts, or which machines, injectors, two-ports and loads are in service. Set these in the data files if they changed before the snapshot. For a branch, set its breaker field or [fields](/user-guide/network/#branches-open-at-one-end).

## Next Steps

- [Solver Settings](/user-guide/solver-settings/), Configure time steps, tolerances, and parallelism
- [Python API Examples](/python/examples/). See complete simulation workflows in Python
