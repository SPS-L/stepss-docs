---
title: Converter Models
description: Inverter-based generator, photovoltaic, grid-forming and grid-following converter injector models in RAMSES
---

Injector models for converter-interfaced units other than the WECC ones: a generic inverter-based generator, a photovoltaic unit, and grid-forming and grid-following converters. The WECC wind turbine and storage models are on [WECC Wind and Storage](/models/injectors/wecc/).

The `INJEC` record these models are entered with, and the rules on model names, are on the [Injector Models](/models/injectors/) page.

## IBG: Inverter-Based Generator (Generic IBR)

### Description

A generic inverter-based resource (IBR), suitable for aggregated distributed generation or any grid-following unit. The model includes a phase-locked loop (PLL), active ($I_p$) and reactive ($I_q$) current control with a current limit, reactive current support at low and high voltage, active power reduction at high frequency, low- and high-voltage ride-through (LVRT, HVRT), frequency protection, and reconnection after an undervoltage trip.

<img src="/images/models/inj-ibg-light.svg"
     alt="Generic inverter-based generator block diagram. The frequency deviation passes a deadband fdbd and sets the active power order Pext times one plus b times the saturated deviation, giving the active current Ip. The terminal voltage drives the LVRT and HVRT logic and a reactive boost kRCI times Vref minus Vt, giving the reactive current Iq. Both enter a current limiter of magnitude Imax that gives priority to reactive current during a voltage dip, and a Park transform resolves them into ix and iy using the PLL angle. The q-axis voltage drives a second-order PI phase-locked loop that freezes below Vmin,pll and supplies that angle."
     class="dark:sl-hidden" />
<img src="/images/models/inj-ibg-dark.svg"
     alt="Generic inverter-based generator block diagram. The frequency deviation passes a deadband fdbd and sets the active power order Pext times one plus b times the saturated deviation, giving the active current Ip. The terminal voltage drives the LVRT and HVRT logic and a reactive boost kRCI times Vref minus Vt, giving the reactive current Iq. Both enter a current limiter of magnitude Imax that gives priority to reactive current during a voltage dip, and a Park transform resolves them into ix and iy using the PLL angle. The q-axis voltage drives a second-order PI phase-locked loop that freezes below Vmin,pll and supplies that angle."
     class="light:sl-hidden" />

### Scientific Description

All currents, `Imax` and `IN` included, are in per unit on the **system base**. The record has no rating of its own.

**Measurements.** $V_t$ is the voltage on the converter side of the impedance $R_e + jX_e$ (`Re`, `Xe`), and $V_m$ is $V_t$ filtered with the time constant $T_m$. The controls use $V_m$.

**PLL.** The PLL angle follows the angle of the filtered voltage, with gains set by the response time $\tau$ (`tau`, converted to seconds):

$$\omega_{\mathrm{PLL}} = \frac{10}{\tau}\,v_q + \frac{25}{\tau^2}\int v_q\,dt, \qquad \frac{d\theta_{\mathrm{PLL}}}{dt} = \omega_{\mathrm{PLL}} - 2\pi\,50\,\omega_{\mathrm{ref}}$$

where $v_q$ is the $q$-axis voltage in the PLL frame and $\omega_{\mathrm{ref}}$ the speed of the reference axes. The angle is frozen while $V_m <$ `Vminpll`.

**Active power.** The unit keeps its initial power $P_0$, less a reduction when the measured frequency $f$ is above `fstart`:

$$P = P_0 - \Delta P, \qquad \Delta P = \max\left(0,\ b\,P_0\,\frac{f - f_{\mathrm{start}}}{50}\right)$$

While $f \ge$ `fr`, $\Delta P$ is held at the highest value it has reached. The active current command is $P/V_m$. The active current rises at `Iprate`$\,\cdot\,$`IN` per second at most; its decrease is not rate limited.

:::caution
The frequency thresholds `fmin`, `fmax`, `fstart` and `fr` are in Hz on a 50 Hz base, whatever the nominal frequency of the system. For a 60 Hz system, multiply each threshold by 50/60.

Use this model with `$OMEGA_REF COI` (the default). With `$OMEGA_REF SYN` it sees twice the frequency deviation of the system.
:::

**Reactive current.** The unit exchanges no reactive power at $V_t$ while $V_m$ is between `dbmin` and `dbmax`, so start it at zero reactive power, as in the example below. Outside this deadband:

- For $V_m <$ `dbmin`, with `CM1` or `CM2` equal to 1, it injects $I_q = I_N\left[m + k_{\mathrm{RCI}}\,(\texttt{dbmin} - V_m)\right]$.
- For $V_m >$ `dbmax`, it absorbs $I_q = I_N\left[n + k_{\mathrm{RCA}}\,(V_m - \texttt{dbmax})\right]$. The $k_{\mathrm{RCA}}$ term needs `HVRT` = 1.

Set only one of `CM1` and `CM2` to 1: with both, the injection is doubled.

**Current limits.** The priority depends on the voltage:

| Voltage | Active current limit | Reactive current limits |
|---|---|---|
| $V_m \ge$ `dbmin` (active priority) | $I_N$ | $\pm\sqrt{I_{\max}^2 - I_p^2}$ |
| $V_m <$ `dbmin` (reactive priority) | $\sqrt{I_{\max}^2 - I_q^2}$ | Injection: $I_N$, or $0.707\,I_{\max}$ with `CM2` = 1. Absorption: $I_N$ |

Both currents then pass a lag of time constant $T_g$.

**Undervoltage trip and reconnection.** A timer runs while $V_m <$ `a`. The unit trips when the voltage has been low for longer than the delay of the LVRT curve:

| Voltage | Delay |
|---|---|
| $V_m <$ `Vmin` | None |
| `Vmin` $\le V_m <$ `Vint` | `tLVRT1` |
| `Vint` $\le V_m <$ `a` | Linear, from `tLVRTint` at `Vint` to `tLVRT2` at `a` |

With `LVRT` = 0, `Vtrip` replaces both `Vmin` and `Vint`. The unit reconnects `Tr` seconds after the trip, and its output ramps up at 0.1 pu/s. With `Tr` above 5 s it never reconnects. After one reconnection the undervoltage protection does not act again.

**Permanent trips.** The unit trips without reconnection when the voltage exceeds `Vmax`, or when the filtered frequency leaves the range from `fmin` to `fmax`.

**Injected currents.**

