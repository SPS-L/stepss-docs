---
title: Model Reference
description: Catalogue of every model RAMSES can load, and where each is documented
---

This is the catalogue of models RAMSES can load. Each family has its own page with
equations, parameters in declaration order, and worked examples. For the record
syntax that references these models, see
[Dynamic Data Records](/user-guide/dynamic-models/).

## How a Model Name Resolves

RAMSES adds the family prefix (`exc_`, `tor_`, `inj_`, `twop_`) automatically, so
`AC1C` and `exc_AC1C` are the same model. Names are **case sensitive**. The stabilizer and limiter slots take the bare name only: `PSS PSS2C`, not `PSS pss_PSS2C`.

A model can be in one of three states, and the tables below say which:

| State | Meaning |
|-------|---------|
| **Built in** | Handled directly by the family dispatcher, no prefix |
| **Registered** | Compiled and mapped to a name, callable from a data file |
| **Not compiled** | Present as source but excluded from the build, so not reachable at all |

:::note[Every compiled model is reachable]
As of 3.79 every model compiled into the library is mapped to a name and can be
loaded by writing that name in a data file. Before 3.79 twenty-four of them
shipped under no name and could not be loaded from a data file. The Hydro-Québec families (`models/*/hq/`) and
`inj_norton` are excluded from the build entirely and are not reachable by any
route.
:::

## Exciters

[Exciter Models](/models/exciters/)

| Data-file name | State | Documented on |
|----------------|-------|---------------|
| `CONSTANT`, `1ST_ORDER` | Built in | [Basic Exciters](/models/exciters/basic/) |
| `GENERIC1`, `GENERIC2` | Built in | [Generic Exciters](/models/exciters/generic/) |
| `GENERIC` | Registered, since 3.57 | [Generic Exciters](/models/exciters/generic/) |
| `kundur` | Registered | [Basic Exciters](/models/exciters/basic/) |
| `AVR_DG` | Registered, since 3.76 | [Generic Exciters](/models/exciters/generic/) |
| `DC1C`, `DC2C`, `DC4C` | Registered, since 3.89 | [IEEE DC Exciters](/models/exciters/ieee-dc/) |
| `DC3A` | Registered; its present data since 3.89 | [IEEE DC Exciters](/models/exciters/ieee-dc/) |
| `AC1C` to `AC11C` | Registered, since 3.89 | [IEEE AC Exciters](/models/exciters/ieee-ac/) |
| `ST1C` to `ST10C` | Registered, since 3.89 | [IEEE ST Exciters](/models/exciters/ieee-st/) |
| `PSS1A`, `PSS2C` to `PSS7C` (slot `PSS`) | Registered, since 3.89 | [Stabilizers and Limiters](/models/exciters/stabilizers-limiters/) |
| `OEL2C`, `OEL3C`, `OEL4C` (slot `OEL`) | Registered, since 3.89 | [Stabilizers and Limiters](/models/exciters/stabilizers-limiters/) |
| `UEL1`, `UEL2C` (slot `UEL`) | Registered, since 3.89 | [Stabilizers and Limiters](/models/exciters/stabilizers-limiters/) |
| `SCL1C`, `SCL2C` (slot `SCL`) | Registered, since 3.89 | [Stabilizers and Limiters](/models/exciters/stabilizers-limiters/) |

## Governors

[Governor Models](/models/governors/)

