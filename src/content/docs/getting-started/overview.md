---
title: Overview
description: An overview of the STEPSS simulation suite
---

**STEPSS** (*Static and Transient Electric Power Systems Simulation*) is a power system simulation tool for dynamic studies of electrical grids. It performs power flow computations and simulates the dynamic response of power systems to disturbances under the phasor approximation.

## The Three Modules

STEPSS includes three modules:

<img src="/images/over-general.svg" alt="The three modules of STEPSS" style="width:60%" />

In the figure above, files shown in blue are provided by the user; those in black are produced internally.

| Module | Full Name | Description |
|--------|-----------|-------------|
| **Helios** | AC Power Flow | Determines the initial operating point using the Newton-Raphson method in polar coordinates. Computes bus voltage magnitudes and phase angles, with optional transformer ratio adjustment. |
| **RAMSES** | RApid Multithreaded Simulation of Electric power Systems | Simulates the dynamic evolution of the power system in response to disturbances. Supports Backward Euler, Trapezoidal, and BDF2 integration methods. Exploits OpenMP parallelism. |
| **CODEGEN** | CODE GENerator | Translates user-defined models from text descriptions into Fortran 2003 code for compilation and linking with RAMSES. Supports excitation controllers, torque controllers, injectors, and two-port components. |

Each module can be used independently:

- **Helios alone**: Run one power flow computation, or a sequence of them until the desired system state is obtained, to inspect that state and/or save the solution for RAMSES
- **RAMSES alone**: With a pre-computed power flow solution, run multiple dynamic simulations from the same initial state
- **CODEGEN alone**: Build and save models for future incorporation into a user-defined version of RAMSES

## Two Editions

STEPSS comes in two editions, which use the same engines and read the same data files:

| Edition | Distributed as | Use it for |
|---|---|---|
| **STEPSS GUI** | a desktop application: an installer for Windows, macOS or Linux | Interactive work: load a network, run it, plot curves, build models |
| **STEPSS in Python** | the `stepss` Python package | Scripting, parameter sweeps, and the scientific Python stack |

A case prepared in one edition runs unchanged in the other, and both can plot the results.

STEPSS GUI includes all three modules. STEPSS in Python includes Helios and RAMSES but **not CODEGEN**: to write your own models, use the GUI or [CODEGEN Studio](/developer/cg-studio/).

Install either from [Installation](/getting-started/installation/).

## Helios Module

Helios solves the AC and AC/DC power flow with the Newton-Raphson method, enforcing generator and SVC reactive limits and adjusting transformer ratios and phase shifts. Its solution is the operating point that initialises a RAMSES simulation. [Power Flow](/user-guide/power-flow/) is the complete reference.

## RAMSES Module

RAMSES simulates the dynamic response of power system models under the phasor (RMS) approximation. It takes as input:

- Network data (shared with the power flow, with a few exceptions detailed in this documentation)
- Dynamic component data
- Solver control parameters (tolerances, time steps, reference speed, etc.)
- Sequence of disturbances and actions

### Solution Method

Three implicit integration methods are available: Backward Euler, Trapezoidal and BDF2. BDF2 allows larger time steps when fast transients are not of interest.

### Solver Acceleration

Two techniques make long simulations and large models faster:

- **Parallel processing.** The model is decomposed into the network, the injectors and the two-ports, and the work on injectors and two-ports is distributed among threads. A Schur-complement approach for the network equations gives exactly the same solution as a non-decomposed scheme.
- **Localization.** After a disturbance, components show different levels of dynamic activity. At each time step RAMSES skips Newton iterations on converged injectors and two-ports, and replaces latent (inactive) injectors with sensitivity-based models. Injectors switch between categories according to their activity.

### Results

RAMSES records the trajectories of the observed variables during the simulation, for plotting in either edition. It can also perform a [small-signal stability analysis](/user-guide/eigenanalysis/) of an operating point.

The papers describing these methods are listed under [Publications](/resources/references/).

## CODEGEN Module

CODEGEN allows incorporating user-defined models in RAMSES. The user describes a model in a text file, and CODEGEN translates it into Fortran 2003 code for compilation and linking.

The user-defined model types are:

- **Excitation controllers** (EXC): excitation system and automatic voltage regulator
- **Stabilizers and limiters** (PSS, OEL, UEL, SCL): models for the slots of an excitation system
- **Torque controllers** (TOR): turbine and speed governor
- **Injectors** (INJ): components connected to a single AC bus
- **Two-ports** (TWOP): components connecting two buses

The model descriptions are plain text files that can be shared freely, and the descriptions of the models RAMSES ships can be downloaded from their pages in the [Model Reference](/models/).

### CODEGEN Studio

[CODEGEN Studio](/developer/cg-studio/) is a browser-based visual editor for building CODEGEN models. You drag blocks onto a canvas, connect them, and export the model file for CODEGEN. It can also open existing model files.

## Next Steps

- [Installation](/getting-started/installation/), Set up STEPSS on your system
- [Quick Start](/getting-started/quickstart/), Run your first simulation
- [License](/getting-started/license/), Terms and the free-version limits
- [Publications](/resources/references/), Papers describing the methods used here
- [About](/resources/about/), The people behind STEPSS
- [Repositories](/resources/repositories/), The public source repositories