$$i_x = I_p \cos\theta_{\mathrm{PLL}} + I_q \sin\theta_{\mathrm{PLL}}$$
$$i_y = I_p \sin\theta_{\mathrm{PLL}} - I_q \cos\theta_{\mathrm{PLL}}$$

A positive $I_q$ injects reactive power.

:::caution
The angle of the bus voltage in the power flow must lie between -90° and +90°. Outside this range the model does not start from the power-flow operating point, and the results are wrong. Choose the angle reference of the power flow accordingly.
:::

### Parameters

| # | Name | Description | Unit |
|---|------|-------------|------|
| 1 | `Imax` | Maximum current magnitude | pu |
| 2 | `IN` | Nominal current | pu |
| 3 | `Iprate` | Maximum rate of rise of the active current, in multiples of `IN` | pu/s |
| 4 | `Tg` | Time constant of the current lags | s |
| 5 | `Tm` | Voltage measurement time constant | s |
| 6 | `tLVRT1` | LVRT trip delay for `Vmin` $\le V_m <$ `Vint` | s |
| 7 | `tLVRT2` | LVRT trip delay at $V_m$ = `a` | s |
| 8 | `tLVRTint` | LVRT trip delay at $V_m$ = `Vint` | s |
| 9 | `Vmax` | Overvoltage trip threshold | pu |
| 10 | `tau` | PLL response time | ms |
| 11 | `Vminpll` | Voltage below which the PLL angle is frozen | pu |
| 12 | `a` | Voltage below which the LVRT timer runs; upper end of the LVRT curve | pu |
| 13 | `Vmin` | Voltage below which the unit trips at once (`LVRT` = 1) | pu |
| 14 | `Vint` | Intermediate voltage of the LVRT curve (`LVRT` = 1) | pu |
| 15 | `fmin` | Underfrequency trip threshold, 50 Hz base | Hz |
| 16 | `fmax` | Overfrequency trip threshold, 50 Hz base | Hz |
| 17 | `fstart` | Frequency above which active power is reduced, 50 Hz base | Hz |
| 18 | `b` | Power reduction gain: fraction of $P_0$ per pu frequency above `fstart` | pu/pu |
| 19 | `fr` | Frequency below which the power reduction is released, 50 Hz base | Hz |
| 20 | `Tr` | Reconnection delay after an undervoltage trip (at most 5) | s |
| 21 | `Re` | Resistance between the bus and the controlled voltage | pu |
| 22 | `Xe` | Reactance between the bus and the controlled voltage | pu |
| 23 | `CM1` | 1: reactive injection below `dbmin`, limited to `IN`; 0: off | |
| 24 | `kRCI` | Reactive current injection gain below `dbmin` | pu/pu |
| 25 | `kRCA` | Reactive current absorption gain above `dbmax` | pu/pu |
| 26 | `m` | Step of reactive current injected below `dbmin`, in multiples of `IN` | |
| 27 | `n` | Step of reactive current absorbed above `dbmax`, in multiples of `IN` | |
| 28 | `dbmin` | Lower edge of the voltage deadband | pu |
| 29 | `dbmax` | Upper edge of the voltage deadband | pu |
| 30 | `HVRT` | 1: `kRCA` term active above `dbmax`; 0: off | |
| 31 | `LVRT` | 1: LVRT curve uses `Vmin` and `Vint`; 0: `Vtrip` replaces both | |
| 32 | `CM2` | 1: reactive injection below `dbmin`, limited to 0.707 `Imax`; 0: off | |
| 33 | `Vtrip` | Undervoltage trip threshold, used when `LVRT` = 0 | pu |

### State Variables

| Variable | Description | Unit |
|----------|-------------|------|
| `vxl`, `vyl` | Terminal voltage components on the converter side of `Re`, `Xe` | pu |
| `Vt` | Magnitude of that voltage | pu |
| `PLLPhaseAngle` | PLL phase angle | rad |
| `Vm` | Filtered voltage magnitude | pu |
| `Ip`, `Iq` | Active and reactive currents | pu |
| `Ipcmd`, `Iqcmd` | Current commands | pu |
| `Iqmax`, `Iqmin` | Reactive current limits | pu |
| `Ipmax`, `Ipmin` | Active current limits | pu |
| `Pgen`, `Qgen` | Generated active and reactive power | pu |

**Observables:** `Ip`, `Iq`, `Pgen`, `Qgen`, `Vm`, `PLLPhaseAngle`, `fmfilt` (filtered frequency, Hz), `Fr`, `Fvh`, `Ffl`, `Ffh`, `Frtemp`, `Ipcmd`, `Vt`, `wpll`, `vq`. `Fr`, `Fvh`, `Ffl` and `Ffh` show which protection has tripped the unit (undervoltage, overvoltage, underfrequency and overfrequency): each is 1 in service and 0 while tripped.

### Usage Example

<details>
<summary>Show the data record</summary>

