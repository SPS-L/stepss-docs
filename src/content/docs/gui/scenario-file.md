---
title: Scenario File
description: The .cfg file in which STEPSS GUI saves the files a case is made of
---


A scenario file records **which files a case is made of**, not what is in them.
STEPSS GUI writes one with **File > Save configuration** and reads it back with
**Load configuration**, so a case set up once reopens in two clicks. It is a
plain text file and is meant to be writable by hand or by a script.

It carries the ten system data rows, the disturbance file, the one-line diagram, the observables file, the three run-time observable rows, and the four recording checkboxes.

### Syntax

`key = value`, one per line, UTF-8, with `#` starting a comment line. Blank
lines are ignored. A key that appears twice keeps the last value.

A hand-written file has three rules to respect:

- `=` and `:` both separate a key from its value. A key containing either must
  escape it; no key defined below does.
- `#` and `!` start a comment only at the beginning of a line.
- A backslash escapes: write `\\` for a literal backslash, and `\t`, `\n`,
  `\r`, `\f` for the control characters. A **leading** space in a value must
  be written `\ `; spaces anywhere else are literal, which is why
  `runtime.1.type = Bus Voltage` needs no quoting.

Windows paths are the case that bites: write `C:/cases/lf.dat` or
`C:\\cases\\lf.dat`, never `C:\cases\lf.dat`.

### Keys

**`stepss.format` is the only mandatory key.** Without it the file is refused
outright, and no other key in it is read. Every other key is optional *to the
loader*: an absent key means an empty field or a cleared tick, and the load
still succeeds. Whether the scenario that comes back can be **run** is a
separate question, answered under [What a runnable scenario
needs](#what-a-runnable-scenario-needs).

| Key | Required | Value |
|---|---|---|
| `stepss.format` | **Yes** | Format number. **`1`** today |
| `data.1` … `data.10` | To run | The ten system data rows, in order. Empty rows are not written |
| `disturbance` | To simulate | The disturbance `.dst` |
| `observables.file` | If recording | The [observables file](/user-guide/file-formats/#observables-file) |
| `diagram` | No | The annotated one-line diagram SVG |
| `runtime.1.type` … `runtime.3.type` | No | Run-time plot row: the observable type, **by its label** (see below) |
| `runtime.1.name` … `runtime.3.name` | No | Run-time plot row: the bus, machine, branch or injector name |
| `record.trajectory` | No | `true` to write the output trajectory (`output.trj`) |
| `record.continuous` | No | `true` to write the continuous trace (`cont.trace`) |
| `record.discrete` | No | `true` to write the discrete trace (`disc.trace`) |
| `record.init` | No | `true` to write the initialisation trace (`init.trace`) |

The four `record.*` keys default to `false`, so a file that omits them loads
with all four ticks cleared and the run writes nothing but its log. The three
`runtime.N` rows default to empty, which is a row that plots nothing; a type
with no name, or a name with no type, is an incomplete row rather than an
error, and it is simply not plotted.

Booleans are `true` or `false`. Anything else is reported and the field is left
at its default.

`runtime.N.type` stores the **label** shown in the dropdown, not a code: one of
`Bus Voltage`, `Machine Speed`, `Omega-delta of machine`, `Active power-delta
of machine`, `Center of Inertia`, `Wall Time`, `Injector solutions`,
`Latency`, `Branch Active Power Origin`, `Branch Active Power
Extremity`, `Branch Reactive Power Origin`, `Branch Reactive Power Extremity`,
`Injector Observable`, `Two-port injector Observable`. A label this build does
not know is reported and that row is left empty.

### What a runnable scenario needs

Loading is tolerant; running is not. These are checked when you press **Run**,
not when the file is loaded, so a `.cfg` missing one of them loads without a
word and then refuses to start:

- **At least one `data.N`.** Both the dynamic simulation and the power flow
  refuse a case with no system data at all.
- **`disturbance`, to simulate.** A dynamic run needs one; a power flow does
  not. The `.dst` must also end in a `STOP` record, which is checked when the
  run starts rather than when the path is set, because the file can be edited
  in between.
- **`observables.file`, whenever `record.trajectory` is `true`.** The
  trajectory needs something to say which quantities it should contain. Setting
  `record.trajectory = true` with no observables file is the one combination
  that is refused outright.

`diagram` is needed only by the power flow's one-line diagram output, and only
when it is set; an unreadable template stops that run, an absent one does not.

### What the file does not carry

- The Analysis tab's small-signal parameters, the working directory and the window geometry.
- **Show observable dialog** and the picker lists behind it; loading a configuration leaves the tick as you set it.

### Paths

**A path inside the `.cfg`'s own folder is stored relative to it, with forward
slashes on every platform.** Anything outside that folder is stored absolute.
Relative paths are resolved against the `.cfg`'s directory, never against the
working directory, and never leave the file: everything downstream of a load
sees an absolute path.

Keep the `.cfg` beside the data it names and the whole folder can be moved, copied or sent to a colleague. A path that would need `..` to express is stored absolute.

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

The section comments and the blank lines are for the reader. Nothing depends on
them and a file without them loads identically.

### Errors on loading

A key that is not recognised, a boolean that is not `true` or `false`, an unknown observable label or a missing file is reported in one sentence, and the rest of the scenario still loads. The file is refused only when `stepss.format` is absent, is not a number, or is higher than this release reads; in the last case the message names the version needed.

## See Also

- [The menus](/gui/interface/#the-menus), Save configuration and Load configuration
- [File Formats](/user-guide/file-formats/), the data files a scenario names
