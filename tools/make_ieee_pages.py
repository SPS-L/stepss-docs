#!/usr/bin/env python3
"""Generate the model reference pages of the IEEE exciters, stabilizers,
limiters and governors from the RAMSES model sources.

    python3 tools/make_ieee_pages.py RAMSES_DIR

RAMSES_DIR is a checkout of stepss-ramses. For every model listed in PAGES the
script reads models/<kind>/ieee/<kind>_<NAME>.txt, the CODEGEN source RAMSES is
built from, and writes one section: what the model is (the header comments of
the source), the record, the parameter table with units and sample data, the
settings that make it reproduce the model it supersedes, and a download link
to the source. Everything but the sample data and the equivalence
settings comes from the source, so the pages follow the implementation.

The sample data of the exciters and governors are the data sets of the RAMSES
test harnesses (tests/exciters/run_exc_tests.py, tests/governors/run_gov_tests.py),
read from those files; those of the stabilizers and limiters are transcribed
below from Annex H of IEEE Std 421.5-2016. Each set carries its source and any
datum that is not in that source.

The pages are written to src/content/docs/models/ and the sources copied to
public/downloads/models/. Block diagrams are included when
public/images/models/<kind>-<name>-light.svg and -dark.svg exist.
"""
import ast
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ieee_prose import PROSE, SOURCE  # noqa: E402
import make_diagrams  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.dirname(HERE)
PAGES_DIR = os.path.join(DOCS, "src", "content", "docs", "models")
DOWNLOADS = os.path.join(DOCS, "public", "downloads", "models")
IMAGES = os.path.join(DOCS, "public", "images", "models")

H1_NOTE = ("The stabilizer data of Annex H were tuned for the synchronous generator of its Table H.1: 100 MVA, "
           "H = 3.25 s, D = 0, T'do = 6.35 s, T''do = 0.06 s, T''qo = 0.077 s, Xd = 1.071, Xq = 0.704, "
           "X'd = 0.351, X''d = X''q = 0.296, Xl = 0.154 pu, saturation factors 0.07 at 1.0 pu and 0.203 at "
           "1.2 pu, Ra = 0.004 pu. Like every sample set of the standard, they are an example of one application "
           "and not typical values; a stabilizer in particular has to be tuned for the machine it serves.")

# Sentences that the model sources repeat; each page intro states them once instead.
COMMON_SENTENCES = [
    "Stabilizer and limiters come from the PSS, OEL, UEL and SCL slots of SYNC_MACH.",
    "The stabilizer output enters the voltage error.",
    "A lead-lag with a lag time constant below 0.005 s is a gain.",
]


def exc_intro(symbols):
    return ("\n\n"
            "- Enter the stabilizer and the limiters in the `PSS`, `OEL`, `UEL` and `SCL` slots of the `SYNC_MACH` "
            "record (see [Exciter Models](/models/exciters/#stabilizer-and-limiter-slots)). Unless a model says "
            "otherwise, the stabilizer output enters the voltage error.\n"
            "- The block diagrams mark the places where these signals can enter as (a) to (d), in colour. The data "
            "`PSS_LOC`, `OEL_LOC`, `UEL_LOC` and `SCL_LOC` choose among them.\n"
            "- At a summation point, the limiter output is added to the signal. At a take-over gate, it replaces the "
            "signal when it is higher (HV gate, for the UEL) or lower (LV gate, for the OEL).\n"
            "- Symbols: " + symbols + "\n"
            "- A lead-lag with a lag time constant below 0.005 s acts as a gain.\n"
            "- The sample data of IEEE Std 421.5-2016 are an example of one application, not typical values.\n"
            "- Click a diagram to open it at full size.")


DC_SYMBOLS = ("VT and IT are the terminal voltage and the stator current of the generator, EFD is the field voltage, "
              "VFE the exciter field current signal, and SE the saturation factor. In `DC4C`, FEX is the "
              "rectifier regulation function of the standard.")
AC_SYMBOLS = ("VT and IT are the terminal voltage and the stator current of the generator, EFD and IFD its field "
              "voltage and current. VE is the exciter voltage behind the commutating reactance, VFE the exciter "
              "field current signal, and SE the saturation factor. FEX, FEX1 and FEX2 are the rectifier regulation "
              "function of the standard.")
ST_SYMBOLS = ("VT and IT are the terminal voltage and the stator current of the generator, EFD and IFD its field "
              "voltage and current. FEX is the rectifier regulation function of the standard.")

# ------------------------------------------------------------------ pages

