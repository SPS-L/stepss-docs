"""User-facing descriptions of the IEEE models, one per model.

make_ieee_pages.py prints these under each block diagram in place of the
header comments of the model source, which are written for the maintainer of
the model (references to figures, footnotes and tables of the standard, and
the reasons behind implementation choices). Each entry is Markdown and is
printed as it stands. Keep to what a user needs to choose data and read the
results: what each switch does, which data remove a part of the model, and
what the initial operating point must satisfy.
"""

LOC2 = "- Limiter inputs: `OEL_LOC`, `UEL_LOC`, `SCL_LOC` = 1 summation point (a), 2 take-over (b)."
LOC2_REG = ("- Limiter inputs: `OEL_LOC`, `UEL_LOC`, `SCL_LOC` = 1 summation point (a), 2 take-over at the "
            "voltage regulator input (b).")
LOC3 = ("- Limiter inputs: `OEL_LOC`, `UEL_LOC`, `SCL_LOC` = 1 summation point (a), 2 take-over at the voltage "
        "error (b), 3 take-over at the voltage regulator output (c).")
KE0 = ("- `KE` = 0 stands for a self-excited field with its rheostat trimmed: RAMSES replaces it with the value "
       "that makes the regulator output zero at the initial operating point.")
SELECT = ("- Limiter paths: while the UEL acts at (b) its own path replaces the AVR path, and likewise for the "
          "OEL. With `PSS_LOC` = 2 the stabilizer enters the voltage error while no limiter acts, and the "
          "stabilizer path (c) while one does.")
PSS_IN = ("Inputs chosen by `IC1` and `IC2`: 1 rotor speed deviation (pu), 2 electrical power PT (pu on the "
          "machine rating), any other value no signal.")
PSS_LOGIC = ("- Output switch: the output turns on when PT rises above `PPSSon` and off when it falls below "
             "`PPSSoff` (`PPSSoff` < `PPSSon`). `PPSSon` = `PPSSoff` = 0 keeps it on at any power.")
CANON = ("- Phase compensation in canonical form: four integrators 1/(sTi1), 1/(sTi2), Ki3/(sTi3), Ki4/(sTi4) "
         "fed back through their sum. `Ki3`, `Ki4` = 1 keeps that integrator, 0 removes it; `Ki4` must be 0 "
         "when `Ki3` is.")

