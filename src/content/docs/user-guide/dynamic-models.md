---
title: Dynamic Data Records
description: Record syntax for machines, injectors, two-ports, and discrete controllers
---

This page is the reference for the **record syntax** of the dynamic data file: which
records exist and what their fields mean. The models
themselves (names, parameters, equations) are documented in the
[Model Reference](/models/), one page per family.

## Model Names

Every device record names a model. Write the name as the [Model Reference](/models/) gives it, for example `AC1C`, `HYGOV`, `GFOL`, `HVDC_LCC` or `LTC`. Names are **case sensitive**, and an unknown name is rejected at load time. A model of your own is built into the engine as described in [User-Defined Models](/developer/user-models/).

## Common Injection Fields

The `SYNC_MACH`, `INJEC` and `IMPLOAD` records all begin with the same four
initialization fields, which set the device's share of the bus injection computed
by the power flow:

| Field | Description | Unit |
|-------|-------------|------|
| `FP` | Fraction of the bus active injection taken by this device | - |
| `FQ` | Fraction of the bus reactive injection taken by this device | - |
| `P` | Initial active power, used when `FP` is zero | MW |
| `Q` | Initial reactive power, used when `FQ` is zero | Mvar |

:::caution[Give the fraction or the power, never both]
For each of the two pairs, exactly one member must be zero. RAMSES stops with
`either the fraction or the active power picked up must be zero` if both `FP` and
`P` are non-zero, and with the matching message for `FQ` and `Q`.
:::

:::caution[Sign of explicit powers]
In `SYNC_MACH` and `INJEC` records, `P` and `Q` are powers **injected** into the network, so a dynamic load given by explicit powers needs negative values. In `IMPLOAD` records they are powers **consumed**, so a load has positive values. The fractions `FP` and `FQ` need no sign: they take a share of the bus injection, whatever its direction.
:::

`P` and `Q` are physical powers in MW and Mvar; RAMSES divides them by the system
base to obtain per unit. See
[Reference Frames & Initialization](/user-guide/reference-frames/) for how these
values feed the initialization.

## Synchronous Machines

A synchronous machine is specified with its excitation controller (`EXC`) and torque
controller (`TOR`):

```
SYNC_MACH Name BUS_NAME FP FQ P Q Snom Pnom H D ibratio
  XT/RL Xl Xd X'd X"d Xq X'q X"q m n Ra T'do T"do T'qo T"qo

EXC EXC_TYPE parameters_passed_to_EXC

[PSS PSS_TYPE parameters_passed_to_PSS]
[OEL OEL_TYPE parameters_passed_to_OEL]
[UEL UEL_TYPE parameters_passed_to_UEL]
[SCL SCL_TYPE parameters_passed_to_SCL]

TOR TOR_TYPE parameters_passed_to_TOR ;
```

The bracketed lines are optional. Each fills one slot of the excitation system with a stabilizer (`PSS`), an overexcitation limiter (`OEL`), an underexcitation limiter (`UEL`) or a stator current limiter (`SCL`), at most once each and in any order between `EXC` and `TOR`. Where each signal enters the exciter is set by the exciter's own data; see [Stabilizer and limiter slots](/models/exciters/#stabilizer-and-limiter-slots).

For the complete mathematical model, the per unit system, and the parameter list,
see the [Synchronous Machine Model](/models/synchronous-machine/) page.

The `parameters_passed_to_EXC` and `parameters_passed_to_TOR` fields are the model's
data parameters, in the order the model declares them. That order is authoritative
per model:

- [Exciter Models](/models/exciters/)
- [Governor Models](/models/governors/)

## Injectors

An injector is a component connected to a single AC bus:

```
INJEC INJ_TYPE NAME BUS_NAME FP FQ P Q parameters_passed_to_INJ ;
```

The trailing fields are the model's data parameters in declaration order. For the
catalogue of injector models and their parameters, see
[Injector Models](/models/injectors/).