PAGES = {
    "exciters/ieee-dc": dict(
        title="IEEE DC Exciters",
        description="The IEEE Std 421.5-2016 dc commutator exciters DC1C, DC2C, DC3A and DC4C in RAMSES",
        intro="The dc commutator exciters of IEEE Std 421.5-2016." + exc_intro(DC_SYMBOLS),
        kind="exc", models=["DC1C", "DC2C", "DC3A", "DC4C"]),
    "exciters/ieee-ac": dict(
        title="IEEE AC Exciters",
        description="The IEEE Std 421.5-2016 alternator-supplied exciters AC1C to AC11C in RAMSES",
        intro="The alternator-supplied rectifier exciters of IEEE Std 421.5-2016." + exc_intro(AC_SYMBOLS),
        kind="exc", models=["AC1C", "AC2C", "AC3C", "AC4C", "AC5C", "AC6C", "AC7C", "AC8C", "AC9C", "AC10C",
                            "AC11C"]),
    "exciters/ieee-st": dict(
        title="IEEE ST Exciters",
        description="The IEEE Std 421.5-2016 static exciters ST1C to ST10C in RAMSES",
        intro="The static exciters of IEEE Std 421.5-2016." + exc_intro(ST_SYMBOLS),
        kind="exc", models=["ST1C", "ST2C", "ST3C", "ST4C", "ST5C", "ST6C", "ST7C", "ST8C", "ST9C", "ST10C"]),
    "exciters/stabilizers-limiters": dict(
        title="Stabilizers and Limiters",
        description="The IEEE Std 421.5-2016 power system stabilizers, overexcitation, underexcitation and stator "
                    "current limiters in RAMSES",
        intro="The power system stabilizers, overexcitation limiters, underexcitation limiters and stator current "
              "limiters of IEEE Std 421.5-2016.\n\n"
              "- Enter each model in the `PSS`, `OEL`, `UEL` or `SCL` slot of a `SYNC_MACH` record. The data `PSS_LOC`, "
              "`OEL_LOC`, `UEL_LOC` and `SCL_LOC` of the exciter choose where its output enters (see "
              "[Exciter Models](/models/exciters/#stabilizer-and-limiter-slots)).\n"
              "- VT is the terminal voltage, IT the stator current, and P and Q the active and reactive power of the "
              "generator, in pu on the machine rating.\n"
              "- The sample data of IEEE Std 421.5-2016 are an example of one application, not typical values.\n"
              "- Click a diagram to open it at full size.",
        kind=None, models=["PSS1A", "PSS2C", "PSS3C", "PSS4C", "PSS5C", "PSS6C", "PSS7C", "OEL2C", "OEL3C",
                           "OEL4C", "UEL1", "UEL2C", "SCL1C", "SCL2C"]),
    "governors/ieee-steam": dict(
        title="Steam Turbine Governors",
        description="The IEEE PES-TR1 steam turbine governors TGOV1, IEEEG1, IEEEG1_LCFB1 and IEESGO in RAMSES",
        intro="The steam turbine-governor models of IEEE PES-TR1 (2013), \"Dynamic Models for Turbine-Governors "
              "in Power System Studies\".",
        kind="tor", models=["TGOV1", "IEEEG1", "IEEEG1_LCFB1", "IEESGO"]),
    "governors/ieee-gas": dict(
        title="Gas Turbine Governors",
        description="The IEEE PES-TR1 gas turbine and combined-cycle governors GAST, GGOV1, GT1, CIGRE_GT and "
                    "CIGRE_CCPP in RAMSES",
        intro="The gas turbine and combined-cycle models of IEEE PES-TR1 (2013), \"Dynamic Models for "
              "Turbine-Governors in Power System Studies\".",
        kind="tor", models=["GAST", "GGOV1", "GT1", "CIGRE_GT", "CIGRE_CCPP"]),
    "governors/ieee-hydro": dict(
        title="Hydro Turbine Governors",
        description="The IEEE PES-TR1 hydro governors HYGOV, HGOV_MH, HGOV_PID, HGOV_DD, HGOV_LL and "
                    "HGOV_PID_KAPLAN in RAMSES",
        intro="The hydro turbine-governor models of IEEE PES-TR1 (2013), \"Dynamic Models for Turbine-Governors "
              "in Power System Studies\". Each `HGOV_` model is a governor with its gate servo, water column "
              "and turbine.",
        kind="tor", models=["HYGOV", "HGOV_MH", "HGOV_PID", "HGOV_DD", "HGOV_LL", "HGOV_PID_KAPLAN"]),
    "governors/other": dict(
        title="Other Governors",
        description="The DEGOV1 diesel governor in RAMSES",
        intro="Governor models found in commercial simulation programs that are not part of IEEE PES-TR1.",
        kind="tor", models=["DEGOV1"]),
}

GOV_WHAT = {
    "TGOV1": "Simple steam turbine-governor",
    "IEEEG1": "Tandem-compound steam turbine-governor",
    "IEEEG1_LCFB1": "IEEEG1 with the LCFB1 outer-loop MW controller",
    "IEESGO": "Steam turbine-governor with reheater",
    "GAST": "Simple gas turbine-governor",
    "GGOV1": "General purpose gas turbine-governor",
    "GT1": "Heavy-duty gas turbine with speed/load governor and temperature control",
    "CIGRE_GT": "Heavy-duty gas turbine of CIGRE Technical Brochure 238",
    "CIGRE_CCPP": "Single-shaft combined-cycle plant of CIGRE Technical Brochure 238",
    "HYGOV": "Hydro governor with mechanical-hydraulic droop and inelastic water column",
    "HGOV_MH": "Mechanical-hydraulic hydro governor with servo and nonlinear turbine",
    "HGOV_PID": "PID hydro governor with servo and nonlinear turbine",
    "HGOV_DD": "Double-derivative hydro governor with servo and nonlinear turbine",
    "HGOV_LL": "Lead-lag hydro governor with servo and nonlinear turbine",
    "HGOV_PID_KAPLAN": "PID hydro governor with a Kaplan turbine",
    "DEGOV1": "Woodward diesel governor",
}

KIND_OF = {"PSS": "pss", "OEL": "oel", "UEL": "uel", "SCL": "scl"}
KEYWORD = {"exc": "EXC", "tor": "TOR", "pss": "PSS", "oel": "OEL", "uel": "UEL", "scl": "SCL"}


def kind_of(name, page_kind):
    if page_kind:
        return page_kind
    return KIND_OF[name[:3]]