| Data-file name | State | Documented on |
|----------------|-------|---------------|
| `CONSTANT`, `1ST_ORDER` | Built in | [Basic and Generic Governors](/models/governors/generic/) |
| `HYDRO_GENERIC1`, `THERMAL_GENERIC1` | Built in | [Basic and Generic Governors](/models/governors/generic/) |
| `HYDRO_DG` | Registered, since 3.76 | [Basic and Generic Governors](/models/governors/generic/) |
| `DEGOV1` | Registered, since 3.40 | [Other Governors](/models/governors/other/) |
| `GAST`, `HYGOV` | Registered, since 3.50 | [Gas](/models/governors/ieee-gas/) and [Hydro Turbine Governors](/models/governors/ieee-hydro/) |
| `TGOV1` | Registered, since 3.50; its present data since 3.89 | [Steam Turbine Governors](/models/governors/ieee-steam/) |
| `IEEEG1`, `IEEEG1_LCFB1`, `IEESGO` | Registered, since 3.89 | [Steam Turbine Governors](/models/governors/ieee-steam/) |
| `GGOV1`, `GT1`, `CIGRE_GT`, `CIGRE_CCPP` | Registered, since 3.89 | [Gas Turbine Governors](/models/governors/ieee-gas/) |
| `HGOV_MH`, `HGOV_PID`, `HGOV_DD`, `HGOV_LL`, `HGOV_PID_KAPLAN` | Registered, since 3.89 | [Hydro Turbine Governors](/models/governors/ieee-hydro/) |
| `GASTURBM`, `GOVCLASM`, `GOVHYDR`, `GOVNUC` | Built in, since 3.79 | [Plant Governors](/models/governors/plant/) |

## Injectors

[Injector Models](/models/injectors/)

| Data-file name | State | Documented on |
|----------------|-------|---------------|
| `LOAD`, `RESTLD`, `THEVEQ` | Built in | [Loads and Equivalents](/models/injectors/loads/) |
| `PQ`, `vfd_load` | Registered | [Loads and Equivalents](/models/injectors/loads/) |
| `INDMACH1`, `INDMACH2` | Built in | [Induction Machines](/models/injectors/induction-machines/) |
| `INDM1` | Registered, since 3.79 | [Induction Machines](/models/injectors/induction-machines/) |
| `WT3`, `WT4`, `BESS` | Registered | [WECC Wind and Storage](/models/injectors/wecc/) |
| `IBG`, `GFOL`, `GFOR` | Registered | [Converter Models](/models/injectors/converters/) |
| `PV` | Registered, since 3.79 | [Converter Models](/models/injectors/converters/) |
| `SVC_GENERIC1` | Built in | [Compensation and Measurement](/models/injectors/compensation-measurement/) |
| `PMU` | Registered | [Compensation and Measurement](/models/injectors/compensation-measurement/) |
| `VFAULT` | Registered, added automatically by RAMSES | [Dynamic Data Records](/user-guide/dynamic-models/) |
| `inj_norton` | Excluded from the build | |

## Two-Port Models

[Two-Port Models](/models/two-port-models/)

| Data-file name | State |
|----------------|-------|
| `HVDC_LCC` | Registered |
| `HVDC_VSC_SC` | Registered |
| `DCL_WCL` | Registered |
| `HVDC_VSC` | Registered, since 3.79 |

## Discrete Controllers

[Discrete Controller Models](/models/discrete-controllers/)

Discrete controllers take no prefix in the data file, though the dispatcher
prepends `dctl_` internally.

| Data-file name | State | Documented on |
|----------------|-------|---------------|
| `LTC`, `LTC2`, `LTCINV`, `OLTC2` | Built in | [Tap Changers](/models/discrete-controllers/tap-changers/) |
| `PST` | Built in | [Protection and Control](/models/discrete-controllers/protection/) |
| `UVLS`, `UVPROT`, `FRT` | Built in | [Protection and Control](/models/discrete-controllers/protection/) |
| `MAIS` | Built in | [Discrete Controller Models](/models/discrete-controllers/) |
| `RT` | Built in | [Protection and Control](/models/discrete-controllers/protection/) |
| `SIM_MINMAXVOLT`, `SIM_MINMAXSPEED` | Built in | [Monitoring](/models/discrete-controllers/monitoring/) |
| `VOLT_VAR` | Built in | [Monitoring](/models/discrete-controllers/monitoring/) |
| `line_prot` | Registered as `dctl_line_prot` | [Protection and Control](/models/discrete-controllers/protection/) |

## The Synchronous Machine

The machine itself is not selected by name; every `SYNC_MACH` record uses the same
model, parameterised by the record's own fields.

- [Synchronous Machine Model](/models/synchronous-machine/), equations and parameters
- [Parameter Conversion](/models/synchronous-machine-param-conversion/), converting between the XT and RL forms

## Next Steps

- [Dynamic Data Records](/user-guide/dynamic-models/), the record syntax that references these models
- [User-Defined Models](/developer/user-models/), write and register a model of your own