```
INJEC  IBG  IBG1  BUS_GEN
      # FP FQ P Q: share of the power-flow injection (FP, FQ) or initial power (P in MW, Q in Mvar)
      1.  0.  0.  0.
      # Imax: Maximum current magnitude (pu)
      1.1
      # IN: Nominal current (pu)
      1.0
      # Iprate: Maximum rate of rise of the active current, in multiples of IN (pu/s)
      0.5
      # Tg: Generator time constant (s)
      0.02
      # Tm: Measurement filter time constant (s)
      0.01
      # tLVRT1: LVRT trip delay for Vmin <= Vm < Vint (s)
      0.15
      # tLVRT2: LVRT trip delay at Vm = a, upper end of the linear ramp (s)
      1.5
      # tLVRTint: LVRT trip delay at Vm = Vint, lower end of the linear ramp (s)
      0.3
      # Vmax: Maximum voltage for operation (pu)
      1.2
      # tau: PLL response time (ms)
      20.0
      # Vminpll: Voltage below which PLL is frozen (pu)
      0.1
      # a: Voltage below which the LVRT timer runs; upper end of the LVRT curve (pu)
      0.9
      # Vmin: Minimum LVRT voltage (pu)
      0.1
      # Vint: Intermediate LVRT voltage (pu)
      0.3
      # fmin: Underfrequency trip threshold on the filtered frequency, 50 Hz system (Hz)
      47.5
      # fmax: Overfrequency trip threshold on the filtered frequency, 50 Hz system (Hz)
      51.5
      # fstart: Frequency above which active power is reduced (Hz)
      50.2
      # b: Overfrequency power reduction gain: fraction of initial P per pu frequency above fstart (pu/pu)
      20.0
      # fr: While the frequency stays at or above fr the power reduction is held at its maximum (Hz)
      50.05
      # Tr: Reconnection delay after an undervoltage trip; above 5 s the unit never reconnects (s)
      1.0
      # Re: Resistance between the terminal bus and the controlled converter-side voltage (pu)
      0.0
      # Xe: Reactance between the terminal bus and the controlled converter-side voltage (pu)
      0.05
      # CM1: 1 enables the m and kRCI injection below dbmin with reactive current limit IN; 0 disables
      1
      # kRCI: Reactive current injection gain below dbmin, in IN per pu voltage (pu/pu)
      2.0
      # kRCA: Reactive current absorption gain above dbmax, in IN per pu voltage (pu/pu)
      1.5
      # m: Step of reactive current injected below dbmin, in multiples of IN; needs CM1 or CM2 = 1 (pu)
      0.0
      # n: Step of reactive current absorbed above dbmax, in multiples of IN (pu)
      0.0
      # dbmin: Lower edge of the voltage dead-band; reactive injection and Q priority below it (pu)
      0.9
      # dbmax: Upper edge of the voltage dead-band; reactive absorption above it (pu)
      1.1
      # HVRT: 1 enables the kRCA absorption term above dbmax; 0 disables it
      1
      # LVRT: 1 uses Vmin and Vint as the LVRT curve breakpoints; 0 replaces both with Vtrip
      1
      # CM2: 1 enables the m and kRCI injection below dbmin with reactive current limit 0.707 Imax; 0 disables
      0
      # Vtrip: Undervoltage trip threshold, used only when LVRT = 0 (pu)
      0.85
;
```

</details>

---

## PV: Photovoltaic Generator

### Description

