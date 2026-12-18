---
title: Migrating to 4.00
description: Model names removed in RAMSES 4.00 and the models that replace them
---

RAMSES 4.00 replaced its exciters and governors with the IEEE models. A data file that names one of the models below stops at load time with a message naming the replacement. Where the replacement reproduces the old model, its section on the family page gives the data that do so.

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
