---
title: Protection and Control
description: Protection, ride-through and control discrete controllers in RAMSES
---

The `DCTL` record these models are entered with, and the rules on model names, are on the [Discrete Controller Models](/models/discrete-controllers/) page.

The protection and ride-through models share a definite-time sequence: the
monitored quantity crosses a threshold, a timer runs, and the trip is issued only
if the quantity is still beyond the threshold when the timer expires. A quantity
that recovers first resets the timer, so a transient dip passes without action.

<img src="/images/models/dctl-relay-timing-light.svg"
     alt="Definite-time relay timing diagram. The monitored voltage dips below the threshold and a timer starts, but the voltage recovers before the delay expires and the timer resets with no trip. A second, deeper dip keeps the voltage below the threshold for the full delay, and the output goes to trip when the timer completes."
     class="dark:sl-hidden" />
<img src="/images/models/dctl-relay-timing-dark.svg"
     alt="Definite-time relay timing diagram. The monitored voltage dips below the threshold and a timer starts, but the voltage recovers before the delay expires and the timer resets with no trip. A second, deeper dip keeps the voltage below the threshold for the full delay, and the output goes to trip when the timer completes."
     class="light:sl-hidden" />

## UVPROT: Under-Voltage Protection Relay

### Description

Trips a **generator or injector** when the voltage at a monitored bus falls below a threshold for a sustained time delay. This models definite-time under-voltage protection relays.

### Logic Description

The relay monitors voltage $V_{meas}$ at a specified bus:

$$
\text{if } V_{meas} < V_{\min}: \quad \text{start timer}
$$
$$
\text{if timer} \ge T_{delay}: \quad \text{trip generator}, \quad \text{state} \leftarrow -1 \text{ (latched)}
$$

Once tripped, the controller is permanently latched and takes no further action.

After a trip the electrical islands are determined again. Equipment on a bus that is no longer connected to a synchronous machine, a Thévenin equivalent (`THEVEQ`) or a DC bus is taken out of service, and the run stops with a message that names the controller when no such island is left.

### Parameters

| Field | Description |
|-------|-------------|
| `bus_name` | Monitored bus name |
| `gen_name` | Synchronous machine to trip |
| `Vmin` | Under-voltage pickup threshold (pu) |
| `T_delay` | Time delay before tripping (s) |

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

Sheds load in **multiple steps** in response to sustained voltage depression. The controller integrates the area between the measured voltage and a threshold (energy integral criterion) and triggers load shedding when the area exceeds a limit $C$. This prevents unnecessary shedding for short transient dips.

After each shedding step, the controller resets the integral and waits a minimum delay before the next step.

### Logic Description

Area integral (trapezoidal):

$$
A(t) = \int_{t_{start}}^{t} \max(V_{th} - V_{meas}, 0) \, dt'
$$

Shedding condition:

$$
\text{if } A \ge C \text{ and } (t - t_{last}) \ge T_{\min}: \quad \text{shed load step}
$$

Amount shed per step (bounded):

$$
\Delta P_{shed} = \text{clip}\left(K \cdot A, \; P_{\min,step}, \; P_{\max,step}\right)
$$

Controller terminates when total shedding reaches the fraction `frac_load` of initial load or when `max_steps` is exhausted.

### Parameters

| Field | Description |
|-------|-------------|
| `bus_name` | Monitored bus |
| `load_name` | Controlled load (injector) |
| `V_th` | Voltage threshold (pu) |
| `C` | Maximum area $\int(V_{th}-V) \, dt$ before shedding (pu·s) |
| `T_min` | Minimum delay between steps (s) |
| `T_max` | Maximum delay between steps (s) |
| `frac_load` | Maximum fraction of load that may be shed |
| `K` | Gain: area → shed amount |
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

Timer 2 is checked only while timer 1 is not running. Once timer 1 has started, only $V_{al1}$ and $V_{al2}$ can trip the unit until the voltage rises above $V_{al4}$ and both timers are cleared. The thresholds must satisfy $V_{al3} < V_{al4}$. The trip is latched.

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

8 fields required. Field 1 is the injector name, fields 2–8 map to `Val1, t1, Val2, t2, Val3, t3, Val4`.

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