A photovoltaic generator with its converter. The active power stays at its power-flow value, less a reduction at high frequency; irradiance is not an input. The structure is close to that of [`IBG`](#ibg-inverter-based-generator-generic-ibr): PLL, current limits, reactive current support at low and high voltage, low- and high-voltage ride-through, frequency protection and reconnection.

### Scientific Description

All currents, `Imax` and `IN` included, are in per unit on the **system base**. The voltages $V_t$ (behind `Re` and `Xe`) and $V_m$ (filtered with $T_m$), the injected currents $i_x$, $i_y$ and the sign of $I_q$ are those of [`IBG`](#ibg-inverter-based-generator-generic-ibr).

**PLL.** The PLL has a proportional gain only: the angle moves at $k_{\mathrm{pll}}\,v_q$ rad/s, and is frozen while $V_m <$ `Vminpll`.

**Active power.** The power is $P_0 - \Delta P$, with the same $\Delta P$ as `IBG`: it starts at `fstart` and is held at its highest value while the frequency is at or above `fr`. The thresholds are in Hz on a 50 Hz base: for a 60 Hz system, multiply each by 50/60.

:::caution
With `$OMEGA_REF COI`, this model does not see a frequency deviation common to the whole system, so the active power reduction and the frequency protection do not respond to it. Use `$OMEGA_REF SYN` to study them.
:::

**Reactive current.** The unit keeps the reactive current of the power flow while $V_m$ is between `dbmin` and `dbmax`. It is dropped when $V_m$ exceeds 1.1 pu and, with `BM` = 1, when $V_m$ is below 0.9 pu. Outside the deadband a further reactive current is added:

- For $V_m <$ `dbmin`, with one of `CM1`, `CM2` and `CM3` equal to 1, an injection of $m\,I_N + k_{\mathrm{RCI}}\,(\texttt{dbmin} - V_m)$.
- For $V_m >$ `dbmax`, an absorption of $n\,I_N + k_{\mathrm{RCA}}\,(V_m - \texttt{dbmax})$. The $k_{\mathrm{RCA}}$ term needs `HVRT` = 1.

Set only one of `CM1`, `CM2` and `CM3` to 1: the injection is multiplied by their sum. `CM3` also adds a PI controller on the voltage during a dip.

**Current limits.** The priority changes at 0.9 pu, whatever the value of `dbmin`:

| Voltage | Active current limit | Reactive injection limit | Reactive absorption limit |
|---|---|---|---|
| $V_m \ge 0.9$ pu (active priority) | $I_N$ | $\sqrt{I_N^2 - I_p^2}$ | $\sqrt{I_{\max}^2 - I_p^2}$ |
| $V_m < 0.9$ pu (reactive priority) | $\sqrt{I_{\max}^2 - I_q^2}$ | $I_{\max}$ (`CM1`), $0.707\,I_{\max}$ (`CM2`), $\sqrt{I_{\max}^2 - I_p^2}$ (`CM3`) | $I_N$ |

With `BM` = 1 the active current is zero while $V_m < 0.9$ pu. Both currents then pass a lag of time constant $T_g$, and the rise of the active current is limited to `ratemax`.

**Trips and reconnection.** The undervoltage trip follows the LVRT curve of [`IBG`](#ibg-inverter-based-generator-generic-ibr); with `LVRT` = 0, both `Vmin` and `Vint` are replaced by 0.8 pu. The output is restored `Tr` seconds after the trip, with the active current rising at `ratemax`. With `Tr` above 5 s it is never restored. Trips on overvoltage (`Vmax`, on the unfiltered $V_t$) and on frequency (`fmin`, `fmax`) are permanent.

:::caution
The angle of the bus voltage in the power flow must lie between -90° and +90°. Outside this range the model does not start from the power-flow operating point, and the results are wrong. Choose the angle reference of the power flow accordingly.
:::

### Parameters

| # | Name | Description | Unit |
|---|------|-------------|------|
| 1 | `Imax` | Maximum converter current | pu |
| 2 | `IN` | Nominal current | pu |
| 3 | `ratemax` | Maximum rate of rise of the active current | pu/s |
| 4 | `Tg` | Time constant of the current lags | s |
| 5 | `Tm` | Voltage measurement time constant | s |
| 6 | `tLVRT1` | LVRT trip delay for `Vmin` $\le V_m <$ `Vint` | s |
| 7 | `tLVRT2` | LVRT trip delay at $V_m$ = `a` | s |
| 8 | `tLVRTint` | LVRT trip delay at $V_m$ = `Vint` | s |
| 9 | `Vmax` | Overvoltage trip threshold | pu |
| 10 | `kpll` | PLL proportional gain | rad/s/pu |
| 11 | `Vminpll` | Voltage below which the PLL angle is frozen | pu |
| 12 | `a` | Voltage below which the LVRT timer runs; upper end of the LVRT curve | pu |
| 13 | `Vmin` | Voltage below which the unit trips at once (`LVRT` = 1) | pu |
| 14 | `Vint` | Intermediate voltage of the LVRT curve (`LVRT` = 1) | pu |
| 15 | `fmin` | Underfrequency trip threshold, 50 Hz base | Hz |
| 16 | `fmax` | Overfrequency trip threshold, 50 Hz base | Hz |
| 17 | `fstart` | Frequency above which active power is reduced, 50 Hz base | Hz |
| 18 | `b` | Power reduction gain: fraction of $P_0$ per pu frequency above `fstart` | pu/pu |
| 19 | `fr` | Frequency below which the power reduction is released, 50 Hz base | Hz |
| 20 | `Tr` | Time at zero output after an LVRT trip (at most 5) | s |
| 21 | `Re` | Resistance between the bus and the controlled voltage | pu |
| 22 | `Xe` | Reactance between the bus and the controlled voltage | pu |
| 23 | `CM1` | 1: reactive injection below `dbmin`, dip limit `Imax`; 0: off | |
| 24 | `kRCI` | Reactive current injection gain below `dbmin` | pu/pu |
| 25 | `kRCA` | Reactive current absorption gain above `dbmax` | pu/pu |
| 26 | `m` | Step of reactive current injected below `dbmin`, in multiples of `IN` | |
| 27 | `n` | Step of reactive current absorbed above `dbmax`, in multiples of `IN` | |
| 28 | `dbmin` | Lower edge of the voltage deadband | pu |
| 29 | `dbmax` | Upper edge of the voltage deadband | pu |
| 30 | `HVRT` | 1: `kRCA` term active above `dbmax`; 0: off | |
| 31 | `LVRT` | 1: LVRT curve uses `Vmin` and `Vint`; 0: 0.8 pu replaces both | |
| 32 | `CM2` | 1: reactive injection below `dbmin`, dip limit 0.707 `Imax`; 0: off | |
| 33 | `CM3` | 1: reactive injection below `dbmin` with a PI voltage term; 0: off | |
| 34 | `BM` | Blocking mode. 1: no active current and no initial reactive current below 0.9 pu; 0: both kept | |

**Observables:** `Ip`, `Iq`, `PLLPhaseAngle`, `Pgen`, `Qgen`, `Qreal`, `Vm`, `Vt`, `Ipmax`, `Iqmax`, `Iqadd`, `Iqext`, `Iqcmd`, `Ptot`, `deltaPlim`, `deltaPfin`, `deltaP`, `fmfilt`, `fm`.

### Usage Example

<details>
<summary>Show the data record</summary>

```
INJEC  PV  PV1  BUS_PV
      # FP FQ P Q: share of the power-flow injection (FP, FQ) or initial power (P in MW, Q in Mvar)
      1.  1.  0.  0.
      # Imax: Maximum converter current; total current limit while Vm < 0.9 pu, and lower reactive current limit in normal operation (pu)
      1.1
      # IN: Nominal current; active and reactive current limit when Vm >= 0.9 pu, reactive absorption limit during a dip, and base of m and n (pu)
      1.0
      # ratemax: Maximum rate of rise of the active current Ip (decrease is not rate limited) (pu/s)
      0.5
      # Tg: Time constant of the active and reactive current lags (Ip and Iq) (s)
      0.02
      # Tm: Voltage measurement time constant (Vm and the voltage components used by the PLL) (s)
      0.01
      # tLVRT1: LVRT trip delay for Vmin <= Vm < Vint (s)
      0.15
      # tLVRT2: LVRT trip delay at Vm = a (upper end of the linear ramp) (s)
      1.5
      # tLVRTint: LVRT trip delay at Vm = Vint (lower end of the linear ramp up to tLVRT2 at Vm = a) (s)
      0.3
      # Vmax: Overvoltage threshold on the unfiltered voltage behind Re + jXe; reaching it trips the unit permanently (pu)
      1.2
      # kpll: PLL proportional gain from q-axis voltage to angle rate (integral gain fixed at zero) (rad/s/pu)
      20.0
      # Vminpll: Voltage below which the PLL angle is frozen (pu)
      0.1
      # a: Voltage below which the LVRT timer runs; upper end of the LVRT curve (pu)
      0.9
      # Vmin: LVRT curve: below this voltage the unit trips at once (used when LVRT = 1) (pu)
      0.1
      # Vint: LVRT curve intermediate voltage between the tLVRT1 plateau and the ramp (used when LVRT = 1) (pu)
      0.3
      # fmin: Underfrequency threshold on the filtered frequency; below it the unit trips permanently (Hz)
      47.5
      # fmax: Overfrequency threshold on the filtered frequency; above it the unit trips permanently (Hz)
      51.5
      # fstart: Frequency above which active power is reduced (Hz)
      50.2
      # b: Overfrequency active power reduction gain: fraction of initial P per pu frequency above fstart (50 Hz base) (pu/pu)
      20.0
      # fr: While filtered frequency >= fr the power reduction is held at its maximum; below fr it follows frequency again (Hz)
      50.05
      # Tr: Time the current output stays at zero after an LVRT trip before it is restored; above 5 s it is never restored (s)
      1.0
      # Re: Resistance between the terminal bus and the controlled (converter side) voltage (pu)
      0.0
      # Xe: Reactance between the terminal bus and the controlled (converter side) voltage (pu)
      0.05
      # CM1: Reactive current injection mode 1: 1 enables the m and kRCI injection below dbmin, dip Iq limit Imax; 0 disables
      1
      # kRCI: Reactive current injection gain per pu voltage below dbmin (active if CM1, CM2 or CM3 is 1) (pu/pu)
      2.0
      # kRCA: Reactive current absorption gain per pu voltage above dbmax (active only if HVRT = 1) (pu/pu)
      1.5
      # m: Step reactive current injected below dbmin, as a multiple of IN (active if CM1, CM2 or CM3 is 1) (pu)
      0.0
      # n: Step reactive current absorbed above dbmax, as a multiple of IN (always active, independent of HVRT) (pu)
      0.0
      # dbmin: Lower edge of the voltage deadband on Vm; reactive injection below it (pu)
      0.9
      # dbmax: Upper edge of the voltage deadband on Vm; reactive absorption above it (pu)
      1.1
      # HVRT: 1 enables the kRCA absorption term above dbmax; 0 disables it (does not affect the Vmax trip)
      1
      # LVRT: 1 uses Vmin and Vint as LVRT curve breakpoints; 0 replaces both with 0.8 pu
      1
      # CM2: Reactive current injection mode 2: 1 enables m and kRCI injection and caps dip Iq at 0.707 Imax; 0 disables
      0
      # CM3: Reactive current injection mode 3: 1 enables m and kRCI injection, dip Iq limit sqrt(Imax^2 - Ipcmd^2) and a PI voltage term; 0 disables
      0
      # BM: Blocking mode: 1 zeroes the active current and drops the initial reactive current while Vm < 0.9 pu; 0 keeps both
      0
;
```

</details>

---

## GFOR: Grid-Forming Converter (VSM)

### Description

A grid-forming voltage source converter (VSC) controlled as a virtual synchronous machine (VSM). It represents a modular multilevel converter (MMC) connected to the grid through its transformer, without an LC filter. The DC voltage is assumed constant and the DC side is not modelled.

The modulated voltage magnitude is held at its setpoint $V_m^0$ in normal operation, while the phase angle $\delta_m$ is driven by a synthetic swing equation with inertia emulation ($H$) and oscillation damping ($D$) against a PLL estimate of the grid frequency. Participation in primary frequency control is optional, through the droop $R_{\mathrm{droop}}$. Overcurrents are limited by proportionally scaling the $d$-$q$ current vector back to the $I_{\mathrm{max}}$ circle with a small time constant.

### Scientific Description

**Reference frame.** The $d$ axis is attached to the internal phase angle $\delta_m$ of the modulated voltage. The voltages at the point of common coupling (PCC), which is the bus of the record, are transformed as:

$$v_d = v_x\cos\delta_m + v_y\sin\delta_m, \qquad v_q = -v_x\sin\delta_m + v_y\cos\delta_m$$

with the analogous transformation for the converter-side currents $i_{xt} = k\, i_x$, $i_{yt} = k\, i_y$, where $k = r\, S_{\mathrm{base}}/S_{\mathrm{nom}}$ converts to per-unit on the converter base.

**Transformer.** The voltage-current relationship across the connection transformer (resistance $R$, inductance $L$, ideal ratio $r$) in the $d$-$q$ frame is:

$$v_{md} = \frac{v_d}{r} + R\, i_d - \omega_m L\, i_q, \qquad v_{mq} = \frac{v_q}{r} + R\, i_q + \omega_m L\, i_d$$

**PLL.** The PLL only estimates the grid angular frequency $\tilde{\omega}_g$ for the damping term. Its diagram is that of [`GFOL`](#gfol-grid-following-converter), with PI gains derived from the time constant $T_{\mathrm{pll}}$:

$$K_{p\omega} = \frac{10}{\omega_N T_{\mathrm{pll}}}, \qquad K_{i\omega} = \frac{25}{\omega_N T_{\mathrm{pll}}^2}, \qquad \omega_N = 2\pi f_N$$

The PLL is frozen when the PCC voltage falls below 0.4 pu and reactivated when it recovers above 0.5 pu. These thresholds are fixed.

**Active power and phase angle control (VSM).**

<img src="/images/models/inj-gfor-vsm-light.svg"
     alt="Grid-forming virtual synchronous machine block diagram. The active power setpoint, the droop contribution, the damping term and the virtual power are summed and divided by 2Hs to give the virtual speed. That speed multiplied by the nominal angular frequency, less the reference, is integrated into the internal angle. The same speed is compared with the PLL estimate of grid frequency through the damping gain D, and with unity through the droop 1 over Rdroop."
     class="dark:sl-hidden" />
<img src="/images/models/inj-gfor-vsm-dark.svg"
     alt="Grid-forming virtual synchronous machine block diagram. The active power setpoint, the droop contribution, the damping term and the virtual power are summed and divided by 2Hs to give the virtual speed. That speed multiplied by the nominal angular frequency, less the reference, is integrated into the internal angle. The same speed is compared with the PLL estimate of grid frequency through the damping gain D, and with unity through the droop 1 over Rdroop."
     class="light:sl-hidden" />

$$2H\frac{d\omega_m}{dt} = P^* - P_{\mathrm{virt}} - D\left(\omega_m - \tilde{\omega}_g\right) + \frac{1 - \omega_m}{R_{\mathrm{droop}}}$$

$$\frac{d\delta_m}{dt} = \omega_N\left(\omega_m - \omega_{\mathrm{ref}}\right)$$

where $P^*$ is the active power setpoint and $P_{\mathrm{virt}}$ is the *virtual power* computed from the **unsaturated** currents:

$$P_{\mathrm{virt}} = \frac{v_d}{r}\, i_d^* + \frac{v_q}{r}\, i_q^*$$

$P_{\mathrm{virt}}$ equals the actual active power $P$ when the current is not limited.

**Current limitation.** The currents $(i_d^*, i_q^*)$ that would result from normal voltage control (i.e. $v_{md} = V_m^0$, $v_{mq} = 0$) are first determined from:

$$V_m^0 = \frac{v_d}{r} + R\, i_d^* - \omega_m L\, i_q^*, \qquad 0 = \frac{v_q}{r} + R\, i_q^* + \omega_m L\, i_d^*$$

The current overload ratio $\rho = \sqrt{(i_d^*)^2 + (i_q^*)^2}\,/\,I_{\mathrm{max}}$ is passed through a first-order lag with time constant $T_e$ (typically 1 ms) and a non-windup **lower limit of 1**, giving $\rho_s$. Both current components are then decreased in the same proportion:

$$i_{ds}^* = \frac{i_d^*}{\rho_s}, \qquad i_{qs}^* = \frac{i_q^*}{\rho_s}$$

<img src="/images/models/inj-gfor-currentlim-light.svg"
     alt="Grid-forming current limitation. In the d-q current plane, a quarter circle marks the maximum current Imax. The unsaturated command lies outside it, and both components are divided by the same factor so the saturated command lands on the circle along the same ray, preserving the angle of the current."
     class="dark:sl-hidden" style="max-width:400px" />
<img src="/images/models/inj-gfor-currentlim-dark.svg"
     alt="Grid-forming current limitation. In the d-q current plane, a quarter circle marks the maximum current Imax. The unsaturated command lies outside it, and both components are divided by the same factor so the saturated command lands on the circle along the same ray, preserving the angle of the current."
     class="light:sl-hidden" style="max-width:400px" />

and the modulated voltage is set to the value that yields the saturated currents:

$$v_{md} = \frac{v_d}{r} + R\, i_{ds}^* - \omega_m L\, i_{qs}^*, \qquad v_{mq} = \frac{v_q}{r} + R\, i_{qs}^* + \omega_m L\, i_{ds}^*$$

When $I < I_{\mathrm{max}}$: $\rho_s = 1$, the currents are unsaturated, and $v_{md} = V_m^0$, $v_{mq} = 0$.

### Parameters

Default values correspond to a 1100 MVA converter. Per-unit values refer to the nominal apparent power of the converter.

| # | Name | Description | Unit | Default |
|---|------|-------------|------|---------|
| 1 | `R` | Resistance of connection transformer | pu | 0.005 |
| 2 | `L` | Inductance of connection transformer | pu | 0.15 |
| 3 | `r` | Ratio of ideal transformer | | 1.02 |
| 4 | `Snom` | Nominal apparent power | MVA | 1100 |
| 5 | `H` | Inertia constant | s | 5.0 |
| 6 | `D` | Damping constant of virtual synchronous machine | | 300 |
| 7 | `Tpll` | Time constant of PLL | s | 0.1 |
| 8 | `Rdroop` | Droop of primary frequency control | pu | 999 |
| 9 | `Imax` | Maximum current (typically 1–1.2) | pu | 1.0 |
| 10 | `Te` | Time constant of current saturation | s | 0.001 |

A very large `Rdroop` (e.g. 999) effectively disables participation in primary frequency control.

The voltage and active power setpoints can be changed during the simulation with [`CHGPRM`](/user-guide/disturbances/#injector--two-port--discrete-controller-parameters) disturbances. Their names are `Vmo` ($V_m^0$, pu) and `Po` ($P^*$, pu on `Snom`). Both are initialized from the power-flow solution.

### State Variables

The main state variables are:

| Variable | Description | Unit |
|----------|-------------|------|
| `wref` | Angular speed of reference axes | pu |
| `ixt`, `iyt` | Converter-side currents (on `Snom` base) | pu |
| `Vm`, `deltam` | Modulated voltage magnitude and phase angle | pu, rad |
| `V` | Voltage magnitude at PCC | pu |
| `mult_pll` | PLL freezing factor (hysteresis output) | |
| `w_pll`, `theta_pll` | PLL frequency and angle estimates | pu, rad |
| `P`, `Pvirt` | Active power and virtual power (on `Snom` base) | pu |
| `omegam` | Angular frequency of modulated voltage | pu |
| `vd`, `vq`, `id`, `iq` | PCC voltage and current in $d$-$q$ frame | pu |
| `id*`, `iq*` | Unsaturated currents | pu |
| `id*s`, `iq*s` | Saturated currents | pu |
| `rho`, `rhos` | Current overload ratio and its saturated value | |
| `Q` | Reactive power (on `Snom` base) | pu |

**Observables:** `P`, `Pvirt`, `Q`, `Vm`, `vmd`, `vmq`, `deltam`, `omegam`, `w_pll`, `I`, `id`, `id*`, `id*s`, `iq`, `iq*`, `iq*s`, `rho`, `rhos`.

### Usage Example

A 1100 MVA grid-forming converter:

<details>
<summary>Show the data record</summary>

```
INJEC  GFOR  HVDC  A
      # FP FQ P Q: share of the power-flow injection (FP, FQ) or initial power (P in MW, Q in Mvar)
      1.  1.  0.  0.
      # R: Resistance of connection transformer (pu)
      0.005
      # L: Inductance of connection transformer (pu)
      0.15
      # r: Ratio of the ideal connection transformer (pu/pu)
      1.02
      # Snom: Nominal apparent power (MVA)
      1100.
      # H: Inertia constant (s)
      5.0
      # D: Damping constant of virtual synchronous machine
      300.
      # Tpll: Time constant of PLL (s)
      0.100
      # Rdroop: Droop of primary frequency control (pu)
      999.
      # Imax: Maximum current (typically 1–1.2) (pu)
      1.0
      # Te: Time constant of current saturation (s)
      0.001
;
```

</details>

:::note
When the initial current is below $I_{\mathrm{max}}$, RAMSES reports `INJECTORS NOT IN STEADY STATE` for this model. The message can be ignored: the converter starts in steady state.
:::

---

## GFOL: Grid-Following Converter

### Description

A grid-following voltage source converter (VSC). It represents a modular multilevel converter (MMC) connected to the grid through its transformer, without an LC filter. The DC side is not modelled. The model includes measurement low-pass filters, a PLL with blocking/unblocking hysteresis, outer active power and voltage/reactive power control loops, inner $d$-$q$ current control loops, a rate-limited $d$-axis current limit with priority to the reactive current, and a piecewise-linear dynamic voltage support characteristic.

### Scientific Description

**Reference frame.** The control frame $(d, q)$ tracks the voltage phasor at the point of common coupling (PCC), which is the bus of the record, through the PLL angle $\tilde{\delta}_g$ (state `theta_pll`):

$$v_d = v_x\cos\tilde{\delta}_g + v_y\sin\tilde{\delta}_g, \qquad v_q = -v_x\sin\tilde{\delta}_g + v_y\cos\tilde{\delta}_g$$

with the analogous transformation for the converter-side currents ($i_{xt} = k\, i_x$, $k = r\, S_{\mathrm{base}}/S_{\mathrm{nom}}$). In steady state $v_q = 0$ and $v_d = V$.

**Phase Locked Loop.**

<img src="/images/models/inj-gfol-pll-light.svg"
     alt="Grid-following phase-locked loop block diagram. The terminal voltage magnitude drives a blocking hysteresis that gates the loop, blocking below Vpllb and releasing above Vpllu. The q-axis voltage, formed from vx and vy with the PLL angle, is gated and drives a proportional-integral controller whose output is the grid frequency estimate. That estimate, scaled by the nominal angular frequency and less the reference, is gated again and integrated to give the PLL angle, which returns to the q-axis voltage transformation."
     class="dark:sl-hidden" />
<img src="/images/models/inj-gfol-pll-dark.svg"
     alt="Grid-following phase-locked loop block diagram. The terminal voltage magnitude drives a blocking hysteresis that gates the loop, blocking below Vpllb and releasing above Vpllu. The q-axis voltage, formed from vx and vy with the PLL angle, is gated and drives a proportional-integral controller whose output is the grid frequency estimate. That estimate, scaled by the nominal angular frequency and less the reference, is gated again and integrated to give the PLL angle, which returns to the q-axis voltage transformation."
     class="light:sl-hidden" />

The $q$-axis voltage error drives a PI controller whose output is the grid frequency estimate $\tilde{\omega}_g$ (state `w_pll`); integrating $\omega_N(\tilde{\omega}_g - \omega_{\mathrm{ref}})$ gives the PLL angle. The PI gains follow from the PLL response time $\tau$:

$$K_{p\omega} = \frac{10}{\omega_N \tau}, \qquad K_{i\omega} = \frac{25}{\omega_N \tau^2}, \qquad \omega_N = 2\pi f_N$$

The PLL is blocked once the PCC voltage $V$ falls below `Vpllb` and reactivated once $V$ recovers above `Vpllu` (hysteresis).

**Inner current control.**

<img src="/images/models/inj-gfol-currentctl-light.svg"
     alt="Grid-following inner current control. Two identical loops compare the d-axis and q-axis current references with the measured currents, drive proportional-integral controllers, and add the cross-coupling terms: the d-axis output takes the transformer voltage over the ratio and subtracts the coupling term, the q-axis output adds it."
     class="dark:sl-hidden" />
<img src="/images/models/inj-gfol-currentctl-dark.svg"
     alt="Grid-following inner current control. Two identical loops compare the d-axis and q-axis current references with the measured currents, drive proportional-integral controllers, and add the cross-coupling terms: the d-axis output takes the transformer voltage over the ratio and subtracts the coupling term, the q-axis output adds it."
     class="light:sl-hidden" />

$$v_{md} = \frac{v_d}{r} - \tilde{\omega}_g L\, i_q + \left(K_p + \frac{K_i}{s}\right)\left(i_d^{\mathrm{ref}} - i_d\right)$$

$$v_{mq} = \tilde{\omega}_g L\, i_d + \left(K_p + \frac{K_i}{s}\right)\left(i_q^{\mathrm{ref}} - i_q\right)$$

combined with the transformer voltage-current relationship in the $d$-$q$ frame:

$$v_{md} = \frac{v_d}{r} + R\, i_d - \tilde{\omega}_g L\, i_q, \qquad v_{mq} = \frac{v_q}{r} + R\, i_q + \tilde{\omega}_g L\, i_d$$

**Active power control.**

<img src="/images/models/inj-gfol-pctl-light.svg"
     alt="Grid-following active power control. The measured active power is filtered, compared with the setpoint, and drives a proportional-integral controller whose output passes a limiter to give the d-axis current reference. Below, the d-axis headroom is computed as the square root of Imax squared less the reactive current squared, and tracked through a lag with rate limits and an integrator; its output sets the limits of the loop above."
     class="dark:sl-hidden" />
<img src="/images/models/inj-gfol-pctl-dark.svg"
     alt="Grid-following active power control. The measured active power is filtered, compared with the setpoint, and drives a proportional-integral controller whose output passes a limiter to give the d-axis current reference. Below, the d-axis headroom is computed as the square root of Imax squared less the reactive current squared, and tracked through a lag with rate limits and an integrator; its output sets the limits of the loop above."
     class="light:sl-hidden" />

The measured active power is filtered with time constant $T_{\mathrm{lpf}}$ and compared with the setpoint $P^0$; a PI controller ($K_{pp}$, $K_{ip}$) with non-windup limits $\pm I_d^{\max}$ produces $i_d^{\mathrm{ref}}$. The limit gives **priority to the reactive current**:

$$I_d^{\max,\mathrm{stat}} = \sqrt{\max\left(I_{\mathrm{max}}^2 - i_q^2,\; 0\right)}$$

and $I_d^{\max}$ tracks this static value through a first-order lag ($T_{\mathrm{rlim}}$, typically 0.002 s) with rate limits `dPdt_min`/`dPdt_max`, limiting in particular the rate of recovery of the active current after it has been decreased by an increase of $i_q$.

**Voltage / reactive power control.**

<img src="/images/models/inj-gfol-qctl-light.svg"
     alt="Grid-following voltage and reactive power control. Either the compensated voltage or the reactive power is filtered and compared with its setpoint, selected by vqswitch. The error is gated to zero below Vs2, drives a proportional-integral controller with limits, and gives the first reactive current component. A second component implements dynamic voltage support, zero above Vs1 and ramping to minus Imax at Vs2. The two are summed and limited to give the reactive current reference."
     class="dark:sl-hidden" />
<img src="/images/models/inj-gfol-qctl-dark.svg"
     alt="Grid-following voltage and reactive power control. Either the compensated voltage or the reactive power is filtered and compared with its setpoint, selected by vqswitch. The error is gated to zero below Vs2, drives a proportional-integral controller with limits, and gives the first reactive current component. A second component implements dynamic voltage support, zero above Vs1 and ramping to minus Imax at Vs2. The two are summed and limited to give the reactive current reference."
     class="light:sl-hidden" />

Depending on `vqswitch`, either the compensated voltage or the reactive power is controlled:

$$V_c = \left|\frac{\bar{v}}{r} + (R_c + jX_c)\,\bar{i}\right| \quad (\texttt{vqswitch}=1), \qquad Q = \frac{v_q}{r} i_d - \frac{v_d}{r} i_q \quad (\texttt{vqswitch}=0)$$

The controlled quantity is filtered ($T_{\mathrm{lpf}}$) and its deviation from setpoint drives a PI controller ($K_{pv}$, $K_{iv}$) with non-windup limits $\pm i_{q1}^{\max}$, giving the component $i_{q1}$. The error is zeroed (controller frozen) while $V < V_{s2}$. A second component $i_{q2}$ implements dynamic voltage support as a piecewise-linear function of $V$: zero above $V_{s1}$, decreasing linearly to $-I_{\mathrm{max}}$ at $V_{s2}$, constant below. The total $i_{q1} + i_{q2}$, limited to $\pm I_{\mathrm{max}}$, is the reactive current reference $i_q^{\mathrm{ref}}$.

With $R_c = R$, $X_c = \omega L$ and $r = 1$, controlling $V_c$ amounts to controlling the magnitude of the modulated voltage.

### Parameters

Default values correspond to a 1200 MVA converter. Per-unit values refer to the nominal apparent power of the converter.

| # | Name | Description | Unit | Default |
|---|------|-------------|------|---------|
| 1 | `R` | Phase reactor resistance | pu | 0.005 |
| 2 | `L` | Phase reactor inductance | pu | 0.15 |
| 3 | `r` | Ratio of ideal transformer | | 1.02 |
| 4 | `Snom` | Nominal apparent power | MVA | 1200 |
| 5 | `Rc` | Resistance used in compensated voltage | pu | 0.005 |
| 6 | `Xc` | Reactance used in compensated voltage | pu | 0.15 |
| 7 | `Kp` | Current control: proportional gain | | 0.573 |
| 8 | `Ki` | Current control: integral gain | | 6.0 |
| 9 | `Tlpf` | Measurement time constant (low-pass filter) | s | 0.0033 |
| 10 | `Kpp` | Active power control: proportional gain | | 0.0333 |
| 11 | `Kip` | Active power control: integral gain | | 10.0 |
| 12 | `Trlim` | Time constant of the $I_d^{\max}$ rate limiter | s | 0.002 |
| 13 | `dPdt_min` | Min rate of change of the $d$-current limit | pu/s | -999 |
| 14 | `dPdt_max` | Max rate of change of the $d$-current limit | pu/s | 10.0 |
| 15 | `Kpv` | Reactive power control: proportional gain | | 0.1667 |
| 16 | `Kiv` | Reactive power control: integral gain | | 50.0 |
| 17 | `tau` | Response time of PLL | s | 0.10 |
| 18 | `Vpllb` | Voltage below which the PLL is blocked | pu | 0.4 |
| 19 | `Vpllu` | Voltage above which the PLL is unblocked | pu | 0.5 |
| 20 | `Imax` | Maximum current (typically 1–1.2) | pu | 1.0 |
| 21 | `Vs1` | Voltage below which dynamic reactive support starts | pu | -1000 |
| 22 | `Vs2` | Voltage at which reactive support is maximum ($V_{s2} < V_{s1}$) | pu | -2000 |
| 23 | `iqmax` | Limit (±) on quadrature current component $i_{q1}$ | pu | 1.001 |
| 24 | `vqswitch` | 1 = voltage control, 0 = reactive power control | flag | 1 |

Setting `Vs1` and `Vs2` to large negative values (as in the defaults above) disables the dynamic voltage support. Typical values of `Kiv` are 50 pu/s for voltage control and 10 pu/s for reactive power control.

The setpoints `P0` and `Q0` (active and reactive power, pu on `Snom`) and `Vc0` (compensated voltage, pu) are initialized from the power-flow solution. They can be changed during the simulation with [`CHGPRM`](/user-guide/disturbances/#injector--two-port--discrete-controller-parameters) disturbances.

### State Variables

The main state variables are:

| Variable | Description | Unit |
|----------|-------------|------|
| `wref` | Angular speed of reference axes | pu |
| `ixt`, `iyt` | Converter-side currents (on `Snom` base) | pu |
| `mult_pll` | PLL freezing factor (hysteresis output) | |
| `w_pll`, `theta_pll` | PLL frequency and angle estimates | pu, rad |
| `V`, `vd`, `vq` | PCC voltage magnitude and $d$-$q$ components | pu |
| `id`, `iq` | Converter currents in $d$-$q$ frame | pu |
| `vmd`, `vmq` | Modulated voltage components | pu |
| `Md`, `Mq` | Current-control PI outputs | pu |
| `Idmax_stat`, `Idmax`, `Idmin` | Static / rate-limited / minimum $d$-current limits | pu |
| `P`, `Pfil` | Active power and its filtered value | pu |
| `id_pi`, `idref` | Active-power PI output and $d$-current reference | pu |
| `Vc`, `Vcfil` | Compensated voltage and its filtered value | pu |
| `Q`, `Qfil` | Reactive power and its filtered value | pu |
| `mult_V` | Voltage/reactive controller freezing factor | |
| `iq_1`, `iq_2`, `iqref` | Reactive current components and reference | pu |

**Observables:** `P_MW`, `Q_Mvar`, `Vc`, `Vm`, `vmd`, `vmq`, `I`, `w_pll`, `theta_pll_deg`, `mult_pll`, `Idmax`, `Md`, `idref`, `id`, `id_pi`, `iq_1`, `iq_2`, `iqref`, `iq`.

### Usage Example

A 1200 MVA grid-following converter:

<details>
<summary>Show the data record</summary>

```
INJEC  GFOL  HVDC1  A
      # FP FQ P Q: share of the power-flow injection (FP, FQ) or initial power (P in MW, Q in Mvar)
      1.  1.  0.  0.
      # R: Phase reactor resistance (pu)
      0.005
      # L: Phase reactor inductance (pu)
      0.15
      # r: Ratio of the ideal connection transformer (pu/pu)
      1.02
      # Snom: Nominal apparent power (MVA)
      1200.
      # Rc: Resistance used in compensated voltage (pu)
      0.005
      # Xc: Reactance used in compensated voltage (pu)
      0.15
      # Kp: Current control: proportional gain
      0.5730
      # Ki: Current control: integral gain
      6.
      # Tlpf: Measurement time constant (low-pass filter) (s)
      0.0033
      # Kpp: Active power control: proportional gain
      0.0333
      # Kip: Active power control: integral gain
      10.
      # Trlim: Time constant of the I_d^max rate limiter (s)
      0.002
      # dPdt_min: Min rate of change of the d-current limit (pu/s)
      -999.
      # dPdt_max: Max rate of change of the d-current limit (pu/s)
      10.
      # Kpv: Reactive power control: proportional gain
      0.1667
      # Kiv: Reactive power control: integral gain
      50.
      # tau: Response time of PLL (s)
      0.10
      # Vpllb: Voltage below which the PLL is blocked (pu)
      0.4
      # Vpllu: Voltage above which the PLL is unblocked (pu)
      0.5
      # Imax: Maximum current (typically 1–1.2) (pu)
      1.000
      # Vs1: Voltage below which dynamic reactive support starts (pu)
      -1000
      # Vs2: Voltage below which reactive support is maximum and the V/Q PI is frozen (pu)
      -2000
      # iqmax: Limit (±) on quadrature current component i_q1 (pu)
      1.001
      # vqswitch: 1 = voltage control, 0 = reactive power control (flag)
      1
;
```

</details>
