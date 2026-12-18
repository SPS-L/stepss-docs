---
title: Governor Models
description: Turbine and speed-governor models available in RAMSES
---

RAMSES turbine-governor (torque) models cover the steam, gas and hydro turbine-governors of IEEE PES-TR1, "Dynamic Models for Turbine-Governors in Power System Studies" (2013), the CIGRE gas turbine and combined-cycle models, a diesel governor, and a set of basic and generic governors.

A governor is the `TOR` line of a `SYNC_MACH` record, the last line before the closing `;`; [Dynamic Data Records](/user-guide/dynamic-models/#synchronous-machines) gives the record. The [Model Index](/models/#governors) lists every name.

## Model Families

The models are documented by family, one page each.

| Page | Models |
|------|--------|
| [Steam Turbine Governors](/models/governors/ieee-steam/) | [`TGOV1`](/models/governors/ieee-steam/#tgov1), [`IEEEG1`](/models/governors/ieee-steam/#ieeeg1), [`IEEEG1_LCFB1`](/models/governors/ieee-steam/#ieeeg1_lcfb1), [`IEESGO`](/models/governors/ieee-steam/#ieesgo) |
| [Gas Turbine Governors](/models/governors/ieee-gas/) | [`GAST`](/models/governors/ieee-gas/#gast), [`GGOV1`](/models/governors/ieee-gas/#ggov1), [`GT1`](/models/governors/ieee-gas/#gt1), [`CIGRE_GT`](/models/governors/ieee-gas/#cigre_gt), [`CIGRE_CCPP`](/models/governors/ieee-gas/#cigre_ccpp) |
| [Hydro Turbine Governors](/models/governors/ieee-hydro/) | [`HYGOV`](/models/governors/ieee-hydro/#hygov), [`HGOV_MH`](/models/governors/ieee-hydro/#hgov_mh), [`HGOV_PID`](/models/governors/ieee-hydro/#hgov_pid), [`HGOV_DD`](/models/governors/ieee-hydro/#hgov_dd), [`HGOV_LL`](/models/governors/ieee-hydro/#hgov_ll), [`HGOV_PID_KAPLAN`](/models/governors/ieee-hydro/#hgov_pid_kaplan) |
| [Other Governors](/models/governors/other/) | [`DEGOV1`](/models/governors/other/#degov1) |
| [Basic and Generic Governors](/models/governors/generic/) | [`CONSTANT`](/models/governors/generic/#constant), [`1ST_ORDER`](/models/governors/generic/#1st_order), [`HYDRO_DG`](/models/governors/generic/#hydro_dg) |

## See Also

- [Model Reference](/models/), the full model catalogue
- [Dynamic Data Records](/user-guide/dynamic-models/), the `SYNC_MACH` record these models sit in
