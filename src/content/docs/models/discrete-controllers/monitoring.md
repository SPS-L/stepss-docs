---
title: Monitoring
description: Discrete controllers that monitor speed and voltage and stop or annotate a RAMSES simulation
---

These models are entered in the dynamic data file as [`DCTL` records](/user-guide/dynamic-models/#discrete-controllers).

## SIM_MINMAXSPEED: Speed Monitoring (Min/Max)

### Description

Stops the simulation, or logs a warning, when the speed of any synchronous machine in service leaves a given range.

### Logic Description

From the time `start_time`, the controller acts at the first time step where the speed $\omega$ of a machine satisfies

$$
\omega < \omega_{min} \quad \text{or} \quad \omega > \omega_{max}
$$

There is no delay before the action. If `warn_only` is not 0, the violations of that time step are logged, the simulation continues and the monitoring ends.

### Parameters

| Field | Description |
|-------|-------------|
| `omega_min` | Lower speed limit (pu) |
| `omega_max` | Upper speed limit (pu), not below `omega_min` |
| `start_time` | Time at which monitoring starts (s) |
| `warn_only` | 0 = stop the simulation on a violation, any other value = log a warning only |

The first three can be changed during the simulation with [`CHGPRM DCTL`](/user-guide/disturbances/#change-parameters-chgprm), under the names `SPEEDMIN`, `SPEEDMAX` and `DEADTIME` (the start time).

### Usage Example

<details>
<summary>Show the data record</summary>

```
DCTL  SIM_MINMAXSPEED  SPEEDMON
      # SPEEDMIN: lowest machine speed allowed (pu)
      0.5
      # SPEEDMAX: highest machine speed allowed (pu)
      1.2
      # start_time: monitoring starts at this time (s)
      0.5
      # warn_only: 0 = stop the simulation on a violation, otherwise log a warning only
      0
;
```

</details>

---

## SIM_MINMAXVOLT: Voltage Monitoring (Min/Max)

### Description

Stops the simulation, or logs a warning, when the voltage of any energised bus leaves a given range.

### Logic Description

From the time `start_time`, the controller acts at the first time step where the voltage $V$ of a bus satisfies

$$
V < V_{min} \quad \text{or} \quad V > V_{max}
$$

There is no delay before the action. If `warn_only` is not 0, the violations of that time step are logged, the simulation continues and the monitoring ends.

### Parameters

| Field | Description |
|-------|-------------|
| `V_min` | Lower voltage limit (pu) |
| `V_max` | Upper voltage limit (pu), not below `V_min` |
| `start_time` | Time at which monitoring starts (s) |
| `warn_only` | 0 = stop the simulation on a violation, any other value = log a warning only |

The first three can be changed during the simulation with [`CHGPRM DCTL`](/user-guide/disturbances/#change-parameters-chgprm), under the names `VMIN`, `VMAX` and `DEADTIME` (the start time).

### Usage Example

<details>
<summary>Show the data record</summary>

```
DCTL  SIM_MINMAXVOLT  VOLTMON
      # VMIN: lowest bus voltage allowed (pu)
      0.80
      # VMAX: highest bus voltage allowed (pu)
      1.15
      # start_time: monitoring starts at this time (s)
      1.0
      # warn_only: 0 = stop the simulation on a violation, otherwise log a warning only
      0
;
```

</details>

---

## VOLT_VAR: Voltage Variability Monitor

### Description

Ranks the buses by the variability of their voltage. At the end of the simulation, the `nb_list` buses with the highest variability are written to the log.

### Logic Description

At each time step, the average voltage of every bus is updated with an exponential moving average:

$$
\bar{V}(t) = \lambda_1 \, \bar{V}(t-h) + (1 - \lambda_1) \, V(t) + (\lambda_1 - \lambda_2)\left(V(t) - V(t-h)\right)
$$

$$
\lambda_1 = e^{-h/T}, \qquad \lambda_2 = \frac{1 - \lambda_1}{h/T}
$$

where $h$ is the time step and $T$ the averaging time window. The variance is the same moving average applied to $(V - \bar{V})^2$. The buses are ranked by the sum of their variance over all time steps.

### Parameters

| Field | Description |
|-------|-------------|
| `window` | Averaging time window $T$ (s) |
| `nb_list` | Number of buses written to the log |

Only one `VOLT_VAR` controller may exist per simulation.

### Usage Example

<details>
<summary>Show the data record</summary>

```
DCTL  VOLT_VAR  VVAR
      # window: averaging time window (s)
      60.0
      # nb_list: number of most variable buses written to the log at the end (an integer)
      5
;
```

</details>
