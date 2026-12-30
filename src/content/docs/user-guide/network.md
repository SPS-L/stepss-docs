---
title: Network Modeling
description: Buses, lines, cables, transformers, switches, and shunts
---

The network model includes buses, lines, cables, transformers, switches, and shunts.

## Buses

In dynamic simulations with RAMSES, the only parameter associated with a bus is its **nominal voltage** (RMS line-to-line voltage), used as base voltage for per-unit conversions.

Two buses with different nominal voltages **cannot** be connected through lines or switches.

### Data Format

```
BUS NAME VNOM ;
```

| Field | Description |
|-------|-------------|
| `NAME` | Bus name (max 8 characters) |
| `VNOM` | Nominal voltage in kV |

Only one BUS record per bus is allowed. All buses must be declared before being referenced.

:::note
For power flow computations, an extended version of the BUS record with six fields is used (see [Power Flow](/user-guide/power-flow/)). When RAMSES encounters the extended format, only the first two fields are read.
:::

### DC Buses

A DC bus is declared with its own record. Its nominal voltage is the **pole-to-neutral** DC voltage, so the impedance base of a DC line is $Z_B = 2\,V_{NOM}^2/S_B$ instead of the $V_{NOM}^2/S_B$ of an AC line.

```
BUSDC NAME VNOM ;
```

| Field | Description | Unit |
|-------|-------------|------|
| `NAME` | Bus name, following the same rules as a BUS name | |
| `VNOM` | Nominal pole-to-neutral DC voltage | kV |

