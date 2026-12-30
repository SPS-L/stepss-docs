---
title: Compensation and Measurement
description: Static var compensator and phasor measurement unit injector models in RAMSES
---

Two injector models that are neither loads nor generators: a static var compensator and a phasor measurement unit.

The `INJEC` record these models are entered with, and the rules on model names, are on the [Injector Models](/models/injectors/) page.

## SVC_GENERIC1: Generic Static Var Compensator

### Description

A dynamic SVC injecting a purely reactive current at its bus. A PI voltage
regulator with droop drives a susceptance $B_{svc}$ between `Bmin` and `Bmax`,
and two lead-lag stabiliser channels can add a supplementary signal to the
voltage reference. The stabiliser input is the speed deviation of the centre of
inertia. The power flow has its own
[SVC record](/user-guide/power-flow/#static-var-compensators-svc).

The voltage reference is initialised from the power flow solution:

$$V_{ref} = V_0 + B_p \cdot B_{svc,0}$$

where $B_p$ is the droop and $B_{svc,0}$ the initial susceptance implied by the
reactive current at the bus.

<img src="/images/models/inj-svc-generic1-light.svg"
     alt="Generic static var compensator block diagram. The bus voltage is subtracted from the reference Vref, to which the stabiliser output dvpss is added. The error drives a PI regulator with gains Kp and Ki and droop Bp, whose output is the susceptance Bsvc limited between Bmin and Bmax, and the injected reactive current is Bsvc times V. Two parallel lead-lag stabiliser channels, each with its own gain, time constant, lead-lag coefficient, output gain and limit, are summed and limited together by Ltot to form dvpss."
     class="dark:sl-hidden" />
<img src="/images/models/inj-svc-generic1-dark.svg"
     alt="Generic static var compensator block diagram. The bus voltage is subtracted from the reference Vref, to which the stabiliser output dvpss is added. The error drives a PI regulator with gains Kp and Ki and droop Bp, whose output is the susceptance Bsvc limited between Bmin and Bmax, and the injected reactive current is Bsvc times V. Two parallel lead-lag stabiliser channels, each with its own gain, time constant, lead-lag coefficient, output gain and limit, are summed and limited together by Ltot to form dvpss."
     class="light:sl-hidden" />

### Parameters

The record carries 17 data parameters, in order:

| # | Name | Description |
|---|------|-------------|
| 1 | `G1` | Gain of the first stabiliser channel |
| 2 | `T1` | Time constant of the first stabiliser channel (s) |
| 3 | `a` | Lead-lag coefficient of the first channel |
| 4 | `K1` | Output gain of the first channel |
| 5 | `L1` | Output limit of the first channel (pu) |
| 6 | `G2` | Gain of the second stabiliser channel |
| 7 | `T2` | Time constant of the second stabiliser channel (s) |
| 8 | `b` | Lead-lag coefficient of the second channel |
| 9 | `K2` | Output gain of the second channel |
| 10 | `L2` | Output limit of the second channel (pu) |
| 11 | `Ltot` | Limit on the summed stabiliser output (pu) |
| 12 | `Kp` | Proportional gain of the voltage regulator |
| 13 | `Ki` | Integral gain of the voltage regulator |
| 14 | `Bp` | Droop, in pu on the SVC base |
| 15 | `Bmax` | Maximum susceptance, in pu of `Bnom` |
| 16 | `Bmin` | Minimum susceptance, in pu of `Bnom` |
| 17 | `Bnom` | Susceptance base of `Bmax`, `Bmin` and `Bp` (Mvar at 1 pu voltage) |

One additional parameter is computed at initialisation:

| # | Name | Description |
|---|------|-------------|
| 18 | `Vref` | Voltage reference, set from the power flow solution |

### Observables

| Name | Description | Unit |
|------|-------------|------|
| `Q` | Reactive power injected | pu on system base |
| `dvpss` | Stabiliser output | pu |
| `Bsvc` | Susceptance | pu on system base |
| `Vref` | Voltage reference | pu |
| `Vb` | Bus voltage magnitude | pu |

---

## PMU: Phasor Measurement Unit

### Description

A measurement-only injector: it injects **zero current** at its bus and reports a filtered
local frequency estimate, the bus voltage magnitude and angle, and the speed and
angle of the moving DQ reference frame. Attach one to any bus whose frequency you
want to record.

The frequency estimate is a first-order filter on the bus voltage phasor. The
measurement time constant is at least 0.05 s: smaller values are raised to it.

<img src="/images/models/inj-pmu-light.svg"
     alt="Phasor measurement unit block diagram. The bus voltage feeds three independent measurement chains: the voltage magnitude and angle, a first-order frequency estimate whose time constant is floored at 0.05 seconds, and the speed and angle of the moving DQ reference frame. The model injects zero current."
     class="dark:sl-hidden" />
<img src="/images/models/inj-pmu-dark.svg"
     alt="Phasor measurement unit block diagram. The bus voltage feeds three independent measurement chains: the voltage magnitude and angle, a first-order frequency estimate whose time constant is floored at 0.05 seconds, and the speed and angle of the moving DQ reference frame. The model injects zero current."
     class="light:sl-hidden" />

### Parameters

| # | Name | Description | Unit |
|---|------|-------------|------|
| 1 | `Tf` | Frequency measurement time constant, recommended 0.05 to 0.10; values below 0.05 are raised to 0.05 | s |

### Observables

| Name | Description | Unit |
|------|-------------|------|
| `f` | Estimated bus frequency | pu of $f_{nom}$ |
| `vm` | Bus voltage magnitude | pu |
| `va` | Bus voltage phase angle in the moving DQ frame, wrapping at $\pm\pi$ | rad |
| `thref` | Accumulated angle of the DQ reference frame with respect to the nominally rotating frame, zero at $t = 0$ | rad |
| `dwref` | Speed deviation of the DQ reference frame from nominal | rad/s |

:::caution
`dwref` and `thref` are only meaningful under `$OMEGA_REF COI`. With
`$OMEGA_REF SYN` the reference frame rotates at nominal speed,
so both stay at zero.
:::

### Usage Example

<details>
<summary>Show the data record</summary>

```
INJEC  PMU  PMU_1041  1041
      # FP FQ P Q: share of the power-flow injection (FP, FQ) or initial power (P in MW, Q in Mvar)
      0.  0.  0.  0.
      # Tf: Frequency measurement time constant, recommended 0.05 to 0.10; values below 0.05 are raised to 0.05 (s)
      0.05
;
```

</details>

All four participation and power fields are zero: the model neither consumes nor
produces power.
