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
| **Removed** | No longer in RAMSES; a data file naming it is refused, with a message naming the replacement (see [Names Removed in 4.00](#names-removed-in-400)) |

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
| `CONSTANT` | Built in | [Basic Exciters](/models/exciters/basic/) |
| `GENERIC1`, `GENERIC2` | Built in | [Generic Exciters](/models/exciters/generic/) |
| `AVR_DG` | Registered, since 3.76 | [Generic Exciters](/models/exciters/generic/) |
| `DC1C`, `DC2C`, `DC4C` | Registered, since 4.00 | [IEEE DC Exciters](/models/exciters/ieee-dc/) |
| `DC3A` | Registered; its present data since 4.00 | [IEEE DC Exciters](/models/exciters/ieee-dc/) |
| `AC1C` to `AC11C` | Registered, since 4.00 | [IEEE AC Exciters](/models/exciters/ieee-ac/) |
| `ST1C` to `ST10C` | Registered, since 4.00 | [IEEE ST Exciters](/models/exciters/ieee-st/) |
| `PSS1A`, `PSS2C` to `PSS7C` (slot `PSS`) | Registered, since 4.00 | [Stabilizers and Limiters](/models/exciters/stabilizers-limiters/) |
| `OEL2C`, `OEL3C`, `OEL4C` (slot `OEL`) | Registered, since 4.00 | [Stabilizers and Limiters](/models/exciters/stabilizers-limiters/) |
| `UEL1`, `UEL2C` (slot `UEL`) | Registered, since 4.00 | [Stabilizers and Limiters](/models/exciters/stabilizers-limiters/) |
| `SCL1C`, `SCL2C` (slot `SCL`) | Registered, since 4.00 | [Stabilizers and Limiters](/models/exciters/stabilizers-limiters/) |

## Governors

[Governor Models](/models/governors/)

| Data-file name | State | Documented on |
|----------------|-------|---------------|
| `CONSTANT`, `1ST_ORDER` | Built in | [Basic and Generic Governors](/models/governors/generic/) |
| `HYDRO_DG` | Registered, since 3.76 | [Basic and Generic Governors](/models/governors/generic/) |
| `DEGOV1` | Registered, since 3.40 | [Other Governors](/models/governors/other/) |
| `GAST`, `HYGOV` | Registered, since 3.50 | [Gas](/models/governors/ieee-gas/) and [Hydro Turbine Governors](/models/governors/ieee-hydro/) |
| `TGOV1` | Registered, since 3.50; its present data since 4.00 | [Steam Turbine Governors](/models/governors/ieee-steam/) |
| `IEEEG1`, `IEEEG1_LCFB1`, `IEESGO` | Registered, since 4.00 | [Steam Turbine Governors](/models/governors/ieee-steam/) |
| `GGOV1`, `GT1`, `CIGRE_GT`, `CIGRE_CCPP` | Registered, since 4.00 | [Gas Turbine Governors](/models/governors/ieee-gas/) |
| `HGOV_MH`, `HGOV_PID`, `HGOV_DD`, `HGOV_LL`, `HGOV_PID_KAPLAN` | Registered, since 4.00 | [Hydro Turbine Governors](/models/governors/ieee-hydro/) |

## Names Removed in 4.00

RAMSES 4.00 replaced its exciters and governors with the models of IEEE Std 421.5-2016 and of the IEEE PES-TR1 report, and removed the models they replace. There are no aliases: a data file that names a removed model stops at load time with a message that names the replacement and links to its settings. Where the replacement reproduces the old model, the replacement's section on its family page gives the data that do so.

| Family | Removed name | Replacement |
|--------|--------------|-------------|
| Exciter | `ST1A` | [`ST1C`](/models/exciters/ieee-st/#st1a-data) |
| Exciter | `ST1A_PSS2B`, `ST1A_PSS3B`, `ST1A_PSS4B` | `ST1C` with [`PSS2C`](/models/exciters/stabilizers-limiters/#pss2b-data), [`PSS3C`](/models/exciters/stabilizers-limiters/#pss3b-data) or [`PSS4C`](/models/exciters/stabilizers-limiters/#pss4b-data) in the `PSS` slot |
| Exciter | `ST1A_IEEEST`, `ST1A_lim`, `ST1A_IEEEST_MAXEX2`, `ST1A_PSS2B_MAXEX2`, `ST1A_PSS4B_MAXEX2` | `ST1C` with models in the [stabilizer and limiter slots](/models/exciters/stabilizers-limiters/) |
| Exciter | `ST2A` | [`ST2C`](/models/exciters/ieee-st/#st2a-data) |
| Exciter | `AC1A` | [`AC1C`](/models/exciters/ieee-ac/#ac1a-data); `AC1A_MAXEX2` is `AC1C` with an `OEL` slot model |
| Exciter | `AC4A` | [`AC4C`](/models/exciters/ieee-ac/#ac4a-data) |
| Exciter | `AC8B`, `AC8B_lim`, `AC8B_PSS3B_lim` | [`AC8C`](/models/exciters/ieee-ac/#ac8b-data), with slot models for the limiters and the stabilizer |
| Exciter | `IEEET5` | [`DC3A`](/models/exciters/ieee-dc/#dc3a) |
| Exciter | `SEXS`, `1ST_ORDER` | [`AC4C`](/models/exciters/ieee-ac/#ac4c) |
| Exciter | `SEXS_IEEEST`, `SEXS_STAB3_lim`, `ENTSOE_simp` | `AC4C` with slot models (`ENTSOE_simp`: `PSS2C`) |
| Exciter | `kundur` | [`ST1C`](/models/exciters/ieee-st/#st1c) with `PSS1A` |
| Exciter | `GENERIC` | [`AC4C`](/models/exciters/ieee-ac/#ac4c) with `PSS1A` and `OEL3C` |
| Exciter | `AC1A_RETRO`, `AC1A_RETRO_PSS4B` | None; the nearest is [`ST3C`](/models/exciters/ieee-st/#st3c) |
| Exciter | `EXPIC1`, `EXPIC1_PSS2B`, `EXPIC1_PSS2B_MAXEX2` | None; the nearest is [`ST2C`](/models/exciters/ieee-st/#st2c) |
| Governor | `ENTSOE_simp` | [`TGOV1`](/models/governors/ieee-steam/#tgov1) |
| Governor | `THERMAL_GENERIC1` | [`IEEEG1`](/models/governors/ieee-steam/#ieeeg1) |
| Governor | `HYDRO_GENERIC1` | [`HGOV_PID`](/models/governors/ieee-hydro/#hgov_pid) |
| Governor | `GOVCLASM`, `GOVNUC` | None; the nearest is [`IEEEG1`](/models/governors/ieee-steam/#ieeeg1) |
| Governor | `GASTURBM` | None; the nearest is [`GGOV1`](/models/governors/ieee-gas/#ggov1) |
| Governor | `GOVHYDR` | None; the nearest is [`HGOV_PID`](/models/governors/ieee-hydro/#hgov_pid) |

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
