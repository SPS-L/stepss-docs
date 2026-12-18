---
title: Model Reference
description: Catalogue of every model RAMSES can load, and where each is documented
---

This is the catalogue of models RAMSES can load. Each family has its own page with
equations, parameters in declaration order, and worked examples. For the record
syntax that references these models, see
[Dynamic Data Records](/user-guide/dynamic-models/).

Write a model's name in the data file exactly as it appears below: names are case sensitive.

## Exciters

[Exciter Models](/models/exciters/)

| Data-file name | Documented on |
|----------------|---------------|
| `CONSTANT` | [Basic Exciters](/models/exciters/basic/) |
| `GENERIC1`, `GENERIC2`, `AVR_DG` | [Generic Exciters](/models/exciters/generic/) |
| `DC1C`, `DC2C`, `DC3A`, `DC4C` | [IEEE DC Exciters](/models/exciters/ieee-dc/) |
| `AC1C` to `AC11C` | [IEEE AC Exciters](/models/exciters/ieee-ac/) |
| `ST1C` to `ST10C` | [IEEE ST Exciters](/models/exciters/ieee-st/) |
| `PSS1A`, `PSS2C` to `PSS7C` (slot `PSS`) | [Stabilizers and Limiters](/models/exciters/stabilizers-limiters/) |
| `OEL2C`, `OEL3C`, `OEL4C` (slot `OEL`) | [Stabilizers and Limiters](/models/exciters/stabilizers-limiters/) |
| `UEL1`, `UEL2C` (slot `UEL`) | [Stabilizers and Limiters](/models/exciters/stabilizers-limiters/) |
| `SCL1C`, `SCL2C` (slot `SCL`) | [Stabilizers and Limiters](/models/exciters/stabilizers-limiters/) |

## Governors

[Governor Models](/models/governors/)

| Data-file name | Documented on |
|----------------|---------------|
| `CONSTANT`, `1ST_ORDER`, `HYDRO_DG` | [Basic and Generic Governors](/models/governors/generic/) |
| `DEGOV1` | [Other Governors](/models/governors/other/) |
| `GAST`, `HYGOV` | [Gas](/models/governors/ieee-gas/) and [Hydro Turbine Governors](/models/governors/ieee-hydro/) |
| `TGOV1`, `IEEEG1`, `IEEEG1_LCFB1`, `IEESGO` | [Steam Turbine Governors](/models/governors/ieee-steam/) |
| `GGOV1`, `GT1`, `CIGRE_GT`, `CIGRE_CCPP` | [Gas Turbine Governors](/models/governors/ieee-gas/) |
| `HGOV_MH`, `HGOV_PID`, `HGOV_DD`, `HGOV_LL`, `HGOV_PID_KAPLAN` | [Hydro Turbine Governors](/models/governors/ieee-hydro/) |

## Injectors

[Injector Models](/models/injectors/)

| Data-file name | Documented on |
|----------------|---------------|
| `LOAD`, `RESTLD`, `THEVEQ`, `PQ`, `vfd_load` | [Loads and Equivalents](/models/injectors/loads/) |
| `INDMACH1`, `INDMACH2`, `INDM1` | [Induction Machines](/models/injectors/induction-machines/) |
| `WT3`, `WT4`, `BESS` | [WECC Wind and Storage](/models/injectors/wecc/) |
| `IBG`, `GFOL`, `GFOR`, `PV` | [Converter Models](/models/injectors/converters/) |
| `SVC_GENERIC1`, `PMU` | [Compensation and Measurement](/models/injectors/compensation-measurement/) |

## Two-Port Models

[Two-Port Models](/models/two-port-models/)

| Data-file name | Documented on |
|----------------|---------------|
| `HVDC_LCC`, `HVDC_VSC`, `HVDC_VSC_SC`, `DCL_WCL` | [Two-Port Models](/models/two-port-models/) |

## Discrete Controllers

[Discrete Controller Models](/models/discrete-controllers/)

| Data-file name | Documented on |
|----------------|---------------|
| `LTC`, `LTC2`, `LTCINV`, `OLTC2` | [Tap Changers](/models/discrete-controllers/tap-changers/) |
| `UVPROT`, `UVLS`, `FRT`, `injprot`, `LOSPROT`, `line_prot` | [Protection and Control](/models/discrete-controllers/protection/) |
| `PST`, `MAIS`, `RT`, `HVDC_LIM` | [Protection and Control](/models/discrete-controllers/protection/) |
| `SIM_MINMAXVOLT`, `SIM_MINMAXSPEED`, `VOLT_VAR` | [Monitoring](/models/discrete-controllers/monitoring/) |

## The Synchronous Machine

The machine itself is not selected by name; every `SYNC_MACH` record uses the same
model, parameterised by the record's own fields.

- [Synchronous Machine Model](/models/synchronous-machine/), equations and parameters
- [Parameter Conversion](/models/synchronous-machine-param-conversion/), converting between the XT and RL forms

## Next Steps

- [Dynamic Data Records](/user-guide/dynamic-models/), the record syntax that references these models
- [User-Defined Models](/developer/user-models/), write and compile a model of your own
- [Migrating to 4.00](/resources/migrating-4-00/), the model names RAMSES 4.00 removed and their replacements
