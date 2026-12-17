---
title: Governor Models
description: Turbine and speed-governor models available in RAMSES
---

RAMSES turbine-governor (torque) models cover the steam, gas and hydro turbine-governors of IEEE PES-TR1, "Dynamic Models for Turbine-Governors in Power System Studies" (2013), the CIGRE gas turbine and combined-cycle models, a diesel governor, and a set of basic and generic governors.

:::note[Usage in Dynamic Data Files]
Governor/torque models in RAMSES are defined as sub-records within a `SYNC_MACH` block using the `TOR` keyword, followed by the model name and its parameters. They are not standalone records. The `TOR` line appears after the `EXC` (exciter) line, and the `;` at the end closes the entire `SYNC_MACH` block.

```
SYNC_MACH name bus FP FQ P Q SNOM Pnom H D IBRATIO
                    XT  Xl  Xd  X'd  X"d  Xq  X'q  X"q  m  n  Ra  T'do  T"do  T'qo  T"qo
              EXC model_name  param1  param2  ...
              [PSS model_name  param1  param2  ...]
              [OEL model_name  param1  param2  ...]
              [UEL model_name  param1  param2  ...]
              [SCL model_name  param1  param2  ...]
              TOR model_name  param1  param2  ... ;
```

The optional `PSS`, `OEL`, `UEL` and `SCL` lines fill the stabilizer and limiter slots of the excitation system; they are described under [Stabilizer and limiter slots](/models/exciters/#stabilizer-and-limiter-slots). The `TOR` line always comes last.

RAMSES adds the `tor_` prefix to the model name automatically, so both `TGOV1` and `tor_TGOV1` resolve to the same model. The built-in governors (`CONSTANT`, `1ST_ORDER`) take no prefix and are written in uppercase.
:::

## Model Families

The models are documented by family, one page each. Which names are built in or registered, and since which release, is stated once, on the [Model Index](/models/#governors).

| Page | Models |
|------|--------|
| [Steam Turbine Governors](/models/governors/ieee-steam/) | [`TGOV1`](/models/governors/ieee-steam/#tgov1), [`IEEEG1`](/models/governors/ieee-steam/#ieeeg1), [`IEEEG1_LCFB1`](/models/governors/ieee-steam/#ieeeg1_lcfb1), [`IEESGO`](/models/governors/ieee-steam/#ieesgo) |
| [Gas Turbine Governors](/models/governors/ieee-gas/) | [`GAST`](/models/governors/ieee-gas/#gast), [`GGOV1`](/models/governors/ieee-gas/#ggov1), [`GT1`](/models/governors/ieee-gas/#gt1), [`CIGRE_GT`](/models/governors/ieee-gas/#cigre_gt), [`CIGRE_CCPP`](/models/governors/ieee-gas/#cigre_ccpp) |
| [Hydro Turbine Governors](/models/governors/ieee-hydro/) | [`HYGOV`](/models/governors/ieee-hydro/#hygov), [`HGOV_MH`](/models/governors/ieee-hydro/#hgov_mh), [`HGOV_PID`](/models/governors/ieee-hydro/#hgov_pid), [`HGOV_DD`](/models/governors/ieee-hydro/#hgov_dd), [`HGOV_LL`](/models/governors/ieee-hydro/#hgov_ll), [`HGOV_PID_KAPLAN`](/models/governors/ieee-hydro/#hgov_pid_kaplan) |
| [Other Governors](/models/governors/other/) | [`DEGOV1`](/models/governors/other/#degov1) |
| [Basic and Generic Governors](/models/governors/generic/) | [`CONSTANT`](/models/governors/generic/#constant-tor_constant), [`1ST_ORDER`](/models/governors/generic/#1st_order-tor_1storder), [`HYDRO_DG`](/models/governors/generic/#hydro_dg-tor_hydro_dg) |

## See Also

- [Model Reference](/models/), the full model catalogue
- [Dynamic Data Records](/user-guide/dynamic-models/), the `SYNC_MACH` record these models sit in
