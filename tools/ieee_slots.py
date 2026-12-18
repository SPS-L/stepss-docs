"""IEEE stabilizer, OEL, UEL and SCL diagrams. See ieee_diagrams.py."""

SIG = "VSI1, VSI2: rotor speed deviation (IC1, IC2 = 1) or electrical power PT (= 2)."
ONOFF = "PSS on: output switched on above PPSSon and off below PPSSoff (always on with PPSSon = PPSSoff = 0)."
TRANS = ("1 + 0.001759 s", "1 + 0.017823 s + 0.00012739 s²")


def slots(D, M):
    def fr(a, b, **kw):
        return {"t": [a, b], "frac": True, **kw}

    def S(signs, **kw):
        return {"t": "S", "signs": signs, **kw}

    def wo(t):
        return fr("s" + t, "1 + s" + t)

    def lim(hi, lo, **kw):
        return {"t": ["Limit"], "hi": hi, "lo": lo, **kw}

    def onoff(c, x, y, sig="VPSS"):
        """Output limit result (node x) times the on/off logic, to VS."""
        m, = c.row(x.r + 46, y, [{"t": "X"}])
        c.link(x, m, sig)
        c.bot_in(m, "PSS on (0 or 1)", length=34)
        c.out(m, "VS", 40)

    def pss1a(t):
        c = D(600, 100, t)
        y = 60
        c.start(14, y, "VSI")
        n = c.row(56, y, [fr("1", "1 + sT6"), fr("KS·sT5", "1 + sT5"),
                          fr("1", "1 + A1·s + A2·s²"), fr("1 + sT1", "1 + sT2"),
                          fr("1 + sT3", "1 + sT4"), lim("VSTmax", "VSTmin")])
        c.arrow(44, y, 56, y)
        c.out(n[-1], "VS", 40)
        c.notes(14, 140, ["VSI: rotor speed deviation (IC = 1) or electrical power PT (IC = 2)."])
        return c

    def dual_front(c, y1, y2):
        """Inputs 1 and 2 of PSS2C and PSS7C, to the ramp-tracking filter
        and the junction that removes input 2 again. Returns that junction."""
        c.start(14, y1, "VSI1")
        a = c.row(64, y1, [lim("VSI1max", "VSI1min"), wo("TW1"), wo("TW2"), fr("1", "1 + sT6"),
                           S({"l": "+", "b": "+"}), ["Ramp-tracking filter", "[(1 + sT8) / (1 + sT9)^M]^N"],
                           S({"l": "+", "b": M})])
        c.arrow(52, y1, 64, y1)
        c.start(14, y2, "VSI2")
        b = c.row(64, y2, [lim("VSI2max", "VSI2min"), wo("TW3"), wo("TW4"), fr("KS2", "1 + sT7")])
        c.arrow(52, y2, 64, y2)
        s1, s2 = a[4], a[6]
        tx = b[-1].r + 16
        k3 = c.blk(s1.cx - 26, (y1 + y2) / 2 + 4, ["KS3"], w=52, h=34)
        c.dot(tx, y2)
        c.poly([(b[-1].r, y2), (s1.cx, y2), (s1.cx, k3.b)])
        c.arrow(s1.cx, k3.t, s1.cx, s1.b)
        c.poly([(tx, y2), (tx, y2 + 44), (s2.cx, y2 + 44), (s2.cx, s2.b)])
        c.sig(b[-1].r + 4, y2 - 7, "X7", anchor="start", size=10)
        return s2

    def pss2c(t):
        c = D(600, 100, t)
        y1, y2, y3 = 80, 170, 290
        s2 = dual_front(c, y1, y2)
        n = c.row(110, y3, [fr("KS1·(1 + sT1)", "1 + sT2"), fr("1 + sT3", "1 + sT4"),
                            fr("1 + sT10", "1 + sT11"), fr("1 + sT12", "1 + sT13"),
                            lim("VSTmax", "VSTmin")])
        c.wrap(s2, n[0], y2 + 70)
        onoff(c, n[-1], y3)
        c.notes(14, 360, [SIG, "Ramp-tracking filter: M from 1 to 5, N from 0 to 4 (N = 0 bypasses it).", ONOFF])
        return c

    def pss3c(t):
        c = D(600, 100, t)
        y1, y2, y3 = 70, 160, 270
        c.start(14, y1, "VSI1")
        a = c.row(64, y1, [fr("KS1", "1 + sT1"), wo("TW1"), S({"l": "+", "b": "+"}), wo("TW3")])
        c.arrow(52, y1, 64, y1)
        c.start(14, y2, "VSI2")
        b = c.row(64, y2, [fr("KS2", "1 + sT2"), wo("TW2")])
        c.arrow(52, y2, 64, y2)
        c.poly([(b[-1].r, y2), (a[2].cx, y2), (a[2].cx, a[2].b)])
        n = c.row(110, y3, [fr("1 + A1·s + A2·s²", "1 + A3·s + A4·s²"),
                            fr("1 + A5·s + A6·s²", "1 + A7·s + A8·s²"), lim("VSTmax", "VSTmin")])
        c.wrap(a[-1], n[0], y2 + 45)
        onoff(c, n[-1], y3)
        c.notes(14, 340, [SIG, ONOFF])
        return c

    def pss4c(t):
        c = D(600, 100, t)
        y1, y2 = 105, 255
        c.start(14, y1, "Δω")
        lw = c.row(56, y1, [fr(*TRANS), {"t": ["Notch filters", "WN1, BW1, WN2, BW2"]}])
        c.arrow(40, y1, 56, y1)
        c.start(14, y2, "−PE")
        hw = c.row(56, y2, [fr("s²", "(1 + s)²·(1 + s/80)"), fr("1", "1 + 2Hs"),
                            {"t": ["Notch filters", "WN1, BW1, WN2, BW2"]}])
        c.arrow(44, y2, 56, y2)
        bx = hw[-1].r + 70
        names = [("Very low band", "VL", "ωLI"), ("Low band", "L", "ωLI"),
                 ("Intermediate band", "I", "ωLI"), ("High band", "H", "ωH")]
        ys = [y1 - 75, y1, y1 + 75, y2 + 45]
        boxes = []
        busx = lw[-1].r + 30
        c.dot(busx, y1)
        c.arrow(lw[-1].r, y1, busx, y1)
        c.sig(lw[-1].r + 4, y1 - 7, "ωLI", anchor="start", size=10)
        for (nm, k, _), yy in zip(names, ys):
            n = c.blk(bx, yy, [nm, f"K{k}·(branch 1 − branch 2)"], w=200)
            c.lims(n, f"V{k}max" if k != "VL" else "VVLmax", f"V{k}min" if k != "VL" else "VVLmin")
            boxes.append(n)
        for n in boxes[:3]:
            c.poly([(busx, y1), (busx, n.cy), (n.l, n.cy)])
        c.arrow(hw[-1].r, y2, hw[-1].r + 30, y2)
        c.poly([(hw[-1].r + 30, y2), (hw[-1].r + 30, boxes[3].cy), (boxes[3].l, boxes[3].cy)], arrow=True)
        c.sig(hw[-1].r + 4, y2 - 7, "ωH", anchor="start", size=10)
        sx = boxes[0].r + 70
        s = c.junc(sx, (ys[0] + ys[3]) / 2)
        for n in boxes:
            c.poly([(n.r, n.cy), (s.cx, n.cy), (s.cx, s.t if n.cy < s.cy else s.b)])
        o, = c.row(s.r + 30, s.cy, [lim("VSTmax", "VSTmin")])
        c.link(s, o)
        c.out(o, "VS", 40)
        # detail of one band
        y3, y4 = 420, 500
        c.label(14, y3 - 46, "Very low band. The other bands have the same structure with their own data "
                "(KL…, KI…, KH… and TL…, TI…, TH…).", anchor="start", size=11, muted=True)
        b1 = c.row(56, y3, [fr("KVL1·(KVL11 + sTVL1)", "1 + sTVL2"), fr("1 + sTVL3", "1 + sTVL4"),
                            fr("1 + sTVL5", "1 + sTVL6"), S({"l": "+", "b": M}), {"t": ["KVL"]},
                            lim("VVLmax", "VVLmin")])
        b2 = c.row(56, y4, [fr("KVL2·(KVL17 + sTVL7)", "1 + sTVL8"), fr("1 + sTVL9", "1 + sTVL10"),
                            fr("1 + sTVL11", "1 + sTVL12")])
        c.start(14, y3, "ωLI")
        c.arrow(44, y3, 56, y3)
        c.dot(48, y3)
        c.poly([(48, y3), (48, y4), (56, y4)])
        sj = b1[3]
        c.poly([(b2[-1].r, y4), (sj.cx, y4), (sj.cx, sj.b)])
        c.out(b1[-1], "VVL", 40)
        c.notes(14, 0, ["Δω: rotor speed deviation (pu); PE: electrical power (pu). The two transducers give ωLI and ωH.",
                        "Each notch filter is (s² + WN²) / (s² + BW·s + WN²), WN and BW in rad/s; WN = 0 removes it."])
        return c

    def pss5c(t):
        c = D(600, 100, t)
        y1, y2 = 105, 255
        c.start(14, y1, "Δω")
        lw = c.row(56, y1, [fr("66·(" + TRANS[0] + ")", TRANS[1])])
        c.arrow(40, y1, 56, y1)
        c.dot(48, y1)
        c.poly([(48, y1), (48, y2), (56, y2)])
        hw = c.row(56, y2, [fr("66·s²", "(1 + s)²·(1 + s/80)")])
        bx = lw[0].r + 110
        names = [("Very low band", "VL", "VVL", "FVL"), ("Low band", "L", "VL", "FL"),
                 ("Intermediate band", "I", "VI", "FI"), ("High band", "H", "VH", "FH")]
        ys = [y1 - 75, y1, y1 + 75, y2 + 45]
        busx = lw[0].r + 40
        c.dot(busx, y1)
        c.arrow(lw[0].r, y1, busx, y1)
        boxes = []
        for (nm, k, v, f), yy in zip(names, ys):
            n = c.blk(bx, yy, [nm, f"K{k}·(G1 − G2) at {f}"], w=200)
            c.lims(n, f"{v}max", f"{v}min")
            boxes.append(n)
        for n in boxes[:3]:
            c.poly([(busx, y1), (busx, n.cy), (n.l, n.cy)])
        c.poly([(hw[0].r, y2), (hw[0].r + 30, y2), (hw[0].r + 30, boxes[3].cy), (boxes[3].l, boxes[3].cy)])
        sx = boxes[0].r + 70
        s = c.junc(sx, (ys[0] + ys[3]) / 2)
        for n in boxes:
            c.poly([(n.r, n.cy), (s.cx, n.cy), (s.cx, s.t if n.cy < s.cy else s.b)])
        o, = c.row(s.r + 30, s.cy, [lim("VSTmax", "VSTmin")])
        c.link(s, o)
        c.out(o, "VS", 40)
        c.notes(14, 360, ["Band with centre frequency F: G1 = (1 + s/(k3·F)) / (1 + s/(k2·F)), "
                          "G2 = (1 + s/(k2·F)) / (1 + s/(k1·F)),",
                          "k1 = 2π/√1.2, k2 = 2π·√1.2, k3 = 2π·1.2·√1.2."])
        return c

    def canonical(c, x, y, sig="SU"):
        """The phase compensation in canonical form, from x on line y, to Y."""
        e, i1, i2, i3, i4 = c.row(x, y, [S({"l": "+", "b": M}), fr("1", "sTi1"),
                                         fr("1", "sTi2"), fr("Ki3", "sTi3"), fr("Ki4", "sTi4")], gap=46)
        c.bot_in(e, "Z1 + Z2 + Z3 + Z4", length=40)
        taps = [(e.r + 20, "K0", "E"), (i1.r + 20, "K1", "Z1"), (i2.r + 20, "K2", "Z2"),
                (i3.r + 20, "K3", "Z3"), (i4.r + 20, "K4", "Z4")]
        c.poly([(i4.r, y), (i4.r + 20, y)], arrow=False)
        bus = y - 120
        for tx, k, z in taps:
            c.dot(tx, y)
            c.sig(tx + 4, y - 7, z, anchor="start", size=10)
            g = c.blk(tx - 22, y - 66, [k], w=44, h=34)
            c.arrow(tx, y, tx, g.b)
            c.poly([(tx, g.t), (tx, bus)], arrow=False)
        so = c.junc(i4.r + 60, bus, {"l": "+"})
        c.poly([(taps[0][0], bus), (so.l, bus)])
        return so

    def pss6c(t):
        c = D(600, 100, t)
        y1, y2, y3 = 70, 160, 380
        c.start(14, y1, "VSI1")
        a = c.row(64, y1, [lim("VSI1max", "VSI1min"), fr("1", "1 + sT1"),
                           {"t": "S", "signs": {"l": "+", "t": M, "b": M}, "gap": 120}, wo("TD"), {"t": ["−1"]}])
        c.arrow(52, y1, 64, y1)
        tx = a[1].r + 20
        c.dot(tx, y1)
        k3 = c.blk(tx + 10, y1 - 62, ["KS1", "1 + sT3"], frac=True)
        c.poly([(tx, y1), (tx, k3.cy), (k3.l, k3.cy)])
        c.poly([(k3.r, k3.cy), (a[2].cx, k3.cy), (a[2].cx, a[2].t)])
        c.start(14, y2, "VSI2")
        b = c.row(64, y2, [lim("VSI2max", "VSI2min"), fr("KS2", "1 + sT2"), fr("s·Macc", "1 + sT4")])
        c.arrow(52, y2, 64, y2)
        c.poly([(b[-1].r, y2), (a[2].cx, y2), (a[2].cx, a[2].b)])
        start = D.N(110, y3 - 1, 0, 2)
        c.wrap(a[-1], start, y2 + 50)
        so = canonical(c, 110, y3)
        k, l = c.row(so.r + 30, so.cy, [{"t": ["KS"]}, lim("VSTmax", "VSTmin")])
        c.link(so, k, "Y")
        onoff(c, l, so.cy)
        c.notes(14, 440, [SIG, "Ki3, Ki4 = 1 or 0; 0 removes that integrator.",
                          ONOFF])
        return c

    def pss7c(t):
        c = D(600, 100, t)
        y1, y2, y3 = 80, 170, 420
        s2 = dual_front(c, y1, y2)
        k1, = c.row(110, y3, [{"t": ["KS1"]}])
        c.wrap(s2, k1, y2 + 75)
        so = canonical(c, k1.r + 46, y3)
        c.link(k1, D.N(k1.r + 46, y3 - 1, 0, 2), "SU")
        l, = c.row(so.r + 30, so.cy, [lim("VSTmax", "VSTmin")])
        c.link(so, l, "Y")
        onoff(c, l, so.cy)
        c.notes(14, 480, [SIG, "Ramp-tracking filter: M from 1 to 5, N from 0 to 4 (N = 0 bypasses it). "
                          "Ki3, Ki4 = 1 or 0; 0 removes that integrator.", ONOFF])
        return c

    # ---------------------------------------------------------------- OEL
    def oel2c(t):
        c = D(600, 100, t)
        y0, y1, y2 = 70, 190, 310
        c.start(14, y1, "IFD or EFD")
        k, ka = c.row(100, y1, [fr("KSCALE", "1 + sTRoel"), {"t": ["Kact"], "sig": "Ipu", "gap": 50}])
        c.arrow(88, y1, 100, y1)
        tx = k.r + 36
        c.dot(tx, y1)
        r = c.row(tx + 34, y0, [{"t": ["Timer logic", "1/s from Tmin to Tmax"]},
                                {"t": ["Ramp rate", "logic"], "sig": "Terr", "gap": 50},
                                fr("1", "s", hi="Iinst", lo="Ilim", gap=40),
                                fr("1", "1 + sTAoel", sig="Iref", gap=46)])
        c.poly([(tx, y1), (tx, y0), (r[0].l, y0)])
        s = c.junc(r[-1].r + 30, y1, {"l": M, "t": "+", "b": "+"})
        c.link(ka, s, "Iact")
        c.poly([(r[-1].r, y0), (s.cx, y0), (s.cx, s.t)])
        c.bot_in(s, "Ibias (activation logic)", anchor="end")
        n = c.row(110, y2, [{"t": ["PID", "KPoel, KIoel, KDoel, TDoel"], "hi": "VOELmax3", "lo": "VOELmin3"},
                            fr("1 + sTC2oel", "1 + sTB2oel", hi="VOELmax2", lo="VOELmin2"),
                            fr("1 + sTC1oel", "1 + sTB1oel", hi="VOELmax1", lo="VOELmin1")])
        c.wrap(s, n[0], y1 + 82)
        c.out(n[-1], "VOEL", 40)
        c.notes(14, 380, [
            "Timer logic: the timer integrates W = Fixedrd + IERRinv2 while Ipu ≤ ITFpu and W = Fixedru + IERRinv2 above,",
            "less KFB times the timer. Terr = TFCL − timer.",
            "IERRinv1 = K1·((Ipu/ITFpu)^c1 − 1) and IERRinv2 = K2·((Ipu/ITFpu)^c2 − 1), the latter limited to [VINVmin, VINVmax].",
            "Ramp rate logic: Iref rises at KRU (SW1 = 0) or IERRinv1 while Terr ≥ KZRU·TFCL, falls at KRD or IERRinv1",
            "while Terr ≤ 0, and holds in between.",
            "Activation logic: Ibias = 0 (enabled) once Terr ≤ 0 or Iact > Iref has lasted Ten; Ibias = Ireset (reset)",
            "once Iref = Iinst and Iref − Iact > ITHoff have lasted Toff."])
        return c

    def oel3c(t):
        c = D(600, 100, t)
        y = 70
        c.start(14, y, "IFD or EFD")
        a = c.row(100, y, [fr("KSCALE", "1 + sTF"), {"t": ["ITFpu^K1 − XM^K1"], "sig": "XM", "gap": 46},
                           {"t": ["KOEL"]}, fr("1", "sTOEL", hi="VOELmax1", lo="VOELmin1", gap=56),
                           S({"l": "+", "b": "+"}, gap=56), lim("VOELmax2", "VOELmin2")])
        c.arrow(88, y, 100, y)
        c.out(a[-1], "VOEL", 40)
        tx = a[2].r + 16
        c.dot(tx, y)
        k = c.blk(tx + 20, y + 80, ["KPOEL while the", "integrator &lt; 0"], w=a[4].cx - 24 - (tx + 20))
        c.poly([(tx, y), (tx, k.cy), (k.l, k.cy)])
        c.poly([(k.r, k.cy), (a[4].cx, k.cy), (a[4].cx, a[4].b)])
        c.notes(14, 170, ["IN selects the input: 1 field current, 2 field voltage. K1 = 1 linear, K1 = 2 quadratic."])
        return c

    def oel4c(t):
        c = D(600, 100, t)
        y = 70
        c.start(14, y, "QREF")
        a = c.row(64, y, [S({"l": "+", "b": M}),
                          {"t": ["Control logic", "QERR ≥ 0 passes; QERR &lt; 0 passes once", "QT > QREF has lasted Tdelay"],
                           "sig": "QERR", "gap": 50},
                          {"t": ["KP + KI/s"], "hi": "0", "lo": "Vmin", "gap": 46}])
        c.arrow(52, y, 64, y)
        c.bot_in(a[0], "QT", length=36)
        c.out(a[-1], "VOEL", 40)
        return c

    # ---------------------------------------------------------------- UEL
    def uel1(t):
        c = D(600, 100, t)
        y1, y2 = 70, 160
        c.start(14, y1, "VT, P, Q")
        a = c.row(84, y1, [{"t": ["|KUC·VT − j·IT|"], "hi": "VUCmax"},
                           S({"l": "+", "b": M}, gap=56, sig="VUC"),
                           {"t": ["KUL + KUI/s"], "hi": "VUImax", "lo": "VUImin"},
                           fr("1 + sTU1", "1 + sTU2"), fr("1 + sTU3", "1 + sTU4"),
                           lim("VUELmax", "VUELmin")])
        c.arrow(76, y1, 84, y1)
        c.start(14, y2, "VT")
        k, = c.row(84, y2, [{"t": ["KUR·VT"], "hi": "VURmax"}])
        c.arrow(40, y2, 84, y2)
        c.poly([(k.r, y2), (a[1].cx, y2), (a[1].cx, a[1].b)])
        c.sig(k.r + 5, y2 - 7, "VUR", anchor="start", size=10)
        c.out(a[-1], "VUEL", 40)
        c.notes(14, 230, ["IT = (P − jQ) / VT, with P and Q in per unit on the machine rating."])
        return c

    def uel2c(t):
        c = D(600, 100, t)
        y1, y2, y3 = 70, 170, 290
        c.start(14, y1, "P")
        a = c.row(56, y1, [{"t": ["P / u^K1"]}, fr("1", "1 + sTUP"),
                           {"t": ["Q′(P′)", "points (P0, Q0) … (P6, Q6)"], "sig": "P′"},
                           {"t": ["Q′·u^K2"]}, fr("1", "1 + sTQref"),
                           S({"l": "+", "b": M}, sig="QREF", gap=56)])
        c.arrow(28, y1, 56, y1)
        c.start(14, y2, "Q")
        q, = c.row(56, y2, [fr("1", "1 + sTUQ")])
        c.arrow(28, y2, 56, y2)
        c.poly([(q.r, y2), (a[-1].cx, y2), (a[-1].cx, a[-1].b)])
        n = c.row(110, y3, [{"t": "X"}, {"t": ["KUL + KUI/s"], "hi": "VUImax", "lo": "VUImin"},
                            fr("1 + sTU1", "1 + sTU2", hi="VUELmax2", lo="VUELmin2"),
                            fr("1 + sTU3", "1 + sTU4", hi="VUELmax1", lo="VUELmin1")])
        c.wrap(a[-1], n[0], y2 + 50)
        c.bot_in(n[0], "Kfix (SW1 = 0) or Kadj (SW1 ≠ 0)", length=36)
        c.out(n[-1], "VUEL", 40)
        c.notes(14, 390, [
            "u = max(VTF, min(1, VTF/Vbias)), with VTF = VT / (1 + sTUV).",
            "Kadj = (VT²/XQ + Q) / |VT²/XQ + Q + jP|, through 1/(1 + sTadj) limited to [0.1, 1]."])
        return c

    # ---------------------------------------------------------------- SCL
    def scl1c(t):
        c = D(600, 100, t)
        y1, y2, y3 = 70, 190, 300
        c.start(14, y1, "IT")
        a = c.row(56, y1, [fr("1", "1 + sTIT"), {"t": ["( · )^K"]},
                           S({"l": "+", "b": M}),
                           {"t": ["Overexcited channel", "SW1 = 0: min(IQ^K − IQmin, ISCLerr)",
                                  "SW1 ≠ 0: ISCLerr while Q > VSCLdb, once picked up"],
                            "sig": "ISCLerr", "gap": 60},
                           {"t": ["KPoex + KIoex/s"], "hi": "VSCLmax", "lo": "VSCLmin"},
                           {"t": ["max( · , 0)"]}])
        c.arrow(32, y1, 56, y1)
        c.bot_in(a[2], "ISCLlim", length=34)
        b = c.row(a[3].l, y2, [{"t": ["Underexcited channel", "SW1 = 0: min(−IQ^K − IQmin, ISCLerr)",
                                       "SW1 ≠ 0: ISCLerr while Q &lt; −VSCLdb, once picked up"]},
                               {"t": ["KPuex + KIuex/s"], "hi": "VSCLmax", "lo": "VSCLmin"},
                               {"t": ["max( · , 0)"]}])
        tx = a[2].r + 16
        c.dot(tx, y1)
        c.poly([(tx, y1), (tx, y2), (b[0].l, y2)])
        s = c.junc(a[-1].r + 50, (y1 + y2) / 2, {"t": M, "b": "+"})
        c.poly([(a[-1].r, y1), (s.cx, y1), (s.cx, s.t)])
        c.poly([(b[-1].r, y2), (s.cx, y2), (s.cx, s.b)])
        c.out(s, "VSCL", 40)
        c.notes(14, y3, [
            "IT = √(P² + Q²) / VT and IQ = Q/VT; IQ^K keeps the sign of IQ, after 1/(1 + sTQSCL).",
            "Pickup (SW1 ≠ 0): ISCLerr above zero for TDSCL (SW2 = 0), or the inverse-time signal",
            "IT/(1 + sTINV) − ISCLlim above zero (SW2 ≠ 0). VSCL enters the summation point (a) of the exciter."])
        return c

    def scl2c(t):
        c = D(600, 100, t)
        y1, y2, y3 = 80, 230, 360
        c.start(14, y1, "IP, IQ")
        a = c.row(70, y1, [{"t": ["IACToel = |KIPoel·IP/(1 + sTIPoel)", "+ j·KIQoel·IQ/(1 + sTIQoel)|"]},
                           S({"l": M, "t": "+", "b": "+"}),
                           {"t": ["HV gate", "with IQminOEL − YO", "and VTmin − VTfilt"]},
                           {"t": ["PID", "KPoel, KIoel, KDoel, TDoel"], "hi": "VOELmax3", "lo": "VOELmin3"},
                           {"t": ["Lead-lags TC2oel/TB2oel,", "TC1oel/TB1oel"], "hi": "VOELmax2, VOELmax1",
                            "lo": "VOELmin2, VOELmin1"}])
        c.arrow(58, y1, 70, y1)
        c.top_in(a[1], "IOELbias")
        c.bot_in(a[1], "IrefOEL", length=34)
        c.out(a[-1], "VSCLoel", 40)
        c.start(14, y2, "IP, IQ")
        b = c.row(70, y2, [{"t": ["IACTuel = |KIPuel·IP/(1 + sTIPuel)", "+ j·KIQuel·IQ/(1 + sTIQuel)|"]},
                           S({"l": "+", "t": M, "b": M}),
                           {"t": ["LV gate", "with IQmaxUEL − YU"]},
                           {"t": ["PID", "KPuel, KIuel, KDuel, TDuel"], "hi": "VUELmax3", "lo": "VUELmin3"},
                           {"t": ["Lead-lags TC2uel/TB2uel,", "TC1uel/TB1uel"], "hi": "VUELmax2, VUELmax1",
                            "lo": "VUELmin2, VUELmin1"}])
        c.arrow(58, y2, 70, y2)
        c.top_in(b[1], "IrefUEL", length=34)
        c.bot_in(b[1], "IUELbias")
        c.out(b[-1], "VSCLuel", 40)
        c.start(14, y3, "IT")
        r = c.row(56, y3, [fr("1", "1 + sTITscl"),
                           {"t": ["Timer and ramp rate logic", "as OEL2C, with TSCL and VTreset"]},
                           fr("1", "s", hi="Iinst", lo="Ilim", sig="rate"),
                           {"t": ["Reference logic", "KPref, active current"], "sig": "I′ref"},
                           fr("1", "1 + sTAoel")])
        c.arrow(32, y3, 56, y3)
        c.out(r[-1], "IrefOEL; IrefUEL = min(IrefOEL, IinstUEL)", 40)
        c.notes(14, 430, [
            "IP = P/VT, IQ = Q/VT, IT = √(P² + Q²) / VT. YO and YU are the filtered reactive currents of each channel.",
            "Timer and ramp rate logic as for OEL2C, with TSCL in place of TFCL; I′ref also falls while VTfilt &lt; VTreset.",
            "Reference logic: Iref = √(I′ref² − IPref²) when KPref > 0 and |I′ref| > |IPref|, Iref = I′ref otherwise,",
            "with IPref = KPref times the filtered active current of the OEL channel.",
            "IOELbias = 0 (enabled) once VTfilt > VTmin and either Terr ≤ 0 or IACToel > IrefOEL has lasted TenOEL; Ireset once",
            "VTfilt &lt; VTreset, or once I′ref = Iinst and IrefOEL − IACToel > ITHoff have lasted Toff. IUELbias alike, with TenUEL",
            "and IrefUEL = IinstUEL, without the voltage conditions.",
            "VSCLoel goes to the LV gate and VSCLuel to the HV gate of a take-over exciter; their sum goes to the summation point."])
        return c

    return {
        "pss-pss1a": pss1a, "pss-pss2c": pss2c, "pss-pss3c": pss3c, "pss-pss4c": pss4c,
        "pss-pss5c": pss5c, "pss-pss6c": pss6c, "pss-pss7c": pss7c,
        "oel-oel2c": oel2c, "oel-oel3c": oel3c, "oel-oel4c": oel4c,
        "uel-uel1": uel1, "uel-uel2c": uel2c, "scl-scl1c": scl1c, "scl-scl2c": scl2c,
    }