PROSE = {
    # ----------------------------------------------------------- DC
    "DC1C": [LOC2, KE0, "- `TF` = 0 removes the rate feedback."],
    "DC2C": [LOC2, "- The regulator output limits scale with the terminal voltage: VT·`VRMAX`, VT·`VRMIN`.", KE0,
             "- `TF` = 0 removes the rate feedback."],
    "DC3A": ["The model has no stabilizer or limiter inputs. The regulator is a rheostat with three positions: "
             "the exciter input is `VRMAX` when the voltage error exceeds `KV`, `VRMIN` when it is below "
             "−`KV`, and the rheostat setting VRH in between.", "", KE0],
    "DC4C": [LOC2, KE0,
             "- `TDR` = 0 removes the derivative channel of the PID and `TF` = 0 the rate feedback."],
    # ----------------------------------------------------------- AC
    "AC1C": [LOC2, "- `TF` = 0 removes the rate feedback."],
    "AC2C": [LOC2, "- `TF` = 0 removes the rate feedback."],
    "AC3C": [LOC2, "- `TF` = 0 removes the rate feedback and `TDR` = 0 the derivative channel of the PID."],
    "AC4C": [LOC2],
    "AC5C": [LOC2, "- `TF1` = 0 removes the rate feedback.",
             "- `KC` = `KD` = 0, with the loaded saturation data, reproduces the AC5A response."],
    "AC6C": [LOC2, "- The exciter field voltage limits scale with the terminal voltage: VT·`EFEMAX`, VT·`EFEMIN`."],
    "AC7C": ["- Stabilizer input: `PSS_LOC` = 1 voltage error (a), 2 after the take-over UEL (b).",
             LOC3[:-1] + "; `OEL_LOC` = 4 take-over at the output of the field current regulator (d).",
             "- `SW2` = 1: the field current regulator is supplied from VB; `SW2` = 2: from the exciter output, "
             "`KR`·EFD.",
             "- `TDR` = 0 removes the derivative channel of the PID and `TF` = 0 the rate feedback."],
    "AC8C": ["- Stabilizer input: `PSS_LOC` = 1 voltage error (a), 2 after the take-over UEL (b).", LOC3,
             "- `TDR` = 0 removes the derivative channel of the PID."],
    "AC9C": ["- Limiter inputs: `OEL_LOC`, `UEL_LOC`, `SCL_LOC` = 1 summation point (a), 2 take-over at the "
             "input of the field current regulator (b).",
             "- `KI2` = `KC2` = 0 and `VB2MAX` = 0 remove the compound source VB2.",
             "- Power stage: `SCT` ≠ 0 is a thyristor bridge. `SCT` = 0 is a chopper, whose output is VCT "
             "while VAVR is at or above `VLIM1`, zero between `VLIM2` and `VLIM1`, and −VFW below `VLIM2`, "
             "VFW = `KFW`·VFE within [`VFWMIN`, `VFWMAX`].",
             "- `TDR` = 0 removes the derivative channel of the PID."],
    "AC10C": ["- Stabilizer input: `PSS_LOC` = 1 voltage error (a), 2 voltage error or stabilizer path (b), "
              "3 stabilizer path at the AVR output (c).", LOC3, SELECT,
              "- The second lead-lag of each path is limited to ±(`VRMAX` − `VRMIN`)·`TB1`/(`KR`·`TC1`), with "
              "the UEL and OEL time constants in their paths and `VRSMAX` − `VRSMIN` in the stabilizer path. "
              "`TC1`, `TUC1` and `TOC1` must not be zero.",
              "- `KI2` = `KC2` = 0 and `VB2MAX` = 0 remove the compound source VB2.",
              "- Current control subsystem: `SWEXC` = 1 feeds back EFD, 2 feeds back VFE. `KCR` = 0 removes the "
              "exciter field current regulator and `KLIM` = 0 the field current limiter; with both at zero the "
              "subsystem passes its input within [`VRMIN`, `VRMAX`]."],
    "AC11C": ["- Stabilizer input: `PSS_LOC` = 1 voltage error (a), 2 voltage error or stabilizer regulator (b), "
              "3 stabilizer regulator at the AVR output (c).", LOC3,
              SELECT.replace("path replaces the AVR path", "regulator replaces the AVR regulator")
                    .replace("stabilizer path (c)", "stabilizer regulator (c)"),
              "- `VBOOST` = 0 removes the additive source VB2 and `VBOOST` = 2 keeps it on."],
    # ----------------------------------------------------------- ST
    "ST1C": ["- Stabilizer input: `PSS_LOC` = 1 voltage error (a), 2 regulator output (b).",
             "- Limiter inputs: `OEL_LOC`, `UEL_LOC` = 1 summation point (a), 2 take-over at the voltage error "
             "(b), 3 take-over at the regulator output (c); `SCL_LOC` = 1 summation point (a), 2 take-over at "
             "the regulator input (b), 3 take-over at the inner-loop output (c).",
             "- `TF` = 0 removes the rate feedback."],
    "ST2C": [LOC2_REG, "- `TF` = 0 removes the rate feedback."],
    "ST3C": [LOC2_REG, "- `KPR` = 1, `KIR` = 0 and `VPIMAX`, `VPIMIN` = ±99 remove the PI regulator."],
    "ST4C": ["- Stabilizer input: `PSS_LOC` = 1 summation point before the take-over UEL (a), 2 after it (b).",
             "- Limiter inputs: `OEL_LOC`, `UEL_LOC`, `SCL_LOC` = 1 summation point (a), 2 take-over at the "
             "voltage regulator input (b), 3 take-over at the inner loop output (c)."],
    "ST5C": ["The stabilizer output enters after the take-over limits.", "", LOC2_REG,
             "- Limiter paths: while the UEL acts at (b) its own lead-lags replace those of the AVR, and likewise "
             "for the OEL.",
             "- The first lead-lag of each path is limited to [`VRMIN`/`KR`, `VRMAX`/`KR`]."],
    "ST6C": ["The stabilizer output enters at the input of the PI voltage regulator.", "",
             "- Limiter inputs: `OEL_LOC`, `UEL_LOC`, `SCL_LOC` = 1 summation point at the voltage error (a), "
             "2 take-over at the voltage regulator input (b), 3 summation point at the PI regulator input (c), "
             "4 take-over at the inner loop output (d).",
             "- The field current limiter output VFCL caps the PI regulator when it is below `VAMAX`, and also "
             "enters the LV gate before the bridge."],
    "ST7C": ["The stabilizer output enters at the voltage regulator input.", "",
             "- Limiter inputs: `OEL_LOC`, `UEL_LOC`, `SCL_LOC` = 1 summation point at the voltage reference (a), "
             "2 take-over at the voltage reference (b), 3 take-over at the voltage regulator output (c).",
             "- The limited voltage reference is available as the observable `VFB`.",
             "- The field voltage feedback FB is subtracted after the lead-lag and also moves the limits of the "
             "two gates after `KPA`."],
    "ST8C": ["The stabilizer output enters the voltage error.", "",
             "- Limiter inputs: `OEL_LOC`, `UEL_LOC`, `SCL_LOC` = 1 summation point (a), 2 take-over at the "
             "field current regulator input (b).",
             "- EFD = VR·VB1 + VB2. `KI2` = `KC2` = `VB2MAX` = 0 removes the second source VB2."],
    "ST9C": ["The stabilizer output enters the voltage error.", "",
             "- Limiter inputs: `OEL_LOC`, `UEL_LOC`, `SCL_LOC` = 1 summation point at the voltage error (a), "
             "2 take-over (b).",
             "- The regulator output is `KA` times the HV gate output plus Z; `KU` sets how sharply Z switches "
             "between `TA` and `TAUEL`."],
    "ST10C": ["- Stabilizer input: `PSS_LOC` = 1 voltage error (a), 2 voltage error or stabilizer path (b), "
              "3 stabilizer path at the AVR output (c).", LOC3, SELECT,
              "- The second lead-lag of each path is limited to ±(`VRMAX` − `VRMIN`)·`TB1`/(`KR`·`TC1`), with "
              "the UEL and OEL time constants in their paths and `VRSMAX` − `VRSMIN` in the stabilizer path. "
              "`TC1`, `TUC1` and `TOC1` must not be zero."],
    # ----------------------------------------------------------- PSS
    "PSS1A": ["Input chosen by `IC`: 1 rotor speed deviation (pu), 2 electrical power PT (pu on the machine "
              "rating), any other value no signal. `T5` = 0 bypasses the washout."],
    "PSS2C": [PSS_IN, "",
              "- Ramp-tracking filter [(1 + sT8)/(1 + sT9)^M]^N, `M` from 1 to 5, `N` from 0 to 4 (`N` = 0 "
              "bypasses it).",
              "- A washout time constant of 0 (`TW1` to `TW4`) bypasses that washout.", PSS_LOGIC],
    "PSS3C": [PSS_IN, "", "- A washout time constant of 0 (`TW1` to `TW3`) bypasses that washout.", PSS_LOGIC],
    "PSS4C": ["Four bands, each the difference of two branches, act on the rotor speed deviation: the very low, "
              "low and intermediate bands through the speed transducer, the high band through the electrical "
              "power transducer, with a negative sign. Each transducer is followed by the same two optional "
              "notch filters."],
    "PSS5C": ["A single input, the rotor speed deviation, reaches the four bands through the two transducers and "
              "the gain 66. Each band is set by its centre frequency and gain only."],
    "PSS6C": [PSS_IN, "", "- `TD` = 0 bypasses the washout.",
              "- `T4` = 0 removes the derivative path of input 2.", CANON, PSS_LOGIC],
    "PSS7C": [PSS_IN, "",
              "- Ramp-tracking filter [(1 + sT8)/(1 + sT9)^M]^N, `M` from 1 to 5, `N` from 0 to 4 (`N` = 0 "
              "bypasses it).",
              "- A washout time constant of 0 (`TW1` to `TW4`) bypasses that washout.", CANON, PSS_LOGIC],
    # ----------------------------------------------------------- OEL
    "OEL2C": ["The limiter lets the field current (or voltage) exceed its continuous rating `ITFpu` for a time "
              "that shortens as the overload grows, then ramps its reference down to the continuous value. Terr "
              "is the time left before it acts.", "",
              "- Input chosen by `IN`: 1 field current, 2 field voltage, in the exciter's per unit. A negative "
              "input counts as zero in the inverse-time terms.",
              "- Summation point use: `VOELmax1` = 0 and `VOELmin1` < 0. Take-over use: `VOELmax1` above the "
              "exciter signal it competes with at the LV gate.",
              "- `Fixedrd` < 0 runs the timer back while the input is below `ITFpu`. `Ten` = 0 enables the "
              "limiter at once.",
              "- Initial operating point: the input must be below `ITFpu`."],
    "OEL3C": ["- Input chosen by `IN`: 1 field current, 2 field voltage, in the exciter's per unit; `KSCALE` "
              "converts it to per unit of its rated value.",
              "- `K1` = 1 gives a linear characteristic, `K1` = 2 a quadratic one.",
              "- The `KPOEL` path acts while the integrator output is negative.",
              "- Initial operating point: the input must be below `ITFpu`."],
    "OEL4C": ["The limiter acts on the reactive power QT (pu on the machine rating). It passes the error "
              "`QREF` − QT at once when positive; when negative, only after QT has stayed above `QREF` for "
              "`Tdelay`, the count restarting whenever QT drops below `QREF`. The PI output stays within "
              "[`Vmin`, 0].", "",
              "- Initial operating point: QT must be below `QREF`."],
    # ----------------------------------------------------------- UEL
    "UEL1": ["The limit is a circle in the P–Q plane: |`KUC`·VT − j·IT| = √((`KUC`·VT − Q/VT)² + (P/VT)²), "
             "compared with the radius `KUR`·VT, all in pu on the machine rating. The two sides are capped at "
             "`VUCmax` and `VURmax`.", "",
             "- The `KUF` path of the standard, fed by the voltage regulator's stabilizing signal, is not "
             "represented.",
             "- Initial operating point: inside the limit. With `KUI` = 0 the PI reduces to the gain `KUL`."],
    "UEL2C": ["The limit curve Q'(P') passes through the seven points (`P0`, `Q0`) to (`P6`, `Q6`), given in "
              "increasing P for VT = 1 pu, and continues straight beyond the first and last points. A curve "
              "with fewer segments places its spare points on the extension of its last segment.", "",
              "- `Vbias` = 1 makes the voltage bias u equal to VTF.",
              "- `SW1` = 0 uses the fixed gain `Kfix`; any other value the adaptive gain Kadj, limited to "
              "[0.1, 1]. `XQ` (quadrature-axis synchronous reactance, pu) is used only for Kadj but must be "
              "positive in both cases.",
              "- The `KUF` and `KFB` paths of the standard are not represented.",
              "- Initial operating point: inside the limit. With `KUI` = 0 the PI reduces to the gain `KUL`."],
    # ----------------------------------------------------------- SCL
    "SCL1C": ["- `SW1` = 0 decides overexcited or underexcited from the reactive current; any other value from "
              "the reactive power, with the dead band `VSCLdb`.",
              "- Initial operating point: IT must be below `ISCLlim`."],
    "SCL2C": ["The limiter has an overexcited (OEL) and an underexcited (UEL) channel acting on the stator "
              "current. Its timer, ramp and inverse-time logic are those of OEL2C.", "",
              "- Set each channel's limits for the location the exciter uses it at.",
              "- A delay of 0 means no delay.",
              "- Initial operating point: IT below `ITFpu` and the terminal voltage above `VTmin`."],
}