AC and DC buses share one set of names: a BUSDC record must not reuse the name of a BUS, and the reverse. A DC bus is joined to other DC buses by [DC lines](#dc-lines-and-cables), and to the AC network only through a converter: in the power flow an [`ACDC` record](/user-guide/power-flow/#acdc-converters-acdc), in RAMSES a converter model such as the DC side of [`HVDC_VSC`](/models/two-port-models/#hvdc_vsc-voltage-source-converter-hvdc).

In the power flow a DC bus has no load, shunt or angle, and carries no generator, SVC or SLACK: power enters and leaves a DC grid only through ACDC converters, and each DC grid needs one converter regulating its voltage (see [DC Grids and AC Islands](/user-guide/power-flow/#dc-grids-and-ac-islands)).

## Lines and Cables

### Modeling

Lines and cables use the same **pi-equivalent** model with series resistance $R$, series reactance $X$, and half-shunt susceptance $\omega C/2$. Shunt conductances are neglected.

<img src="/images/netw-line.svg" alt="Pi-equivalent of lines and cables" style="width:60%" />

Under the phasor approximation, **series capacitors** can also be modeled with this pi-equivalent by setting $R = 0$, $C = 0$, and $X$ to a negative value.

### Data Format

```
LINE NAME BUS1 BUS2 R X WC2 SNOM BR ;
```

| Field | Description | Unit |
|-------|-------------|------|
| `NAME` | Line name (max 20 characters) | |
| `BUS1` | First bus name | |
| `BUS2` | Second bus name | |
| `R` | Series resistance | Ω |
| `X` | Series reactance | Ω |
| `WC2` | Half shunt susceptance $\omega C/2$ | μS |
| `SNOM` | Nominal apparent power, used to display line loading or in user-defined models (0 = infinite) | MVA |
| `BR` | Breaker status (0 = open, other = closed), or two fields for the BUS1 and BUS2 ends | |

Line orientation is arbitrary: BUS1 and BUS2 may be swapped. Only one LINE record per line is allowed.

Lines must not connect two buses with different nominal voltages.

:::note
To connect a line through a single end, see [Branches Open at One End](#branches-open-at-one-end).
:::

:::note
A line that is out of service in the data can be put into service during a dynamic simulation.
:::

### DC Lines and Cables

A LINE record whose two buses are both [DC buses](#dc-buses) is a DC line or cable. It uses the same record, but only the resistance enters the model: in DC steady state the series reactance and the shunt capacitance carry no current, so the branch is a conductance

$$
G = \frac{1}{R}, \qquad R \text{ in per unit on } Z_B = \frac{2\,V_{NOM}^2}{S_B}.
$$

`X` and `WC2` are ignored, and RAMSES writes `X and WC2 ignored in the DC network` to the log for each DC line where one of them is not zero. A resistance below the minimum series impedance is raised to it and logged as `resistance changed to`.

A LINE joining an AC bus to a DC bus is refused with the message `links an AC with a DC bus`.

The power flow uses the same model and also ignores `X` and `WC2`, with a warning. It requires `R` greater than zero (at least $10^{-9}$ pu) and does not apply the minimum series impedance of AC lines. A TRANSFO, TRFO or SWITCH between two DC buses is an error in the power flow, and so is any branch with one AC end and one DC end.

## Switches

A switch is a connection **without impedance** between two buses. It is modelled as a very short line with $R = 0$, $\omega C/2 = 0$, and $X$ set to a very small value. Thus it has no active power losses and negligible reactive power losses.

### Data Format

```
SWITCH NAME BUS1 BUS2 BR ;
```

| Field | Description |
|-------|-------------|
| `NAME` | Switch name (max 20 characters) |
| `BUS1` | First bus name (max 8 characters) |
| `BUS2` | Second bus name (max 8 characters) |
| `BR` | Status (0 = open, other = closed) |

Switch orientation is arbitrary: BUS1 and BUS2 may be swapped. Only one SWITCH record per switch is allowed.

Switches must not connect two buses with different nominal voltages.

A switch that is open in the data can be closed during a dynamic simulation.

## Transformers

### Modeling

Transformers are represented by a two-port model with:
- Series resistance $R$ (copper losses)
- Leakage reactance $X$
- Magnetizing susceptances $B_1$ and $B_2$ (negative values). Usually one of them is zero.
- Transformer ratio magnitude $n$ and phase angle $\phi$. A phase-shifting transformer is characterized by a nonzero value of $\phi$.

<img src="/images/netw-transfo.svg" alt="Two-port model of transformers" style="width:60%" />

Iron losses are neglected (no shunt resistance). $R$, $X$, $B_1$, and $B_2$ are specified on the "from" side.

### Base Conversions

#### Manufacturer Data Conversion

The values of $R$, $X$, $B_1$, and $B_2$ relate to the following characteristics from manufacturer data:

- $S_{nom}$: nominal apparent power
- $V_{N1}$ (resp. $V_{N2}$): nominal voltage on the "from" (resp. "to") side
- $R_{baseV_{N1}}$ (resp. $X_{baseV_{N1}}$): series resistance (resp. Leakage reactance) in per unit on the $(S_{nom}, V_{N1})$ base
- $B_{1\,baseV_{N1}}$ and $B_{2\,baseV_{N1}}$: shunt susceptances in per unit on the $(S_{nom}, V_{N1})$ base
- $V_{o1}$ and $V_{o2}$: open-circuit voltages corresponding to the transformer ratio (very often $V_{o1} = V_{N1}$ and $V_{o2} = V_{N2}$)

Let $V_{B1}$ and $V_{B2}$ be the nominal voltages of the "from" and "to" buses, as specified in their BUS records.

Parameters are specified in **percent** on the $(S_{nom}, V_{B1})$ base:

$$
R = 100 \cdot R_{baseV_{N1}} \left(\frac{V_{N1}}{V_{B1}}\right)^2 \quad\quad X = 100 \cdot X_{baseV_{N1}} \left(\frac{V_{N1}}{V_{B1}}\right)^2
$$

$$
B_1 = 100 \cdot B_{1\,baseV_{N1}} \left(\frac{V_{B1}}{V_{N1}}\right)^2 \quad\quad B_2 = 100 \cdot B_{2\,baseV_{N1}} \left(\frac{V_{B1}}{V_{N1}}\right)^2
$$

$$
n = 100 \cdot \frac{V_{o2} \cdot V_{B1}}{V_{o1} \cdot V_{B2}}
$$

### Data Format: Full Model (TRANSFO)

```
TRANSFO NAME FROMBUS TOBUS R X B1 B2 N PHI SNOM BR ;
```

| Field | Description | Unit |
|-------|-------------|------|
| `NAME` | Transformer name (max 20 characters) | |
| `FROMBUS` | "From" bus name | |
| `TOBUS` | "To" bus name | |
| `R` | Series resistance | % |
| `X` | Leakage reactance | % |
| `B1` | Shunt susceptance (from side) | % |
| `B2` | Shunt susceptance (to side) | % |
| `N` | Transformer ratio magnitude | % |
| `PHI` | Transformer ratio phase angle | degree |
| `SNOM` | Nominal apparent power (must not be zero) | MVA |
| `BR` | Breaker status (0 = open, other = closed), or two fields for the FROMBUS and TOBUS ends | |

A transformer is defined once, by one TRANSFO record or one TRFO record. RAMSES accepts one exception: a later TRANSFO record with the same name, the same FROMBUS and the same TOBUS replaces R, X, B1, B2, N, PHI, SNOM and BR of that transformer. The operating-point file exported by the power flow uses this to give the solved ratios to RAMSES. RAMSES refuses a repeated TRFO record, a TRANSFO record whose buses differ from those of the first definition or are swapped, and a TRANSFO record whose name belongs to a branch that is not a transformer.

:::caution
The power flow (Helios) has no such exception: it reads a repeated record as a second transformer in parallel. Do not load the exported operating-point file in the power flow together with the network file.
:::

:::caution
The orientation is **not arbitrary**: FROMBUS and TOBUS cannot be swapped.
:::

:::note
A transformer that is out of service in the data can be put into service during a dynamic simulation.
:::

:::note
To connect a transformer through a single end, see [Branches Open at One End](#branches-open-at-one-end).
:::

### Data Format: Combined Model (TRFO)

```
TRFO NAME FROMBUS TOBUS CONBUS R X B N SNOM NFIRST NLAST NBPOS TOLV VDES BR ;
```

This simplified model has $B_2 = 0$ and $\phi = 0$, and **combines the transformer model with load tap changer (LTC) data for the power flow** in a single record. The LTC fields (`CONBUS`, `NFIRST`, `NLAST`, `NBPOS`, `TOLV`, `VDES`) carry the information needed to adjust the transformer ratio during power flow computation. These fields are not used by RAMSES during dynamic simulation. The TRFO record cannot be used for phase-shifting transformers.

To control the transformer ratio during dynamic simulation, associate a [DCTL LTC](/models/discrete-controllers/tap-changers/#ltc-load-tap-changer-standard) controller with the transformer.

See [Power Flow](/user-guide/power-flow/) for details on ratio adjustment.

| Field | Description | Unit |
|-------|-------------|------|
| `NAME` | Transformer name (max 20 characters) | |
| `FROMBUS` | "From" bus name (max 8 characters) | |
| `TOBUS` | "To" bus name (max 8 characters) | |
| `CONBUS` | Controlled bus for power flow ratio adjustment (max 8 characters). Not used by RAMSES, but a dummy name must be provided | |
| `R` | Series resistance | % |
| `X` | Leakage reactance | % |
| `B` | Shunt susceptance (from side; $B_2 = 0$) | % |
| `N` | Transformer ratio magnitude | % |
| `SNOM` | Nominal apparent power (must not be zero) | MVA |
| `NFIRST` | Ratio at first tap position (lower bound), used by the power flow for ratio adjustment | % |
| `NLAST` | Ratio at last tap position (upper bound), used by the power flow for ratio adjustment | % |
| `NBPOS` | Number of tap positions (including first and last), used by the power flow for ratio adjustment | |
| `TOLV` | Voltage tolerance for tap adjustment, used by the power flow | pu |
| `VDES` | Desired controlled bus voltage, used by the power flow | pu |
| `BR` | Breaker status (0 = open/out of service, other = closed/in service) | |

## Non-Reciprocal Two-Ports

<img src="/images/netw-twop.svg" alt="A two-port connecting buses i and j" style="width:60%" />

A non-reciprocal two-port has a non-symmetric nodal admittance matrix:

$$
\mathbf{Y} = \begin{bmatrix}
(G_{si} + jB_{si}) + (G_{ij} + jB_{ij}) & -(G_{ij} + jB_{ij}) \\
-(G_{ji} + jB_{ji}) & (G_{ji} + jB_{ji}) + (G_{sj} + jB_{sj})
\end{bmatrix}
$$

with $G_{ij} \ne G_{ji}$ and $B_{ij} \ne B_{ji}$.

Typically, non-reciprocal two-ports are produced when reducing a network that includes phase-shifting transformers, to obtain an equivalent.

### Data Format

```
NRTP NAME FROMBUS TOBUS GIJ BIJ GJI BJI GSI BSI GSJ BSJ BR ;
```

| Field | Description |
|-------|-------------|
| `NAME` | Name of the two-port (max 20 characters) |
| `FROMBUS` | Name of bus $i$ (max 8 characters) |
| `TOBUS` | Name of bus $j$ (max 8 characters) |
| `GIJ` | Conductance from $i$ to $j$ (pu on nominal bus voltages and system base power) |
| `BIJ` | Susceptance from $i$ to $j$ (pu) |
| `GJI` | Conductance from $j$ to $i$ (pu) |
| `BJI` | Susceptance from $j$ to $i$ (pu) |
| `GSI` | Shunt conductance at bus $i$ (pu) |
| `BSI` | Shunt susceptance at bus $i$ (pu) |
| `GSJ` | Shunt conductance at bus $j$ (pu) |
| `BSJ` | Shunt susceptance at bus $j$ (pu) |
| `BR` | Breaker status (0 = open, other = closed), or two fields for the FROMBUS and TOBUS ends |

The orientation is **not arbitrary**: FROMBUS and TOBUS cannot be swapped. Only one NRTP record per two-port is allowed.

:::note
Parameters are in per unit on nominal bus voltages and system base power (default 100 MVA). The base power is set with `$SBASE` for the power flow and with `$S_BASE` for RAMSES. Give both the same value.
:::

:::note
A non-reciprocal two-port **can** connect buses with different nominal voltages (unlike lines and switches).
:::

:::note
A two-port that is out of service in the data can be put into service during a dynamic simulation.
:::

## Branches Open at One End

In RAMSES, the last field `BR` of a LINE, TRANSFO or NRTP record can be given as two fields, the breaker at the first bus and then the breaker at the second bus. This line is closed at bus 5 and open at bus 6:

```
LINE 5-6  5  6  1.3225  13.225  41.352  9999.  1 0 ;
```

With one field, the value holds for both ends. SWITCH and TRFO records take one field only.

No current flows at the open end, so the branch adds one admittance at the bus of its closed end. For a TRANSFO of ratio $n$ (pu) with series admittance $Y = 1/(R + jX)$, it is

$$
\begin{aligned}
\text{open at TOBUS:} \quad & jB_1 + \frac{Y \, jB_2}{Y + jB_2} \\
\text{open at FROMBUS:} \quad & \frac{1}{n^2} \left( jB_2 + \frac{Y \, jB_1}{Y + jB_1} \right)
\end{aligned}
$$

With $n = 1$ this is also the admittance of a LINE, where $B_1 = B_2 = \omega C/2$. For an NRTP it is

$$
\begin{aligned}
\text{open at TOBUS:} \quad & Y_{si} + \frac{Y_{ij} \, Y_{sj}}{Y_{ji} + Y_{sj}} \\
\text{open at FROMBUS:} \quad & Y_{sj} + \frac{Y_{ji} \, Y_{si}}{Y_{ij} + Y_{si}}
\end{aligned}
$$

with $Y_{ij} = G_{ij} + jB_{ij}$ and likewise for the other three.

:::caution
The power flow (Helios) does not model a branch open at one end. For a LINE or TRANSFO it uses the first breaker field for the whole branch and ignores the second without a message, so the line above is closed at both ends in the power flow. It refuses an NRTP record with two breaker fields.
:::

For a file used by both programs, add a bus at the open end, connect the branch to it and set a single `BR` to a nonzero value.

## Shunts

### Modeling

The shunt element is a purely reactive, constant shunt admittance. The reactive power $Q$ it produces varies with the square of the voltage:

$$
Q = B \cdot V^2
$$

where $B$ is the susceptance. The element is a capacitor ($B > 0$) or a reactor ($B < 0$).

### Data Format

```
SHUNT NAME BUS_NAME QNOM BR ;
```

| Field | Description | Unit |
|-------|-------------|------|
| `NAME` | Shunt name (max 20 characters) | |
| `BUS_NAME` | Name of the bus to which the shunt is connected (max 8 characters) | |
| `QNOM` | Nominal reactive power produced by the shunt at the nominal bus voltage (positive = capacitor, negative = reactor) | Mvar |
| `BR` | Breaker status (1 = in service, 0 = out of service) | |

Only one SHUNT record per named shunt is allowed. **Multiple shunts at the same bus** are allowed, each with its own name; in this case, the susceptances are added (taking signs into account).

A shunt that is out of service in the data can be put into service during a dynamic simulation.

:::caution
The SHUNT record is used by RAMSES. For the power flow, shunt data is specified in the extended BUS record (see [Power Flow](/user-guide/power-flow/)).
:::

## Subnetworks

A part of the network, such as a distribution grid, can be defined as a subnetwork with its own base power:

```
SUBNET NAME SBASE BUS1 BUS2 ... ;
```

| Field | Description | Unit |
|-------|-------------|------|
| `NAME` | Subnetwork name, used only once | |
| `SBASE` | Base power of the subnetwork (greater than zero) | MVA |
| `BUS1`, `BUS2`, ... | Buses of the subnetwork | |

For example, a distribution grid with three buses and a base power of 50 MVA:

```
SUBNET GRID1 50. D1 D2 D3 ;
```

Buses that are in no SUBNET record form the main network, which uses the system base power.

Per-unit quantities on the base power of the network, such as the power `Po` of a `LOAD` in a [`CHGPRM`](/user-guide/disturbances/#change-parameters-chgprm) disturbance, are on `SBASE` for the equipment inside the subnetwork.

- A bus belongs to one subnetwork at most.
- Each subnetwork is connected to the main network by one to five branches. Two subnetworks cannot be connected directly.
- A case has at most 500 subnetworks.

When a subnetwork is connected to the main network at several buses, RAMSES adds internal links between these buses. They appear in the results with names such as `DA_ 1- 2`, and their flows are always zero.

Subnetworks are used by RAMSES only. To reduce the simulation time, see [Subnetwork Latency](/user-guide/solver-settings/#subnetwork-latency).

## Zones

A zone gives a name to a group of buses:

```
ZONE NAME BUS1 BUS2 ... ;
```

Zones do not change the simulation. Use them in Python to select the buses of a [subsystem](/python/api-reference/#subsystems).

## Next Steps

- [Power Flow](/user-guide/power-flow/), Configure generators, loads, and compute the initial operating point
- [AC/DC Converters](/user-guide/power-flow/#acdc-converters-acdc), Join DC grids to the AC network in the power flow
- [Dynamic Data Records](/user-guide/dynamic-models/), Add synchronous machines and controllers
