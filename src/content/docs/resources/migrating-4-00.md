---
title: Migrating to 4.00
description: Models removed or changed in RAMSES 4.00 and how to convert their data
---

RAMSES 4.00 replaced its exciters and governors with the IEEE models. A data file that names one of the models below stops at load time with a message naming the replacement. For some models, the link in the table opens a section that gives the data with which the replacement behaves like the old model.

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

## DC3A

The exciter `DC3A` keeps its name, but its data have a new order and 13 values instead of 14. A line in the old order stops the run with the message `record has no TOR part`. Rewrite each line by hand.

Old line:

```
EXC DC3A Kvcomp Rc Xc TR TRH KV VRMAX VRMIN TE KE E1 SE1 E2 SE2
```

New line:

```
EXC DC3A RC XC TR KE TE KV VRMAX VRMIN TRH EFD1 SEEFD1 EFD2 SEEFD2
```

- `Kvcomp` is removed. If it was 1, copy the other values to their new positions. If it had another positive value, also divide `RC`, `XC` and `KV` by it.
- `E1`, `SE1`, `E2` and `SE2` are now called `EFD1`, `SEEFD1`, `EFD2` and `SEEFD2`.
- `KE` = 0 is no longer used as zero: RAMSES replaces it with the value that makes the regulator output zero at the initial operating point.

The parameters are described under [DC3A](/models/exciters/ieee-dc/#dc3a).
