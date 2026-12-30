---
title: Protection and Control
description: Protection, ride-through and control discrete controllers in RAMSES
---

These models are entered in the dynamic data file as [`DCTL` records](/user-guide/dynamic-models/#discrete-controllers).

`UVPROT`, `injprot` and `LOSPROT` act after a definite time: a timer starts when the monitored quantity crosses its threshold, and the trip is issued if the quantity is still beyond the threshold when the delay expires. If the quantity recovers first, the timer resets.

<img src="/images/models/dctl-relay-timing-light.svg"
     alt="Definite-time relay timing diagram. The monitored voltage dips below the threshold and a timer starts, but the voltage recovers before the delay expires and the timer resets with no trip. A second, deeper dip keeps the voltage below the threshold for the full delay, and the output goes to trip when the timer completes."
     class="dark:sl-hidden" />
<img src="/images/models/dctl-relay-timing-dark.svg"
     alt="Definite-time relay timing diagram. The monitored voltage dips below the threshold and a timer starts, but the voltage recovers before the delay expires and the timer resets with no trip. A second, deeper dip keeps the voltage below the threshold for the full delay, and the output goes to trip when the timer completes."
     class="light:sl-hidden" />

## UVPROT: Under-Voltage Protection Relay

### Description

Trips a **synchronous machine** when the voltage at a monitored bus stays below a threshold for a given time.

### Logic Description

The timer starts when the voltage of the monitored bus falls below `Vmin` and resets when it recovers. When the timer reaches `T_delay`, the machine is tripped. The controller acts once.

After a trip, equipment on a bus that is no longer connected to a synchronous machine, a Thévenin equivalent (`THEVEQ`) or a DC bus is taken out of service. If no energised island is left, the run stops with a message that names the controller.

### Parameters

| Field | Description |
|-------|-------------|
| `bus_name` | Monitored bus name |
| `gen_name` | Synchronous machine to trip |
| `Vmin` | Voltage threshold, $0 < V_{min} \le 1$ (pu) |
| `T_delay` | Time delay before tripping, > 0 (s) |

### Usage Example

<details>
<summary>Show the data record</summary>

```
DCTL  UVPROT  UV_GEN1
      # bus: monitored bus
      BUS_HV
      # generator: synchronous machine tripped by the relay
      GEN1
      # Vmin: voltage threshold, 0 < Vmin <= 1 (pu)
      0.85
      # T_delay: time below Vmin before tripping, > 0 (s)
      0.5
;
```

</details>

---

## UVLS: Under-Voltage Load Shedding

### Description

Sheds load in **steps** when the voltage of a monitored bus stays low. The size of each step depends on how deep the voltage drop is.

### Logic Description

The time $\Delta t$ is counted from the instant when the voltage $V$ falls below the threshold $V_{th}$, or from the last shedding step. Over this time, the controller integrates the voltage deficit:

$$
A = \int (V_{th} - V) \, dt
$$

A step is shed when

$$
(A \ge C \;\text{ or }\; \Delta t \ge T_{max}) \quad \text{and} \quad \Delta t \ge T_{min}
$$

The active power shed is proportional to the mean voltage deficit, within limits:

$$
\Delta P = \min\left(\max\left(K \, \frac{A}{\Delta t}, \; P_{min,step}\right), \; P_{max,step}\right)
$$

The reactive power is reduced in the same proportion, so the power factor of the load does not change. $A$ and $\Delta t$ restart from zero after each step and when the voltage recovers above $V_{th}$.

The controller stops when the total load shed reaches `frac_load` times the initial load, or after `max_steps` steps.

### Parameters

| Field | Description |
|-------|-------------|
| `bus_name` | Monitored bus |
| `load_name` | Load that is shed: an injector whose model has the parameters `P0` and `Q0` |
| `V_th` | Voltage threshold (pu) |
| `C` | Area $A$ that triggers a step (pu·s) |
| `T_min` | Minimum delay before a step (s) |
| `T_max` | Delay after which a step is shed even if $A < C$ (s) |
| `frac_load` | Maximum fraction of the initial load that may be shed, capped at 1 |
| `K` | Load shed per unit of mean voltage deficit (MW/pu) |
| `P_min_step` | Minimum load shedding per step (MW) |
| `P_max_step` | Maximum load shedding per step (MW) |
| `max_steps` | Maximum number of shedding steps |

### Usage Example

<details>
<summary>Show the data record</summary>

```
DCTL  UVLS  UVLS1
      # bus: monitored bus
      BUS_MV
      # load: injector shed by the controller (needs parameters P0 and Q0)
      LOAD1
      # V_th: voltage threshold (pu)
      0.90
      # C: area of voltage deficit that triggers shedding (pu s)
      0.5
      # T_min: minimum delay from arming to shedding (s)
      5.0
      # T_max: maximum delay from arming; shedding is forced after it (s)
      20.0
      # frac_load: fraction of the load that may be shed, capped at 1
      0.3
      # K: gain: shed amount per unit of mean voltage deficit (MW/pu)
      2.0
      # P_min_step: minimum load shed per step (MW)
      5.0
      # P_max_step: maximum load shed per step (MW)
      50.0
      # max_steps: maximum number of shedding steps
      5
;
```

</details>

---

## FRT: Fault Ride-Through Controller

### Description

Trips an inverter-based generator (IBG) that cannot ride through a voltage dip. It monitors the voltage of the bus the injector is connected to and runs two timers against four voltage thresholds.

### Logic Description

Timer 1 covers deep dips and timer 2 covers shallow ones. Let $V$ be the monitored voltage and $\tau_1$, $\tau_2$ the time elapsed on each timer.

| Condition | Action |
|-----------|--------|
| $V < V_{al3}$, timer 1 not running | Start timer 1 |
| $\tau_1 < t_1$ | No trip |
| $t_1 \le \tau_1 < t_2$ and $V < V_{al1}$ | Trip |
| $\tau_1 \ge t_2$ and $V < V_{al2}$ | Trip |
| $V < V_{al4}$, neither timer running | Start timer 2 |
| $\tau_2 \ge t_3$ and $V < V_{al4}$ | Trip |
| $V > V_{al4}$ | Clear both timers |

Timer 2 is checked only while timer 1 is not running. Once timer 1 has started, only $V_{al1}$ and $V_{al2}$ can trip the unit until the voltage rises above $V_{al4}$ and both timers are cleared. The thresholds must satisfy $V_{al3} < V_{al4}$. The controller acts once.

### Parameters

| Field | Description |
|-------|-------------|
| `inj_name` | Controlled injector |
| `Val1` | Trip voltage on timer 1 between `t1` and `t2` (pu) |
| `t1` | End of the no-trip period of timer 1 (s) |
| `Val2` | Trip voltage on timer 1 after `t2` (pu) |
| `t2` | Time on timer 1 from which `Val2` applies (s) |
| `Val3` | Voltage below which timer 1 starts (pu) |
| `t3` | Time on timer 2 after which the unit trips if the voltage is still below `Val4` (s) |
| `Val4` | Voltage below which timer 2 starts; both timers clear above it (pu) |

### Usage Example

<details>
<summary>Show the data record</summary>

```
DCTL  FRT  FRT_WTG1
      # injector: injector tripped by the relay
      WT1
      # Val1: trip voltage between t1 and t2 after timer 1 starts (pu)
      0.30
      # t1: end of the no-trip period of timer 1 (s)
      0.15
      # Val2: trip voltage after t2 on timer 1 (pu)
      0.70
      # t2: time on timer 1 from which Val2 applies (s)
      0.5
      # Val3: voltage below which timer 1 starts; must be below Val4 (pu)
      0.50
      # t3: time on timer 2 after which the unit trips if the voltage is still below Val4 (s)
      1.5
      # Val4: voltage below which timer 2 starts; both timers reset when the voltage rises above it (pu)
      0.90
;
```

</details>

---

## injprot: Injector Protection

### Description

Trips an injector when one of its observables stays outside given bounds for a given time. Any observable of the injector's model can be monitored, for example a current, a voltage or a power.

### Logic Description

The timer starts when the observable $x$ leaves the bounds, $x < L_{lower}$ or $x > L_{upper}$, and resets when it returns within them. When the timer reaches `T_trip`, the injector is tripped. The controller acts once.

After a trip, equipment on a bus that is no longer connected to a synchronous machine, a Thévenin equivalent (`THEVEQ`) or a DC bus is taken out of service. If no energised island is left, the run stops with a message that names the controller.

### Parameters

| Field | Description |
|-------|-------------|
| `inj_name` | Monitored/controlled injector name |
| `var_name` | Name of an observable of the injector's model |
| `lower_bound` | Lower bound $L_{lower}$, below `upper_bound` |
| `upper_bound` | Upper bound $L_{upper}$ |
| `T_trip` | Time out-of-bounds before tripping (s) |

### Usage Example

<details>
<summary>Show the data record</summary>

```
DCTL  injprot  PROT_WTG1
      # injector: injector tripped by the relay
      WT1
      # observable: name of an observable of that injector's model
      vt
      # lower_bound: lower bound on the observable, below upper_bound
      0.85
      # upper_bound: upper bound on the observable
      1.15
      # T_trip: time out of bounds before tripping (s)
      1.0
;
```

</details>

---

## LOSPROT: Loss-of-Synchronism Protection

### Description

Trips a **synchronous machine** when its rotor speed stays above a threshold for a given time.

### Logic Description

The timer starts when the rotor speed exceeds `omega_max` and resets when it returns below. When the timer reaches `T_delay`, the machine is tripped. The controller acts once.

After a trip, equipment on a bus that is no longer connected to a synchronous machine, a Thévenin equivalent (`THEVEQ`) or a DC bus is taken out of service. If no energised island is left, the run stops with a message that names the controller.

### Parameters

| Field | Description |
|-------|-------------|
| `gen_name` | Synchronous machine to trip |
| `omega_max` | Maximum rotor speed threshold (pu) |
| `T_delay` | Time delay before tripping (s) |

### Usage Example

<details>
<summary>Show the data record</summary>

```
DCTL  LOSPROT  LOS_GEN2
      # generator: synchronous machine tripped by the relay
      GEN2
      # omega_max: speed threshold, > 0 (pu)
      1.05
      # T_delay: time above omega_max before tripping, >= 0 (s)
      0.2
;
```

</details>

---

## line_prot: Line Overcurrent Protection

### Description

Opens any line of a given set whose **apparent power flow** exceeds its rating multiplied by a factor.

### Logic Description

The apparent power is checked separately at the two ends of each line. An end is opened when

$$
|S| > \text{oversize\_factor} \times S_{nom}
$$

where $S_{nom}$ is the rating `SNOM` of the line in the network data. The action is immediate, without delay.

:::caution
Give every protected line a nonzero `SNOM`. A line with `SNOM` = 0 is opened as soon as it carries power.
:::

After a trip, equipment on a bus that is no longer connected to a synchronous machine, a Thévenin equivalent (`THEVEQ`) or a DC bus is taken out of service. If no energised island is left, the run stops with a message that names the controller.

### Parameters

| Field | Description |
|-------|-------------|
| `oversize_factor` | Opening threshold as a multiple of the rating (1.05 = 5% overload permitted) |
| `nb_lines` | Number of protected lines |
| `line_1`, ... | Names of protected branches (space-separated) |

### Usage Example

<details>
<summary>Show the data record</summary>

```
DCTL  line_prot  LINEPROT1
      # oversize: trip threshold as a multiple of the branch rating
      1.05
      # nb_lines: number of protected branches
      2
      # branch: protected branch
      L1-L2
      # branch: protected branch
      L3-L4
;
```

</details>

---

## PST: Phase-Shifting Transformer Control

### Description

Moves the phase angle of a phase-shifting transformer (PST) to hold the **active power flow** of a monitored branch, which may be the PST itself or another branch. The setpoint is the initial power flow.

### Logic Description

Let $P$ be the active power entering the monitored branch at its first end, $P_{set}$ its initial value and $\delta P$ the half-deadband. The phase angle moves by one position when

$$
|P - P_{set}| > \delta P
$$

has lasted for `delay_first`, and then every `delay_next` until the power is back within the deadband. The phase angle always stays between `phase_min` and `phase_max`.

### Parameters

| Field | Description |
|-------|-------------|
| `pst_branch` | PST branch name (must be type `trfo`) |
| `mon_branch` | Branch whose active power flow is held at the setpoint |
| `direction` | >0: increasing the phase angle raises the power; <0: decreasing it raises the power; 0 is refused |
| `phase_min` | Minimum phase angle (degrees) |
| `phase_max` | Maximum phase angle (degrees) |
| `nb_positions` | Number of positions |
| `half_deadband` | Power half-deadband $\delta P$ (pu) |
| `delay_first` | First change delay (s) |
| `delay_next` | Subsequent change delay (s) |

### Usage Example

<details>
<summary>Show the data record</summary>

```
DCTL  PST  PST_L1
      # branch: phase-shifting transformer whose phase is moved
      PST-TR1
      # mon_branch: branch whose active power flow is held at its initial value; may be the PST itself
      LINE-MON
      # direction: sign of the phase change that raises the power (only the sign is used, 0 is refused)
      1
      # phase_min: minimum phase angle (deg)
      -30.
      # phase_max: maximum phase angle (deg)
      30.
      # nb_positions: number of tap positions, at least 2
      21
      # half_deadband: half of the power deadband (pu)
      0.02
      # delay_first: delay before the first tap change (s)
      30.0
      # delay_next: delay between subsequent tap changes (s)
      10.0
;
```

</details>

---

## MAIS: Automatic Shunt Reactor Switching

### Description

Switches shunt compensation at one bus in steps to keep its voltage within limits. Low voltage increases the shunt susceptance (reactors out), high voltage decreases it (reactors in). The bus needs at least one in-service `SHUNT`, and the steps are applied to its susceptance.

### Logic Description

Seven tests run on the monitored bus voltage $V$, each with its own threshold, delay and susceptance step:

| Test | Condition | Step |
|------|-----------|------|
| Undervoltage 1, 2 | $V < SO_k$ | $+PXL$ |
| Voltage drop 1, 2, 3 | $V_0 - V > SH_k$, with $V_0$ the initial voltage | $+PXL$ |
| Overvoltage 1, 2 | $V > SU_k$ | $PXL < 0$ |

A test starts its timer when its condition becomes true and resets it when the condition clears. When the timer reaches the delay, the step is applied, provided the total change since the start of the simulation stays within `LMLN` (increase) and `LMLP` (decrease). These two limits are also capped by what the shunts present at the bus can provide.

Each test acts at most once. After a step, the timers of the other tests that are running restart from zero, so the next step waits a full delay. The controller does nothing while its bus is de-energised.

### Parameters

| Field | Description |
|-------|-------------|
| `bus_name` | Monitored and controlled bus |
| `SO1`, `TC1`, `PXL1` | First undervoltage test: threshold (pu), delay (s), step (Mvar, $\ge 0$) |
| `SO2`, `TC2`, `PXL2` | Second undervoltage test: threshold (pu), delay (s), step (Mvar, $\ge 0$) |
| `SH1`, `TC3`, `PXL3` | First voltage-drop test: drop from the initial voltage (pu), delay (s), step (Mvar, $\ge 0$) |
| `SH2`, `TC4`, `PXL4` | Second voltage-drop test: same three data |
| `SH3`, `TC5`, `PXL5` | Third voltage-drop test: same three data |
| `SU1`, `TC6`, `PXL6` | First overvoltage test: threshold (pu), delay (s), step (Mvar, $\le 0$) |
| `SU2`, `TC7`, `PXL7` | Second overvoltage test: threshold (pu), delay (s), step (Mvar, $\le 0$) |
| `LMLN` | Maximum total increase of the susceptance (Mvar, $\ge 0$) |
| `LMLP` | Maximum total decrease of the susceptance (Mvar, $\le 0$) |

Steps and limits are reactive powers at nominal voltage, as `QNOM` of a [`SHUNT`](/user-guide/network/). To disable a test, give it a very long delay.

### Usage Example

<details>
<summary>Show the data record</summary>

```
DCTL  MAIS  MAIS701
      # bus: monitored and controlled bus
      701
      # SO1, TC1, PXL1: first undervoltage test
      0.965  11.0  330.0
      # SO2, TC2, PXL2: second undervoltage test
      0.965  16.0  330.0
      # SH1, TC3, PXL3: first voltage-drop test
      0.035  11.0  330.0
      # SH2, TC4, PXL4: second voltage-drop test
      0.035  999.0  330.0
      # SH3, TC5, PXL5: third voltage-drop test
      0.000  999.0  330.0
      # SU1, TC6, PXL6: first overvoltage test
      1.035  12.0  -330.0
      # SU2, TC7, PXL7: second overvoltage test
      1.07  1.5  -330.0
      # LMLN, LMLP: limits on the total change
      660.0  -660.0
;
```

</details>

---

## RT: Real-Time Simulation Control

### Description

Makes the simulation follow **wall-clock time** at a given ratio, for example for hardware-in-the-loop testing. With a ratio of 1, one second of simulated time takes one second; with a ratio of 2, the simulation runs at most twice as fast as real time.

When the simulation is ahead of the wall clock, RAMSES waits. When it falls behind, it runs at full speed until it catches up; the run does not stop. The optional `lead_time` lets the simulated time run ahead by that amount.

### Parameters

| Field | Description |
|-------|-------------|
| `ratio` | Ratio to real time (1.0 = real time, >1 = faster) |
| `lead_time` | How far simulated time may run ahead (s), optional, default 0 |

Only one `RT` controller may exist per simulation.

Observable: `elapsed` (elapsed wall-clock time, in s).

### Usage Example

<details>
<summary>Show the data record</summary>

```
DCTL  RT  RT_CTL
      # ratio: simulated time per second of wall time
      1.0
      # lead_time: how far the simulation may run ahead of scaled wall time (optional, default 0) (s)
      0.01
;
```

</details>

---

## HVDC_LIM: HVDC LCC Limiter/Controller

### Description

Supervises an LCC-HVDC link modelled with [`HVDC_LCC`](/models/two-port-models/#hvdc_lcc-line-commutated-converter-hvdc). It moves the tap changers of the converter transformers, applies the lower limits on the firing and extinction angles, and shuts the link down when the AC voltage drops too much.

### Logic Description

The control modes `rec_ctl` and `inv_ctl` are those of the `HVDC_LCC` model. $\alpha$ is the firing angle of the rectifier and $\gamma$ the extinction angle of the inverter.

**Tap changers**: a transformer ratio moves by one step when the controlled quantity has been outside its band for the delay of that converter, and again after each further delay. The ratio decreases when the quantity is below the band and increases when it is above.

| Tap changer | Control mode | Controlled quantity | Band |
|-------------|--------------|---------------------|------|
| Rectifier | `rec_ctl` = 1 or 2 | $\alpha$ | `alpha_min_des` to `alpha_max_des` |
| Rectifier | `rec_ctl` = −1 | $V_{dr}$ | `V_min_des` to `V_max_des` |
| Inverter | `inv_ctl` = 1 or −1 | $\gamma$ | `gamma_min_des` to `gamma_max_des` |
| Inverter | `inv_ctl` = 2 or −2 | $V_{di}$ | `V_min_des` to `V_max_des` |

**Minimum firing angle**: when $\alpha$ falls below `alphamin` with `rec_ctl` = 1 or 2, the rectifier holds $\alpha$ at `alphamin` (`rec_ctl` = −1) and the inverter takes over the current control (`inv_ctl` = −1). The current is then held at its value at that instant minus `deltaI`.

**Minimum extinction angle**: when $\gamma$ falls below `gammamin` with `inv_ctl` = 1, the inverter holds $\gamma$ at `gammamin` (`inv_ctl` = −2).

**Shutdown**: the link is shut down (`rec_ctl` = 3, `inv_ctl` = 3) after a sudden voltage dip at either end, when

$$
V_1 \le V_{1d} \cos\alpha \quad \text{or} \quad V_2 \le V_{2d} \cos\gamma
$$

where $V_1$, $V_2$ are the AC voltages and $V_{1d}$, $V_{2d}$ the same voltages delayed by a time constant of 0.02 s. The link returns to operation when both AC voltages exceed the values that $V_{1d}$ and $V_{2d}$ had at the shutdown. The rectifier then takes back its previous control mode, and the inverter controls the voltage (`inv_ctl` = 1).

### Parameters

| Field | Description |
|-------|-------------|
| `hvdc_name` | Target HVDC two-port device name |
| `nr_min` | Minimum rectifier transformer ratio |
| `nr_max` | Maximum rectifier transformer ratio |
| `nr_step` | Rectifier tap step size |
| `ni_min` | Minimum inverter transformer ratio |
| `ni_max` | Maximum inverter transformer ratio |
| `ni_step` | Inverter tap step size |
| `alpha_min_des` | Desired minimum firing angle (degrees) |
| `alpha_max_des` | Desired maximum firing angle (degrees) |
| `gamma_min_des` | Desired minimum extinction angle (degrees) |
| `gamma_max_des` | Desired maximum extinction angle (degrees) |
| `V_min_des` | Minimum desired DC voltage (kV) |
| `V_max_des` | Maximum desired DC voltage (kV) |
| `delay_rect` | Delay before each rectifier tap change (s) |
| `delay_inv` | Delay before each inverter tap change (s) |
| `alphamin` | Minimum firing angle limit (degrees) |
| `deltaI` | Reduction of the DC current when the inverter takes over the current control (kA) |
| `gammamin` | Minimum extinction angle (degrees) |

### Usage Example

<details>
<summary>Show the data record</summary>

```
DCTL  HVDC_LIM  HVDCLIM1
      # twop: HVDC_LCC two-port controlled
      HVDClink
      # nr_min: minimum rectifier transformer ratio
      0.85
      # nr_max: maximum rectifier transformer ratio
      1.15
      # nr_step: rectifier ratio step
      0.00625
      # ni_min: minimum inverter transformer ratio
      0.85
      # ni_max: maximum inverter transformer ratio
      1.15
      # ni_step: inverter ratio step
      0.00625
      # alpha_min_des: lower edge of the desired firing angle band (deg)
      15.0
      # alpha_max_des: upper edge of the desired firing angle band (deg)
      18.0
      # gamma_min_des: lower edge of the desired extinction angle band (deg)
      15.0
      # gamma_max_des: upper edge of the desired extinction angle band (deg)
      18.0
      # V_min_des: lower edge of the desired DC voltage band (kV)
      400.0
      # V_max_des: upper edge of the desired DC voltage band (kV)
      600.0
      # delay_rect: delay between rectifier tap changes (s)
      10.0
      # delay_inv: delay between inverter tap changes (s)
      10.0
      # alphamin: minimum firing angle (deg)
      5.0
      # deltaI: DC current reduction when alpha reaches alphamin and the inverter takes current control (kA)
      0.0
      # gammamin: minimum extinction angle (deg)
      15.0
;
```

</details>