# ------------------------------------------------------------------ governors
# For a governor the lead line keeps only its first sentence (the source); these
# lists replace the rest of the header.

PU = "- Speed deviations are per unit of nominal speed; every other per unit value is on the machine base."
SELECT_GT = ("- Low value select: the controller that is not selected follows the selected output, so that it takes "
             "over without a jump. A controller with a proportional gain does this through its integral term; one "
             "without integrates its error within [`min`, `max`] and rests on `max`.")
HYDRO = [
    "- Turbine: nonlinear inelastic water column; `beta` = 0 drops the nonlinearity.",
    "- The gate curve includes the no-load flow and the turbine gain, so set `qnl` = 0 and `At` = 1 when you "
    "use it.",
    "- The damping `Dt` multiplies the speed deviation by the gate.",
    "- `db2` = 0 removes the backlash; the servo lag `Tbl` follows it.",
    PU,
]

PROSE.update({
    "IEEEG1": ["The high-pressure (`K1`, `K3`, `K5`, `K7`) and low-pressure (`K2`, `K4`, `K6`, `K8`) outputs both "
               "drive the machine shaft, so the model represents a tandem-compound unit."],
    "IEEEG1_LCFB1": ["IEEEG1 with the outer-loop MW controller LCFB1, which shifts the load reference. The "
                     "high-pressure (`K1`, `K3`, `K5`, `K7`) and low-pressure (`K2`, `K4`, `K6`, `K8`) outputs "
                     "both drive the machine shaft.", "",
                     "- LCFB1: the deadband is followed by the error limit `emax`; the output is limited to "
                     "±`Irmax` like the integrator, without windup."],
    "IEESGO": ["- The power limits act on the controller output only; nothing winds up behind them."],
    "GGOV1": ["- `flag` = 1 and `Dm` < 0 use the speed itself rather than its deviation.",
              "- A PI with zero proportional gain integrates its error directly rather than following fsr; the "
              "load limiter integral then rests at 1, where it starts.",
              "- The acceleration limiter integrates with gain `Ka` while selected, through a lag `Tacc`.",
              "- The error limits follow the deadband.",
              "- `rup` and `rdown` limit the rate of the load limiter output, through the lag `Trl`.",
              "- The engine delay `Teng` is a second-order Padé approximation.",
              "- Every per unit value is on the machine base."],
    "GT1": ["A speed/load governor and a temperature controller compete at a low value select. Each "
            "controller integrates within its own limits.", "",
            "- `Lset` makes the governor input zero at the initial point; `MWset` is the initial electrical "
            "power.",
            "- Initial operating point: the governor is selected, so the power must be below the maximum power.",
            "- Every per unit value is on the machine base."],
    "CIGRE_GT": ["A speed/load governor, an acceleration controller and a temperature controller compete at a "
                 "low value select. Each controller output is limited to [`min`, `max`].", "",
                 SELECT_GT,
                 "- The heat is divided by F(ω) before the temperature measurement; points with y = 1 leave it "
                 "out.",
                 "- `Fm` = 0 sets the fuel multiplier to 1, `Fm` = 1 to the speed.",
                 "- `Lset` makes the speed error zero at the initial point; `MWset` is the initial electrical "
                 "power.",
                 "- Initial operating point: the governor is selected, so the power must be below the "
                 "temperature limit, and `aset` must be positive.",
                 "- Every per unit value is on the machine base."],
    "CIGRE_CCPP": ["A single-shaft combined-cycle plant: the gas turbine of CIGRE_GT, a heat recovery steam "
                   "generator and steam turbine driven by the gas turbine power Pgt, and the shaft power "
                   "(1 − `KST`)·Pgt + `KST`·Pst.", "",
                   "- Pgt and Pst are per unit of their own turbine rating; `KST` is the share of the shaft rating "
                   "from the steam turbine. The shaft power and the electrical power fed back to the gas turbine "
                   "are on the machine base.",
                   "- Gas turbine: as CIGRE_GT, with the same select logic, deadband, speed function F, `Fm`, "
                   "`Lset` and `MWset`.",
                   "- Steam side: the supplementary firing `Qs` and the bypass valve opening `Bv` are constant.",
                   "- The over- and under-frequency controls are not represented, so the steam valve follows the "
                   "pressure controller. It integrates within [0, 1]; with the inlet pressure above `Pref` it "
                   "rests at 1 and the plant runs in sliding pressure.",
                   "- Initial operating point: steady state from the shaft power, which sets Pgt; the gas turbine "
                   "governor is selected, so the power must be below the temperature limit and `aset` positive."],
    "HGOV_MH": ["Mechanical-hydraulic governor: permanent droop `Rp` and temporary droop "
                "`Rt`·s`Tr`/(1 + s`Tr`) on the gate.", ""] + HYDRO,
    "HGOV_PID": ["PID governor, with the permanent droop on the electrical power or on the gate command. The "
                 "integral term has no limits.", ""] + HYDRO,
    "HGOV_DD": ["Double-derivative governor: the speed path is 1 + s`Kd`/(1 + s`Tf`) + s²`Kd`/(1 + s`Tf`)², "
                "the one gain `Kd` on both derivatives. `Tf` = 0 removes both derivatives.", ""] + HYDRO,
    "HGOV_LL": ["Lead-lag governor: three lead-lag stages on the speed and an integral controller.", ""] + HYDRO,
    "HGOV_PID_KAPLAN": ["PID governor, with the permanent droop on the electrical power or on the gate command, "
                        "driving a variable-pitch Kaplan turbine. The integral term has no limits.", "",
                        "- The gate g sets a flow coefficient qg(g). The gate command u also sets the blade "
                        "setting bs(u), which the blade b follows through the lag `Tblade`.",
                        "- Water column: inelastic, h = (q/(qg·b))², `Tw`·dq/dt = `Ho` − h.",
                        "- Turbine power q·h·(eff(g) − `Keff`·(bs − b)²) − `Dt`·Δω·g.",
                        "- qg·bs·eff must increase with the gate, so that the initial gate is defined.",
                        "- `db2` = 0 removes the backlash; the servo lag `Tbl` follows it.",
                        PU],
})

# Lead lines that need more than their first sentence trimmed.
SOURCE = {
    "HYGOV": "Source: IEEE PES-TR1, governor of Figure 4-3 with the turbine and water column of Figures 4-10a and "
             "4-15.",
}