# ------------------------------------------------------------------ sample data
# Exciters: (constant of run_exc_tests.py, label). Overrides restore a value of
# the table where the harness moved it for its own operating point.
EXC_SETS = {
    "DC1C": [("DC1C", "Table H.2, with EFDMIN = 0, which the table does not give. KE = 0 makes RAMSES compute "
                      "KE at initialisation, as footnote a of the table asks.")],
    "DC2C": [("DC2C", "Table H.4, with EFDMIN = 0, which the table does not give.")],
    "DC3A": [("DC3A_1", "Table H.6, set 1."), ("DC3A_2", "Table H.6, set 2.")],
    "DC4C": [("DC4C", "Table H.7, power source in position A, with EFDMIN = 0, which the table does not give.",
              {"VRMAX": "2.7", "VRMIN": "-2.7"})],
    "AC1C": [("AC1C", "Table H.8, with VEMIN = 0 and VFEMAX = 99, which the table does not give.")],
    "AC2C": [("AC2C", "Table H.9.")],
    "AC3C": [("AC3C", "Table H.10.")],
    "AC4C": [("AC4C", "Table H.11.")],
    "AC5C": [("AC5C", "Table H.12, with KC = KD = 0, VEMIN = 0 and VFEMAX = 99, which the table does not "
                      "give.")],
    "AC6C": [("AC6C", "Table H.13, with VEMIN = 0, which the table does not give.")],
    "AC7C": [("AC7C_1", "Table H.15 (set 1, brushless exciter)."),
             ("AC7C_2", "Table H.17 (set 2, dc exciter).")],
    "AC8C": [("AC8C", "Table H.18, with VPIDMAX = VRMAX/KA, VPIDMIN = -1 and VEMIN = 0, which the table does "
                      "not give.")],
    "AC9C": [("AC9C_1", "Table H.19 (set 1, thyristor bridge), with VLIM1 = 0 and VLIM2 = -0.1."),
             ("AC9C_2", "Table H.20 (set 2, chopper), with VLIM1 = 0 and VLIM2 = -0.1.")],
    "AC10C": [("AC10C_1", "Table H.21, with every selector at (b) as its note gives, and VEMIN = 0.")],
    "AC11C": [("AC11C_1", "Table H.22, with the stabilizer at (c) and the limiters at (b) as its note gives, "
                          "and VEMIN = 0.")],
    "ST1C": [("ST1C_1", "Table H.23 (set 1)."), ("ST1C_2", "Table H.25 (set 2).")],
    "ST2C": [("ST2C", "Table H.27. The table gives no PI regulator, which KPR = 1 and KIR = 0 remove.")],
    "ST3C": [("ST3C_1", "Table H.28 (set 1, potential source)."),
             ("ST3C_2", "Table H.30 (set 2, compound source).")],
    "ST4C": [("ST4C_1", "Table H.31 (set 1, potential source)."),
             ("ST4C_2", "Table H.32 (set 2, compound source).")],
    "ST5C": [("ST5C_1", "Table H.33.")],
    "ST6C": [("ST6C_1", "Table H.34.")],
    "ST7C": [("ST7C_1", "Table H.35.", {"VMAX": "1.1", "VRMAX": "5."})],
    "ST8C": [("ST8C_1", "Table H.36.")],
    "ST9C": [("ST9C_1", "Table H.37.")],
    "ST10C": [("ST10C_1", "Table H.38, with the stabilizer at (c) and the limiters at (b) as the table note "
                          "asks.")],
}
EXC_SET_NOTES = {
    "ST3C": "Neither table gives the PI regulator, which KPR = 1, KIR = 0 and VPIMAX, VPIMIN = 99, -99 remove.",
    "AC9C": "The tables give SE(E1) = 0.001 at E1 = 4.167 and SE(E2) = 0.01 at E2 = 3.125, a saturation that "
            "grows as the exciter voltage falls; the two factors are exchanged here.",
}

TR1_2015 = "The sample data are the example data of IEEE PES-TR1."
HYDRO_EX = "The sample data are illustrative. Their gate curve is the line gv = g, which has no effect."
# Governors: (expression in the constants of run_gov_tests.py, label).
TOR_SETS = {
    "TGOV1": [("TGOV1", TR1_2015)],
    "GAST": [("GAST", TR1_2015)],
    "IEEEG1": [("IEEEG1", TR1_2015)],
    "IEEEG1_LCFB1": [("IEEEG1_LCFB1", "The sample data are those of [IEEEG1](#ieeeg1), followed by typical LCFB1 data from IEEE PES-TR1.")],
    "IEESGO": [("IEESGO", "The sample data are illustrative.")],
    "GGOV1": [("GGOV1", "The sample data are typical data from IEEE PES-TR1.")],
    "GT1": [("GT1", "The sample data come from Pourbeik and Modau (2008), at an ambient temperature of 18 °C.")],
    "CIGRE_GT": [("CIGRE_GT", "The sample data come from CIGRE Technical Brochure 238, with the temperature limit at 0.915 pu power.")],
    "CIGRE_CCPP": [("CIGRE_GT + ' ' + HRSG", "The sample data are those of [CIGRE_GT](#cigre_gt), followed by steam generator and steam turbine data from CIGRE Technical Brochure 238. The steam turbine has a third of the shaft rating and runs in sliding pressure.")],
    "HYGOV": [("HYGOV", TR1_2015)],
    "HGOV_MH": [("HGOV_MH + SERVO + ' ' + TURB", HYDRO_EX)],
    "HGOV_PID": [("HGOV_PID + SERVO + ' ' + TURB", HYDRO_EX)],
    "HGOV_DD": [("HGOV_DD + SERVO + ' ' + TURB", HYDRO_EX)],
    "HGOV_LL": [("HGOV_LL + SERVO + ' ' + TURB", HYDRO_EX)],
    "HGOV_PID_KAPLAN": [("HGOV_PID + SERVO + ' ' + KAPLAN",
                         "The sample data are illustrative.")],
    "DEGOV1": [("DEGOV1", "The sample data are illustrative.")],
}