One injector affects the whole simulation rather than one bus:
**`THEVEQ`** imposes a constant-frequency voltage source and forces the
synchronous reference frame. Its single data parameter is the three-phase
short-circuit power of the equivalent network, in MVA, which RAMSES converts to
the Thévenin reactance at initialization. See
[Thévenin Equivalent](/models/injectors/loads/#theveq-thévenin-equivalent).

## Impedance Loads

`IMPLOAD` is a record in its own right, not an `INJEC` model, and takes no model
parameters:

```
IMPLOAD loadname BUS_NAME FP FQ P Q ;
```

The record has exactly six fields; the `FP`/`FQ`/`P`/`Q` group behaves as described in
[Common Injection Fields](#common-injection-fields), with explicit powers counted as consumption. Each name must be
unique, and names starting with `M_` are reserved for the automatic loads described below. A record at a bus with zero
initial voltage is skipped with a message in the log.

The load is a constant admittance, set by the initial voltage $V_0$ and the initial consumed powers $P_0$ and $Q_0$:

$$G = \frac{P_0}{V_0^2}, \qquad B = -\frac{Q_0}{V_0^2}$$

so that its power varies with the square of the bus voltage:

$$P = P_0\left(\frac{V}{V_0}\right)^2, \qquad Q = Q_0\left(\frac{V}{V_0}\right)^2$$

The load has no dynamics, no limits and no frequency dependence. The one exception is [`$NET_FREQ_UPD T`](/user-guide/solver-settings/#network-frequency-update), which rescales its reactance with the island speed, both in the network solution and in the powers reported for the load.

Any bus injection left unclaimed after all records are processed becomes an automatic impedance load, named `M_` and the bus name; see [Initialization Procedure](/user-guide/reference-frames/#initialization-procedure).

This is a normal way to represent a load that has no dynamic model. An automatic load that generates power usually points to a mistake in the data: a machine record is missing at a bus with a `GENER` record, or the angle of an `LFRESV` record is in degrees instead of radians. RAMSES therefore gives a warning, and continues the run, when an automatic load

- generates more than 0.1 pu of active power, or
- has more than 0.1 pu of active or reactive power, of either sign, at a bus with a `GENER` record.

A load that consumes active power at a bus without a `GENER` record gives no warning, however large it is, and the second rule works only if the `GENER` records are in the files given to RAMSES. The limit is on the base power of the bus. There is one warning per load, with the powers counted as consumption, so a generated power is negative:

```
bus 2: the initial mismatch is absorbed in the impedance load M_2, with a consumption of -699.999 MW and -234.629 Mvar, at a bus with a GENER record
```

## Two-Port Components

Two-port components connect two buses, and carry an independent injection group for
each end:

```
TWOP MODEL_NAME TWOP_NAME BUS1 BUS2 IND FP1 FQ1 P1 Q1 FP2 FQ2 P2 Q2 DATA1 DATA2 ... ;
```

| Field | Description |
|-------|-------------|
| `MODEL_NAME` | Two-port model name |
| `TWOP_NAME` | Name of this device |
| `BUS1`, `BUS2` | Names of the two connected buses |
| `IND` | `S` keeps the two buses in the same electrical island, as for an AC link; `A` makes the link asynchronous, so the two ends can run at different frequencies, as an HVDC link must |
| `FP1` … `Q1` | Injection group for end 1, as in [Common Injection Fields](#common-injection-fields) |
| `FP2` … `Q2` | Injection group for end 2 |
| `DATA1 DATA2 …` | Model data parameters, in declaration order |

For the available models and their parameters, see
[Two-Port Models](/models/two-port-models/).

## Discrete Controllers

Discrete controllers act on the system at discrete instants rather than through
differential equations:

```
DCTL CTRL_TYPE CTLNAME parameters ;
```

For the catalogue, the field
lists, and the switching logic of each controller, see
[Discrete Controller Models](/models/discrete-controllers/).

## Next Steps

- [Model Reference](/models/), Browse the model catalogue
- [Disturbances](/user-guide/disturbances/), Define faults, trips, and parameter changes
- [Solver Settings](/user-guide/solver-settings/), Configure the numerical solver
