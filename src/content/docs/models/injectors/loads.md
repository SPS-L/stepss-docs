---
title: Loads and Equivalents
description: Load models and the Thévenin equivalent among the RAMSES injectors
---

Injector models for loads (exponential recovery, voltage and frequency dependent, restorative, constant power) and for a Thévenin equivalent of an external system.

The `INJEC` record these models are entered with, and the rules on model names, are on the [Injector Models](/models/injectors/) page. The constant-impedance load is a record of its own, described under [Impedance Loads](/user-guide/dynamic-models/#impedance-loads).

In the equations below, $P$ and $Q$ are the powers consumed by the load, $P_0$ and $Q_0$ their initial values, $V$ the bus voltage magnitude in per unit, $V_0$ its initial value, and $\Delta\omega = \omega_{\mathrm{COI}} - 1$ the per-unit deviation of the centre-of-inertia speed of the island.

## LOAD: Exponential Recovery Load

### Description

`LOAD` is a static load, a sum of three exponential terms in the voltage with a frequency factor, reached through a fast recovery. Immediately after a voltage change the load behaves as a constant admittance; it then recovers to its exponential characteristic. The recovery variables are limited, so in a deep voltage dip the load stays a constant admittance; the voltage below which this happens can be given in the record. With exponents above 2 the limits act at high voltage instead, and the record can give the smallest value of each upper limit. Active and reactive power have separate characteristics, recovery variables and limits. This is the restorative load model of [1], with the three-term characteristic of [2] and a multiplicative recovery variable as in [3].

<img src="/images/models/inj-load-light.svg"
     alt="Exponential recovery load block diagram. The bus voltage gives the static characteristic FP(V)/FP(V0). From it is subtracted the recovery variable xP multiplied by (V/V0) squared. The difference feeds an integrator of time constant Tr, limited between 0 and xPmax, whose state xP sets the consumed power P0 times xP times (V/V0) squared times one plus DP times the speed deviation. The limit xPmax follows from the threshold voltage VthP and is not lower than xPmaxLB. The reactive side has the same structure, with FQ, DQ, VthQ and xQmaxLB."
     class="dark:sl-hidden" />
<img src="/images/models/inj-load-dark.svg"
     alt="Exponential recovery load block diagram. The bus voltage gives the static characteristic FP(V)/FP(V0). From it is subtracted the recovery variable xP multiplied by (V/V0) squared. The difference feeds an integrator of time constant Tr, limited between 0 and xPmax, whose state xP sets the consumed power P0 times xP times (V/V0) squared times one plus DP times the speed deviation. The limit xPmax follows from the threshold voltage VthP and is not lower than xPmaxLB. The reactive side has the same structure, with FQ, DQ, VthQ and xQmaxLB."
     class="light:sl-hidden" />

### Scientific Description

The static characteristics are sums of three exponential terms:

$$F_P(V) = A_1 V^{\alpha_1} + A_2 V^{\alpha_2} + (1-A_1-A_2)\,V^{\alpha_3}$$

$$F_Q(V) = B_1 V^{\beta_1} + B_2 V^{\beta_2} + (1-B_1-B_2)\,V^{\beta_3}$$

Exponents 0, 1 and 2 give constant power, constant current and constant impedance, so the ZIP load is a special case. The recovery variables $x_P$ and $x_Q$ start at 1 and follow:

$$T_r\,\dot{x}_P = \frac{F_P(V)}{F_P(V_0)} - x_P\left(\frac{V}{V_0}\right)^2, \qquad 0 \le x_P \le x_P^{\max}$$

$$T_r\,\dot{x}_Q = \frac{F_Q(V)}{F_Q(V_0)} - x_Q\left(\frac{V}{V_0}\right)^2, \qquad 0 \le x_Q \le x_Q^{\max}$$

The time constant $T_r$ is common to all `LOAD` records and is set with [`$T_LOAD_REST`](/user-guide/solver-settings/#load-restoration-time-constant). The recovery proceeds with the time constant $T_r\,(V_0/V)^2$, so it is slower at low voltage. The consumed powers are:

$$P = P_0\, x_P \left(\frac{V}{V_0}\right)^2\left(1 + D_P\,\Delta\omega\right), \qquad Q = Q_0\, x_Q \left(\frac{V}{V_0}\right)^2\left(1 + D_Q\,\Delta\omega\right)$$

and the currents injected into the network, with $G_0 = P_0/V_0^2$ and $B_0 = -Q_0/V_0^2$:

$$i_x = -G_0\, x_P\, v_x\left(1 + D_P\,\Delta\omega\right) + B_0\, x_Q\, v_y\left(1 + D_Q\,\Delta\omega\right)$$

$$i_y = -G_0\, x_P\, v_y\left(1 + D_P\,\Delta\omega\right) - B_0\, x_Q\, v_x\left(1 + D_Q\,\Delta\omega\right)$$

Once recovered, and away from the limits, the load follows its static characteristic:

$$P = P_0\,\frac{F_P(V)}{F_P(V_0)}\left(1 + D_P\,\Delta\omega\right), \qquad Q = Q_0\,\frac{F_Q(V)}{F_Q(V_0)}\left(1 + D_Q\,\Delta\omega\right)$$

#### Limits on the recovery variables

The lower limits are zero. The upper limits follow from two threshold voltages, $V_{\mathrm{th},P}$ and $V_{\mathrm{th},Q}$, and from a lower bound for each upper limit, $L_P$ and $L_Q$. These are the optional data `VthP`, `VthQ`, `xPmaxLB` and `xQmaxLB`. When they are not given, the thresholds are 0.7 pu and the lower bounds 1.05. The limits are computed once, at initialization:

$$x_P^{\max} = \max\left[L_P,\ \frac{F_P(V_{\mathrm{th},P})}{F_P(V_0)}\left(\frac{V_0}{V_{\mathrm{th},P}}\right)^2\right], \qquad x_Q^{\max} = \max\left[L_Q,\ \frac{F_Q(V_{\mathrm{th},Q})}{F_Q(V_0)}\left(\frac{V_0}{V_{\mathrm{th},Q}}\right)^2\right]$$

The second term is the value the recovery variable needs for the load to follow its characteristic at the threshold voltage. With exponents below 2, $x_P$ increases as the voltage falls. It reaches its limit at the threshold or, when the lower bound is the larger of the two terms, at a lower voltage. Below that voltage the load is a constant admittance, and draws less than its characteristic asks for:

$$P = P_0\, x_P^{\max}\left(\frac{V}{V_0}\right)^2\left(1 + D_P\,\Delta\omega\right)$$

When the voltage is back above it, the load follows its characteristic again. The same holds for $Q$. The two powers are limited independently, each with its own threshold and lower bound.

For a single exponent $\alpha$, a lower bound $L$ and a threshold not above $V_0$, the load is a constant admittance in these ranges:

| Exponent | Upper limit | Constant admittance |
|---|---|---|
| $\alpha < 2$ | $(V_0/V_{\mathrm{th}})^{2-\alpha}$, if above $L$ | Below $V_{\mathrm{th}}$ |
| $\alpha < 2$, threshold close to $V_0$ | $L$ | Below $V_0\,L^{-1/(2-\alpha)}$, which is lower than $V_{\mathrm{th}}$ |
| $\alpha = 2$ | $L$, no effect | At any voltage |
| $\alpha > 2$ | $L$ | Above $V_0\,L^{1/(\alpha-2)}$ |

For example, with $V_0 = 1$ pu and a threshold of 0.7 pu, the second term is 2.04 for a constant-power load ($\alpha = 0$) and 1.43 for a constant-current load ($\alpha = 1$). Both are above the default lower bound, so the load is a constant admittance below 0.7 pu.

Where the lower bound sets the limit, the voltage at which the constant admittance begins is:

| Exponent | Constant admittance | $L = 1.05$ (default) | $L = 1.2$ |
|---|---|---|---|
| $\alpha = 0$ | Below | $0.976\,V_0$ | $0.913\,V_0$ |
| $\alpha = 1$ | Below | $0.952\,V_0$ | $0.833\,V_0$ |
| $\alpha = 3$ | Above | $1.05\,V_0$ | $1.2\,V_0$ |
| $\alpha = 4$ | Above | $1.025\,V_0$ | $1.095\,V_0$ |

With an exponent above 2 the limit acts at high voltage, whatever the threshold; at low voltage such a load follows its characteristic. A larger lower bound lets it follow the characteristic to a higher voltage. The larger bound also has an effect at low voltage: with an exponent below 2 it overrides a threshold close to $V_0$, and the load follows its characteristic to a voltage lower than the threshold. With $L = 1.2$, $\alpha = 1$ and $V_0 = 1$ pu, for example, a threshold of 0.9 pu is overridden and the constant admittance begins at 0.833 pu.

A load that starts below 0.7 pu can leave out the optional data: the default threshold is not compared with $V_0$. The lower bound is then 1.05. With $\alpha < 2$ the limit is 1.05, as in the second row of the first table. With $\alpha > 2$ the limit is $(0.7/V_0)^{\alpha-2}$ if this is above 1.05, and the load is a constant admittance above 0.7 pu; otherwise the last row of the first table applies.

[`RESTLD`](#restld-restorative-load) takes the four limits and its own time constant as data, but has a single exponential term. [`vfd_load`](#vfd_load-voltage-and-frequency-dependent-load) has the same three-term characteristic and one threshold for both powers, but no recovery.

### Parameters

| # | Name | Description | Unit |
|---|------|-------------|------|
| 1 | `DP` | Frequency sensitivity of active power | pu/pu |
| 2 | `A1` | Proportion of type-1 component in $P$ | |
| 3 | `alpha1` | Voltage exponent for $P$ (type 1) | |
| 4 | `A2` | Proportion of type-2 component in $P$ | |
| 5 | `alpha2` | Voltage exponent for $P$ (type 2) | |
| 6 | `alpha3` | Voltage exponent for $P$ (type 3, proportion $= 1-A_1-A_2$) | |
| 7 | `DQ` | Frequency sensitivity of reactive power | pu/pu |
| 8 | `B1` | Proportion of type-1 component in $Q$ | |
| 9 | `beta1` | Voltage exponent for $Q$ (type 1) | |
| 10 | `B2` | Proportion of type-2 component in $Q$ | |
| 11 | `beta2` | Voltage exponent for $Q$ (type 2) | |
| 12 | `beta3` | Voltage exponent for $Q$ (type 3, proportion $= 1-B_1-B_2$) | |
| 13 | `VthP` | Optional. Threshold voltage of $P$, from which `xPmax` is computed (default 0.7). Greater than 0 and not greater than $V_0$ | pu |
| 14 | `VthQ` | Optional. Threshold voltage of $Q$, from which `xQmax` is computed (default 0.7). Greater than 0 and not greater than $V_0$ | pu |
| 15 | `xPmaxLB` | Optional. Lower bound of `xPmax` (default 1.05). Greater than 1 |  |
| 16 | `xQmaxLB` | Optional. Lower bound of `xQmax` (default 1.05). Greater than 1 |  |

Give all four optional data or none, so the record has 12 or 16 data. To change only one of them, write the default values for the others; for a load that starts below 0.7 pu, the thresholds must then be lower than the default, since a threshold in the record is compared with $V_0$. Any other number of data stops the run, and so does a threshold or a lower bound out of its range:

```
load LOAD1: VthP = 1.100000000000 pu must be greater than 0 and not greater than the initial voltage V0 = 0.9859618080990 pu
load LOAD1: xPmaxLB = 1.000000000000 must be greater than 1
The number of data given for injector LOAD1 do not match the demanded (  14/=  12 or   16).
```

A lower bound of exactly 1 is refused because $x_P$ and $x_Q$ start at 1. With an exponent of 2 they stay at 1, and rounding would make a limit of 1 act and release repeatedly. A value slightly above 1 is accepted.

#### Parameters for CHGPRM

[`CHGPRM`](/user-guide/disturbances/#injector--two-port--discrete-controller-parameters) uses the names of the table, written exactly as here, since upper and lower case differ. It can also change these parameters, computed at initialization:

| Name | Description |
|------|-------------|
| `P0`, `Q0` | Initial powers consumed, divided by $V_0^2$ (pu). A change in % is a change of the load in %; a change of 10 MW in `P0` changes the load by $10\,V_0^2$ MW |
| `V0` | Initial voltage (pu) |
| `xPmin`, `xPmax`, `xQmin`, `xQmax` | Limits on $x_P$ and $x_Q$ |

A change of `VthP`, `VthQ`, `xPmaxLB` or `xQmaxLB` during a run has no effect, because the limits are already computed. Change `xPmax` or `xQmax` instead, for example to the value 1.2 at $t$ = 10 s:

```
10.000 CHGPRM INJ LOAD1 xPmax 1.2 SETP 0
```

### State Variables

| Variable | Description |
|----------|-------------|
| `iy` | $y$-component of injected current (pu on system base) |
| `ix` | $x$-component of injected current (pu on system base) |
| `xp` | Active power recovery variable (dimensionless) |
| `xq` | Reactive power recovery variable (dimensionless) |

**Observables:** `P` and `Q` (consumed, pu on system base), `xp`, `xq`

### Usage Example

<details>
<summary>Show the data record</summary>

```
INJEC  LOAD  LOAD1  BUS1
      # FP FQ P Q: share of the power-flow injection (FP, FQ) or initial power (P in MW, Q in Mvar)
      1.  1.  0.  0.
      # DP: Frequency sensitivity of active power (pu/pu)
      1.5
      # A1: Proportion of type-1 component in P
      0.3
      # alpha1: Voltage exponent of the A1 term of P
      1.0
      # A2: Proportion of type-2 component in P
      0.2
      # alpha2: Voltage exponent of the A2 term of P
      2.0
      # alpha3: Voltage exponent of the remaining (1-A1-A2) term of P
      0.5
      # DQ: Frequency sensitivity of reactive power (pu/pu)
      1.8
      # B1: Proportion of type-1 component in Q
      0.4
      # beta1: Voltage exponent of the B1 term of Q
      2.5
      # B2: Proportion of type-2 component in Q
      0.1
      # beta2: Voltage exponent of the B2 term of Q
      3.0
      # beta3: Voltage exponent of the remaining (1-B1-B2) term of Q
      2.0
;
```

</details>

A load of 100 MW and 30 Mvar with the optional data. Its active power is a constant current and becomes a constant admittance below 0.8 pu. Its reactive power has an exponent of 4; the lower bound of 1.2 lets it follow its characteristic up to about $1.095\,V_0$, instead of $1.025\,V_0$ with the default:

<details>
<summary>Show the data record</summary>

```
INJEC  LOAD  LOAD2  BUS2
      # FP FQ P Q: share of the power-flow injection (FP, FQ) or initial power (P in MW, Q in Mvar)
      0.  0.  -100.  -30.
      # DP A1 alpha1 A2 alpha2 alpha3
      0.  1.  1.  0.  0.  0.
      # DQ B1 beta1 B2 beta2 beta3
      0.  1.  4.  0.  0.  0.
      # VthP VthQ: threshold voltages of P and Q (pu)
      0.8  0.7
      # xPmaxLB xQmaxLB: lower bounds of the upper limits xPmax and xQmax (no unit)
      1.05  1.2
;
```

</details>

### References

1. D. Fabozzi, *Decomposition, Localization and Time-Averaging Approaches in Large-Scale Power System Dynamic Simulation*, PhD thesis, University of Liège, 2012, Appendix A.3.
2. IEEE Task Force on Load Representation for Dynamic Performance, "Load representation for dynamic performance analysis," *IEEE Transactions on Power Systems*, 1993. [doi:10.1109/59.260837](https://doi.org/10.1109/59.260837)
3. T. Van Cutsem and C. Vournas, *Voltage Stability of Electric Power Systems*, Springer, 1998, Section 4.6.2. [doi:10.1007/978-0-387-75536-6](https://doi.org/10.1007/978-0-387-75536-6)

---

## vfd_load: Voltage and Frequency Dependent Load

### Description

`vfd_load` is a static load, a sum of three exponential terms in the voltage with a frequency factor, that switches to a constant admittance below a threshold voltage given in the record. The switch avoids the high currents, and the numerical difficulties, that a constant-power or constant-current characteristic causes in deep voltage dips. Unlike `LOAD`, the model has no recovery dynamics: the powers follow the voltage through a 3 ms filter.

<img src="/images/models/inj-vfd-load-light.svg"
     alt="Voltage and frequency dependent load block diagram. The bus voltage passes a 3 ms filter. At or above the threshold Vmin the powers are a three-term exponential characteristic of the filtered voltage, with fractions a1 and a2 and exponents alpha1, alpha2 and alpha3, normalised at the initial voltage and multiplied by one plus Dp times the frequency deviation. Below Vmin they are those of a constant admittance Geq and Beq, without a frequency factor. The frequency deviation comes either from the local bus, measured with time constant Tmes, or from the centre-of-inertia speed."
     class="dark:sl-hidden" />
<img src="/images/models/inj-vfd-load-dark.svg"
     alt="Voltage and frequency dependent load block diagram. The bus voltage passes a 3 ms filter. At or above the threshold Vmin the powers are a three-term exponential characteristic of the filtered voltage, with fractions a1 and a2 and exponents alpha1, alpha2 and alpha3, normalised at the initial voltage and multiplied by one plus Dp times the frequency deviation. Below Vmin they are those of a constant admittance Geq and Beq, without a frequency factor. The frequency deviation comes either from the local bus, measured with time constant Tmes, or from the centre-of-inertia speed."
     class="light:sl-hidden" />

### Scientific Description

The load is placed behind an ideal transformer of constant ratio $r = V_0/V_{d0}$, where $V_{d0}$ is the initial voltage of the distribution bus on the load side. $V_{d0}$ is given by `Vinit`. With `Vinit` = 0, which is the case of the diagram, $V_{d0} = V_0$ and $r = 1$: the load is directly at the network bus. The transformer passes the power unchanged, so the load starts at its power-flow power as long as $V_{d0}$ is not below the threshold $V_{\min}$ defined next.

The characteristics use $V_f$, the distribution voltage $V/r$ behind a filter with a time constant of 3 ms. For $V_f \ge V_{\min}$, the consumed powers are:

$$P = P_0\left(1 + D_p\,\Delta f\right)\frac{F_P(V_f)}{F_P(V_{d0})}, \qquad Q = Q_0\left(1 + D_q\,\Delta f\right)\frac{F_Q(V_f)}{F_Q(V_{d0})}$$

with

$$F_P(V) = a_1 V^{\alpha_1} + a_2 V^{\alpha_2} + (1-a_1-a_2)\,V^{\alpha_3}, \qquad F_Q(V) = b_1 V^{\beta_1} + b_2 V^{\beta_2} + (1-b_1-b_2)\,V^{\beta_3}$$

For $V_f < V_{\min}$, the load is a constant admittance:

$$P = G_{\mathrm{eq}}\,V_f^2, \qquad Q = -B_{\mathrm{eq}}\,V_f^2$$

$$G_{\mathrm{eq}} = \frac{P_0}{V_{\min}^2}\,\frac{F_P(V_{\min})}{F_P(V_{d0})}, \qquad B_{\mathrm{eq}} = -\frac{Q_0}{V_{\min}^2}\,\frac{F_Q(V_{\min})}{F_Q(V_{d0})}$$

The threshold is $V_{\min} = \max(0.1,\ V_{\mathrm{low}})$ and applies to $P$ and $Q$ alike. The two regimes meet at $V_{\min}$ at nominal frequency. The admittance has no frequency factor, so with $\Delta f \ne 0$ the powers step by the factor $1 + D_p\,\Delta f$ or $1 + D_q\,\Delta f$ at the switch.

The injected currents are:

$$i_x = -\frac{P\,v_x + Q\,v_y}{\max(r^2 V_f^2,\ 0.01)}, \qquad i_y = \frac{Q\,v_x - P\,v_y}{\max(r^2 V_f^2,\ 0.01)}$$

When $r V_f$, the filtered network voltage, is below 0.1 pu, the divisor is constant, and the load draws less than the observables `P` and `Q` report.

With `foption` = 1, $\Delta f$ is the deviation of the local bus frequency, estimated from the rotation of the bus voltage phasor with the time constant `Tmes`. With any other value it is $\Delta\omega$, and `Tmes` has no effect on the load.

### Parameters

| # | Name | Description | Unit |
|---|------|-------------|------|
| 1 | `Dp` | Frequency sensitivity of active power | pu/pu |
| 2 | `a1` | Fraction of type-1 component in $P$ | |
| 3 | `alpha1` | Voltage exponent of type-1 $P$ component | |
| 4 | `a2` | Fraction of type-2 component in $P$ | |
| 5 | `alpha2` | Voltage exponent of type-2 $P$ component | |
| 6 | `alpha3` | Voltage exponent of type-3 $P$ component (fraction $= 1-a_1-a_2$) | |
| 7 | `Dq` | Frequency sensitivity of reactive power | pu/pu |
| 8 | `b1` | Fraction of type-1 component in $Q$ | |
| 9 | `beta1` | Voltage exponent of type-1 $Q$ component | |
| 10 | `b2` | Fraction of type-2 component in $Q$ | |
| 11 | `beta2` | Voltage exponent of type-2 $Q$ component | |
| 12 | `beta3` | Voltage exponent of type-3 $Q$ component (fraction $= 1-b_1-b_2$) | |
| 13 | `Vinit` | Initial voltage $V_{d0}$ of the equivalent distribution bus; 0 = the initial voltage of the network bus | pu |
| 14 | `Vlow` | Distribution voltage below which the load is a constant admittance (recommended 0.5–0.7; values below 0.1 are raised to 0.1) | pu |
| 15 | `foption` | 1 = local bus frequency; any other value = COI speed | flag |
| 16 | `Tmes` | Time constant of the local frequency measurement (recommended 0.1; values below 0.05 are raised to 0.05) | s |

### State Variables

| Variable | Description | Unit |
|----------|-------------|------|
| `Vreal` | Voltage at equivalent distribution bus | pu |
| `V` | Filtered distribution-bus voltage (3 ms filter) | pu |
| `P` | Active power consumed | pu |
| `Q` | Reactive power consumed | pu |
| `fbus` | Local bus frequency (used if `foption=1`) | pu |
| `df` | Frequency deviation $\Delta f$ | pu |
| `u` | Regime switch (1 = above $V_{\min}$, 0 = constant admittance) | |

**Observables:** `P` and `Q` (consumed, pu on system base), `df`, `u`

### Usage Example

<details>
<summary>Show the data record</summary>

```
INJEC  vfd_load  LOAD2  BUS2
      # FP FQ P Q: share of the power-flow injection (FP, FQ) or initial power (P in MW, Q in Mvar)
      1.  1.  0.  0.
      # Dp: Frequency sensitivity of active power (pu/pu)
      1.5
      # a1: Fraction of type-1 component in P
      0.7
      # alpha1: Voltage exponent of type-1 P component
      2.0
      # a2: Fraction of type-2 component in P
      0.2
      # alpha2: Voltage exponent of type-2 P component
      1.0
      # alpha3: Voltage exponent of type-3 P component
      0.5
      # Dq: Frequency sensitivity of reactive power (pu/pu)
      1.2
      # b1: Fraction of type-1 component in Q
      0.5
      # beta1: Voltage exponent of type-1 Q component
      2.5
      # b2: Fraction of type-2 component in Q
      0.1
      # beta2: Voltage exponent of type-2 Q component
      1.5
      # beta3: Voltage exponent of type-3 Q component
      0.8
      # Vinit: Initial voltage of the equivalent distribution bus; 0 = that of the network bus (pu)
      0.0
      # Vlow: Voltage below which the load is a constant admittance (recommended 0.5–0.7) (pu)
      0.6
      # foption: 1 = local bus frequency; any other value = COI speed (flag)
      0
      # Tmes: Frequency measurement time constant (s)
      0.1
;
```

</details>

---

## RESTLD: Restorative Load

### Description

The restorative load model represents loads that self-restore toward a nominal characteristic after a voltage disturbance. The load's active and reactive powers are governed by two internal recovery variables that evolve dynamically, allowing the simulation to capture the slow restoration of thermostatically controlled loads (heating, cooling) and similar self-restoring demand.

<img src="/images/models/inj-restld-light.svg"
     alt="Restorative load block diagram. The steady-state term, V/V0 raised to alpha-s, has the recovery state multiplied by V/V0 raised to alpha-t subtracted from it. The difference drives an integrator of time constant Tr limited between xPmin and xPmax, whose state scales the injected currents through the initial conductance and susceptance and the frequency factors. The reactive side has the same structure with exponents beta-s and beta-t."
     class="dark:sl-hidden" />
<img src="/images/models/inj-restld-dark.svg"
     alt="Restorative load block diagram. The steady-state term, V/V0 raised to alpha-s, has the recovery state multiplied by V/V0 raised to alpha-t subtracted from it. The difference drives an integrator of time constant Tr limited between xPmin and xPmax, whose state scales the injected currents through the initial conductance and susceptance and the frequency factors. The reactive side has the same structure with exponents beta-s and beta-t."
     class="light:sl-hidden" />

### Scientific Description

The recovery variables start at 1 and follow:

$$T_r\,\dot{x}_P = \left(\frac{V}{V_0}\right)^{\alpha_s} - x_P\left(\frac{V}{V_0}\right)^{\alpha_t}, \qquad x_{P,\min} \le x_P \le x_{P,\max}$$

$$T_r\,\dot{x}_Q = \left(\frac{V}{V_0}\right)^{\beta_s} - x_Q\left(\frac{V}{V_0}\right)^{\beta_t}, \qquad x_{Q,\min} \le x_Q \le x_{Q,\max}$$

A limit is held until the derivative of the variable changes sign. The consumed powers are:

$$P = P_0\, x_P\left(\frac{V}{V_0}\right)^2\left(1 + D_P\,\Delta\omega\right), \qquad Q = Q_0\, x_Q\left(\frac{V}{V_0}\right)^2\left(1 + D_Q\,\Delta\omega\right)$$

and the currents injected into the network, with $G_0 = P_0/V_0^2$ and $B_0 = -Q_0/V_0^2$:

$$i_x = -G_0\, x_P\, v_x\left(1 + D_P\,\Delta\omega\right) + B_0\, x_Q\, v_y\left(1 + D_Q\,\Delta\omega\right)$$

$$i_y = -G_0\, x_P\, v_y\left(1 + D_P\,\Delta\omega\right) - B_0\, x_Q\, v_x\left(1 + D_Q\,\Delta\omega\right)$$

The response just after a voltage change is that of a constant admittance, whatever the value of $\alpha_t$, which affects only the recovery. Once recovered, and away from the limits, $P$ varies with $(V/V_0)^{2+\alpha_s-\alpha_t}$. Set $\alpha_t = \beta_t = 2$ for $\alpha_s$ and $\beta_s$ to be the exponents of the recovered load. With these values and $\alpha_s < 2$, an upper limit of $x_{P,\max} = (V_{\mathrm{low}}/V_0)^{\alpha_s-2}$ makes the load a constant admittance below $V_{\mathrm{low}}$.

### Parameters

| # | Name | Description | Unit |
|---|------|-------------|------|
| 1 | `DP` | Frequency sensitivity of active power | pu/pu |
| 2 | `alphat` | Active power exponent multiplying $x_P$ in the recovery equation (normally 2) | |
| 3 | `alphas` | Steady-state active power voltage exponent, for `alphat` = 2 | |
| 4 | `xP_min` | Minimum limit for $x_P$ | |
| 5 | `xP_max` | Maximum limit for $x_P$ | |
| 6 | `DQ` | Frequency sensitivity of reactive power | pu/pu |
| 7 | `betat` | Reactive power exponent multiplying $x_Q$ in the recovery equation (normally 2) | |
| 8 | `betas` | Steady-state reactive power voltage exponent, for `betat` = 2 | |
| 9 | `xQ_min` | Minimum limit for $x_Q$ | |
| 10 | `xQ_max` | Maximum limit for $x_Q$ | |
| 11 | `Tr` | Load recovery time constant | s |

### State Variables

| Variable | Description | Unit |
|----------|-------------|------|
| `iy` | $y$-component of injected current | pu |
| `ix` | $x$-component of injected current | pu |
| `xp` | Active power recovery variable | |
| `xq` | Reactive power recovery variable | |

**Observables:** `P` and `Q` (consumed, pu on system base), `xp`, `xq`

### Usage Example

<details>
<summary>Show the data record</summary>

```
INJEC  RESTLD  RESTLD1  BUS2
      # FP FQ P Q: share of the power-flow injection (FP, FQ) or initial power (P in MW, Q in Mvar)
      1.  1.  0.  0.
      # DP: Frequency sensitivity of active power (pu/pu)
      1.5
      # alphat: Active power exponent multiplying xP in the recovery equation
      2.0
      # alphas: Active power steady-state exponent in the recovery equation
      0.0
      # xP_min: Lower limit of active power recovery state xP
      0.0
      # xP_max: Upper limit of active power recovery state xP
      2.0
      # DQ: Frequency sensitivity of reactive power (pu/pu)
      1.2
      # betat: Reactive power exponent multiplying xQ in the recovery equation
      2.0
      # betas: Reactive power steady-state exponent in the recovery equation
      0.0
      # xQ_min: Lower limit of reactive power recovery state xQ
      0.0
      # xQ_max: Upper limit of reactive power recovery state xQ
      2.0
      # Tr: Load recovery time constant (s)
      60.0
;
```

</details>

---

## PQ: Constant PQ Load

### Description

The simplest injector model: maintains constant active and reactive power consumption regardless of bus voltage or frequency. The power is fixed at its initial operating-point value. A small first-order filter (time constant `Tout`) drives the injected currents smoothly to their target values, preventing algebraic loops.

<img src="/images/models/inj-pq-light.svg"
     alt="Constant PQ load block diagram. The two current references are formed from the initial powers and the measured voltage components divided by the voltage squared (not less than 0.01), and each passes a first-order filter of time constant Tout to give the injected current. The initial powers are fixed, so the power drawn does not follow the voltage."
     class="dark:sl-hidden" />
<img src="/images/models/inj-pq-dark.svg"
     alt="Constant PQ load block diagram. The two current references are formed from the initial powers and the measured voltage components divided by the voltage squared (not less than 0.01), and each passes a first-order filter of time constant Tout to give the injected current. The initial powers are fixed, so the power drawn does not follow the voltage."
     class="light:sl-hidden" />

### Scientific Description

In this section $P_0$ and $Q_0$ are the initial powers **injected** into the network, so they are negative for a load. The current references are set to deliver them at the bus voltage $V$:

$$I_{x,\mathrm{set}} = \frac{P_0 v_x + Q_0 v_y}{\max(V^2,\ 0.01)}, \qquad I_{y,\mathrm{set}} = \frac{P_0 v_y - Q_0 v_x}{\max(V^2,\ 0.01)}$$

These references pass through a first-order filter with time constant $T_{\mathrm{out}}$ to produce the actual injected currents:

$$T_{\mathrm{out}}\,\dot{i}_x + i_x = I_{x,\mathrm{set}}, \qquad T_{\mathrm{out}}\,\dot{i}_y + i_y = I_{y,\mathrm{set}}$$

The powers are constant down to 0.1 pu. Below that voltage the divisor is constant and the power falls with $V^2$.

### Parameters

| # | Name | Description | Unit |
|---|------|-------------|------|
| 1 | `Tout` | Output filter time constant (recommended: 0.01 s) | s |

Initial conditions $P_0$, $Q_0$, $V_0$ are computed automatically at initialization.

### State Variables

| Variable | Description | Unit |
|----------|-------------|------|
| `ix` | Injected $x$-current | pu |
| `iy` | Injected $y$-current | pu |
| `Ixset` | Current reference $x$ | pu |
| `Iyset` | Current reference $y$ | pu |
| `P` | Active power injected into the network | pu |
| `Q` | Reactive power injected into the network | pu |
| `V` | Bus voltage magnitude | pu |

**Observables:** `P` and `Q` (injected into the network, pu on system base), so a load shows negative values, unlike the other load models on this page

### Usage Example

<details>
<summary>Show the data record</summary>

```
INJEC  PQ  LOAD_PQ  BUS3
      # FP FQ P Q: share of the power-flow injection (FP, FQ) or initial power (P in MW, Q in Mvar)
      1.  1.  0.  0.
      # Tout: Output filter time constant (recommended: 0.01 s) (s)
      0.01
;
```

</details>

---

## THEVEQ: Thévenin Equivalent

### Description

Models an external network or generator cluster as a Thévenin equivalent: an ideal voltage source $\bar{E}_{\mathrm{th}}$ behind a pure reactance $X_{\mathrm{th}}$. The model computes the internal voltage magnitude and phase angle at initialization from the initial bus conditions and holds them constant during the simulation. It is useful for representing neighbouring system equivalents or simplified machine representations.

<img src="/images/models/inj-theveq-light.svg"
     alt="Thevenin equivalent block diagram. The internal voltage magnitude and phase angle are fixed at initialisation, and the injected currents follow directly from them, the terminal voltage and the Thevenin reactance. The model has no state."
     class="dark:sl-hidden" />
<img src="/images/models/inj-theveq-dark.svg"
     alt="Thevenin equivalent block diagram. The internal voltage magnitude and phase angle are fixed at initialisation, and the injected currents follow directly from them, the terminal voltage and the Thevenin reactance. The model has no state."
     class="light:sl-hidden" />

### Scientific Description

The Thévenin reactance is obtained from the specified short-circuit power $S_{\mathrm{sc}}$ (MVA):

$$X_{\mathrm{th}} = \frac{S_{\mathrm{base}}}{S_{\mathrm{sc}}}$$

The internal voltage phasor is computed at $t=0$:

$$E_{\mathrm{th},x} = v_x - X_{\mathrm{th}}\, i_y, \qquad E_{\mathrm{th},y} = v_y + X_{\mathrm{th}}\, i_x$$

$$E_{\mathrm{th}} = \sqrt{E_{\mathrm{th},x}^2 + E_{\mathrm{th},y}^2}, \qquad \phi = \arctan\!\left(\frac{E_{\mathrm{th},y}}{E_{\mathrm{th},x}}\right)$$

During simulation the injected currents satisfy:

$$i_y = -\frac{E_{\mathrm{th}}\cos\phi - v_x}{X_{\mathrm{th}}}, \qquad i_x = \frac{E_{\mathrm{th}}\sin\phi - v_y}{X_{\mathrm{th}}}$$

### Parameters

| # | Name | Description | Unit |
|---|------|-------------|------|
| 1 | `XTH` | Short-circuit power of the equivalent (converted to $X_{\mathrm{th}}$ at initialization) | MVA |

Internal parameters `ETH` (Thévenin voltage magnitude, pu) and `phase` (internal angle, rad) are computed automatically.

### State Variables

| Variable | Description | Unit |
|----------|-------------|------|
| `iy` | Injected $y$-current | pu |
| `ix` | Injected $x$-current | pu |

**Observables:** `P`, `Q` (in MW and Mvar at system base)

### Usage Example

<details>
<summary>Show the data record</summary>

```
INJEC  THEVEQ  EQUIV1  SLACK_BUS
      # FP FQ P Q: share of the power-flow injection (FP, FQ) or initial power (P in MW, Q in Mvar)
      1.  1.  0.  0.
      # XTH: Short-circuit power of the equivalent (MVA)
      2000.0
;
```

</details>
