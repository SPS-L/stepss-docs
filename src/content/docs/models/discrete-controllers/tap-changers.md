---
title: Tap Changers
description: "Load tap changer controllers in RAMSES: LTC, LTC2, LTCINV and OLTC2"
---

These models are entered in the dynamic data file as [`DCTL` records](/user-guide/dynamic-models/#discrete-controllers).

:::note[TRFO and DCTL LTC]
The [TRFO record](/user-guide/network/#data-format-combined-model-trfo) also contains load tap changer data (tap range, positions, controlled bus, voltage setpoint), but only the power flow uses them. To control the ratio during a dynamic simulation, add one of the controllers below, whether the transformer was defined with TRANSFO or TRFO.
:::

All tap changers follow the sequence below: when the voltage leaves a deadband around its setpoint, a delay runs, and then the tap moves by one position. The models differ in how the delay and the setpoint are obtained.

<img src="/images/models/dctl-ltc-timing-light.svg"
     alt="Tap changer timing diagram. The monitored voltage starts inside a deadband around the setpoint, a disturbance drives it below, and after delay_first the first tap change is made. Two further changes follow, each after delay_next, raising the voltage step by step until it is back inside the deadband, after which the tap holds. A second trace shows the tap position rising as a staircase at those same instants."
     class="dark:sl-hidden" />
<img src="/images/models/dctl-ltc-timing-dark.svg"
     alt="Tap changer timing diagram. The monitored voltage starts inside a deadband around the setpoint, a disturbance drives it below, and after delay_first the first tap change is made. Two further changes follow, each after delay_next, raising the voltage step by step until it is back inside the deadband, after which the tap holds. A second trace shows the tap position rising as a staircase at those same instants."
     class="light:sl-hidden" />

## LTC: Load Tap Changer (Standard)

### Description

Moves the ratio of a transformer to keep the voltage of a **monitored bus** within a deadband. The voltage setpoint is the initial voltage of that bus.

The first tap change is made after `delay_first`, and the following ones after `delay_next`.

### Logic Description

Let $V$ be the monitored bus voltage, $V_{set}$ the setpoint and $\delta V$ the half-deadband. The tap moves by one position when

$$
|V - V_{set}| > \delta V \quad \text{and} \quad t - t_{last} \ge \tau
$$

where $t_{last}$ is the time when the voltage left the deadband or the time of the last tap change, and $\tau$ is `delay_first` for the first tap change and `delay_next` for the following ones. The sequence starts again from `delay_first` once the voltage has returned within the deadband.

If $V < V_{set} - \delta V$, the ratio moves in the direction that raises the voltage, given by `direction`. If $V > V_{set} + \delta V$, it moves in the opposite direction. The ratio always stays between `ratio_min` and `ratio_max`.

### Parameters

| Field | Description |
|-------|-------------|
| `branch_name` | Transformer branch name (must be type `trfo`) |
| `bus_name` | Monitored (controlled) bus name |
| `direction` | >0: increasing the ratio raises the voltage; <0: decreasing it raises the voltage; 0 is refused |
| `ratio_min` | Minimum transformer ratio (**% of nominal**, e.g. `85.` for 0.85 pu) |
| `ratio_max` | Maximum transformer ratio (**% of nominal**, e.g. `115.` for 1.15 pu) |
| `nb_positions` | Number of tap positions (step = (max−min)/(nb−1)) |
| `half_deadband` | Voltage half-deadband $\delta V$ (pu) |
| `delay_first` | Delay before first tap change (s) |
| `delay_next` | Delay between subsequent tap changes (s) |

:::caution
The ratio limits are in **percent**, not per unit. A record with `0.85 1.15` gives limits of 0.0085 and 0.0115 pu.
:::

### Usage Example

<details>
<summary>Show the data record</summary>

```
DCTL  LTC  LTC_TR1
      # branch: transformer whose ratio is controlled
      TR1-HV-MV
      # bus: bus whose voltage is controlled
      BUS_MV
      # direction: sign of the ratio change that raises the voltage (only the sign is used, 0 is refused)
      1
      # ratio_min: minimum ratio (%)
      85.
      # ratio_max: maximum ratio (%)
      115.
      # nb_positions: number of tap positions, at least 2
      33
      # half_deadband: half of the voltage deadband (pu)
      0.01
      # delay_first: delay before the first tap change (s)
      30.0
      # delay_next: delay between subsequent tap changes (s)
      10.0
;
```

</details>

---

## LTC2: Load Tap Changer (Variant 2)

### Description

Same as [`LTC`](#ltc-load-tap-changer-standard), but the voltage setpoint is given in the data (`Vset`) instead of being taken from the initial voltage.

The setpoint and the half-deadband can be changed during the simulation with [`CHGPRM DCTL`](/user-guide/disturbances/#change-parameters-chgprm), under the names `Vsetpt` and `DB`.

### Parameters

| Field | Description |
|-------|-------------|
| `branch_name` | Transformer branch (type `trfo`) |
| `bus_name` | Monitored bus |
| `direction` | >0: increasing the ratio raises the voltage; <0: decreasing it raises the voltage; 0 is refused |
| `ratio_min` | Minimum ratio (% of nominal) |
| `ratio_max` | Maximum ratio (% of nominal) |
| `nb_positions` | Number of tap positions |
| `half_deadband` | Voltage half-deadband (pu) |
| `Vset` | Voltage setpoint (pu) |
| `delay_first` | First tap change delay (s) |
| `delay_next` | Subsequent tap change delay (s) |

### Usage Example

<details>
<summary>Show the data record</summary>

```
DCTL  LTC2  LTC2_TR1
      # branch: transformer whose ratio is controlled
      TR1-HV-MV
      # bus: bus whose voltage is controlled
      BUS_MV
      # direction: sign of the ratio change that raises the voltage (only the sign is used, 0 is refused)
      -1
      # ratio_min: minimum ratio (%)
      88.
      # ratio_max: maximum ratio (%)
      120.
      # nb_positions: number of tap positions, at least 2
      33
      # half_deadband: half of the voltage deadband (pu)
      0.01
      # Vset: voltage setpoint (pu)
      1.0
      # delay_first: delay before the first tap change (s)
      30
      # delay_next: delay between subsequent tap changes (s)
      8
;
```

</details>

---

## LTCINV: Inverse-Time Load Tap Changer

### Description

A tap changer with an **inverse-time** delay: the larger the voltage deviation, the sooner the tap moves.

### Logic Description

While the voltage $V$ is outside the deadband $V_{set} \pm \delta V$, the controller integrates the deviation:

$$
\Sigma = \int |V - V_{set}| \, dt
$$

The tap moves by one position when

$$
\frac{\tau_{max} \, \delta V - \Sigma}{|V - V_{set}|} \le \text{accel}
$$

For a constant deviation, the delay is therefore $\tau_{max} \, \delta V / |V - V_{set}| - \text{accel}$. The integral $\Sigma$ restarts from zero after each tap change and each time the voltage leaves the deadband.

### Parameters

| Field | Description |
|-------|-------------|
| `branch_name` | Transformer branch |
| `bus_name` | Monitored bus |
| `direction` | >0: increasing the ratio raises the voltage; <0: decreasing it raises the voltage; 0 is refused |
| `ratio_min` | Minimum ratio (% of nominal) |
| `ratio_max` | Maximum ratio (% of nominal) |
| `nb_positions` | Number of tap positions |
| `half_deadband` | Voltage half-deadband (pu) |
| `Vset` | Voltage setpoint (pu) |
| `delay_max` | $\tau_{max}$: delay for a deviation equal to the half-deadband, before `accel` is subtracted (s) |
| `accel` | Time subtracted from the inverse-time delay (s); a larger value makes the tap move sooner |

### Usage Example

<details>
<summary>Show the data record</summary>

```
DCTL  LTCINV  LTCINV_TR1
      # branch: transformer whose ratio is controlled
      TR1-HV-MV
      # bus: bus whose voltage is controlled
      BUS_MV
      # direction: sign of the ratio change that raises the voltage (only the sign is used, 0 is refused)
      1
      # ratio_min: minimum ratio (%)
      85.
      # ratio_max: maximum ratio (%)
      115.
      # nb_positions: number of tap positions, at least 2
      33
      # half_deadband: half of the voltage deadband (pu)
      0.01
      # Vset: voltage setpoint (pu)
      1.025
      # delay_max: delay for a voltage error equal to the half deadband (s)
      60.0
      # accel: time subtracted from the inverse-time delay (s)
      0.1
;
```

</details>

---

## OLTC2: On-Load Tap Changer Type 2

### Description

A tap changer with a voltage setpoint given in the data and **line drop compensation**: it can regulate the voltage at a point beyond the controlled bus, estimated from the transformer current.

### Logic Description

The controller uses the compensated voltage

$$
V_{comp} = \left| \bar{V} + (R_{comp} + j X_{comp}) \, \bar{I} \right|
$$

where $\bar{V}$ is the voltage phasor at the controlled bus and $\bar{I}$ the current phasor flowing from that bus into the transformer. With $R_{comp} = X_{comp} = 0$, it is the voltage of the controlled bus. The controlled bus must be an end of the transformer when compensation is used.

The deadband and the delays then work as in [`LTC`](#ltc-load-tap-changer-standard), applied to $V_{comp}$ and `Vset`.

:::caution
If the initial compensated voltage is outside `Vset` ± `half_deadband`, the transformer is taken to be at the end of its tap range, and tap changes that would correct the voltage are blocked.

If the bus or the transformer is unknown, or `nb_positions` is below 2, the controller is disabled with a message in the log and the simulation continues.
:::

### Parameters

| Field | Description |
|-------|-------------|
| `branch_name` | Transformer branch |
| `bus_name` | Controlled bus |
| `direction` | >0: increasing the ratio raises the voltage; <0: decreasing it raises the voltage; 0 locks the tap |
| `ratio_min` | Minimum ratio (% of nominal) |
| `ratio_max` | Maximum ratio (% of nominal) |
| `nb_positions` | Number of tap positions |
| `half_deadband` | Voltage half-deadband (pu) |
| `Vset` | Voltage setpoint (pu) |
| `delay_first` | First tap change delay (s) |
| `delay_next` | Subsequent tap change delay (s) |
| `R_comp` | Line drop compensation resistance (pu) |
| `X_comp` | Line drop compensation reactance (pu) |
| `verbose` | 1 = full log messages, any other value = fewer messages |
| `ratio2_factor` | Factor applied to the ratio printed in the log messages; it has no effect on the simulation |

### Usage Example

<details>
<summary>Show the data record</summary>

```
DCTL  OLTC2  OLTC_TR2
      # branch: transformer whose ratio is controlled
      TR1-HV-MV
      # bus: bus whose voltage is controlled
      BUS_MV
      # direction: sign of the ratio change that raises the voltage (0 locks the tap)
      1
      # ratio_min: minimum ratio (%)
      88.
      # ratio_max: maximum ratio (%)
      112.
      # nb_positions: number of tap positions, at least 2
      25
      # half_deadband: half of the voltage deadband (pu)
      0.0075
      # Vset: voltage setpoint; the initial voltage must lie within Vset +/- half_deadband (pu)
      1.02
      # delay_first: delay before the first tap change (s)
      45.0
      # delay_next: delay between subsequent tap changes (s)
      15.0
      # R_comp: line-drop compensation resistance (pu)
      0.0
      # X_comp: line-drop compensation reactance (pu)
      0.0
      # verbose: 1 = full log messages; any other value gives fewer
      1
      # ratio2_factor: scales the tap ratio printed in log messages only
      1.0
;
```

</details>
