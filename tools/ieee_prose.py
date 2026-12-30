"""User-facing descriptions of the IEEE models, one per model.

make_ieee_pages.py prints these under each block diagram in place of the
header comments of the model source, which are written for the maintainer of
the model (references to figures, footnotes and tables of the standard, and
the reasons behind implementation choices). Each entry is Markdown and is
printed as it stands. Keep to what a user needs to choose data and read the
results: what each switch does, which data remove a part of the model, and
what the initial operating point must satisfy.
"""

LOC2 = "- Limiter inputs `OEL_LOC`, `UEL_LOC`, `SCL_LOC`: 1 = summation point (a), 2 = take-over gate (b)."
LOC2_REG = ("- Limiter inputs `OEL_LOC`, `UEL_LOC`, `SCL_LOC`: 1 = summation point (a), 2 = take-over gate at the "
            "voltage regulator input (b).")
LOC3 = ("- Limiter inputs `OEL_LOC`, `UEL_LOC`, `SCL_LOC`: 1 = summation point (a), 2 = take-over gate at the voltage "
        "error (b), 3 = take-over gate at the voltage regulator output (c).")
PSS_UEL = "- Stabilizer input `PSS_LOC`: 1 = voltage error (a), 2 = after the take-over gate of the UEL (b)."
KE0 = ("- With `KE` = 0, RAMSES computes `KE` so that the regulator output is zero at the initial operating point. "
       "This represents a self-excited exciter.")
TF0 = "- `TF` = 0 removes the rate feedback."
TDR0 = "- `TDR` = 0 removes the derivative channel of the PID."
VB2_OFF = "- `KI2` = `KC2` = 0 and `VB2MAX` = 0 remove the compound source VB2."
SELECT = ("- Limiter paths: while the UEL acts at (b), the UEL {path} replaces that of the AVR. While the OEL acts at "
          "(b), the OEL {path} does.")
PSS_SELECT = ("- Stabilizer input `PSS_LOC`: 1 = voltage error (a), 2 = location (b), 3 = {path} at the AVR output (c). "
              "With 2, the stabilizer enters the voltage error while no limiter acts, and the {path} while one does.")
LEADLAG2 = ("- The second lead-lag of the AVR path is limited to ±(`VRMAX` − `VRMIN`)·`TB1`/(`KR`·`TC1`). The UEL path "
            "uses `TUB1` and `TUC1` in this formula, the OEL path `TOB1` and `TOC1`, and the stabilizer path "
            "`VRSMAX` − `VRSMIN`. `TC1`, `TUC1` and `TOC1` must not be zero.")
PSS_IN = ("`IC1` and `IC2` choose the two inputs: 1 = rotor speed deviation (pu), 2 = electrical power PT (pu on the "
          "machine rating), any other value = no signal.")
PSS_LOGIC = ("- Output switch: the output turns on when PT rises above `PPSSon` and off when it falls below "
             "`PPSSoff`. `PPSSoff` must be below `PPSSon`. `PPSSon` = `PPSSoff` = 0 keeps the output on at any power.")
RAMP = ("- Ramp-tracking filter: [(1 + sT8)/(1 + sT9)^M]^N, with `M` from 1 to 5 and `N` from 0 to 4. `N` = 0 "
        "bypasses it.")
CANON = ("- Phase compensation: four integrators 1/(sTi1), 1/(sTi2), Ki3/(sTi3) and Ki4/(sTi4) in series, with the "
         "sum of their outputs fed back. `Ki3` and `Ki4` are 1 to keep the integrator and 0 to remove it. `Ki4` must "
         "be 0 when `Ki3` is 0.")

