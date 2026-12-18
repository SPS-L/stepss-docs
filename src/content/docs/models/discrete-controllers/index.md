---
title: Discrete Controller Models
description: Protection, tap changer, and discrete control models in RAMSES
---

Discrete controllers (DCTL) in RAMSES implement **event-driven logic** rather than continuous differential equations. They fire at specific simulation events (voltage crossing a threshold, a timer expiring, a tap position changing) and execute discrete actions such as tripping a generator, shedding load, or adjusting a transformer tap.

A discrete controller is a `DCTL` record of its own in the dynamic data file; [Dynamic Data Records](/user-guide/dynamic-models/#discrete-controllers) gives the record. The [Model Index](/models/#discrete-controllers) lists every name.

## Model Families

The controllers are documented by family, one page each.

| Page | Models |
|------|--------|
| [Tap Changers](/models/discrete-controllers/tap-changers/) | [`LTC`](/models/discrete-controllers/tap-changers/#ltc-load-tap-changer-standard), [`LTC2`](/models/discrete-controllers/tap-changers/#ltc2-load-tap-changer-variant-2), [`LTCINV`](/models/discrete-controllers/tap-changers/#ltcinv-inverse-time-load-tap-changer), [`OLTC2`](/models/discrete-controllers/tap-changers/#oltc2-on-load-tap-changer-type-2) |
| [Protection and Control](/models/discrete-controllers/protection/) | [`UVPROT`](/models/discrete-controllers/protection/#uvprot-under-voltage-protection-relay), [`UVLS`](/models/discrete-controllers/protection/#uvls-under-voltage-load-shedding), [`FRT`](/models/discrete-controllers/protection/#frt-fault-ride-through-controller), [`injprot`](/models/discrete-controllers/protection/#injprot-injector-protection), [`LOSPROT`](/models/discrete-controllers/protection/#losprot-loss-of-synchronism-protection), [`line_prot`](/models/discrete-controllers/protection/#line_prot-line-overcurrent-protection), [`PST`](/models/discrete-controllers/protection/#pst-phase-shifting-transformer-control), [`MAIS`](/models/discrete-controllers/protection/#mais-automatic-shunt-reactor-switching), [`RT`](/models/discrete-controllers/protection/#rt-real-time-simulation-control), [`HVDC_LIM`](/models/discrete-controllers/protection/#hvdc_lim-hvdc-lcc-limitercontroller) |
| [Monitoring](/models/discrete-controllers/monitoring/) | [`SIM_MINMAXSPEED`](/models/discrete-controllers/monitoring/#sim_minmaxspeed-speed-monitoring-minmax), [`SIM_MINMAXVOLT`](/models/discrete-controllers/monitoring/#sim_minmaxvolt-voltage-monitoring-minmax), [`VOLT_VAR`](/models/discrete-controllers/monitoring/#volt_var-voltage-variability-monitor) |