# Stabilizers and limiters: Annex H of IEEE Std 421.5-2016, by datum name.
H1_H = 3.25    # inertia constant of the Table H.1 generator (s)
H1_XQ = 0.704  # its quadrature axis synchronous reactance (pu)
OEL2C_BASE = dict(IN=1, TC1oel=0.1, TB1oel=0.1, TC2oel=0.1, TB2oel=0.1, KPoel=0.5, KIoel=0, KDoel=0, TDoel=0.1,
                  VOELmax3=100, VOELmin3=-100, VOELmax2=100, VOELmin2=-100, VOELmax1=10, VOELmin1=-10,
                  Ireset=100, Ten=0.2, Toff=5, ITHoff=0.05, KSCALE=1, TRoel=0.01, Kact=1, ITFpu=3, Iinst=6,
                  Ilim=3, TAoel=0.04, c1=0, K1=0, c2=2, K2=0.0296, VINVmax=100, VINVmin=0, Fixedru=0,
                  Fixedrd=-0.001, TFCL=10, Tmax=10, Tmin=0, KFB=0, KRD=-1000, KRU=1000, KZRU=0.99, SW1=0)
SCL1C_1 = dict(ISCLlim=1.05, TIT=0.005, K=1, TQSCL=0, IQmin=0, VSCLdb=0.1, TINV=30, TDSCL=0, SW1=0, SW2=1,
               KPoex=0, KIoex=0.2, KPuex=0, KIuex=0.2, VSCLmax=1, VSCLmin=0)
SCL2C_BASE = dict(TB1oel=0.1, TC1oel=0.1, TB2oel=0.1, TC2oel=0.1, KPoel=0.5, KIoel=0, KDoel=0, TDoel=0.1,
                  VOELmax3=100, VOELmin3=-100, VOELmax2=100, VOELmin2=-100, VOELmax1=10, VOELmin1=-10,
                  TB1uel=0.1, TC1uel=0.1, TB2uel=0.1, TC2uel=0.1, KPuel=0.5, KIuel=0, KDuel=0, TDuel=0.1,
                  VUELmax3=100, VUELmin3=-100, VUELmax2=100, VUELmin2=-100, VUELmax1=10, VUELmin1=-10,
                  Ireset=100, TenOEL=0.01, TenUEL=0, Toff=5, ITHoff=0.05, TIQoel=0.01, KIQoel=1, TIPoel=0.01,
                  KIPoel=1, TIQuel=0.01, KIQuel=1, TIPuel=0.01, KIPuel=1, TITscl=0.01, ITFpu=1.1, Iinst=5,
                  IinstUEL=1.1, Ilim=1.1, TAoel=0.04, c1=0, K1=0, c2=2, K2=0.0333, VINVmax=100, VINVmin=0,
                  Fixedru=0, Fixedrd=-0.001, TSCL=1, Tmax=1, Tmin=0, KFB=0, SW1=0, KRD=-1000, KRU=1000, KZRU=0.99,
                  TVTscl=0.01, VTmin=0.9, VTreset=0.8, IQminOEL=0.02, IQmaxUEL=-0.02, KPref=0)


def pss4c_band(prefix, k1, t1, t2, k2, t7, t8, k, vmax, vmin):
    d = {}
    p = prefix  # KVL, KL, KI, KH
    t = "T" + p[1:]
    d[p + "1"], d[p + "11"] = k1, 1
    for i, v in zip(range(1, 7), (t1, t2, 0, 0, 0, 0)):
        d["%s%d" % (t, i)] = v
    d[p + "2"], d[p + "17"] = k2, 1
    for i, v in zip(range(7, 13), (t7, t8, 0, 0, 0, 0)):
        d["%s%d" % (t, i)] = v
    d[p], d["V%smax" % p[1:]], d["V%smin" % p[1:]] = k, vmax, vmin
    return d


PSS4C_H40 = dict(H=H1_H, WN1=0, BW1=0, WN2=0, BW2=0, VSTmax=0.15, VSTmin=-0.15)
PSS4C_H40.update(pss4c_band("KVL", 66, 12.1, 14.5, 66, 14.5, 17.4, 0.5, 0.01, -0.01))
PSS4C_H40.update(pss4c_band("KL", 66, 1.73, 2.075, 66, 2.075, 2.491, 3, 0.075, -0.075))
PSS4C_H40.update(pss4c_band("KI", 66, 0.2018, 0.2421, 66, 0.2421, 0.2906, 20, 0.6, -0.6))
PSS4C_H40.update(pss4c_band("KH", 66, 0.01345, 0.01614, 66, 0.01614, 0.01937, 80, 0.6, -0.6))

SPEED_POWER = ("The table does not name the inputs; IC1 = 1 (speed) and IC2 = 2 (electrical power) follow "
               "clause %s.")
