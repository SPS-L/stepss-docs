---
title: User-Defined Models
description: Creating custom models with CODEGEN
---

You can add models of your own to RAMSES. You describe the model in a text file, CODEGEN translates the file into Fortran, and the **Compile** button of STEPSS GUI builds the result into the simulator. This page explains how a model is structured, gives the full syntax of the model file, and ends with the steps to build the model.

## Watch it

Episode 6 of the [video series](/resources/videos/), *Writing Your Own Model with CODEGEN*, covers this page.

<div class="video-embed"><iframe src="https://www.youtube-nocookie.com/embed/A84N_CLLMDA" title="STEPSS Episode 6: Writing Your Own Model with CODEGEN" loading="lazy" allowfullscreen allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture"></iframe></div>

## Model Categories

| Category | Acronym | Description |
|----------|---------|-------------|
| Excitation controller | `EXC` | Excitation system and AVR |
| Power system stabilizer | `PSS` | Stabilizer feeding the exciter of the same machine |
| Overexcitation limiter | `OEL` | Limiter feeding the exciter of the same machine |
| Underexcitation limiter | `UEL` | Limiter feeding the exciter of the same machine |
| Stator current limiter | `SCL` | Limiter feeding the exciter of the same machine |
| Torque controller | `TOR` | Turbine and speed governor |
| Injector | `INJ` | Component connected to a single AC bus |
| Two-port | `TWOP` | Component connecting two buses |

## States

Every model has three categories of states:

- **Input states** ($\mathbf{x}_{IN}$), provided by the system
- **Internal states** ($\mathbf{x}_{ITL}$), computed by the model
- **Output states** ($\mathbf{x}_{OUT}$), returned to the system

<img src="/images/states.svg" alt="Input, internal, and output states" style="width:60%" />

### Input and Output States by Category

| Model Type | Input States | Output States |
|------------|-------------|---------------|
| exc | `[v]`, `[p]`, `[q]`, `[omega]`, `[if]`, and the slot signals below | `[vf]` |
| pss | `[v]`, `[p]`, `[q]`, `[omega]`, `[if]`, `[vf]` | `[vs]` |
| oel | `[v]`, `[p]`, `[q]`, `[omega]`, `[if]`, `[vf]` | `[voel]` |
| uel | `[v]`, `[p]`, `[q]`, `[omega]`, `[if]`, `[vf]` | `[vuel]` |
| scl | `[v]`, `[p]`, `[q]`, `[omega]`, `[if]`, `[vf]` | `[vsclsum]`, `[vscloel]`, `[vscluel]` |
| tor | `[p]`, `[omega]` | `[tm]` |
| inj | `[vx]`, `[vy]`, `[omega]` | `[ix]`, `[iy]` |
| twop | `[vx1]`, `[vy1]`, `[vx2]`, `[vy2]`, `[omega1]`, `[omega2]` | `[ix1]`, `[iy1]`, `[ix2]`, `[iy2]` |

**Notation**:
- `[v]`: terminal voltage (pu), `[p]`/`[q]`: active/reactive power produced by the machine (pu on $S_{nom}$; for `tor`, `[p]` is in pu on the turbine rated power)
- `[omega]`: rotor speed (pu), `[if]`/`[vf]`: field current/voltage (pu on exciter base)
- `[tm]`: mechanical torque (pu on turbine rated torque)
- `[vx]`, `[vy]`: rectangular voltage components, `[ix]`, `[iy]`: rectangular current components
- `[omega]` (for `inj`): center-of-inertia angular frequency (pu)
- `[omega1]`, `[omega2]` (for `twop`): center-of-inertia (COI) angular frequency of the subsystem of each bus (pu)

A model does not have to use all its input states.

### Stabilizer and Limiter Models

