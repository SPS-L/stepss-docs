---
title: Scenario File
description: The .cfg file in which STEPSS GUI saves the files a case is made of
---

A scenario file lists the files and settings of a case, so you can open the case again in one step. In STEPSS GUI, **File**, then **Save configuration** writes one, and **Load configuration** opens it. It is a plain text file with the extension `.cfg`, which you can also write by hand or with a script.

It holds the ten system data files, the disturbance file, the one-line diagram, the observables file, the three runtime observables, and what to save during the run. It holds the names of these files, not their contents.

### Syntax

Write one `key = value` per line, in UTF-8.

- A line that starts with `#` or `!` is a comment. Blank lines are ignored.
- If a key appears twice, the last value is used.
- A backslash is a special character, so write Windows paths as `C:/cases/lf.dat` or `C:\\cases\\lf.dat`, never `C:\cases\lf.dat`.
- Values can contain spaces without quotes, as in `runtime.1.type = Bus Voltage`. If a value starts with a space, write that space as a backslash followed by a space.

### Keys

Only `stepss.format` is needed to load the file. A missing key leaves its field empty or its box unticked. To run the case you need more: see [What a runnable scenario needs](#what-a-runnable-scenario-needs).

| Key | Required | Value |
|---|---|---|
| `stepss.format` | **Yes** | Always `1` |
| `data.1` … `data.10` | To run | The ten rows of system data files |
| `disturbance` | To simulate | The [disturbance file](/user-guide/disturbances/) (`.dst`) |
| `observables.file` | To save a trajectory | The [observables file](/user-guide/file-formats/#observables-file) |
| `diagram` | No | The [one-line diagram](/user-guide/power-flow/#annotated-one-line-diagram) (`.svg`) |
| `runtime.1.type` … `runtime.3.type` | No | Runtime observable: the quantity to plot, one of the labels below |
| `runtime.1.name` … `runtime.3.name` | No | Runtime observable: the name of the equipment |
| `record.trajectory` | No | `true` to write the output trajectory (`output.trj`) |
| `record.continuous` | No | `true` to write the continuous trace (`cont.trace`) |
| `record.discrete` | No | `true` to write the discrete trace (`disc.trace`) |
| `record.init` | No | `true` to write the initialisation trace (`init.trace`) |

The `record.*` keys are `true` or `false`, and `false` when missing.

The values of `runtime.N.type` are `Bus Voltage`, `Machine Speed`, `Omega-delta of machine`, `Active power-delta of machine`, `Center of Inertia`, `Wall Time`, `Injector solutions`, `Latency`, `Branch Active Power Origin`, `Branch Active Power Extremity`, `Branch Reactive Power Origin`, `Branch Reactive Power Extremity`, `Injector Observable` and `Two-port injector Observable`. `Wall Time` and `Injector solutions` need no name. Any other row without a name is not plotted. [Runtime observables](/gui/interface/#runtime-observables) explains each quantity and the name it takes.

### What a runnable scenario needs

STEPSS checks these when you start a run, not when you load the file:

- **At least one `data.N`**, for the power flow and for the dynamic simulation.
- **`disturbance`**, for the dynamic simulation. The disturbance file must have a `STOP` record.
- **`observables.file`**, when `record.trajectory` is `true`. You can also choose the observables with **Show observable dialog** on the Observables tab after loading.
- If you set `diagram`, the file must exist, or the power flow does not start.

### What the file does not carry

- The settings of the small-signal analysis on the Analysis tab.
- The selections made with **Show observable dialog** on the Observables tab.

### Paths

Files in the folder of the `.cfg` file, or in a folder inside it, are saved with a path relative to that folder. All other files are saved with their full path. If you keep the `.cfg` file in the folder of the data files, you can move, copy or share the whole folder.

When you write the file by hand, relative paths start from the folder of the `.cfg` file. Forward slashes work on every platform.

### Example

A Kundur two-area case, saved beside its data:

```ini
# STEPSS scenario. Save configuration wrote this; Load configuration reads it.
# Paths inside this file's own directory are stored relative to it, so the
# folder can be moved or copied whole. Everything else is absolute.
# Saved by STEPSS 4.00

stepss.format = 1

# System data
data.1 = lf.dat
data.2 = dyn.dat
data.3 = solveroptions.dat
disturbance = disturb.dst
diagram = kundur.svg

# Observables
observables.file = obs.dat
runtime.1.type = Bus Voltage
runtime.1.name = 9
runtime.2.type = Machine Speed
runtime.2.name = G1
runtime.3.type = 
runtime.3.name = 

# Recording
record.trajectory = true
record.continuous = false
record.discrete = false
record.init = false
```

### Errors on loading

STEPSS reports an unknown key, a value other than `true` or `false`, an unknown observable label or a missing file, and still loads the rest. It refuses the file only when `stepss.format` is missing or is not `1`. To replace a `.cfg` file in an older format, set the case up again in the GUI and save it.

## See Also

- [The menus](/gui/interface/#the-menus), Save configuration and Load configuration
- [File Formats](/user-guide/file-formats/), the data files a scenario names