SLOT_SETS = {
    "PSS1A": [(dict(IC=1, T6=0, KS=16.7, T5=1.65, A1=0, A2=0, T1=0.15, T2=0.03, T3=0.15, T4=0.03, VSTmax=0.10,
                    VSTmin=-0.066),
               "Table H.26 (for the ST1C data of Table H.25). The table does not name the input; IC = 1 (speed) "
               "is an assumption. A1 = A2 = 0 removes the second-order block, as note 2 of the table asks.")],
    "PSS2C": [(dict(IC1=1, VSI1max=2, VSI1min=-2, TW1=10, TW2=10, T6=0, IC2=2, VSI2max=2, VSI2min=-2, TW3=10,
                    TW4=0, T7=10, KS2=round(10 / (2 * H1_H), 4), KS3=1, T8=0.3, T9=0.15, M=2, N=4, KS1=20,
                    T1=0.16, T2=0.02, T3=0.16, T4=0.02, T10=0, T11=0, T12=0, T13=0, VSTmax=0.20, VSTmin=-0.066,
                    PPSSon=0, PPSSoff=0),
               "Table H.24 (for the ST1C data of Table H.23). KS2 = T7/2H with the H of Table H.1, and TW4 = 0 "
               "and T10 = T11 = 0 bypass the fourth washout and the third lead-lag, as the table notes ask. The "
               "table gives no fourth lead-lag, which T12 = T13 = 0 remove. " + SPEED_POWER % "9.5")],
    "PSS3C": [(dict(IC1=2, KS1=1, T1=0.02, TW1=1.5, IC2=1, KS2=0, T2=1.5, TW2=1.5, TW3=0, A1=0, A2=0, A3=0.02,
                    A4=0, A5=0, A6=0, A7=0, A8=0, VSTmax=0.10, VSTmin=-0.10, PPSSon=0, PPSSoff=0),
               "Table H.39. The table does not name the inputs; IC1 = 2 (electrical power) and IC2 = 1 (speed) "
               "follow clause 9.7.")],
    "PSS4C": [(PSS4C_H40, "Tables H.40 and H.41, with the H of Table H.1. The table gives no notch filter, "
                          "which WN1 = WN2 = 0 remove.")],
    "PSS5C": [(dict(FVL=0.01, KVL=0.5, VVLmax=0.01, VVLmin=-0.01, FL=0.07, KL=3, VLmax=0.075, VLmin=-0.075,
                    FI=0.6, KI=20, VImax=0.6, VImin=-0.6, FH=9, KH=80, VHmax=0.6, VHmin=-0.6, VSTmax=0.15,
                    VSTmin=-0.15), "Table H.42.")],
    "PSS6C": [(dict(IC1=2, VSI1max=2, VSI1min=-2, T1=0.01, KS1=1, T3=0.4405, IC2=1, VSI2max=2, VSI2min=-2,
                    KS2=1, T2=0.01, Macc=20.6838, T4=0.4405, TD=1.7809, K0=1.3322, Ti1=0.06, K1=0.2903,
                    Ti2=0.5794, K2=0.7371, Ti3=3.5414, K3=0.0813, Ti4=1, K4=0, Ki3=1, Ki4=0, KS=1, VSTmax=0.05,
                    VSTmin=-0.05, PPSSon=0.21, PPSSoff=0.19),
               "Table H.43. The table does not name the inputs; IC1 = 2 (electrical power) and IC2 = 1 (speed) "
               "follow clause 9.11.")],
    "PSS7C": [(dict(IC1=1, VSI1max=2, VSI1min=-2, TW1=10, TW2=10, T6=0, IC2=2, VSI2max=2, VSI2min=-2, TW3=10,
                    TW4=0, T7=10, KS2=0.7052, KS3=1, T8=0.5, T9=0.1, M=5, N=1, KS1=50, K0=0.399, Ti1=0.03,
                    K1=1.8462, Ti2=0.0293, K2=0.4231, Ti3=0.2804, K3=0.2104, Ti4=1, K4=0, Ki3=1, Ki4=0,
                    VSTmax=0.05, VSTmin=-0.05, PPSSon=0.21, PPSSoff=0.10),
               "Table H.44. TW4 = 0 bypasses that washout, as the table note asks. " + SPEED_POWER % "9.12")],
    "OEL2C": [(OEL2C_BASE, "Table H.46, set 1 (take-over at the input of the voltage regulator)."),
              (dict(OEL2C_BASE, TC1oel=0.2, TB1oel=2, KPoel=500, TFCL=1, Tmax=1),
               "Table H.46, set 2 (take-over at the output of the voltage regulator)."),
              (dict(OEL2C_BASE, KPoel=0.3, KIoel=1, VOELmax3=0, VOELmax2=0, VOELmax1=0),
               "Table H.46, set 3 (summation point).")],
    "OEL3C": [(dict(IN=1, KSCALE=1, TF=0.02, K1=1, ITFpu=3.7, KOEL=1, TOEL=24, VOELmax1=0.66, VOELmin1=-1,
                    KPOEL=1, VOELmax2=0, VOELmin2=-1),
               "Table H.47. The table leaves KSCALE to be computed from the base of the input signal; 1 here.")],
    "OEL4C": [(dict(QREF=0.4, Tdelay=20, KP=1, KI=1, Vmin=-0.2), "Table H.48.")],
    "UEL1": [(dict(KUC=1.38, KUR=1.95, VURmax=5.8, VUCmax=5.8, KUI=0, KUL=100, VUImax=18, VUImin=-18, TU1=0,
                   TU2=0.05, TU3=0, TU4=0, VUELmax=18, VUELmin=-18),
              "Table H.50. Its stabilizer gain KUF = 3.3 has no datum: the KUF path is not represented.")],
    "UEL2C": [(dict(TUV=5, TUP=5, TUQ=0, Vbias=1, K1=2, K2=2, TQref=0, Kfix=1, Tadj=3, SW1=0, XQ=H1_XQ, KUI=0.5,
                    KUL=0.8, VUImax=0.25, VUImin=0, TU1=0, TU2=0, TU3=0, TU4=0, VUELmax1=0.25, VUELmin1=0,
                    VUELmax2=99, VUELmin2=-99, P0=0, Q0=-0.31, P1=0.3, Q1=-0.31, P2=0.6, Q2=-0.28, P3=0.9,
                    Q3=-0.21, P4=1.02, Q4=0, P5=1.1, Q5=0.14, P6=1.2, Q6=0.315),
               "Table H.51, with the Xq of Table H.1. The table gives five points; P5, Q5 and P6, Q6 lie on the "
               "extension of its last segment. Its stabilizer gain KUF = 0 has no datum.")],
    "SCL1C": [(SCL1C_1, "Table H.52 (set 1, inverse time on the reactive current)."),
              (dict(SCL1C_1, TINV=0, TDSCL=10, SW2=0, KPoex=0.1, KIoex=1, KPuex=0.1, KIuex=1, VSCLmax=0.3),
               "Table H.53 (set 2, fixed time on the reactive current)."),
              (dict(SCL1C_1, TIT=0.1, TQSCL=0.02, IQmin=0.1, TINV=0, SW1=1, SW2=0, KIoex=0.0303, KIuex=0.0303,
                    VSCLmax=0.2, VSCLmin=-0.1),
               "Table H.54 (set 3, on the reactive power).")],
    "SCL2C": [(SCL2C_BASE, "Tables H.55 and H.56, set 1 (take-over at the input of the voltage regulator)."),
              (dict(SCL2C_BASE, TB1oel=12.5, TC1oel=1.5, KPoel=250, VOELmax2=20, VOELmin2=-20, VOELmin1=-8.7,
                    TB1uel=12.5, TC1uel=1.5, KPuel=250, VUELmin1=-8.7),
               "Tables H.55 and H.56, set 2 (take-over at the output of the voltage regulator)."),
              (dict(SCL2C_BASE, KPoel=0.3, KIoel=1, VOELmax3=0, VOELmin3=-0.1, VOELmax2=0, VOELmin2=-0.1,
                    VOELmax1=0, VOELmin1=-0.1, KPuel=0.3, KIuel=1, VUELmax3=0.1, VUELmin3=0, VUELmax2=0.1,
                    VUELmin2=0, VUELmax1=0.1, VUELmin1=0),
               "Tables H.55 and H.56, set 3 (summation point).")],
}