PROSE = {
    # ----------------------------------------------------------- DC
    "DC1C": [LOC2, KE0, TF0],
    "DC2C": [LOC2, "- The regulator output limits are proportional to the terminal voltage: VT·`VRMAX` and "
             "VT·`VRMIN`.", KE0, TF0],
    "DC3A": ["The model has no stabilizer or limiter inputs. The exciter input is `VRMAX` when the voltage error is "
             "above `KV`, `VRMIN` when it is below −`KV`, and the rheostat setting VRH in between.", "",
             KE0.replace("regulator output", "exciter input")],
    "DC4C": [LOC2, KE0, TDR0, TF0],
    # ----------------------------------------------------------- AC
    "AC1C": [LOC2, TF0],
    "AC2C": [LOC2, TF0],
    "AC3C": [LOC2, TF0, TDR0],
    "AC4C": [LOC2],
    "AC5C": [LOC2, "- `TF1` = 0 removes the rate feedback.",
             "- With `KC` = `KD` = 0, enter the saturation factors `SEVE1` and `SEVE2` of the loaded exciter."],
    "AC6C": [LOC2, "- The exciter field voltage limits are proportional to the terminal voltage: VT·`EFEMAX` and "
             "VT·`EFEMIN`."],
    "AC7C": [PSS_UEL, LOC3[:-1] + ". `OEL_LOC` = 4 is the take-over gate at the output of the field current "
             "regulator (d).",
             "- `SW2` = 1 supplies the field current regulator from VB, `SW2` = 2 from the exciter output, `KR`·EFD.",
             TDR0, TF0],
    "AC8C": [PSS_UEL, LOC3, TDR0],
    "AC9C": ["- Limiter inputs `OEL_LOC`, `UEL_LOC`, `SCL_LOC`: 1 = summation point (a), 2 = take-over gate at the "
             "input of the field current regulator (b).",
             VB2_OFF,
             "- Power stage: any `SCT` other than 0 is a thyristor bridge, with output VCT. `SCT` = 0 is a chopper. "
             "Its output is VCT while the field current regulator output VAVR is at or above `VLIM1`, zero between "
             "`VLIM2` and `VLIM1`, and −VFW below `VLIM2`. VFW is `KFW`·VFE, limited to [`VFWMIN`, `VFWMAX`].",
             TDR0],
    "AC10C": [PSS_SELECT.format(path="stabilizer path"), LOC3, SELECT.format(path="path"), LEADLAG2, VB2_OFF,
              "- Current control subsystem: `SWEXC` = 1 feeds back EFD, 2 feeds back VFE. `KCR` = 0 removes the "
              "exciter field current regulator and `KLIM` = 0 the field current limiter. With both at zero, the "
              "subsystem only limits its input to [`VRMIN`, `VRMAX`]."],
    "AC11C": [PSS_SELECT.format(path="stabilizer regulator"), LOC3, SELECT.format(path="regulator"),
              "- `VBOOST` = 0 removes the additive source VB2 and `VBOOST` = 2 keeps it on."],
    # ----------------------------------------------------------- ST
    "ST1C": ["- Stabilizer input `PSS_LOC`: 1 = voltage error (a), 2 = regulator output (b).",
             "- Limiter inputs `OEL_LOC`, `UEL_LOC`: 1 = summation point (a), 2 = take-over gate at the voltage error "
             "(b), 3 = take-over gate at the regulator output (c).",
             "- Limiter input `SCL_LOC`: 1 = summation point (a), 2 = take-over gate at the regulator input (b), "
             "3 = take-over gate at the inner loop output (c).",
             TF0],
    "ST2C": [LOC2_REG, TF0],
    "ST3C": [LOC2_REG, "- `KPR` = 1, `KIR` = 0, `VPIMAX` = 99 and `VPIMIN` = -99 remove the PI regulator."],
    "ST4C": ["- Stabilizer input `PSS_LOC`: 1 = summation point before the take-over gate of the UEL (a), 2 = after "
             "it (b).",
             "- Limiter inputs `OEL_LOC`, `UEL_LOC`, `SCL_LOC`: 1 = summation point (a), 2 = take-over gate at the "
             "voltage regulator input (b), 3 = take-over gate at the inner loop output (c)."],
    "ST5C": ["The stabilizer output enters after the take-over gates.", "", LOC2_REG,
             SELECT.format(path="path"),
             "- The first lead-lag of each path is limited to [`VRMIN`/`KR`, `VRMAX`/`KR`]."],
    "ST6C": ["The stabilizer output enters at the input of the PI voltage regulator.", "",
             "- Limiter inputs `OEL_LOC`, `UEL_LOC`, `SCL_LOC`: 1 = summation point at the voltage error (a), "
             "2 = take-over gate at the voltage regulator input (b), 3 = summation point at the PI regulator input "
             "(c), 4 = take-over gate at the inner loop output (d).",
             "- The upper limit of the PI regulator is the lower of `VAMAX` and the field current limiter output "
             "VFCL. VFCL also enters the LV gate before the rectifier bridge."],
    "ST7C": ["The stabilizer output enters at the voltage regulator input.", "",
             "- Limiter inputs `OEL_LOC`, `UEL_LOC`, `SCL_LOC`: 1 = summation point at the voltage reference (a), "
             "2 = take-over gate at the voltage reference (b), 3 = take-over gate at the voltage regulator output "
             "(c).",
             "- The observable `VFB` gives the voltage reference after the limiters.",
             "- The field voltage feedback FB is subtracted after the lead-lag. It also sets the limits of the two "
             "gates after `KPA`: VT·`VRMIN` − `KH`·FB for the HV gate and VT·`VRMAX` − `KL`·FB for the LV gate."],
    "ST8C": ["- Limiter inputs `OEL_LOC`, `UEL_LOC`, `SCL_LOC`: 1 = summation point (a), 2 = take-over gate at the "
             "field current regulator input (b).",
             "- The field voltage is EFD = VR·VB1 + VB2. `KI2` = `KC2` = `VB2MAX` = 0 removes the second source "
             "VB2."],
    "ST9C": ["- Limiter inputs `OEL_LOC`, `UEL_LOC`, `SCL_LOC`: 1 = summation point at the voltage error (a), "
             "2 = take-over gate (b)."],
    "ST10C": [PSS_SELECT.format(path="stabilizer path"), LOC3, SELECT.format(path="path"), LEADLAG2],
    # ----------------------------------------------------------- PSS
    "PSS1A": ["`IC` chooses the input: 1 = rotor speed deviation (pu), 2 = electrical power PT (pu on the machine "
              "rating), any other value = no signal. `T5` = 0 bypasses the washout."],
    "PSS2C": [PSS_IN, "", RAMP,
              "- A washout time constant of 0 (`TW1` to `TW4`) bypasses that washout.", PSS_LOGIC],
    "PSS3C": [PSS_IN, "", "- A washout time constant of 0 (`TW1` to `TW3`) bypasses that washout.", PSS_LOGIC],
    "PSS4C": ["The stabilizer adds the outputs of four frequency bands, each the difference of two branches. The very "
              "low, low and intermediate bands use the rotor speed deviation Δω (pu). The high band uses the "
              "electrical power PE (pu on the machine rating), with a negative sign.", "",
              "- Each input passes through a fixed transducer and the same two optional notch filters."],
    "PSS5C": ["The only input is the rotor speed deviation. It passes through two fixed transducers and a gain of 66 "
              "to four frequency bands. The data of each band are its centre frequency, gain and output limits."],
    "PSS6C": [PSS_IN, "", "- `TD` = 0 bypasses the washout.",
              "- `T4` = 0 removes the derivative path of input 2.", CANON, PSS_LOGIC],
    "PSS7C": [PSS_IN, "", RAMP,
              "- A washout time constant of 0 (`TW1` to `TW4`) bypasses that washout.", CANON, PSS_LOGIC],
    # ----------------------------------------------------------- OEL
    "OEL2C": ["The limiter lets the field current (or voltage) exceed its rated value `ITFpu` for a time that "
              "shortens as the overload grows. It then ramps its reference down from the instantaneous limit `Iinst` "
              "to the thermal limit `Ilim`.", "",
              "- `IN` chooses the input: 1 = field current, 2 = field voltage, in the per unit system of the exciter. "
              "`KSCALE` converts it to per unit of its rated value.",
              "- For a summation point of the exciter, set `VOELmax1` = 0 and `VOELmin1` < 0. For a take-over gate, "
              "set `VOELmax1` above the exciter signal at that gate.",
              "- With `Fixedrd` < 0 the timer runs back while the input is below `ITFpu`. With `Ten` = 0 the limiter "
              "acts as soon as Iact exceeds Iref."],
    "OEL3C": ["- `IN` chooses the input: 1 = field current, 2 = field voltage, in the per unit system of the exciter. "
              "`KSCALE` converts it to per unit of its rated value.",
              "- `K1` = 1 gives a linear characteristic, `K1` = 2 a quadratic one.",
              "- The `KPOEL` path acts while the integrator output is negative.",
              "- Initial operating point: the input must be below `ITFpu`."],
    "OEL4C": ["The limiter acts on the reactive power QT (pu on the machine rating). When QT has stayed above `QREF` "
              "for `Tdelay`, a PI controller acts on the error `QREF` − QT. The delay restarts whenever QT drops "
              "below `QREF`. While QT is below `QREF`, the error passes without delay. The output stays within "
              "[`Vmin`, 0].", "",
              "- Initial operating point: QT must be below `QREF`."],
    # ----------------------------------------------------------- UEL
    "UEL1": ["The limit is a circle in the P–Q plane. `KUC` sets its centre and `KUR` its radius. The limiter acts "
             "on the difference between |`KUC`·VT − j·IT| = √((`KUC`·VT − Q/VT)² + (P/VT)²), capped at `VUCmax`, and "
             "the radius `KUR`·VT, capped at `VURmax`.", "",
             "- With `KUI` = 0 the PI controller is the gain `KUL`.",
             "- The input of the standard from the voltage regulator, with gain KUF, is not represented.",
             "- Initial operating point: it must be inside the limit."],
    "UEL2C": ["The limit curve Q'(P') passes through the seven points (`P0`, `Q0`) to (`P6`, `Q6`). Enter them in "
              "increasing P, for VT = 1 pu. The curve continues straight beyond the first and last points. If it "
              "needs fewer points, place the spare ones on the extension of its last segment.", "",
              "- `SW1` = 0 uses the fixed gain `Kfix`, any other value the adaptive gain Kadj. `XQ` is used only for "
              "Kadj but must be positive in both cases.",
              "- With `KUI` = 0 the PI controller is the gain `KUL`.",
              "- The inputs of the standard from the voltage regulator, with gains KUF and KFB, are not "
              "represented.",
              "- Initial operating point: it must be inside the limit."],
    # ----------------------------------------------------------- SCL
    "SCL1C": ["The limiter acts when the stator current exceeds `ISCLlim`. It has one channel for overexcited and one "
              "for underexcited operation.", "",
              "- `SW1` = 0 chooses the channel from the reactive current, with the dead band `IQmin`. Any other value "
              "chooses it from the reactive power, with the dead band `VSCLdb`.",
              "- Set `SCL_LOC` = 1 in the exciter: this limiter acts only at a summation point.",
              "- Initial operating point: IT must be below `ISCLlim`."],
    "SCL2C": ["The limiter has an overexcited (OEL) and an underexcited (UEL) channel, both acting on the stator "
              "current. Its timer, ramp and inverse-time logic are those of [OEL2C](#oel2c).", "",
              "- Choose the output limits of each channel for the input location `SCL_LOC` of the exciter. In the "
              "sample data, sets 1 and 2 are for take-over gates and set 3 for a summation point.",
              "- Initial operating point: IT must be below `ITFpu` and the terminal voltage above `VTmin`."],
}
PROSE["OEL2C"].append("- Initial operating point: the input must be below `ITFpu`.")

