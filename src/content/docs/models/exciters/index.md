---
title: Exciter Models
description: Excitation system, stabilizer and limiter models available in RAMSES
---

RAMSES excitation models cover the excitation systems of IEEE Std 421.5-2016 with its stabilizers and limiters, and a set of simpler and generic regulators. The IEEE models are written in the CODEGEN language and compiled into Fortran; the basic and generic ones are implemented directly in Fortran.

:::note[Usage in Dynamic Data Files]
Exciter models in RAMSES are defined as sub-records within a `SYNC_MACH` block using the `EXC` keyword, followed by the model name and its parameters. They are not standalone records. The `EXC` line appears after the machine parameters and before the `TOR` (torque/governor) line. The entire block ends with a single `;` after the `TOR` record.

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

RAMSES adds the `exc_` prefix to the model name automatically, so both `AC1C` and `exc_AC1C` are accepted. Which names exist, and since which release, is stated once, on the [Model Index](/models/#exciters).
:::

## Stabilizer and limiter slots

IEEE Std 421.5-2016 draws every excitation system with up to four input signals that come from separate models: the stabilizer output VS, and the outputs VOEL, VUEL and VSCL of the overexcitation, underexcitation and stator current limiters. In RAMSES each of them is a model of its own, entered in a slot of the `SYNC_MACH` record after the `EXC` line:

| Slot | Models | Signal |
|------|--------|--------|
| `PSS` | [`PSS1A`](/models/exciters/stabilizers-limiters/#pss1a), [`PSS2C`](/models/exciters/stabilizers-limiters/#pss2c), [`PSS3C`](/models/exciters/stabilizers-limiters/#pss3c), [`PSS4C`](/models/exciters/stabilizers-limiters/#pss4c), [`PSS5C`](/models/exciters/stabilizers-limiters/#pss5c), [`PSS6C`](/models/exciters/stabilizers-limiters/#pss6c), [`PSS7C`](/models/exciters/stabilizers-limiters/#pss7c) | VS |
| `OEL` | [`OEL2C`](/models/exciters/stabilizers-limiters/#oel2c), [`OEL3C`](/models/exciters/stabilizers-limiters/#oel3c), [`OEL4C`](/models/exciters/stabilizers-limiters/#oel4c) | VOEL |
| `UEL` | [`UEL1`](/models/exciters/stabilizers-limiters/#uel1), [`UEL2C`](/models/exciters/stabilizers-limiters/#uel2c) | VUEL |
| `SCL` | [`SCL1C`](/models/exciters/stabilizers-limiters/#scl1c), [`SCL2C`](/models/exciters/stabilizers-limiters/#scl2c) | VSCL, one signal on overexcitation and one on underexcitation |

Each slot is optional and appears at most once; the slots may come in any order, but all of them sit between the `EXC` line and the `TOR` line. A slot that is left out contributes nothing: its signal is zero at the summation point and never wins at a take-over gate.

Where a signal enters the exciter is a datum of the exciter, not of the slot. The exciters carry the selectors `PSS_LOC`, `OEL_LOC`, `UEL_LOC` and `SCL_LOC`, one per signal the standard lets the user place, and their values follow the letters of the exciter's figure in the standard: in most models 1 is the summation point (a), 2 the take-over gate at the voltage error (b), and 3, where the figure has it, the take-over gate at the regulator output (c). The section of each exciter lists what its selectors mean. Signals that the standard draws at a single place have no selector.

The slots feed the IEEE Std 421.5-2016 exciters of the [DC](/models/exciters/ieee-dc/), [AC](/models/exciters/ieee-ac/) and [ST](/models/exciters/ieee-st/) pages; `DC3A`, whose figure has none of these inputs, ignores them. Of the other exciters only [`kundur`](/models/exciters/basic/#kundur-exc_kundur) reads a slot, the `PSS` one; the others ignore all four.

The generator of the [5-bus test system](/test-systems/5bus/), with an AC4C exciter, a PSS1A stabilizer and an OEL3C limiter:

<details>
<summary>Show the data record</summary>

```
SYNC_MACH   G   5   1.   1.   0.   0.   500. 460.  4.  0.  2.05
    XT      0.15  2.2   0.3   0.2   2.   0.4   0.2   0.   6.0257  0.   7.00  0.05  1.5   0.05
  EXC AC4C 0. 0. 0. 1. 1. 0.40 9999. -9999. 5. 0. 70. 0. 1 1 1
  PSS PSS1A 1 0. 10. 5. 0. 0. 0.323 0.0138 0.323 0.0138 0.06 -0.06
  OEL OEL3C 1 1. 0. 1 2.90 2.0 8.0 2.2 -0.2 0. 0. -0.2
  TOR IEEEG1 25. 0.10 0. 0.40 0.05 -0.05 1.0 0.0 0.3 0.4 0. 5.0 0.3 0. 0.3 0.3 0. 0. 0. 0. 0.  ;
```

</details>

## Model Families

The models are documented by family, one page each.

| Page | Models |
|------|--------|
| [IEEE DC Exciters](/models/exciters/ieee-dc/) | [`DC1C`](/models/exciters/ieee-dc/#dc1c), [`DC2C`](/models/exciters/ieee-dc/#dc2c), [`DC3A`](/models/exciters/ieee-dc/#dc3a), [`DC4C`](/models/exciters/ieee-dc/#dc4c) |
| [IEEE AC Exciters](/models/exciters/ieee-ac/) | [`AC1C`](/models/exciters/ieee-ac/#ac1c), [`AC2C`](/models/exciters/ieee-ac/#ac2c), [`AC3C`](/models/exciters/ieee-ac/#ac3c), [`AC4C`](/models/exciters/ieee-ac/#ac4c), [`AC5C`](/models/exciters/ieee-ac/#ac5c), [`AC6C`](/models/exciters/ieee-ac/#ac6c), [`AC7C`](/models/exciters/ieee-ac/#ac7c), [`AC8C`](/models/exciters/ieee-ac/#ac8c), [`AC9C`](/models/exciters/ieee-ac/#ac9c), [`AC10C`](/models/exciters/ieee-ac/#ac10c), [`AC11C`](/models/exciters/ieee-ac/#ac11c) |
| [IEEE ST Exciters](/models/exciters/ieee-st/) | [`ST1C`](/models/exciters/ieee-st/#st1c), [`ST2C`](/models/exciters/ieee-st/#st2c), [`ST3C`](/models/exciters/ieee-st/#st3c), [`ST4C`](/models/exciters/ieee-st/#st4c), [`ST5C`](/models/exciters/ieee-st/#st5c), [`ST6C`](/models/exciters/ieee-st/#st6c), [`ST7C`](/models/exciters/ieee-st/#st7c), [`ST8C`](/models/exciters/ieee-st/#st8c), [`ST9C`](/models/exciters/ieee-st/#st9c), [`ST10C`](/models/exciters/ieee-st/#st10c) |
| [Stabilizers and Limiters](/models/exciters/stabilizers-limiters/) | the models of the four slots above |
| [Basic Exciters](/models/exciters/basic/) | [`CONSTANT`](/models/exciters/basic/#constant-exc_constant), [`1ST_ORDER`](/models/exciters/basic/#1st_order-exc_1storder), [`kundur`](/models/exciters/basic/#kundur-exc_kundur) |
| [Generic Exciters](/models/exciters/generic/) | [`GENERIC1`](/models/exciters/generic/#generic1-exc_generic1), [`AVR_DG`](/models/exciters/generic/#avr_dg-exc_avr_dg), [`GENERIC2`](/models/exciters/generic/#generic2-exc_generic2), [`GENERIC`](/models/exciters/generic/#generic-exc_generic) |

The IEEE models are named as in the standard. Where IEEE Std 421.5-2016 supersedes an earlier model (AC1A by AC1C, ST1A by ST1C, PSS2B by PSS2C and so on), RAMSES provides only the current one, and the section of each model gives the settings that make it reproduce the model it supersedes.

## See Also

- [Model Reference](/models/), the full model catalogue
- [Dynamic Data Records](/user-guide/dynamic-models/), the `SYNC_MACH` record these models sit in
