---
title: Discrete Controller Models
description: Protection, tap changer, and discrete control models in RAMSES
---

Discrete controllers act on the system at discrete instants, for example when a voltage crosses a threshold or a delay expires. They trip equipment, shed load, move transformer taps, or monitor the simulation.

Each one is entered in the dynamic data file as a [`DCTL` record](/user-guide/dynamic-models/#discrete-controllers).

## Model Families

| Page | Models |
|------|--------|
| [Tap Changers](/models/discrete-controllers/tap-changers/) | [`LTC`](/models/discrete-controllers/tap-changers/#ltc-load-tap-changer-standard), [`LTC2`](/models/discrete-controllers/tap-changers/#ltc2-load-tap-changer-variant-2), [`LTCINV`](/models/discrete-controllers/tap-changers/#ltcinv-inverse-time-load-tap-changer), [`OLTC2`](/models/discrete-controllers/tap-changers/#oltc2-on-load-tap-changer-type-2) |
| [Protection and Control](/models/discrete-controllers/protection/) | [`UVPROT`](/models/discrete-controllers/protection/#uvprot-under-voltage-protection-relay), [`UVLS`](/models/discrete-controllers/protection/#uvls-under-voltage-load-shedding), [`FRT`](/models/discrete-controllers/protection/#frt-fault-ride-through-controller), [`injprot`](/models/discrete-controllers/protection/#injprot-injector-protection), [`LOSPROT`](/models/discrete-controllers/protection/#losprot-loss-of-synchronism-protection), [`line_prot`](/models/discrete-controllers/protection/#line_prot-line-overcurrent-protection), [`PST`](/models/discrete-controllers/protection/#pst-phase-shifting-transformer-control), [`MAIS`](/models/discrete-controllers/protection/#mais-automatic-shunt-reactor-switching), [`RT`](/models/discrete-controllers/protection/#rt-real-time-simulation-control), [`HVDC_LIM`](/models/discrete-controllers/protection/#hvdc_lim-hvdc-lcc-limitercontroller) |
| [Monitoring](/models/discrete-controllers/monitoring/) | [`SIM_MINMAXSPEED`](/models/discrete-controllers/monitoring/#sim_minmaxspeed-speed-monitoring-minmax), [`SIM_MINMAXVOLT`](/models/discrete-controllers/monitoring/#sim_minmaxvolt-voltage-monitoring-minmax), [`VOLT_VAR`](/models/discrete-controllers/monitoring/#volt_var-voltage-variability-monitor) |
