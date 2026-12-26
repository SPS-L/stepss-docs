---
title: File Formats
description: Data file syntax and conventions used in STEPSS
---

Data files are organized into **records** and **comments**. The
[observables file](#observables-file) is the one file a case needs that is
neither: it is described at the end of this page.

## Records

Each record includes:
- A leading **keyword** that identifies the information provided
- One or more **fields** (numeric or character)
- A **terminating semicolon** (`;`) that marks the end of the record

```
LINE A-B BUS_A BUS_B 3.0 30.0 150.0 1400.0 1 ;
```

Inside the record, the keyword, fields, and semicolon are separated by at least one space. Anything after the semicolon is ignored. The next record (or comment) starts with the next line. Helios warns when the ignored text contains another semicolon, because a second record on a line is not read.

:::caution
Missing spaces between fields will cause parsing errors:
```
LINE A-B BUS_ABUS_B 3.0 30.0 150.0 1400.0 1 ;    ❌ Missing space
LINE A-B BUS_A BUS_B 3.030.0 150.0 1400.0 1 ;     ❌ Missing space
```
:::

A record may **span multiple lines**; the semicolon indicates the end. Spanning over several lines is highly recommended for records that include many fields. Note that, depending on the text editor and its settings, a long record could appear truncated when displayed.

```
INJEC  GFOL  VSC1  A
      # FP FQ P Q: share of the power-flow injection (FP, FQ) or initial power (P in MW, Q in Mvar)
      1.0  1.0  0.0  0.0
      # R: Phase reactor resistance (pu)
      0.005
      # L: Phase reactor inductance (pu)
      0.15
      # r: Ratio of the ideal connection transformer (pu/pu)
      1.02
      # Snom: Nominal apparent power (MVA)
      1200.0
      # Rc: Resistance used in compensated voltage (pu)
      0.005
      # Xc: Reactance used in compensated voltage (pu)
      0.15
      # Kp: Current control: proportional gain
      0.573
      # Ki: Current control: integral gain
      6.0
      # Tlpf: Measurement time constant (low-pass filter) (s)
      0.0033
      # Kpp: Active power control: proportional gain
      0.0333
      # Kip: Active power control: integral gain
      10.0
      # Trlim: Time constant of the I_d^max rate limiter (s)
      0.002
      # dPdt_min: Min rate of change of the d-current limit (pu/s)
      -999.0
      # dPdt_max: Max rate of change of the d-current limit (pu/s)
      10.0
      # Kpv: Reactive power control: proportional gain
      0.1667
      # Kiv: Reactive power control: integral gain
      50.0
      # tau: Response time of PLL (s)
      0.10
      # Vpllb: Voltage below which the PLL is blocked (pu)
      0.4
      # Vpllu: Voltage above which the PLL is unblocked (pu)
      0.5
      # Imax: Maximum current (typically 1–1.2) (pu)
      1.0
      # Vs1: Voltage below which dynamic reactive support starts (pu)
      -1000.
      # Vs2: Voltage below which reactive support is maximum and the V/Q PI is frozen (pu)
      -2000.
      # iqmax: Limit (±) on quadrature current component i_q1 (pu)
      1.001
      # vqswitch: 1 = voltage control, 0 = reactive power control (flag)
      1
;
```

Some records have optional fields, which are always located at the end of the record.

### Numeric Fields

Numeric fields are written in free format: with or without a decimal point, with or without an exponent. The exponent can be denoted by `E` or `D`:

```
30   30.   30.0   3E01   3.E01   3.0E01   3.E1   3.e1
```

All of the above represent the same number.

### Character Fields

- Limited to **20 characters** (only first 20 are read; the rest is silently ignored without warning). It is discouraged to have more than 20 characters in a field
- Some fields are limited to **8 characters** (e.g., bus names); characters beyond 8 are ignored
- Uppercase letters are significant (case-sensitive)
- If a field includes a **space** or **slash** (`/`), enclose it in quotes (`'` or `"`). Between quotes, leading spaces are significant while trailing ones are ignored
- Keywords do not include spaces, so quoting them is unnecessary
- The semicolon (`;`) **must not** be included in any character field, even within quotes

## Unknown Keywords

RAMSES and Helios read the same data files, and each leaves out the records meant for the other. RAMSES checks the keyword of every record when it loads the files:

- A keyword that only Helios reads, such as `GENER` or `SLACK`, is left out without a message. See [Record Sharing](/user-guide/power-flow/#record-sharing-between-power-flow-and-ramses).
- A keyword that neither program reads is reported with one warning, which gives the number of records left out and the name in the first one. The simulation goes on without them. `%` does not start a comment: a line such as `%LOAD L1 ...` is a record with the unknown keyword `%LOAD`.
- A keyword that RAMSES reads, written in the wrong case, stops the simulation with a message that names the record. RAMSES keywords are in upper case: write `LINE`, not `line`. Helios accepts both, so the two programs would otherwise work on different networks.

## Comments

There are three ways to insert comments:

1. **Exclamation mark** (`!`): A line whose first non-blank character is `!` is memorized and reproduced on output (up to 130 characters after the `!`)
2. **Sharp** (`#`): A line whose first non-blank character is `#` is completely ignored, useful for field labels
3. **After semicolon**: Anything after the `;` terminator is ignored

```
INJEC  INDMACH1  SM  2
      # FP FQ P Q: share of the power-flow injection (FP, FQ) or initial power (P in MW, Q in Mvar)
      0.2  0.2  0.  0.
      # SNOM: Machine nominal apparent power, 0 = infer from LF (MVA)
      0.
      # RS: Stator resistance (pu (machine base))
      0.031
      # Lls: Stator leakage inductance (pu (machine base))
      0.1
      # LSR: Magnetizing inductance (pu (machine base))
      3.2
      # RR: Rotor resistance (pu (machine base))
      0.018
      # Llr: Rotor leakage inductance (pu (machine base))
      0.180
      # H: Inertia constant (s)
      0.7
      # A: Quadratic coefficient of load torque vs speed
      0.5
      # B: Linear coefficient of load torque vs speed
      0.0
      # LF: Load factor, initial P over SNOM, used only when SNOM = 0
      0.6
;
```

Comments do not span multiple lines. If several lines are needed, each must start with `!` or `#`. Empty lines are ignored.

## Sharing Data Between Files

Records may be distributed over an **arbitrary number of data files**, read sequentially. The order of records inside files does not matter, and the order in which files are read does not matter either.

A typical organization:
- One file for network data
- One file for power flow data
- One file for dynamic component data
- One file for simulation control parameters

These files can be listed in any order in the command file. The second and third files, for instance, may be swapped in the list without any effect.

## Observables File

The observables file is not a data file. It carries no records, none of the
keywords above and no semicolons: it is a plain list, one request per line,
naming the equipment whose variables the trajectory file is to contain. STEPSS
GUI takes it on the [Observables tab](/gui/interface/#recording-to-file), where
it is required whenever a trajectory is saved.

Each line is a type and a name:

```
SYNC g1
```

The name is the equipment's own, read into 20 characters and case-sensitive; a
longer one is truncated silently. A `*` in place of a name selects every
component of that type.

### Types

| Keyword | Selects | Recorded per component |
|---|---|---|
| `BUS` | buses | 2: voltage magnitude (pu), phase angle (deg) |
| `SHUNT` | shunts | 1: reactive power produced (Mvar) |
| `IMPLOAD` | impedance loads | 2: active (MW) and reactive (Mvar) power consumed |
| `BRANCH` | lines and transformers | 6: P and Q entering at each end (MW, Mvar), then transformer ratio magnitude and its angle (deg) |
| `SYNC` | synchronous machines | 15, plus whatever the machine's exciter and torque models publish |
| `INJEC` | injectors | whatever the injector model publishes |
| `TWOP` | two-port injectors | whatever the two-port model publishes |
| `DCTL` | discrete controllers | whatever the controller publishes |

A keyword is read all-uppercase or all-lowercase, so `Bus` is neither and is
rejected. Dynamic loads are injectors and belong under `INJEC`; `IMPLOAD` is
for the impedance loads alone.

The curve picker lists three of these categories under other names: `IMPLOAD` appears
as `LOAD`, `INJEC` as `INJ` and `TWOP` as `LINK`. Write the keywords above in this file.

:::caution
An unknown keyword, and a name matching no equipment in the case, are both
skipped with a warning rather than refused. The run then finishes normally with
fewer curves in the trajectory than were asked for, so a missing curve is worth
looking for in the log before it is blamed on the simulation.
:::

### Coordinates

Two of the types take a three-letter suffix on the keyword, choosing what the
recorded numbers mean:

| Written | Records |
|---|---|
| `BUS-POL`, or plain `BUS` | voltage as magnitude and angle |
| `BUS-REC` | voltage as real and imaginary parts (pu) |
| `BRANCH-POW`, or plain `BRANCH` | flows as P and Q |
| `BRANCH-CUR` | the current at each end, as real and imaginary parts (pu) |

The suffix does not change how many values are recorded, only what they are.

The currents of `BRANCH-CUR` are in per unit on the nominal voltage of the bus at that end and the system base power, or the base power of the `SUBNET` when both ends of the branch are in the same one. [`getBranchCur`](/python/api-reference/#getbranchcurnames) always uses the system base power.

:::caution
`BUS-REC *` records polar coordinates for every bus; rectangular coordinates have to be asked for one bus at a time. `BRANCH-CUR *` records currents for every branch.
:::

### Comments and an example

A line whose first non-blank character is `#` or `!` is ignored, as is an empty
line.

```
# what to record from the Kundur two-area run
SYNC    g1
SYNC    g2
BUS     b7
BUS-REC b9
BRANCH  *
```

At least one request has to be accepted. A file where none is leaves the
trajectory without a header, and nothing is recorded.

## Scenario File (`.cfg`)

STEPSS GUI saves the list of files a case is made of in a scenario file, described on its own page: [Scenario File](/gui/scenario-file/).

## Next Steps

- [Network Modeling](/user-guide/network/), Define buses, lines, transformers, and shunts
- [Power Flow](/user-guide/power-flow/), Set up and run power flow computations
