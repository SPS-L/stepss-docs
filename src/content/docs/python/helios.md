---
title: Helios Power-Flow API
description: Running AC power flows from Python with stepss.helios.HeliosSession
---

The `stepss.helios` module runs power flows with [Helios](/user-guide/power-flow/), the STEPSS AC power-flow program. Helios is installed with the `stepss` package.

Errors, such as a missing file or an unknown element name, raise `stepss.HeliosError` with a message that gives the reason.

## Basic Workflow

Load a data file into a `HeliosSession`, solve the power flow, and read the results:

```python
from stepss.helios import HeliosSession

with HeliosSession() as pf:
    pf.load_file('network.dat')
    converged = pf.solve()

    v, angle = pf.get_bus_voltage('1041')     # one bus (pu, rad)
    p, q = pf.get_branch_flow('1042-1044')    # from-end flow (MW, Mvar)
```

`solve()` returns `True` if the power flow converged and `False` if not. After it, `pf.converged`, `pf.solver_status`, `pf.iterations` and `pf.max_mismatch` describe the outcome, and `pf.last_error` holds the last message of Helios.

## Solver Options

The options are the [solver settings](/user-guide/power-flow/#computation-control-parameters) of the data file. Set them after `load_file()`, because loading a file replaces them with the values of the file:

```python
from stepss.helios import Option

pf.load_file('network.dat')
pf.set_option(Option.TOLAC, 0.001)     # MW
pf.set_option(Option.MAX_ITER, 30)
pf.solve()
```

## Vectorized Results

These methods return the results of all elements as NumPy arrays, in the order of the lists `bus_names()`, `branch_names()` and `generator_names()`:

```python
v_pu, angle_rad = pf.get_bus_voltages()
p_load, q_load = pf.get_bus_loads()
p_from, q_from, p_to, q_to = pf.get_branch_flows()
p_gen, q_gen, status = pf.get_generator_outputs()

names = pf.bus_names()
print(f"lowest voltage: {v_pu.min():.4f} pu at {names[v_pu.argmin()]}")
```

For all data and results of one element, use `get_bus_info(name)`, `get_branch_info(name)`, `get_generator_info(name)` or `get_converter_info(name)`.

## AC/DC Converters

A case with `BUSDC` and `ACDC` records (see [AC/DC Converters (ACDC)](/user-guide/power-flow/#acdc-converters-acdc)) solves like any other, and its DC buses appear in `bus_names()` with `bus_type` `BusType.DC`. The converters have their own getters:

```python
from stepss.helios import ConverterMode

with HeliosSession() as pf:
    pf.load_file('case5_mtdc_droop.dat')
    pf.solve()

    for name in pf.converter_names():
        c = pf.get_converter_info(name)
        print(f"{c.name} {c.mode.name:5} PAC {c.pac_mw:8.2f} MW  "
              f"PDC {c.pdc_mw:8.2f} MW  loss {c.converter_loss_mw:5.2f} MW")

    pac, qac, pdc, status = pf.get_converter_outputs()   # NumPy arrays
```

`get_converter_info()` returns a `ConverterInfo` with the same quantities as the converter table of the power flow:

| Field | Meaning |
|-------|---------|
| `ac_bus`, `dc_bus`, `in_service` | Connection and status |
| `pac_mw`, `qac_mvar` | Power at the AC bus: `PAC` drawn from it, `QAC` injected into it |
| `pdc_mw` | Power delivered into the DC bus; `PAC` and `PDC` are positive when rectifying |
| `mode` | `ConverterMode`: `PQ`, `PV`, `VDC`, `DROOP`, `LIMIT` or `REF`, as the table's mode column |
| `q_control` | `-2` holding `VAC`, `1` fixed Q, `2` at `QMAX`, `3` at `QMIN` |
| `rectifying` | Direction of the active power |
| `vc_pu`, `pc_mw`, `qc_mvar` | Converter node behind the station; without a station they equal the AC bus voltage, `PAC` and `-QAC` |
| `station_loss_mw`, `converter_loss_mw` | `PAC - Pc` lost in the station and `Pc - PDC` in the converter |

An out-of-service converter reports zero powers. A case that fails on its DC side ends with `pf.solver_status` set to `SolverStatus.NO_DC_REGULATION` or `SolverStatus.CONVERTER_INFEASIBLE`, and `pf.last_error` names the element (see [Solver Outcomes](/user-guide/power-flow/#solver-outcomes)).

## Modifying the System

Change the loaded system, then call `apply_changes()`. It checks that the network is still connected, shares the change in active power among the generators in service, and solves the power flow again. It returns `True` if the power flow converged.

The `change_*` methods add to the present value, and `set_load()` sets a new one:

```python
pf.trip_branch('1042-1044')
pf.change_load('1041', 50.0, 10.0)     # +50 MW, +10 Mvar
pf.set_generator_voltage('g6', 1.02)
pf.apply_changes()                     # redispatch + re-solve

pf.reset()                             # back to the state saved at load
```

## Contingency Screening

Trip the branches, generators or SVCs one at a time, or run the contingencies of a file. The file format and the steps of the screening are described under [Contingency Screening](/user-guide/power-flow/#contingency-screening). Each result says whether the contingency converged and is accepted, and lists the violations. The loaded system is not changed:

```python
results = pf.run_contingencies(branches=True, generators=True,
                               v_min=0.95, v_max=1.05, overload=100.0)
for r in results:
    if not r.accepted:
        print(r.name, r.violations)

pf.clear_last_error()
results = pf.run_contingencies(file='contingencies.txt')
print(pf.last_error)                   # unknown element names and action codes
```

Choose the elements to trip with `branches=True`, `generators=True` and `svcs=True`.

The automatic N-1 contingencies are named after the element they trip, prefixed `BR: `, `GN: ` or `SV: `. The limits are:

| Argument | Default | Meaning |
|----------|--------:|---------|
| `v_min`, `v_max` | 0.9, 1.1 | Lowest and highest bus voltage allowed (pu) |
| `overload` | 100 | Highest branch loading allowed (% of `SNOM`) |
| `dv_max` | 999 | Largest voltage drop allowed from the base case (pu). The default turns this check off |

## Exporting Results

```python
pf.write_dump('solved_case.dat')      # data file with the solution, for Helios
pf.write_voltrat('volt_rat.dat')      # LFRESV + TRANSFO records, RAMSES initial conditions
pf.write_matlab('system.m')           # operating point and admittance matrix
pf.write_diagram('template.svg', 'diagram.svg')
```

To start a dynamic simulation from the solved power flow, add the file written by `write_voltrat()` to the RAMSES case, after the network file: `case.addData('volt_rat.dat')`. For its contents, see [Exported Operating Point](/user-guide/power-flow/#bus-voltages-initial-values-and-results-lfresv).

## Runnable Examples

Five example scripts are in the package repository, under [`examples/helios/`](https://github.com/SPS-L/stepss-python-ui/tree/master/examples/helios): basic solve, options and arrays, modify and re-solve, contingency screening, and exports.

## Further Reading

- [Power Flow user guide](/user-guide/power-flow/), data format and solver settings
- `help(stepss.HeliosSession)` in Python lists all methods with their arguments
