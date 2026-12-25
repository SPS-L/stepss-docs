---
title: Injector Models
description: Load, machine, renewable generation, and BESS injector models in RAMSES
---

RAMSES injector models represent loads, induction machines, inverter-based resources (IBR), and battery energy storage systems (BESS) connected to network buses.

An injector is an `INJEC` record of its own in the dynamic data file; [Dynamic Data Records](/user-guide/dynamic-models/#injectors) gives the record. The [Model Index](/models/#injectors) lists every name.

## Model Families

The models are documented by family, one page each.

| Page | Models |
|------|--------|
| [Loads and Equivalents](/models/injectors/loads/) | [`LOAD`](/models/injectors/loads/#load-exponential-recovery-load), [`vfd_load`](/models/injectors/loads/#vfd_load-voltage-and-frequency-dependent-load), [`RESTLD`](/models/injectors/loads/#restld-restorative-load), [`PQ`](/models/injectors/loads/#pq-constant-pq-load), [`THEVEQ`](/models/injectors/loads/#theveq-thévenin-equivalent) |
| [Induction Machines](/models/injectors/induction-machines/) | [`INDMACH1`](/models/injectors/induction-machines/#indmach1-single-cage-induction-machine), [`INDMACH2`](/models/injectors/induction-machines/#indmach2-double-cage-induction-machine), [`INDM1`](/models/injectors/induction-machines/#indm1-alternative-induction-machine) |
| [WECC Wind and Storage](/models/injectors/wecc/) | [`WT3`](/models/injectors/wecc/#wt3-type-3-wind-turbine-dfig), [`WT4`](/models/injectors/wecc/#wt4-type-4-wind-turbine-full-converter), [`BESS`](/models/injectors/wecc/#bess-battery-energy-storage-system) |
| [Converter Models](/models/injectors/converters/) | [`IBG`](/models/injectors/converters/#ibg-inverter-based-generator-generic-ibr), [`PV`](/models/injectors/converters/#pv-photovoltaic-generator), [`GFOR`](/models/injectors/converters/#gfor-grid-forming-converter-vsm), [`GFOL`](/models/injectors/converters/#gfol-grid-following-converter) |
| [Compensation and Measurement](/models/injectors/compensation-measurement/) | [`SVC_GENERIC1`](/models/injectors/compensation-measurement/#svc_generic1-generic-static-var-compensator), [`PMU`](/models/injectors/compensation-measurement/#pmu-phasor-measurement-unit) |
