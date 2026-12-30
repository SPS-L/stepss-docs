---
title: Power Flow
description: Power flow data records and solver settings for the Helios engine
---

**Helios** is the power-flow program of STEPSS. It computes the operating point
from which a RAMSES dynamic simulation starts. It uses the Newton-Raphson method,
and takes into account reactive power limits, transformer tap adjustment, static
var compensators, and converters between DC grids and the AC network.

You can run Helios in two ways, with the same data files:

- in STEPSS GUI, with **Run power flow** on the [Power Flow Simulation tab](/gui/interface/#power-flow-simulation);
- in Python, with `stepss.helios.HeliosSession`; see [Power Flow with Helios](/python/helios/).

The power flow uses the following network records documented in [Network Modeling](/user-guide/network/): BUS, BUSDC, LINE, SWITCH, TRANSFO, TRFO, NRTP.

The additional records specific to power flow computations are documented below.

## Watch it

Episode 3 of the [video series](/resources/videos/), *Helios in Depth*, covers this page.

<div class="video-embed"><iframe src="https://www.youtube-nocookie.com/embed/gM7FrQYJ0l0" title="STEPSS Episode 3: Helios in Depth" loading="lazy" allowfullscreen allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture"></iframe></div>

## Load and Shunt Data

Load and shunt data are specified in an extended version of the BUS record:

```
BUS NAME VNOM PLOAD QLOAD BSHUNT QSHUNT ;
```

| Field | Description | Unit |
|-------|-------------|------|
| `NAME` | Bus name (max 8 characters) | |
| `VNOM` | Nominal voltage | kV |
| `PLOAD` | Total active power load (positive = consumed) | MW |
| `QLOAD` | Total reactive power load (positive = consumed) | Mvar |
| `BSHUNT` | Nominal reactive power of constant-susceptance shunt: the reactive power produced under the nominal voltage of the bus (positive = capacitor, negative = reactor) | Mvar |
| `QSHUNT` | Reactive power of constant-power shunt (positive = capacitor) | Mvar |

If no load is connected to the bus, set PLOAD and QLOAD to zero. If no shunt is connected, set BSHUNT and QSHUNT to zero. `QSHUNT` is optional: a five-field BUS record is accepted and QSHUNT defaults to zero.

The total reactive power $Q$ produced by both shunt components:

$$
Q = \text{BSHUNT} \cdot \left(\frac{V}{V_{nom}}\right)^2 + \text{QSHUNT}
$$

:::note
The PLOAD, QLOAD, BSHUNT, and QSHUNT fields are **ignored by RAMSES**.
:::

## Generator Data

```
GENER NAME BUS P Q VIMP SNOM QMIN QMAX BR ;
```

| Field | Description | Unit |
|-------|-------------|------|
| `NAME` | Generator name (max 20 characters) | |
| `BUS` | Connection bus name | |
| `P` | Active power produced | MW |
| `Q` | Reactive power produced (ignored if VIMP ≠ 0) | Mvar |
| `VIMP` | Imposed voltage (0 = PQ bus, nonzero = PV bus) | pu |
| `SNOM` | Nominal apparent power | MVA |
| `QMIN` | Lower reactive power limit | Mvar |
| `QMAX` | Upper reactive power limit | Mvar |
| `BR` | Breaker status (0 = open) | |

For PV buses, if the upper reactive power limit QMAX is exceeded, the bus switches to PQ type with QMAX enforced, and Newton iterations continue. If subsequently the bus voltage rises above VIMP, the bus switches back to PV type. Similarly, if QMIN is exceeded, the bus switches to PQ type with QMIN enforced; it switches back to PV if the voltage subsequently drops below VIMP.

QMIN and QMAX are used only if VIMP is nonzero (PV bus).

In Python, [`write_dump()`](/python/helios/) saves the solved case as a data file that can be edited and solved again. Its GENER records contain the solved P and Q, and the VIMP of the original data, so each generator keeps its type (PV or PQ). A PV generator that ended at QMIN or QMAX is also written with its original VIMP.

An extended variant with active power limits and a participation factor exists:

```
GENER NAME BUS P Q VIMP SNOM QMIN QMAX PMIN PMAX PART BR ;
```

| Field | Description | Unit |
|-------|-------------|------|
| `PMIN` | Minimum active power the generator can produce | MW |
| `PMAX` | Maximum active power the generator can produce | MW |
| `PART` | Participation factor used when redistributing an active power imbalance | |

`PMIN` and `PMAX` are applied in two cases:

- Before the computation, a `P` outside the limits is set to the nearest limit. The slack generator is exempt by default; see `$PLIM` in [Computation Control Parameters](#computation-control-parameters).
- When generation is redistributed after a change of the system or a contingency, the generators share the imbalance in proportion to `PART`, within these limits.

They are not checked during the Newton iterations, so the solved power of the slack generator can be outside its limits.

In both forms, an extra bus name between `BUS` and `P` is accepted and ignored.

Only one generator is allowed per bus.

A disconnected generator (`BR` = 0) produces no power.

:::note
A generator producing constant active and reactive powers can be modeled as a negative load using the BUS record (negative PLOAD/QLOAD) without a GENER record.
:::

## Slack Bus

The slack bus is **mandatory**. Its generator balances the active power of the network, losses included.

A PV-type generator must be connected to the slack bus. Its voltage magnitude (from the GENER record) is imposed, and the voltage phase angle is set to zero.

```
SLACK NAME ;
```

| Field | Description |
|-------|-------------|
| `NAME` | Bus name (max 8 characters) |

A SLACK record may appear once per AC island, where an island is a set of AC buses joined by in-service branches; two SLACK records in one island are an error. At least one SLACK record is required. Each slack generator balances its own island, and the global power balance reports the sum of all slack generators.

An island without a SLACK takes as its reference the first in-service [AC/DC converter](#acdc-converters-acdc) on it, in record order, with `VAC` given; that converter must have `VDC` `*`, and the log names it. Islands with neither a SLACK nor such a converter are ignored with a warning. Only islands with a reference, and the DC grids their converters energise, are solved.

## Static Var Compensators (SVC)

The SVC record can represent any component that controls voltage with a droop. It has no active power losses.

The SVC is modeled with a controllable susceptance $B$ at a controlled bus $i$, regulating the voltage at a monitored bus $j$:

<img src="/images/SVC.svg" alt="SVC model" style="width:60%" />

$$
I_{Qi} = G(V_j^o - V_j) V_i \quad \text{(voltage control)}
$$

$$
I_{Qi} = B_{max} V_i \quad \text{(upper limit)} \quad\quad I_{Qi} = B_{min} V_i \quad \text{(lower limit)}
$$

### Data Format

```
SVC NAME CON_BUS MON_BUS V0 Q0 SNOM BMAX BMIN G BR ;
```

| Field | Description | Unit |
|-------|-------------|------|
| `NAME` | SVC name (max 20 characters) | |
| `CON_BUS` | Controlled bus where the susceptance $B$ is varied (max 8 characters) | |
| `MON_BUS` | Monitored bus whose voltage is regulated (max 8 characters) | |
| `V0` | Voltage setpoint $V_j^o$ (0 = constant power mode with $P=0$, $Q=Q0$, no limits tested) | pu |
| `Q0` | Reactive power setpoint (ignored if V0 ≠ 0) | Mvar |
| `SNOM` | Nominal reactive power | Mvar |
| `BMAX` | Maximal nominal reactive power: reactive power produced under $V_i = 1$ pu when $B = B_{max}$ | Mvar |
| `BMIN` | Minimal nominal reactive power: reactive power produced under $V_i = 1$ pu when $B = B_{min}$ | Mvar |
| `G` | Gain, in pu on the ($V_B$, SNOM) base, where $V_B$ is the nominal voltage at the controlled bus | pu |
| `BR` | Breaker status (0 = open, other = closed) | |

It is common for BMAX to be positive and BMIN negative, but other combinations are allowed.

For SVCs with nonzero V0, the voltage control equation is solved initially. If the susceptance upper limit BMAX is exceeded, the limit is enforced and Newton iterations continue. The SVC reverts to voltage control when $G(V_j^o - V_j) < B_{max}$. Similarly, if BMIN is exceeded, the lower limit is enforced; the SVC reverts when $G(V_j^o - V_j) > B_{min}$.

Only one SVC is allowed per bus. It is not allowed to connect both a generator and an SVC to the same bus.

RAMSES ignores the SVC record. For the dynamic simulation, represent the SVC with an injector such as [`SVC_GENERIC1`](/models/injectors/compensation-measurement/#svc_generic1-generic-static-var-compensator).

## AC/DC Converters (ACDC)

Helios solves the AC network together with one or more DC grids, made of [DC buses](/user-guide/network/#dc-buses) and [DC lines](/user-guide/network/#dc-lines-and-cables). The `ACDC` record describes a voltage-source converter between an AC bus and a DC bus, with optional DC voltage droop, quadratic converter losses and a converter station.

The AC bus of the record is the point of common coupling (PCC), where the AC set-points apply. Without a station the converter sits directly at the PCC. With a station, a transformer ($R_{TF} + jX_{TF}$) runs from the PCC to a filter node carrying the filter susceptance $B_F$, and a phase reactor ($R_C + jX_C$) runs from the filter node to the converter node, whose voltage is $V_c$ and whose power into the converter is $P_c + jQ_c$. The converter losses are between the converter node and the DC bus.

### Data Format

The record always carries all 26 fields. A `*` marks a field that is free or absent; what `*` means differs per field and is given in the last column.

```
ACDC NAME ACBUS DCBUS PAC QAC VAC PDC VDC EFF QMIN QMAX KDROOP DVDB PMIN PMAX LOSSA LOSSB LOSSCR LOSSCI KVC RTF XTF BF RC XC BR ;
```

| Field | Description | Unit | `*` means |
|-------|-------------|------|-----------|
| `NAME` | Converter name, unique | | required |
| `ACBUS` | AC bus (a BUS record), the PCC | | required |
| `DCBUS` | DC bus (a BUSDC record) | | required |
| `PAC` | Active power drawn from the AC grid at the PCC, positive when rectifying | MW | free |
| `QAC` | Reactive power injected into the AC grid at the PCC | Mvar | 0 when fixed |
| `VAC` | AC voltage set-point at the PCC | pu | no AC voltage control |
| `PDC` | Active power delivered into the DC bus, positive when rectifying; for a droop converter, the power set-point $P_{SET}$ | MW | free |
| `VDC` | DC voltage set-point; for a droop converter, the voltage set-point $V_{SET}$ | pu | no DC voltage control |
| `EFF` | Efficiency, $0 < \text{EFF} \le 1$ | pu | use the `LOSS` fields |
| `QMIN` | Lower reactive limit at the PCC, used with `VAC` | Mvar | no lower limit |
| `QMAX` | Upper reactive limit at the PCC, used with `VAC` | Mvar | no upper limit |
| `KDROOP` | Droop gain, MW of `PDC` change per pu of DC voltage, > 0 | MW/pu | no droop |
| `DVDB` | Symmetric deadband around `VDC`, ≥ 0 | pu | 0 |
| `PMIN` | Lower `PDC` limit of a droop converter | MW | no lower limit |
| `PMAX` | Upper `PDC` limit of a droop converter | MW | no upper limit |
| `LOSSA` | Constant loss | MW | use `EFF` |
| `LOSSB` | Linear loss coefficient, multiplies the converter current | kV | use `EFF` |
| `LOSSCR` | Quadratic loss coefficient when the converter is physically rectifying, multiplies the current squared | Ω | use `EFF` |
| `LOSSCI` | Quadratic loss coefficient when inverting | Ω | use `EFF` |
| `KVC` | Converter-side line voltage base for the loss current, > 0 | kV | VNOM of `ACBUS` |
| `RTF` | Station transformer resistance, PCC to filter node | pu | 0 (absent) |
| `XTF` | Station transformer reactance | pu | 0 (absent) |
| `BF` | Filter susceptance at the filter node, capacitive positive | pu | 0 (absent) |
| `RC` | Phase reactor resistance, filter node to converter node | pu | 0 (absent) |
| `XC` | Phase reactor reactance | pu | 0 (absent) |
| `BR` | Status (1 = in service, 0 = out of service) | | required |

Powers are divided by `$SBASE`. The station impedances and `BF` are in pu on `$SBASE` and the VNOM of `ACBUS`. With every station field `*`, the converter node is the PCC.

### Control Modes

The given fields select how the converter behaves on each side.

**AC side**, from `VAC`:

- `VAC` `*`: `QAC` is fixed (PQ).
- `VAC` given: the PCC is a PV bus and `QAC` floats between `QMIN` and `QMAX`; a `*` in either limit leaves that side unbounded. `QMIN` greater than `QMAX` is an error.

**DC side**, from `VDC` and `KDROOP`:

- Both `*`: **fixed power**. One of `PAC` and `PDC` is given and the other follows.
- `VDC` given, `KDROOP` `*`: **constant DC voltage**. The DC bus is held at `VDC` and the power floats; any `PAC` or `PDC` given is only a starting guess. This converter is the DC slack of its grid.
- `VDC` and `KDROOP` given: **droop**. `PDC` (as $P_{SET}$) must be given, and the power follows the DC voltage.

A droop converter follows

$$
P_{DC} = P_{SET} - K_{DROOP}\, d(V_{DC} - V_{SET})
$$

where the deadband function $d(x)$ is $0$ for $|x| \le \text{DVDB}$, $x - \text{DVDB}$ above it and $x + \text{DVDB}$ below it. At `PMIN` or `PMAX` the converter holds that power.

The DC-side fields are refused when they do not form one of these modes: `KDROOP` with `VDC` `*`; `DVDB`, `PMIN` or `PMAX` without `KDROOP`; `PMIN` greater than `PMAX`; `KDROOP` ≤ 0; `DVDB` < 0; and a droop converter with `PDC` `*`.

### Losses

The coupling between the converter node and the DC bus takes exactly one of two forms. Any other combination of `EFF` and the four `LOSS` fields (both, neither, or only some of the four `LOSS` fields) is an error naming the record.

**Efficiency only**: `EFF` given and all four `LOSS` fields `*`. With $P_c$ the power flowing into the converter at the converter node, rectifying $P_{DC} = \text{EFF}\cdot P_c$ and inverting $P_c = \text{EFF}\cdot P_{DC}$.

**Quadratic losses**: `LOSSA`, `LOSSB`, `LOSSCR` and `LOSSCI` all given and `EFF` `*`:

$$
P_c - P_{DC} = \text{LOSSA} + \text{LOSSB}\cdot I + \text{LOSSC}\cdot I^2, \qquad I = \frac{|S_c|}{\sqrt{3}\,|V_c|\,\text{KVC}} \ \text{(kA)}
$$

where `LOSSC` is `LOSSCR` when the converter is physically rectifying ($P_c > 0$) and `LOSSCI` when it is inverting.

A converter whose `PAC` is free (fixed `PDC`, constant DC voltage or droop) can deliver at most a certain `PDC`: beyond it the losses grow faster than the power. A solve that ends with a converter asked for more stops with the status `CONVERTER_INFEASIBLE` (see [Solver Outcomes](#solver-outcomes)).

### Which Powers to Give

**Efficiency-only converter without a station, fixed power** (`VDC` `*`): `PAC`, `PDC` and `EFF` form a triplet, and two of the three must be given; the third is filled in from rectifying $P_{DC} = \text{EFF}\cdot P_{AC}$ or inverting $P_{AC} = \text{EFF}\cdot P_{DC}$.

- With both powers given, the direction follows their sign (zero counts as rectifying), the two must not have opposite signs, and the smaller magnitude must be the one leaving the converter, which fixes `EFF`.
- With all three given, the efficiency the two powers imply must match `EFF` within $10^{-4}$, or the record is refused.
- A record with only one of the three is refused.
- `PAC` and `PDC` both zero with `EFF` `*` is accepted with `EFF` = 1. Exactly one of them zero with `EFF` `*` is refused, since the efficiency cannot be determined.

**Efficiency-only converter with `VDC` given**: the solver finds the power. `EFF` must be given, unless `PAC` and `PDC` are both given and non-zero, in which case their ratio fixes it. `PAC` and `PDC` both zero with `EFF` `*` is refused.

**Converter with `LOSS` fields or a station**: `EFF` is never derived from `PAC` and `PDC`, and their signs and ratio are not checked.

- A free-power converter (constant DC voltage, droop, or the reference of its AC island) takes `PAC` and `PDC` as starting guesses only, with any values and signs. A droop converter's `PDC` is still its $P_{SET}$.
- A fixed-power converter takes exactly one of `PAC` and `PDC` as its set-point; the other follows through the station and the losses. Giving both is an error, except for a converter with `VAC` given and `VDC` `*` that becomes the reference of its AC island.
- With a station and no `LOSS` fields, `EFF` must be given, and it relates `PDC` to the converter-node power $P_c$, not to `PAC`.

A converter with `VAC` given and `VDC` `*` may leave both `PAC` and `PDC` as `*` when it becomes the reference of its AC island: its power then balances the island. If it does not become the reference, the record is refused, because nothing else fixes its power.

### DC Grids and AC Islands

- **Every DC grid needs at least one in-service converter with `VDC` given**, constant voltage or droop. Two constant-voltage converters on one DC bus are refused; two droop converters on one DC bus are allowed.
- A DC bus carries no equipment of its own: a SLACK, GENER or SVC on a DC bus is an error. Power enters and leaves a DC grid only through ACDC converters. LFRESV on a DC bus sets the voltage magnitude and ignores the angle.
- `VAC` is refused on a bus whose voltage something else already holds: the slack bus, a bus with an in-service PV generator, a bus whose voltage an SVC controls, or a bus where another converter sets `VAC`.
- A converter with `VAC` given can be the **reference of an AC island** that has no SLACK record (see [Slack Bus](#slack-bus)). Such a converter must not also hold the DC voltage, so a converter with `VDC` given, constant or droop, cannot be an island reference, and a droop converter that would become one is refused.

### Converter Results

In Python, [`get_converter_info()`](/python/helios/#acdc-converters) gives the results of each converter: `PAC`, `QAC` and `PDC`, the voltage $V_c$ and the powers $P_c$ and $Q_c$ at the converter node, the station loss $P_{AC} - P_c$ and the converter loss $P_c - P_{DC}$. Its `mode` shows how the power of the converter is set:

| Mode | Meaning |
|------|---------|
| `PQ` | Fixed power, fixed `QAC` |
| `PV` | Fixed power, `VAC` given |
| `VDC` | Constant DC voltage |
| `REF` | Reference of its AC island |
| `DROOP` | Droop converter on its law, inside or outside its deadband |
| `LIMIT` | Droop converter held at `PMIN` or `PMAX` |

In a case saved with `write_dump()`, constant-voltage converters and island references have their solved `PAC` and `PDC`, which are starting guesses when the file is solved again. A droop converter keeps its set-point $P_{SET}$ in `PDC`.

### Solver Outcomes

Two outcomes are specific to AC-DC cases. Both end the solve as not converged and print a message naming the element:

| Status | Cause | Message |
|--------|-------|---------|
| `NO_DC_REGULATION` | A DC grid has no converter regulating its voltage: no constant-voltage converter, and every droop converter is inside its deadband or at `PMIN` or `PMAX` | `the DC grid containing BUSDC '<name>' has no converter regulating its voltage` |
| `CONVERTER_INFEASIBLE` | A converter cannot deliver the `PDC` it must through its losses and station, or converters whose powers are not fixed form a ring in which each power depends on the others | `ACDC '<name>' cannot deliver PDC = <p> MW: its losses and station allow at most <pmax> MW at the PCC voltage reached` (for the first cause) |

STEPSS GUI shows the status and the message in the Power Flow Simulation pane; from Python they are `pf.solver_status` and `pf.last_error`, see [AC/DC Converters](/python/helios/#acdc-converters).

### Example

The DC link of `case5_ptp`, one of the [MatACDC benchmark cases](/test-systems/#power-flow-benchmarks): converter `C1` at AC bus `2` draws 60 MW from the AC grid and injects -40 Mvar, while `C2` at AC bus `3` holds the DC voltage at 1 pu and the voltage of its PCC at 1 pu, starting from a `PAC` guess of 0. Both use quadratic losses and a station.

```
BUSDC D1 345 ;
BUSDC D2 345 ;
LINE LD1-2 D1 D2 61.893 0. 0. 0. 1 ;
ACDC C1 2 D1 60 -40 * * * * * * * * * * 1.103 0.887 4.371 2.885 345 0.0015 0.1121 0.0887 0.0001 0.16428 1 ;
ACDC C2 3 D2 0 * 1 * 1 * * * * * * * 1.103 0.887 4.371 2.885 345 0.0015 0.1121 0.0887 0.0001 0.16428 1 ;
```

### Importing MatACDC Cases

A MatACDC case maps onto the ACDC record field by field:

- `rtf xtf bf rc xc` go to `RTF XTF BF RC XC`, multiplied by `baseMVA/baseMVAac` (1 in the four published cases). `basekVac` goes to `KVC`, and `LossA LossB` to `LOSSA LOSSB`.
- `LossCrec` goes to `LOSSCI` and `LossCinv` to `LOSSCR`. The two are swapped because MatACDC uses `LossCrec` when the converter injects power into the AC grid, which is inverter operation.
- `P_g` and `Q_g` are injections into the AC grid, so `PAC = -P_g` and `QAC = Q_g`; `Vtar` goes to `VAC`.
- A DC slack converter holds `VDC` at the `busdc` voltage. A droop converter takes `KDROOP = 1/DROOP` (MatACDC's unit is pu of voltage per MW), `PDC = -Pdcset`, `VDC = Vdcset` and `DVDB = dVdcset`.
- A PV converter on a bus with a PV generator becomes fixed `QAC = 0`, as in MatACDC.
- BUSDC `VNOM` is MatACDC's `basekVdc`. With `pol = 2` a DC line's `R` is `r * basekVdc^2 / baseMVAdc` Ω; with `pol = 1` it is twice that.

## Transformer Ratio Adjustment for Voltage Control

The ratio of a designated transformer can be adjusted to bring a controlled voltage inside a deadband $[V_{des} - \epsilon,\; V_{des} + \epsilon]$, where $V_{des}$ is the desired voltage and $\epsilon$ is the tolerance.

The ratio is changed in **discrete steps** between a minimum and maximum value. During computation, the ratio is changed by one step at a time, after which Newton iterations run until convergence. The process repeats until the controlled voltage falls in the deadband. When multiple transformers are adjusted, some may reach their deadbands before others.

### Via TRFO Record

The controlled bus is `CONBUS` in the TRFO record. This must be one of the two ending buses of the transformer. An empty or blank string **enclosed within quotes** indicates that the transformer ratio is not to be adjusted; in this case, dummy values must still be provided for the remaining fields.

The ratio corresponding to tap position $p$ ($1 \le p \le \text{NBPOS}$):

$$
n = \frac{\text{NFIRST}}{100} + \frac{p-1}{\text{NBPOS}-1} \cdot \frac{\text{NLAST} - \text{NFIRST}}{100}
$$

The initial ratio from the `N` field of the TRFO record is adjusted to the nearest tap position before starting the power flow computation.

Relevant fields in the TRFO record:

| Field | Description | Unit |
|-------|-------------|------|
| `NFIRST` | Ratio at first tap position (lower bound) | % |
| `NLAST` | Ratio at last tap position (upper bound) | % |
| `NBPOS` | Total number of tap positions (including first and last) | |
| `TOLV` | Voltage tolerance $\epsilon$ | pu |
| `VDES` | Desired voltage $V_{des}$ | pu |

### Via LTC-V Record

The ratio adjustment can also be given in a separate LTC-V record. Use it for a transformer defined with a TRANSFO record.

```
LTC-V NAME CON_BUS NFIRST NLAST NBPOS TOLV VDES ;
```

| Field | Description | Unit |
|-------|-------------|------|
| `NAME` | Name of the controlled transformer (max 20 characters) | |
| `CON_BUS` | Controlled bus (max 8 characters) | |
| `NFIRST` | Ratio at first tap position (lower bound) | % |
| `NLAST` | Ratio at last tap position (upper bound) | % |
| `NBPOS` | Total number of tap positions (including first and last) | |
| `TOLV` | Voltage tolerance $\epsilon$ | pu |
| `VDES` | Desired voltage $V_{des}$ | pu |

A transformer can be controlled by a **single tap changer only**. The LTC-V record can also be associated with a TRFO record, provided that no adjustment is specified in the TRFO record itself.

The record has exactly seven fields.

## Phase-Shifting Transformer Adjustment (PSHIFT-P)

The phase angle of a transformer can be adjusted to bring the active power flow in a monitored branch inside a deadband $[P_{des} - \epsilon,\; P_{des} + \epsilon]$. The adjustment mechanism is similar to the in-phase ratio adjustment described above.

```
PSHIFT-P CONTRFO MONBRANCH PHAFIRST PHALAST NBPOS SIGN PDES TOLP ;
```

| Field | Description | Unit |
|-------|-------------|------|
| `CONTRFO` | Name of the transformer whose phase angle is adjusted (max 20 characters, defined in a TRFO or TRANSFO record). If the transformer does not exist, the record is ignored with a warning | |
| `MONBRANCH` | Name of the branch where active power $P$ is monitored (max 20 characters, defined in a LINE, TRFO, or TRANSFO record). $P$ is the active power leaving the first bus of the branch record | |
| `PHAFIRST` | Phase angle $\phi$ at first tap position (lower bound) | degrees |
| `PHALAST` | Phase angle $\phi$ at last tap position (upper bound) | degrees |
| `NBPOS` | Number of tap positions | |
| `SIGN` | Direction indicator: `1` means $\phi$ must increase to increase power flow; `-1` means it must decrease. Any other value is an error | |
| `PDES` | Desired active power flow | MW |
| `TOLP` | Tolerance $\epsilon$ | MW |

The phase angle $\phi$ at tap position $p$ ($1 \le p \le \text{NBPOS}$) is:

$$
\phi = \text{PHAFIRST} + \frac{p-1}{\text{NBPOS}-1}(\text{PHALAST} - \text{PHAFIRST})
$$

The initial phase angle from the `PHI` field of the TRANSFO record is adjusted to the nearest tap position before starting the power flow computation.

Helios also computes in which direction the phase angle must move. If the result is opposite to SIGN, Helios uses its own result.

Only one PSHIFT-P record per transformer is allowed. The PSHIFT-P record is intended for use with a TRANSFO record, but can also be used with a TRFO record (in which case the angle is initialized to zero).

A transformer cannot be controlled by both an LTC-V and a PSHIFT-P record.

If the reactance or the ratio changes with the tap position, add the data of each position to the record:

```
PSHIFT-P CONTRFO MONBRANCH PHAFIRST PHALAST NBPOS SIGN PDES TOLP 0 0
         POS1 X1 N1 PHI1
         POS2 X2 N2 PHI2 ... ;
```

The two fields after `TOLP` are not used, but must be present. Each group of four fields gives a tap position, the reactance (%), the ratio (%) and the phase angle (degrees). Give at least two groups, in increasing order of position, starting with position 1. Values between two given positions are interpolated. `PHAFIRST`, `PHALAST` and `NBPOS` are then not used.

:::caution[Records that are not supported]
`PSHIFT-I` and `TURLIM` are not supported and are rejected with an error. For active power limits, use the 12/13-field GENER variant above, which carries PMIN, PMAX and PART.

Records that are not part of the power-flow format at all (`SYNC_MACH`, `INJEC`, `DCTL`, and the rest of the dynamic data) are skipped with a warning, so a combined data file can be handed to the power flow unchanged.
:::

## Zone and Cut Aggregation

Two optional records group equipment for reporting. They do not affect the solution.

```
BUSPART ZONE_NAME BUS_NAME PARTP PARTQ ;
```

| Field | Description |
|-------|-------------|
| `ZONE_NAME` | Zone name; the zone is created on first use |
| `BUS_NAME` | Bus to include in the zone (max 8 characters) |
| `PARTP` | Active power participation weight of this bus in the zone |
| `PARTQ` | Reactive power participation weight of this bus in the zone |

In Python, `change_zone_load()` and `change_zone_generation()` change the load or the generation of a zone, shared among its buses with these weights. A record with an unknown bus name is skipped.

```
BRAPART CUT_NAME BRANCH_NAME BUS_NAME SIGN ;
```

| Field | Description |
|-------|-------------|
| `CUT_NAME` | Cut name; the cut is created on first use |
| `BRANCH_NAME` | Branch to include in the cut (max 20 characters) |
| `BUS_NAME` | One endpoint of the branch, fixing the direction of the flow that is summed |
| `SIGN` | `+1` or `-1`, applied to that branch's contribution |

The power through the cut is the sum of its branch flows, with their signs. In Python, `get_cut_flow()` returns it.

## Bus Voltages: Initial Values and Results (LFRESV)

On output, the power flow produces a file with the computed bus voltage magnitudes and phase angles. These are stored in LFRESV records. The syntax is:

```
LFRESV BUS MODV PHASV ;
```

| Field | Description | Unit |
|-------|-------------|------|
| `BUS` | Bus name (max 8 characters) | |
| `MODV` | Voltage magnitude | pu |
| `PHASV` | Voltage phase angle, referenced to slack bus | radians |

If the input data contain LFRESV records, the Newton iterations start from these voltages. Without them, PQ buses start at 1 pu and PV buses at the voltage of their generator, all with zero angle.

To check that a set of LFRESV records belongs to a network, solve the power flow with both. It converges without iterations if they match and no generator is at a reactive limit. With a generator at a limit, it takes a few iterations.

RAMSES starts the dynamic simulation from the voltages in the LFRESV records.

:::note
The exported operating-point file (**Add Helios results to data** in the GUI, `write_voltrat()` in the API) contains one LFRESV record per bus and one TRANSFO record per in-service LTC transformer, with its *solved* ratio. Give this file to RAMSES after the network file: each TRANSFO record then replaces the parameters of the transformer of the same name, whether the network file defines it with a TRANSFO or a TRFO record (see [Transformers](/user-guide/network/#transformers)).

A hand-maintained operating-point file with TRFO records (e.g. `volt_rat_B.dat` of the Nordic test system) is used differently. A TRFO record cannot be repeated, so such a file takes the place of the TRFO records of the network file and cannot be added to them. RAMSES ignores the tap-changer fields of a TRFO record. To move the taps during the simulation, add a [DCTL LTC](/models/discrete-controllers/tap-changers/#ltc-load-tap-changer-standard) record to the dynamic data.
:::

## Computation Control Parameters

The power flow uses Newton-Raphson iterations to solve the power flow equations. Convergence is achieved when both the active and reactive power mismatches fall below specified thresholds, all transformer ratio and phase-shift controls are satisfied, and all generators and SVCs are within their reactive limits.

Three convergence indices are used:
- $\epsilon_P$: largest absolute mismatch of the active power equations
- $\epsilon_Q$: largest absolute mismatch of the reactive power equations
- $\epsilon_S$: largest apparent power mismatch, compared with `$MISQLIM`, `$MISBLOC` and `$MISADJ` below

The following records control the computation. Each record starts with `$` and has a single numeric field; any other number of fields is an error. An unknown `$` record is ignored without a message.

| Parameter | Default | Unit | Description |
|-----------|---------|------|-------------|
| `$SBASE` | 100 | MVA | System base power (on which pu values are expressed) |
| `$TOLAC` | 0.1 | MW | Convergence tolerance on active power mismatch ($\epsilon_P$) |
| `$TOLREAC` | 0.1 | Mvar | Convergence tolerance on reactive power mismatch ($\epsilon_Q$) |
| `$NBITMA` | 20 | | Maximum number of Newton iterations |
| `$MISQLIM` | 20 | MVA | Apparent power mismatch threshold below which generator/SVC reactive limits are checked and enforced (set to 0 to skip) |
| `$MISBLOC` | 10 | MVA | Apparent power mismatch threshold below which a faster factorization of the Jacobian is used. It affects the computing time only |
| `$MISADJ` | 10 | MVA | Apparent power mismatch threshold below which transformer ratios and phase shifts are adjusted (set to 0 to skip) |
| `$DIVDET` | 0 | | Set to 1 to activate divergence detection; 0 to skip |
| `$PLIM` | 1 | | 1 = the `P` of the slack generator is not limited to PMIN and PMAX before the computation; 0 = it is limited, as for the other generators. Used only with GENER records that contain PMIN and PMAX |

With `$DIVDET` set to 1, divergence is detected when $\varphi(k) > 1.1\,\varphi(k-1)$, where:

$$\varphi(k) = \sqrt{\sum_i \left[(f_i - P_i^o)^2 + (g_i - Q_i^o)^2\right]}$$

measures the power mismatches of all buses $i$ at iteration $k$. $f_i$ and $g_i$ are the computed active and reactive power injections, and $P_i^o$ and $Q_i^o$ the specified ones. The test is suspended after a limit is enforced or a transformer ratio is changed.

## Run Outcome

Only a converged run gives a valid power-flow solution. A run that reaches the maximum number of iterations, diverges, meets a singular Jacobian or ends in one of the two [AC-DC outcomes](#solver-outcomes) may still have written results, but they are not a solution. STEPSS GUI reports the status in the Power Flow Simulation pane and in the status bar; from Python, `pf.converged` and `pf.solver_status` give it, and a data or usage error raises `HeliosError`, see [Power Flow with Helios](/python/helios/).

## Contingency Screening

Contingency screening re-solves the power flow once for each outage in a list and reports, for every outage, whether the post-contingency operating point stays within the voltage and loading limits you set. The list is either generated automatically (one outage per in-service branch, generator or SVC, see [Power Flow with Helios](/python/helios/#contingency-screening)) or read from a contingency file, described here.

### Contingency File

A contingency file is a plain-text file holding one or more contingency blocks. Each block has a name line, one or more actions, and a closing `end_contingency` line:

```
NAME
ACTION
ELEMENT
...
end_contingency
```

| Line | Content |
|------|---------|
| `NAME` | Free text naming the contingency, reported with its results. The first non-blank line of a block is its name |
| `ACTION` | One of the action codes in the table below, alone on its line. Codes are case-insensitive |
| `ELEMENT` | The name of the element the action applies to, alone on the line **directly after** the action code, written as in the data file but without quotes |
| `end_contingency` | Closes the block |

A block with several actions is an N-k contingency: all its actions are applied together before the power flow is solved. Blank lines between blocks and between actions are skipped, but the element name must follow its action code with no blank line in between.

| Action | Effect | Lines after the code |
|--------|--------|----------------------|
| `BT` | Branch trip: opens a branch defined by a `LINE`, `TRANSFO`, `TRFO`, `SWITCH` or `NRTP` record | Branch name |
| `GT` | Generator trip: disconnects a generator defined by a `GENER` record. The slack generator cannot be tripped | Generator name |
| `ST` | SVC trip: disconnects an SVC defined by an `SVC` record | SVC name |
| `HC` | Shunt change: adds a value to the `BSHUNT` field of a bus, so the change is a constant-susceptance shunt and its reactive power varies with the square of the voltage | Bus name, then the change in Mvar under nominal voltage (positive = capacitor, negative = reactor) on the following line |

`BT1` is also accepted and acts as `BT`; the line after its branch name is read and ignored.

**Example:** three contingencies for the [6-bus microgrid](https://github.com/SPS-L/stepss-6-bus-MG): a line outage, a generator outage, and a double outage of both with a 0.5 Mvar capacitor switched in at bus `B`.

```
Trip line B-C
BT
B-C
end_contingency

Trip generator F
GT
F
end_contingency

Trip line B-C and generator F, switch capacitor at B
BT
B-C
GT
F
HC
B
0.5
end_contingency
```

:::caution[Check the warnings after every run]
An element name that does not match any element of the network is skipped with a warning, and the contingency is still run without that action. A misspelt name therefore produces the base case, which is usually reported as accepted. An unknown action code is skipped in the same way. From Python, read `pf.last_error` after the run to see these warnings.
:::

### How Each Contingency Is Run

Every contingency starts from the operating point at which screening was launched, and the network is returned to that point when screening ends. For each contingency:

1. The actions of the block are applied.
2. Any part of the network left without a connection to a slack bus, or to a converter acting as the reference of an AC island (see [DC Grids and AC Islands](#dc-grids-and-ac-islands)), is removed for this contingency, and its buses are left out of the checks.
3. The active power lost with tripped generators and removed islands is redistributed over the generators that have a participation factor, in proportion to their `PART` and within their `PMIN`/`PMAX` limits (12/13-field `GENER` records, see [Generator Data](#generator-data)).
4. The power flow is solved, starting from the base-case voltages and transformer ratios.
5. The solution is checked against the limits, and every violation is listed.

| Check | Violation when |
|-------|----------------|
| Voltage band | A bus voltage is below the minimum or above the maximum voltage (pu) |
| Voltage drop | A bus voltage has dropped from its base-case value by at least the maximum drop (pu) |
| Branch loading | The apparent power at either end of a branch exceeds the given percentage of its `SNOM`. Branches with no `SNOM` are not checked |

A contingency is **accepted** when its power flow converges with no violation, and **refused** otherwise. A contingency whose power flow does not converge is refused and reported as diverged.

In Python, the contingency file is passed to `pf.run_contingencies(file=...)`, together with the limits; see [Power Flow with Helios](/python/helios/#contingency-screening). STEPSS GUI does not offer contingency screening.

## Record Sharing Between Power Flow and RAMSES

The following table summarises which records are used by the power flow and by RAMSES respectively.

| Record | Power flow | RAMSES |
|--------|-----|--------|
| BUS | All 6 fields (QSHUNT optional) | First 2 fields (NAME, VNOM) |
| BUSDC | All fields | All fields |
| LINE | All fields, [first breaker field](/user-guide/network/#branches-open-at-one-end) only | All fields |
| SWITCH | All fields | All fields |
| NRTP | All fields, [one breaker field](/user-guide/network/#branches-open-at-one-end) only; a second is refused | All fields |
| TRANSFO | All fields, [first breaker field](/user-guide/network/#branches-open-at-one-end) only | All fields |
| TRFO | All fields | Fields 1 to 9 and 15 only |
| SHUNT | Ignored | All fields |
| GENER | All fields | Bus name only, for the [warning about automatic loads](/user-guide/dynamic-models/#impedance-loads) |
| SVC | All fields | Ignored |
| ACDC | All fields | Ignored |
| SLACK | All fields | Ignored |
| LFRESV | Input: initial values; Output: solution | Input: initial values for RAMSES |
| LTC-V | Used | Ignored |
| PSHIFT-P | Used | Ignored |
| BUSPART, BRAPART | Used for reporting | Ignored |

## Annotated One-line Diagram

Helios can write the results of a solved case on an SVG drawing of the network.

A **template** is an SVG file with placeholder codes typed into its text elements as plain text. You can draw it with any SVG editor. A placeholder is a code letter directly followed by its argument, with no space, so `%A` (bus voltage magnitude) applied to bus `E` is written `%AE`. A branch code takes the branch name and the bus end separated by a comma: `%D` (P flow) on branch `D-E` at its `E` end is `%DD-E,E`.

| Code | Argument | Value |
|---|---|---|
| `%A` | bus | voltage magnitude (pu) |
| `%B` | bus | voltage (kV) |
| `%C` | bus | angle (degrees) |
| `%D` | branch, bus | P flow at that bus end (MW) |
| `%E` | branch, bus | Q flow at that bus end (Mvar) |
| `%F` | branch | loading fraction |
| `%G` | generator | P (MW) |
| `%H` | bus | shunt Q (Mvar) |
| `%J` | transformer | tap position |
| `%K` | generator | Q (Mvar) |
| `%L` | SVC | Q (Mvar) |
| `%R` | bus | load P (MW) |
| `%S` | bus | load Q (Mvar) |
| `%T` | branch | breaker status, blank or `X` |
| `%U` | generator | breaker status, blank or `X` |

:::caution[Codes that are not supported]
`%I` and `%M` to `%Q` have no value: the word `unknown` appears in their place. The same word appears when the name in a placeholder is not in the case.
:::

In Python, `pf.write_diagram('template.svg', 'diagram.svg')` fills in the template; see [Power Flow with Helios](/python/helios/).

### In STEPSS GUI

Load the template in the one-line diagram field of the *System Data* tab. Each **Run power flow** then opens the diagram with the results in a new window, described under [The Interface](/gui/interface/#power-flow-simulation).

**Worked example:** [SPS-L/stepss-6-bus-MG](https://github.com/SPS-L/stepss-6-bus-MG), bundled in STEPSS GUI under *File > Open Examples*, contains the template `6bus.svg`. Open the example and press **Run power flow** to see the diagram with the solved voltages, angles and flows.

## Next Steps

- [Reference Frames & Initialization](/user-guide/reference-frames/), Understand how RAMSES initializes from the power flow solution
- [Dynamic Data Records](/user-guide/dynamic-models/), Define synchronous machines, injectors, and controllers