# ------------------------------------------------------------------ equivalence
# The model a C model supersedes and the settings that make it reproduce that
# model, as clause 1.4 and the clause of each superseded model give them.
EQUIV = {
    "DC1C": ("DC1A", "6.2", "the same parameters and EFDMIN = -99"),
    "DC2C": ("DC2A", "6.4", "the same parameters and EFDMIN = -99"),
    "AC1C": ("AC1A", "7.2", "the same parameters, VEMIN = 0 and VFEMAX = 99. EFEMAX and EFEMIN are the VRMAX "
                            "and VRMIN of AC1A"),
    "AC2C": ("AC2A", "7.4", "the same parameters and VEMIN = 0 for a brushless exciter"),
    "AC3C": ("AC3A", "7.6", "the same parameters and no PID controller: KPR = 1, KIR = 0, KDR = 0, "
                            "TDR = 0.1, VPIDMAX = 99 and VPIDMIN = -99"),
    "AC4C": ("AC4A", "7.8", "the same parameters"),
    "AC5C": ("AC5A", "7.10", "the same parameters, KC = 0, KD = 0, VEMIN = 0 and VFEMAX = 99"),
    "AC6C": ("AC6A", "7.12", "the same parameters"),
    "AC8C": ("AC8B", "7.16", "the same parameters, a constant power source (SW1 = 2), KP = 1, "
                             "THETAP = KI = XL = KC1 = 0 and VBMAX = 99. The two models give the "
                             "same results as long as the PID output does not reach its limits"),
    "ST1C": ("ST1A", "8.2", "the same parameters"),
    "ST2C": ("ST2A", "8.4", "the same parameters, XL = THETAP = 0, VBMAX = 999 and no PI controller: "
                            "KPR = 1, KIR = 0, VPIMAX = 99 and VPIMIN = -99"),
    "ST3C": ("ST3A", "8.6", "the same parameters and no PI controller: KPR = 1, KIR = 0, VPIMAX = 99 "
                            "and VPIMIN = -99"),
    "ST5C": ("ST5B", "8.10", "the same parameters"),
    "ST7C": ("ST7B", "8.14", "the same parameters and TA = 0"),
    "PSS2C": ("PSS2B", "9.4", "no fourth lead-lag (T12 = T13 = 0) and the output always on "
                              "(PPSSon = PPSSoff = 0)"),
    "PSS3C": ("PSS3B", "9.6", "the output always on (PPSSon = PPSSoff = 0)"),
    "PSS4C": ("PSS4B", "9.8", "no very low-frequency band (KVL = 0)"),
    "UEL2C": ("UEL2", "11.3", "Vbias = 1, TQref = 0, VUELmax2 = 99, VUELmin2 = -99, SW1 = 0 and "
                              "Kfix = 1"),
}

# ------------------------------------------------------------------ reading


def harness_constants(path):
    """The string constants defined at the top level of a test harness."""
    tree = ast.parse(open(path).read())
    env = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            try:
                value = eval(compile(ast.Expression(node.value), path, "eval"), {"__builtins__": {}}, dict(env))
            except Exception:
                continue
            if isinstance(value, (str, int, float)):
                env[node.targets[0].id] = value
    return env


UNIT = re.compile(r"^(.*?)\s*\(([^()]*)\)\s*$")


REF = re.compile(r"^[A-Z][A-Za-z ,-]*: (clause|Annex|IEEE|section)")


def read_model(path):
    """Title, references, prose paragraphs and data of a model source.

    The header comments open with a title block (the source clause and figure,
    then one line per further reference, "Topic: clause ..."), closed by the
    SPDX line; the paragraphs after it describe the model."""
    lines = open(path).read().splitlines()
    title, refs, prose, data, section, in_title = [], [], [], [], None, True
    for line in lines[2:]:
        s = line.strip()
        if s.startswith("%"):
            section = s
            continue
        if section is None:
            if not s.startswith("!"):
                continue
            body = s[1:].strip()
            if "SPDX" in body:
                in_title = False
            elif "stepss.sps-lab.org" in body:
                continue
            elif in_title:
                if REF.match(body):
                    refs.append(body)
                elif refs:
                    refs[-1] += " " + body
                else:
                    title.append(body)
            else:
                prose.append(body)
        elif section == "%data" and s:
            name, _, comment = s.partition("!")
            desc, unit = comment.strip(), ""
            m = UNIT.match(desc)
            if m and len(m.group(2)) <= 12 and not re.search(r"^[a-d]$|^\d+$|^[A-Z]{2,}$| or | to | - |^position",
                                                             m.group(2)):
                desc, unit = m.group(1), m.group(2)
            unit = {"s2": "s²", "s and s**2": "s, s²"}.get(unit, unit)
            data.append((name.strip(), desc, unit))
    paras, cur = [], []
    for h in prose:
        if h:
            cur.append(h)
        elif cur:
            paras.append(" ".join(cur))
            cur = []
    if cur:
        paras.append(" ".join(cur))
    return re.sub(r" of Figure \d+$", "", " ".join(title)), refs, paras, data