A stabilizer (`pss`), an overexcitation limiter (`oel`), an underexcitation limiter (`uel`) and a stator current limiter (`scl`) are separate models. In a data file each one has its own optional line, called a slot, between the `EXC` and `TOR` lines of the [`SYNC_MACH` record](/models/exciters/#stabilizer-and-limiter-slots). Its output goes to the exciter of the same machine. These models read the same machine quantities as an exciter, and also the field voltage `[vf]`.

The exciter model decides where each signal enters. An `exc` model reads the signals under these names:

| Name in an `exc` model | Comes from | Value when the slot is empty |
|------------------------|------------|------------------------------|
| `[vs]` | `[vs]` of the `pss` model | 0 |
| `[voelsum]` | `[voel]` of the `oel` model, for a summing point | 0 |
| `[voelto]` | `[voel]` of the `oel` model, for a low-value (take-over) gate | 9999 |
| `[vuelsum]` | `[vuel]` of the `uel` model, for a summing point | 0 |
| `[vuelto]` | `[vuel]` of the `uel` model, for a high-value (take-over) gate | -9999 |
| `[vsclsum]` | `[vsclsum]` of the `scl` model, for a summing point | 0 |
| `[vscloel]` | `[vscloel]` of the `scl` model, for a low-value gate | 9999 |
| `[vscluel]` | `[vscluel]` of the `scl` model, for a high-value gate | -9999 |

`[voelsum]` and `[voelto]` carry the same signal, and so do `[vuelsum]` and `[vuelto]`. They differ only in their value when the slot is empty: use the `sum` name when the exciter adds the signal, and the `to` name when the signal enters a minimum or maximum gate. An empty slot then has no effect.

The IEEE exciters let the user choose the place of each signal with a data value (`PSS_LOC`, `OEL_LOC`, `UEL_LOC`, `SCL_LOC`). For example, this line of `exc_ST1C` adds to the voltage error every signal whose value is 1:

```
{VREF}-[VC]+equal({PSS_LOC},1.d0)*[vs]+equal({OEL_LOC},1.d0)*[voelsum]+equal({UEL_LOC},1.d0)*[vuelsum]+equal({SCL_LOC},1.d0)*[vsclsum]-[VFB]-[VERR]
```

Your exciter may use any of these names, or none. A signal that the exciter does not use has no effect.

A `pss`, `oel`, `uel` or `scl` model must declare its output (all three outputs for `scl`) in `%states` with an initial value, and must use it in a block; otherwise CODEGEN stops with an error. The models of [Stabilizers and Limiters](/models/exciters/stabilizers-limiters/) are complete examples, with their CODEGEN files to download.

## Equations

The model state vector is:

$$
\mathbf{x} = \begin{bmatrix} \mathbf{x}_{ITL} \\ \mathbf{x}_{OUT} \end{bmatrix}
$$

The differential-algebraic equations take the form:

$$
\mathbf{T}\dot{\mathbf{x}} = \mathbf{f}(\mathbf{x}, \mathbf{x}_{IN}, \mathbf{u}, \mathbf{z})
$$

where:
- $\mathbf{T}$ is a (mostly zero) matrix. Row $i$ is all zeros for algebraic equations, or contains a single $T_{ij}$ for differential equations (where $i$ and $j$ may be different). The nonzero components of $\mathbf{T}$ are time constants, typically.
- $\mathbf{u}$ contains operating-point dependent parameters
- $\mathbf{z}$ contains discrete variables

The model must have a number of equations at least equal to the number of output states.

### Initialization

At initialization ($t = 0$, steady state assumed):

1. **Input states**: given from power flow solution
2. **Output states**: also given (from machine/network equations)
3. **Internal states**: initialized explicitly or automatically
4. **Parameters $\mathbf{u}$**: computed from the initial input and output states, so that the model starts in steady state. One parameter is needed per output state, typically a setpoint

During simulation, the input, internal, and output states are computed together with the other system states. The parameters $\mathbf{u}$ remain constant unless a [disturbance](/user-guide/disturbances/) changes them.

### Example: Simple AVR

A simple excitation system with gain $G$ and time constant $T$:

<img src="/images/simple_AVR.svg" alt="Simple AVR block diagram" style="width:60%" />

$$
0 = V^o - V - dV
$$
$$
T\frac{dv_f}{dt} = -v_f + G \cdot dV
$$

- Input: $V$ (terminal voltage)
- Internal: $dV$ (algebraic state)
- Output: $v_f$ (differential state)
- Parameter: $V^o$ (voltage setpoint)

At initialization ($\dot{v}_f = 0$): $dV(0) = v_f(0)/G$, then $V^o = V(0) + dV(0)$.

## Model Assembly

CODEGEN decomposes a model into a set of simple, interconnected **modelling blocks** (time constants, integrators, controllers, non-linearities, etc.). Each block contributes its algebraic and/or differential equations, which together form the complete DAE system.

Blocks are interconnected through **links**. Each link is an internal state: give it a unique name and an initial value.

Many blocks also have internal states of their own. You do not name or initialize these.

Some modelling blocks also involve discrete variables $\mathbf{z}$.

## Discrete Transitions

Discrete variables $\mathbf{z}$ control which set of equations is active. Transitions occur when inequality constraints are violated (e.g., a state exceeds its limit).

<img src="/images/disc_steps.svg" alt="Discrete transition identification and treatment" style="width:60%" />

### Example: AVR with Non-Windup Limits

When the integrator output $v_f$ is limited between $v_f^{min}$ and $v_f^{max}$:

<img src="/images/simple_AVR2.svg" alt="AVR with non-windup limits" style="width:60%" />

- **Normal** ($z = 0$): $T\dot{v}_f = -v_f + G \cdot dV$
- **Upper limit** ($z = 1$): $0 = v_f^{max} - v_f$
- **Lower limit** ($z = -1$): $0 = v_f^{min} - v_f$

Transition logic (pseudo-code):
```
if z == 0:
    if v_f > v_f_max:    z = 1     # hit upper limit
    elif v_f < v_f_min:  z = -1    # hit lower limit
elif z == 1:
    if (-v_f + G*dV)/T < 0:  z = 0  # release from upper
elif z == -1:
    if (-v_f + G*dV)/T > 0:  z = 0  # release from lower
```

RAMSES handles the transitions during the simulation. When an inequality is violated at the end of a time step, it changes $\mathbf{z}$ and computes the time step again with the new equations.

:::caution
If $\mathbf{z}$ keeps switching back and forth within a time step, the simulation can stop. Adjust the model so that its conditions do not contradict each other, for example with a margin between entering and leaving a limit.
:::

## Model File Structure

A CODEGEN model file is a text file with six mandatory parts, in this order:

1. **Header**: model type and name
2. **%data**: input data values read from the simulation data file
3. **%parameters**: operating-point dependent parameters computed at initialization
4. **%states**: internal states and their initial values
5. **%observables**: quantities available for plotting
6. **%models**: modelling blocks and their interconnections

All keywords must be written exactly as specified (case-sensitive), each on its own line.

Write each definition, each expression and each block argument on **one line** of at most 1000 characters. An expression cannot continue on the next line.

## Model File Syntax Specification

### Header

The first two lines of the file are the type and the name of the model:

```
<type of model>
<name of model>
```

- **Line 1**: model type, must be `exc`, `pss`, `oel`, `uel`, `scl`, `tor`, `inj`, or `twop`
- **Line 2**: model name, at most **20 characters**

Comment lines may follow, before `%data`.

The generated file is named `{type}_{name}.f90`. For example, type `exc` and name `simple_avr` produces `exc_simple_avr.f90`, and type `pss` and name `MYPSS` produces `pss_MYPSS.f90`. A data file names the model without the prefix: `EXC simple_avr` or `PSS MYPSS`.

### Data Section

Starts with the keyword `%data`.

Each data item must be given a unique name. That name, enclosed with curly braces `{name}`, is used everywhere else in the model description.

Do **not** write the braces in this section, where the name is defined.

Each name may be followed by a comment on the same line, starting with `!`.

The record in the simulation data file gives the values in the same order as the names in this section.

#### Reserved Base Power Names

The following base powers are available in the expressions of `inj` and `twop` models. Write them **without** braces, and do not use these names for anything else:

| Model Type | Name | Meaning |
|-----------|------|---------|
| inj | `sbase` | System base power (MVA) |
| twop | `sbase1` | Base power of the subnetwork that includes bus 1 (MVA) |
| twop | `sbase2` | Base power of the subnetwork that includes bus 2 (MVA) |

### Parameter Section

Starts with the keyword `%parameters`.

Each parameter is defined with:
```
<name> = <mathematical expression>
```

Refer to a parameter as `{name}` in expressions, but write its name without braces before the `=` sign.

Rules:
- A data and a parameter **cannot share the same name**
- Expressions may involve data and previously defined parameters (in `{}`), and the initial values of the input and output states (in `[]`). Internal states are not allowed
- Mathematical expressions use **FORTRAN syntax**:
  - Exponent: `**` (not `^` as in MATLAB)
  - Boolean operators: `.lt.` (less than), `.le.` (less or equal), `.gt.` (greater than), `.ge.` (greater or equal), `.eq.` (equal), `.ne.` (not equal)
  - The Fortran math functions (`cos`, `sqrt`, `abs`, `max`, etc.) and the [CODEGEN functions](/developer/codegen-blocks/functions/) can be used

### State Section

Starts with the keyword `%states`.

Declare here every **internal state**. Do not declare the input and output states, whose initial values are known from the power flow. The exception is the output of a `pss`, `oel`, `uel` or `scl` model, which must be given an initial value here.

Each internal state is defined with:
```
<name> = <initial value expression>
```

Refer to a state as `[name]` in expressions, but write its name without brackets before the `=` sign.

Rules:
- A state **cannot share a name** with a data or parameter
- Initial value expressions may involve data (`{}`), parameters (`{}`), or previously defined states (`[]`)
- Input and output states are also referenced with brackets (e.g., `[vf]`, `[vx]`) in expressions

#### Reserved State Names

The following names are reserved for input and output states and must not be used for internal states:

| Model Type | Name | Meaning |
|-----------|------|---------|
| exc | `[v]` | Terminal voltage (pu) |
| exc | `[p]` | Active power produced (pu on Snom) |
| exc | `[q]` | Reactive power produced (pu on Snom) |
| exc | `[omega]` | Rotor speed (pu) |
| exc | `[if]` | Field current (pu on exciter base) |
| exc | `[vf]` | Field voltage (pu on exciter base) |
| exc | `[vs]`, `[voelsum]`, `[voelto]`, `[vuelsum]`, `[vuelto]`, `[vsclsum]`, `[vscloel]`, `[vscluel]` | Signals of the stabilizer and limiters (see [Stabilizer and Limiter Models](#stabilizer-and-limiter-models)) |
| pss, oel, uel, scl | `[v]`, `[p]`, `[q]`, `[omega]`, `[if]`, `[vf]` | Inputs, as for exc |
| pss | `[vs]` | Stabilizer output |
| oel | `[voel]` | Overexcitation limiter output |
| uel | `[vuel]` | Underexcitation limiter output |
| scl | `[vsclsum]`, `[vscloel]`, `[vscluel]` | Stator current limiter outputs |
| tor | `[p]` | Active power produced by the machine (pu on turbine rated power) |
| tor | `[omega]` | Rotor speed (pu) |
| tor | `[tm]` | Mechanical torque (pu on turbine rated) |
| inj | `[vx]` | x-component of bus voltage |
| inj | `[vy]` | y-component of bus voltage |
| inj | `[omega]` | COI angular frequency (pu) |
| inj | `[ix]` | x-component of injected current |
| inj | `[iy]` | y-component of injected current |
| twop | `[vx1]`, `[vy1]` | Voltage at bus 1 |
| twop | `[vx2]`, `[vy2]` | Voltage at bus 2 |
| twop | `[omega1]` | COI frequency of subsystem with bus 1 (pu) |
| twop | `[omega2]` | COI frequency of subsystem with bus 2 (pu) |
| twop | `[ix1]`, `[iy1]` | Current injected at bus 1 |
| twop | `[ix2]`, `[iy2]` | Current injected at bus 2 |

### Observable Section

Starts with the keyword `%observables`.

Observables are quantities that can be plotted as functions of time. They may be input, output, or internal states, as well as data or parameters (useful for plotting a controller setpoint, for instance).

Observable names must be written **without** enclosing braces or brackets, exactly as defined in their respective sections.

### Model Section

Starts with the keyword `%models`.

List the modelling blocks one after the other, each followed by its arguments. The order of the blocks does not matter.

<img src="/images/states-links.svg" alt="Interconnected modelling blocks" style="width:60%" />

Each block is identified by:

```
& <block name>
```

**The `&` symbol must be followed by a space**, then the block name. Each block declaration may be followed by a comment starting with `!`.

After the block name, write one argument per line, in the order given for the block in [CODEGEN Blocks](/developer/codegen-blocks/). First come the input and output states of the block, by name **without** brackets. Then come the data, parameters or expressions of the block, with their braces.

The model section ends at the end of the file.

### Time Variable

Time is neither a data, parameter, nor a state. When needed in expressions, use `t` (without brackets or braces).

### Complete File Format

```
<type of model>
<name of model>
%data
<name of data 1>       ! optional comment
<name of data 2>
...
%parameters
<name of parameter 1> = <math expression>
...
%states
<name of state 1> = <initial value expression>
...
%observables
<name of observable 1>
...
%models
& <block name>         ! optional comment
<state name>
<state name>
<data, parameter, or expression>
...
& <block name 2>
...
```

### Complete Example: simple_avr

The following is the complete model file for the simple AVR with non-windup limits described above. The model type is `exc`, the name is `simple_avr`, and it has three observables: one parameter (`Vo`), one internal state (`dv`), and one output state (`vf`).

```
exc
simple_avr
%data
G                   ! gain of exciter
T                   ! time constant of the exciter
vfmin               ! lower field voltage
vfmax               ! upper field voltage
%parameters
Vo = [v]+ [vf]/{G}  ! voltage setpoint of AVR
%states
dv = [vf]/{G}       ! voltage error
%observables
Vo
dv
vf
%models
& algeq             ! calculation of voltage error
{Vo}-[v]-[dv]
& tf1plim           ! exciter transfer function
dv
vf
{G}
{T}
{vfmin}
{vfmax}
```

From this file CODEGEN produces `exc_simple_avr.f90`.

## Error Detection

### Errors CODEGEN catches

- Unbalanced braces `{}` or brackets `[]`
- Missing section keywords (`%data`, `%parameters`, `%states`, `%observables`, `%models`)
- Multiply defined data, states, or parameters
- Reserved name used for an internal state
- Unknown state or block name
- An expression that continues on a second line
- Output variable not appearing in any equation
- Number of states ≠ number of equations

### Errors CODEGEN does NOT catch (cause compiler errors)

These appear only when you press **Compile**:

- Typos in math function names (e.g., `cus` instead of `cos`)
- Exponent written as `^` instead of `**`
- Forgotten `{}` around data or parameter names
- Forgotten `[]` around state names

## Data Record Formats

### INJEC Record (User-Defined Injectors)

Use an `INJEC` record to place your injector model at a bus:

```
INJEC MODEL_NAME INJ_NAME BUS FP FQ P Q DATA1 DATA2 ... ;
```

`MODEL_NAME` is the name in the second line of the model file. `INJ_NAME` is the name you give to this injector (at most 20 characters), and `BUS` the bus it is connected to. `DATA1 DATA2 ...` are the values of the `%data` section, in the same order. `FP`, `FQ`, `P` and `Q` set the initial powers; see [Common Injection Fields](/user-guide/dynamic-models/#common-injection-fields).

### TWOP Record (User-Defined Two-Ports)

Use a `TWOP` record to place your two-port model between two buses:

```
TWOP MODEL_NAME TWOP_NAME BUS1 BUS2 IND FP1 FQ1 P1 Q1 FP2 FQ2 P2 Q2 DATA1 DATA2 ... ;
```

`MODEL_NAME` is the name in the second line of the model file, `TWOP_NAME` the name you give to this component (at most 20 characters), and `DATA1 DATA2 ...` are the values of the `%data` section, in the same order. Set `IND` to `S` when both buses run at the same frequency, as with an AC link, or to `A` when they can run at different frequencies, as with an HVDC link; `[omega1]` and `[omega2]` can then differ. The other fields are described in [Two-Port Components](/user-guide/dynamic-models/#two-port-components).

## Building User Models

Build the model into the simulator on the [Codegen tab](/gui/interface/#codegen) of STEPSS GUI:

1. Write the model file as a `.txt` file.
2. Press **Load files for Codegen** and select it.
3. Press **Run Codegen** to translate it into Fortran.
4. Press **Compile** to build a custom simulator that includes your model. The simulations you then start in the GUI use it, and a data file can name your model.

Compiling needs a Fortran toolchain on the machine; [Installation](/getting-started/installation/#installing-stepss) says which routes bring it.

See the [CODEGEN Blocks](/developer/codegen-blocks/) reference for the available modelling blocks.

## Next Steps

- [CODEGEN Blocks](/developer/codegen-blocks/), Reference for all modelling blocks
- [CODEGEN Model Examples](/developer/codegen-examples/), Complete model files for each type
- [The Codegen tab](/gui/interface/#codegen), Translate and compile a model in STEPSS GUI
