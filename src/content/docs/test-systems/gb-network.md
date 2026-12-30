---
title: GB Network
description: Reduced Great Britain transmission system with HVDC links for dynamic simulation and wide-area monitoring studies
---

The GB Network is a 50 Hz reduced-order representation of the Great Britain transmission grid with 87 buses and 36 synchronous machines (thermal and CCGT units with `ST1C` exciters and governor models), shunt compensation, and five HVDC links: three with line-commutated converters (LCC) and two with voltage-source converters (VSC). It is used for dynamic simulation and for wide-area monitoring and control studies.

**Repository:** [SPS-L/stepss-GB-Network](https://github.com/SPS-L/stepss-GB-Network)

## One-line Diagram

<img src="/images/gb_oneline.png" alt="One-line diagram of the GB network with HVDC-LCC links" style="width:80%" />

---

## Quick Start

```python
import stepss

case = stepss.cfg()
case.addData('GBdyn.dat')      # dynamic data: machines, exciters, governors, loads
case.addData('GBhvdc.txt')     # HVDC links
case.addData('GBvoltrat.dat')  # power-flow solution
case.addData('settings.dat')   # solver settings
case.addDst('disturb.dst')     # no active disturbance, stops at t = 180 s
case.addObs('obs.dat')         # observables to record
case.addTrj('output.trj')      # results file

sim = stepss.sim()
sim.execSim(case)
```

`disturb.dst` contains examples of line and machine trips, bus faults, and HVDC parameter changes, as comments. To use one, remove the `#` and set the names and times. In STEPSS GUI, open the case with **File > Load configuration** and the file `GB-Network.cfg`.

---

## Download

The test system files are available in the [stepss-GB-Network repository](https://github.com/SPS-L/stepss-GB-Network).

## See Also

- [Test Systems](/test-systems/), the other benchmark networks
- [Two-Port Models](/models/two-port-models/), the models of the HVDC links
- [Disturbances](/user-guide/disturbances/), the records used in `disturb.dst`