# ------------------------------------------------------------------ governors
# For a governor the lead line keeps only its first sentence (the source); these
# lists replace the rest of the header.

PU = "- Speed deviations are per unit of nominal speed. Every other per unit value is on the turbine rating `Pnom`."
PU_ALL = "- Every per unit value is on the turbine rating `Pnom`."
TRACK_GT = ("- A controller that is not selected follows the selected output through its integral term, so that it "
            "takes over without a jump. If its proportional gain is zero, it integrates its own error instead and "
            "waits at `maxf`.")
MWSET = "MWset is the initial electrical power."
HYDRO = [
    "- With `beta` = 0 the head does not depend on the speed.",
    "- The gate curve already includes the no-load flow and the turbine gain. When you use it, set `qnl` = 0 and "
    "`At` = 1.",
    PU,
]

PROSE.update({
    "IEEEG1": ["The high-pressure (`K1`, `K3`, `K5`, `K7`) and low-pressure (`K2`, `K4`, `K6`, `K8`) outputs both "
               "drive the machine shaft, so the model represents a tandem-compound unit."],
    "IEEEG1_LCFB1": ["IEEEG1 with the outer-loop MW controller LCFB1, which shifts the load reference of the "
                     "governor. The high-pressure (`K1`, `K3`, `K5`, `K7`) and low-pressure (`K2`, `K4`, `K6`, `K8`) "
                     "outputs both drive the machine shaft."],
    "IEESGO": ["- `PMAX` and `PMIN` limit the output of the controller."],
    "GGOV1": ["The speed governor, the load limiter and the acceleration limiter compete at a low value select. Its "
              "output, after the valve limits, is the fuel demand fsr.", "",
              "- With `Kpgov` = 0 or `Kpload` = 0, that controller integrates its own error instead of following fsr. "
              "With `Kpload` = 0 the integral of the load limiter starts at its maximum, 1.",
              "- The acceleration limiter integrates with gain `Ka` while it is selected.",
              "- The speed error limits `maxerr` and `minerr` act after the deadband.",
              "- The engine delay `Teng` is represented by a second-order Padé approximation.",
              PU_ALL],
    "GT1": ["A speed/load governor and a temperature controller compete at a low value select. Each "
            "controller integrates within its own limits.", "",
            "- RAMSES computes two references at the initial operating point: Lset makes the governor input zero and "
            + MWSET,
            "- Initial operating point: the power must be below the maximum power, so that the governor is "
            "selected.",
            PU_ALL],
    "CIGRE_GT": ["A speed/load governor, an acceleration controller and a temperature controller compete at a "
                 "low value select. Each controller output is limited to [`minf`, `maxf`].", "",
                 TRACK_GT,
                 "- The heat is divided by F(ω) before the temperature measurement. Set `y1` to `y5` to 1 to remove "
                 "this correction.",
                 "- The fuel flow is multiplied by 1 with `Fm` = 0 and by the speed with `Fm` = 1.",
                 "- RAMSES computes two references at the initial operating point: Lset makes the speed error zero "
                 "and " + MWSET,
                 "- Initial operating point: the power must be below the temperature limit and `aset` must be "
                 "positive, so that the governor is selected.",
                 PU_ALL],
    "CIGRE_CCPP": ["A single-shaft combined-cycle plant. It consists of the gas turbine of [CIGRE_GT](#cigre_gt) and "
                   "a heat recovery steam generator with a steam turbine, driven by the gas turbine power Pgt.", "",
                   "- Pgt and the steam turbine power Pst are per unit of the rating of their own turbine. `KST` is "
                   "the share of the steam turbine in the shaft rating. The shaft power Pm and the electrical power "
                   "PE are on the turbine rating `Pnom`.",
                   "- The controller selection, `Fm`, Lset and MWset of the gas turbine work as in "
                   "[CIGRE_GT](#cigre_gt).",
                   "- The supplementary firing `Qs` and the bypass valve opening `Bv` are constant.",
                   "- The pressure controller sets the steam admission valve, between 0 and 1. With the inlet "
                   "pressure above `Prefs` the valve stays fully open and the pressure varies with the load (sliding "
                   "pressure).",
                   "- The over- and under-frequency controls of the steam turbine are not represented.",
                   "- Initial operating point: the gas turbine power must be below the temperature limit and `aset` "
                   "must be positive, so that the governor is selected."],
    "HGOV_MH": ["Mechanical-hydraulic governor with permanent droop `Rp` and temporary droop "
                "`Rt`·s`Tr`/(1 + s`Tr`) on the gate.", ""] + HYDRO,
    "HGOV_PID": ["PID governor. The permanent droop `Rp` acts on the electrical power with `Fpe` = 1 and on the gate "
                 "command with `Fpe` = 0. The integral term has no limits.", ""] + HYDRO,
    "HGOV_DD": ["Double-derivative governor. The speed deviation passes through 1 + s`Kd`/(1 + s`Tf`) + "
                "s²`Kd`/(1 + s`Tf`)². `Tf` = 0 removes both derivatives.", ""] + HYDRO,
    "HGOV_LL": ["Lead-lag governor: three lead-lag stages on the speed deviation, followed by an integral "
                "controller.", ""] + HYDRO,
    "HGOV_PID_KAPLAN": ["PID governor driving a Kaplan turbine with variable blade pitch. The permanent droop `Rp` "
                        "acts on the electrical power with `Fpe` = 1 and on the gate command with `Fpe` = 0. The "
                        "integral term has no limits.", "",
                        "- The blade position b follows the setting bs(u) through the lag `Tblade`.",
                        "- Water column: h = (q/(qg·b))² and `Tw`·dq/dt = `Ho` − h.",
                        "- Turbine power: Pm = q·h·(eff(g) − `Keff`·(bs − b)²) − `Dt`·Δω·g.",
                        "- The product qg·bs·eff must increase with the gate, otherwise the initial gate is not "
                        "defined.",
                        PU],
    "DEGOV1": [],
})

# Lead lines that replace the reference block of the model source.
SOURCE = {
    "HYGOV": "Source: IEEE PES-TR1, governor of Figure 4-3 with the turbine and water column of Figures 4-10a and "
             "4-15.",
    "HGOV_MH": "Source: IEEE PES-TR1, Figures 4-3, 4-10b and 4-15.",
    "HGOV_PID": "Source: IEEE PES-TR1, Figures 4-4, 4-10b and 4-15.",
    "HGOV_DD": "Source: IEEE PES-TR1, Figures 4-5, 4-10b and 4-15.",
    "HGOV_LL": "Source: IEEE PES-TR1, Figures 4-6, 4-10b and 4-15.",
    "HGOV_PID_KAPLAN": "Source: IEEE PES-TR1, Figures 4-4 and 4-17.",
    "DEGOV1": "Woodward diesel governor. Source: NEPLAN V555 turbine-governor model manual.",
}