A **generic injector protection** relay that monitors any observable variable of an injector (e.g., current magnitude, active power, reactive power) and trips the injector if the variable goes outside prescribed bounds for a sustained time.

The controller identifies the variable to monitor by name from the injector's observable list, making it flexible and applicable to any injector model.

### Logic Description

$$
\text{if } x_{obs} < L_{lower} \text{ or } x_{obs} > L_{upper}: \quad \text{start timer}
$$
$$
\text{if timer} \ge T_{trip}: \quad \text{trip injector}, \quad \text{state} \leftarrow -1
$$

The controller latches once tripped and cannot reset. Its state is:
- `1` = active (monitoring)
- `0` = idle (within bounds)
- `−1` = already tripped

After a trip the electrical islands are determined again. Equipment on a bus that is no longer connected to a synchronous machine, a Thévenin equivalent (`THEVEQ`) or a DC bus is taken out of service, and the run stops with a message that names the controller when no such island is left.

### Parameters

| Field | Description |
|-------|-------------|
| `inj_name` | Monitored/controlled injector name |
| `var_name` | Observable variable name (from injector's observable list) |
| `lower_bound` | Lower bound for the variable |
| `upper_bound` | Upper bound for the variable |
| `T_trip` | Time out-of-bounds before tripping (s) |

5 fields required.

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

Trips a **synchronous generator** when its rotor speed exceeds a maximum threshold for a sustained time, detecting loss of synchronism (pole slipping). The controller monitors the machine's per-unit rotor speed $\omega$ and triggers disconnection when $\omega > \omega_{max}$ for longer than the specified time delay.

### Logic Description

$$
\text{if } \omega > \omega_{max}: \quad \text{start timer}
$$
$$
\text{if timer} \ge T_{delay}: \quad \text{trip generator}, \quad \text{state} \leftarrow -1
$$

The timer resets if the speed returns within bounds. The controller latches permanently after tripping.

After a trip the electrical islands are determined again. Equipment on a bus that is no longer connected to a synchronous machine, a Thévenin equivalent (`THEVEQ`) or a DC bus is taken out of service, and the run stops with a message that names the controller when no such island is left.

### Parameters

| Field | Description |
|-------|-------------|
| `gen_name` | Controlled synchronous generator name |
| `omega_max` | Maximum rotor speed threshold (pu) |
| `T_delay` | Time delay before tripping (s) |

3 fields required.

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

Monitors the **apparent power flow on a set of lines** and trips them if they exceed their thermal rating (with a configurable oversize factor). It is designed to protect multiple lines simultaneously and disconnects any line whose flow exceeds `oversize_factor × S_max`.

The controller compares each line's apparent power flow with the branch rating `SNOM` given in the network data.

### Logic Description

For each monitored branch $k$:

$$
\text{if } |S_k| > \text{oversize\_factor} \times S_{max,k}: \quad \text{disconnect branch } k
$$

The action is immediate (no time delay); the oversize factor allows temporary overloads.

After a trip the electrical islands are determined again. Equipment on a bus that is no longer connected to a synchronous machine, a Thévenin equivalent (`THEVEQ`) or a DC bus is taken out of service, and the run stops with a message that names the controller when no such island is left.

### Parameters

| Field | Description |
|-------|-------------|
| `oversize_factor` | Allowed overload factor (e.g., 1.05 = 5% overload permitted) |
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

Controls the phase angle of a phase-shifting transformer (PST) to hold the **active power flow** on a monitored branch, which may be the PST itself or another branch. It is structurally identical to `LTC` but acts on the PST angle rather than on voltage: the deadband is in MW (or pu power), and the controller moves the tap to keep active power within a band around the setpoint.

### Logic Description

Let $P_{meas}$ be the active power flow on the monitored branch and $P_{set}$ the setpoint (initialised at $t=0$):

$$
\text{if } |P_{meas} - P_{set}| > \delta P: \quad \text{start timer}
$$
$$
\text{if timer} \ge \tau_{delay}: \quad \text{advance/retard PST angle by } \Delta\phi
$$

The direction parameter defines whether increasing the tap increases or decreases power flow.

### Parameters

| Field | Description |
|-------|-------------|
| `pst_branch` | PST branch name (must be type `trfo`) |
| `mon_branch` | Branch whose active power flow is held at the setpoint |
| `direction` | Sign convention for power vs. Angle |
| `ratio_min` | Minimum PST ratio (pu) |
| `ratio_max` | Maximum PST ratio (pu) |
| `nb_positions` | Number of positions |
| `half_deadband` | Power half-deadband (pu) |
| `delay_first` | First change delay (s) |
| `delay_next` | Subsequent change delay (s) |

9 fields required.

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

Switches shunt compensation at one bus in steps to keep its voltage within limits, in the manner of the automatic shunt reactor switching scheme used by Hydro-Québec. Low voltage increases the shunt susceptance (reactors out), high voltage decreases it (reactors in). The bus needs at least one in-service `SHUNT`, and the steps are applied to its susceptance.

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
| `SH2`, `TC4`, `PXL4` | Second voltage-drop test, as above |
| `SH3`, `TC5`, `PXL5` | Third voltage-drop test, as above |
| `SU1`, `TC6`, `PXL6` | First overvoltage test: threshold (pu), delay (s), step (Mvar, $\le 0$) |
| `SU2`, `TC7`, `PXL7` | Second overvoltage test: threshold (pu), delay (s), step (Mvar, $\le 0$) |
| `LMLN` | Maximum total increase of the susceptance (Mvar, $\ge 0$) |
| `LMLP` | Maximum total decrease of the susceptance (Mvar, $\le 0$) |

24 fields required. Steps and limits are reactive powers at nominal voltage, as `QNOM` of a [`SHUNT`](/user-guide/network/). A test is effectively disabled by a very long delay.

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

Forces the RAMSES simulation to track **wall-clock time** at a configurable ratio, enabling hardware-in-the-loop (HIL) or real-time simulation testing. A ratio of 1.0 means the simulation runs in exact real time; a ratio of 2.0 allows the simulation to run up to twice as fast as real time (useful for digital twin applications).

At each time step, simulated time $t$ is due at wall-clock time $(t - \text{lead\_time})/\text{ratio}$ after the start of the run. When the simulation is ahead of that, RAMSES sleeps until it is due, so the wait takes no CPU. When the simulation falls behind, it carries on at full speed; nothing stops the run. The optional `lead_time` lets simulated time run that far ahead of scaled wall-clock time.

### Parameters

| Field | Description |
|-------|-------------|
| `ratio` | Ratio to real time (1.0 = real time, >1 = faster) |
| `lead_time` | How far simulated time may run ahead of scaled wall-clock time (s), optional, default 0 |

1 or 2 fields. Only one `DCTL RT` controller may be active per simulation.

Observable: `elapsed` (wall-clock elapsed time in seconds).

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

A discrete controller that **supervises and adjusts an LCC-HVDC link** (`HVDC_LCC`) by:
- Moving rectifier and inverter transformer tap changers to maintain firing and extinction angles within desired ranges
- Triggering reduced-current or blocked operation when AC voltages are too low for normal commutation
- Setting the `alphamin`, `gammamin`, and `Idred` parameters of the HVDC model

It interacts directly with the HVDC two-port model's internal parameters.

### Logic Description

**Rectifier tap changer**: if $\alpha$ is outside $[\alpha_{min,des}, \alpha_{max,des}]$ for longer than `delay_rect`, move rectifier transformer tap.

**Inverter tap changer**: if $\gamma$ is outside $[\gamma_{min,des}, \gamma_{max,des}]$ for longer than `delay_inv`, move inverter transformer tap.

**Reduced-current control**: when $V_{dc}$ falls below $V_{min,des}$ or $V_{max,des}$ the controller switches the inverter to reduced-current mode (`inv_ctl = -1`) and sets $I_{red}$.

**Blocked operation**: if conditions are unrecoverable (very low AC voltage), the HVDC is blocked (`rec_ctl = 3`, `inv_ctl = 3`).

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
| `delay_rect` | Delay between rectifier tap changes (s) |
| `delay_inv` | Delay between inverter tap changes (s) |
| `alphamin` | Minimum firing angle limit (degrees) |
| `Idred` | Reduced DC current (kA) |
| `gammamin` | Minimum extinction angle (degrees) |

18 fields required.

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