REFNUM = r"[A-Z]?[\d.\-]*\d[a-z]?"
REFWORD = r"(?:clauses?|Annex|section|chapter|Appendix|Tables?)"


def user_text(text):
    """Header prose without the bookkeeping of the standard: clause, annex and
    table references are for the maintainer of the model, not for its user."""
    text = re.sub(r"\s*\([^()]*\b(?:clauses?|Annex|Appendix|Tables?)\b[^()]*\)", "", text)
    text = re.sub(r"[,;]?\s*\b(?:as )?(?:in|of|per|see|from|by)\s+(?:IEEE Std 421\.5-2016,?\s*)?%s\s+%s"
                  r"(?:\s*(?:,|and)\s*(?:%s\s+)?%s)*" % (REFWORD, REFNUM, REFWORD, REFNUM), "", text)
    text = re.sub(r",? as lettered in Figure \d+", "", text)
    text = re.sub(r"\s{2,}", " ", text).replace(" .", ".").replace(" ,", ",")
    return text


def gov_lead(text):
    """The reference block of a governor source as one short source line."""
    subs = [
        (r"IEEE PES-TR1 \(2013\), Dynamic Models for Turbine-Governors in Power System Studies, ", "IEEE PES-TR1, "),
        (r"CIGRE Technical Brochure 238 \(2003\), Modeling of Gas Turbines and Steam Turbines in Combined-Cycle "
         r"Power Plants, ", "CIGRE Technical Brochure 238, "),
        (r"P\. Pourbeik and F\. Modau, Model Development and Field Testing of a Heavy-Duty Gas-Turbine Generator, "
         r"IEEE Transactions on Power Systems, vol\. 23, no\. 2, pp\. 664-672, May 2008, Figure 15 and equation \(2\), "
         r"with typical data in Table III", "Pourbeik and Modau (2008), Figure 15"),
        (r"(?:and )?section [\d.]+(?:, |: )", ""),
        (r", typical data in Appendix C", ""),
        (r",? with typical data", ""),
        (r" and Appendix A; deadband of type 2 of Appendix B", "; type 2 deadband"),
        (r" and equation \(2\)", ""),
        (r"IEEE PES Task Force report \"Test Systems for Voltage Stability Analysis and Security Assessment\" "
         r"\(2015\)", "the IEEE PES report \"Test Systems for Voltage Stability Analysis and Security Assessment\""),
        (r"\s*\(2015\), p\. 11", ""),
    ]
    for a, b in subs:
        text = re.sub(a, b, text)
    if text.startswith(("IEEE PES-TR1", "CIGRE")):
        text = "Source: " + text
    m = re.match(r"^(Source: [^:]*?Figures? [^:.]*?): (.)", text)
    if m:
        text = m.group(1) + ". " + m.group(2).upper() + text[m.end():]
    return user_text(text)


def set_kind(label):
    """What distinguishes one sample set from another, if the label says so."""
    m = re.search(r"\(([^()]*)\)", label)
    if not m:
        return None
    k = re.sub(r"^set \d+,?\s*", "", m.group(1))
    return k[:1].upper() + k[1:] if k else None


def esc(text):
    return re.sub(r"([*_<>\[\]|`])", r"\\\1", text)


def fmt(v):
    if isinstance(v, str):
        return v.rstrip(".") if re.fullmatch(r"-?\d+\.", v) else v
    if v == int(v):
        return "%d" % v
    return "%g" % v


# ------------------------------------------------------------------ writing


def record_block(keyword, name, names, width=80):
    first = "%s %s " % (keyword, name)
    lines, cur = [], first
    for n in names:
        if len(cur) + len(n) + 1 > width and cur.strip() != first.strip():
            lines.append(cur.rstrip())
            cur = " " * len(first)
        cur += n + " "
    lines.append(cur.rstrip())
    return "\n".join(lines)


def diagram_notes(kind, name):
    """The notes of the block diagram, joined into sentences. They are printed
    under the figure rather than drawn in it, where they would be too small."""
    fn = make_diagrams.DIAGRAMS.get("%s-%s" % (kind, name.lower()))
    if fn is None:
        return []
    lines = getattr(fn(make_diagrams.THEMES["light"]), "note_lines", [])
    notes = []
    for line in lines:
        if notes and not notes[-1].endswith("."):
            notes[-1] += " " + line
        else:
            notes.append(line)
    return [re.sub(r"([*_<>\[\]|`])", r"\\\1", n) for n in notes]


def section(name, kind, ramses, exc_env, tor_env):
    fname = "%s_%s.txt" % (kind, name)
    path = os.path.join(ramses, "models", kind, "ieee", fname)
    title, refs, rest, data = read_model(path)
    names = [d[0] for d in data]
    out = ["## %s" % name, ""]

    m = re.match(r"^(IEEE Std 421\.5-2016), (?:clauses?|Annex) [^:]*?(Figures? [^:]*?)?: (Type .*)$", title)
    if m:
        lead = "%s. Source: %s%s." % (m.group(3), m.group(1), ", " + m.group(2) if m.group(2) else "")
    else:
        lead = gov_lead(title if title.endswith(".") else title + ".")
        if name in SOURCE:
            lead = SOURCE[name]
        elif name in PROSE:
            lead = re.split(r"(?<=\.) (?=[A-Z])", lead)[0].replace("; type 2 deadband", "")
    out += [esc(lead), ""]

    light = os.path.join(IMAGES, "%s-%s-light.svg" % (kind, name.lower()))
    if os.path.exists(light):
        alt = "%s block diagram." % name
        for theme, hide in (("light", "dark:sl-hidden"), ("dark", "light:sl-hidden")):
            svg = "/images/models/%s-%s-%s.svg" % (kind, name.lower(), theme)
            out += ['<a href="%s" title="Open the diagram at full size"><img src="%s"' % (svg, svg),
                    '     alt="%s"' % alt, '     class="%s" /></a>' % hide]
        out.append("")

    if name in PROSE or diagram_notes(kind, name):
        prose = PROSE.get(name, [])
        k = next((i for i, x in enumerate(prose) if x.startswith("- ")), len(prose))
        lead_paras = [x for x in prose[:k] if x]
        for x in lead_paras:
            out += [x, ""]
        tail = ("- Initial operating point", "- Every per unit", "- Speed deviations are per unit")
        first = [x for x in prose[k:] if x and not x.startswith(tail)]
        last = [x for x in prose[k:] if x.startswith(tail)]
        items = first + ["- " + n for n in diagram_notes(kind, name)] + last
        if items:
            out += items + [""]
        rest = []
    for p in rest:
        text = user_text(p)
        for common in COMMON_SENTENCES:
            text = text.replace(common, "").strip()
        text = re.sub(r"  +", " ", text)
        if text:
            out += [esc(text), ""]

    out += ["### Record", "", "```", record_block(KEYWORD[kind], name, names), "```", ""]

    sets = []
    if kind == "exc":
        for entry in EXC_SETS.get(name, []):
            const, label = entry[0], entry[1]
            values = exc_env[const].split()
            if len(values) != len(names):
                raise SystemExit("%s: %d data in %s, %d in the model" % (name, len(values), const, len(names)))
            vals = dict(zip(names, values))
            vals.update(entry[2] if len(entry) > 2 else {})
            sets.append((vals, label))
    elif kind == "tor":
        for expr, label in TOR_SETS.get(name, []):
            values = eval(expr, {"__builtins__": {}}, dict(tor_env)).split()
            if len(values) != len(names):
                raise SystemExit("%s: %d data in %s, %d in the model" % (name, len(values), expr, len(names)))
            sets.append((dict(zip(names, values)), label))
    else:
        for vals, label in SLOT_SETS.get(name, []):
            missing, extra = set(names) - set(vals), set(vals) - set(names)
            if missing or extra:
                raise SystemExit("%s: missing %s, unknown %s" % (name, sorted(missing), sorted(extra)))
            sets.append((vals, label))

    out += ["### Parameters", ""]
    head = "| Datum | Description | Unit |"
    rule = "|---|---|---|"
    for i in range(len(sets)):
        head += (" Sample |" if len(sets) == 1 else " Set %d |" % (i + 1))
        rule += "---:|"
    out += [head, rule]
    for n, desc, unit in data:
        row = "| `%s` | %s | %s |" % (n, esc(desc[:1].upper() + desc[1:]), esc(unit))
        for vals, _ in sets:
            row += " %s |" % fmt(vals[n])
        out.append(row)
    out.append("")
    if sets:
        if kind == "tor":
            out += [sets[0][1], ""]
        else:
            what = "The sample data come" if len(sets) == 1 else "The sample sets come"
            out += ["%s from IEEE Std 421.5-2016." % what, ""]
            kinds = [set_kind(label) for _, label in sets]
            if len(sets) > 1 and all(kinds):
                out += ["- Set %d: %s" % (i + 1, k) for i, k in enumerate(kinds)]
                out.append("")

    if name in EQUIV:
        old, clause, how = EQUIV[name]
        out += ["### %s data" % old, "",
                "%s replaces %s. To use %s data, enter %s with %s."
                % (name, old, old, name, how), ""]

    os.makedirs(os.path.join(DOWNLOADS, kind), exist_ok=True)
    shutil.copyfile(path, os.path.join(DOWNLOADS, kind, fname))
    out += ["### Source", "",
            "CODEGEN description of the model: [download `%s`](/downloads/models/%s/%s)." % (fname, kind, fname), ""]
    return out


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    ramses = os.path.abspath(sys.argv[1])
    exc_env = harness_constants(os.path.join(ramses, "tests", "exciters", "run_exc_tests.py"))
    tor_env = harness_constants(os.path.join(ramses, "tests", "governors", "run_gov_tests.py"))
    for slug, page in PAGES.items():
        out = ["---", "title: %s" % page["title"], "description: %s" % page["description"], "---", "",
               "<!-- Generated by tools/make_ieee_pages.py from the RAMSES model sources: edit that script or the "
               "sources, not this file. -->", "", page["intro"] + (
                   "" if "Click a diagram" in page["intro"] else "\n\nClick a diagram to open it at full size."), ""]
        if page.get("note"):
            out += [":::note[Sample data]", page["note"], ":::", ""]
        out += ["| Model | Description |", "|---|---|"]
        for name in page["models"]:
            kind = kind_of(name, page["kind"])
            title = read_model(os.path.join(ramses, "models", kind, "ieee", "%s_%s.txt" % (kind, name)))[0]
            m = re.search(r"Type (\S+) (.*)$", title)
            what = m.group(2) if m and m.group(1) == name else GOV_WHAT[name]
            out.append("| [`%s`](#%s) | %s |" % (name, name.lower(), esc(what[:1].upper() + what[1:])))
        out.append("")
        for name in page["models"]:
            out += section(name, kind_of(name, page["kind"]), ramses, exc_env, tor_env)
        path = os.path.join(PAGES_DIR, slug + ".md")
        with open(path, "w") as f:
            f.write("\n".join(out).rstrip("\n") + "\n")
        print("wrote", os.path.relpath(path, DOCS))


if __name__ == "__main__":
    main()
