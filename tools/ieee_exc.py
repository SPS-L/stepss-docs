"""IEEE Std 421.5-2016 exciter diagrams. See ieee_diagrams.py."""

VE_SRC = ("The source voltage is VE = |KP·VT + j(KI + KP·XL)·IT| with SW1 = 1, where KP has the angle THETAP. "
          "With SW1 = 2 it is constant, VE = KP.")
AC_VEMAX = "The upper limit of VE is (VFEMAX − KD·IFD) / (KE + SE(VE))."


def exciters(D, M):
    def fr(a, b, **kw):
        return {"t": [a, b], "frac": True, **kw}

    def S(signs, **kw):
        return {"t": "S", "signs": signs, **kw}

    PID = ["PID", "KPR, KIR, KDR, TDR"]

    def dc_exc(c, a, y, efd_gap=90):
        """VR (from node a) to EFD through the dc rotating exciter."""
        s, te = c.row(a.r + 46, y, [S({"l": "+", "b": M}), fr("1", "sTE", lo="EFDMIN")])
        c.link(a, s, "VR")
        c.out(te, "EFD", efd_gap)
        c.under(s, te.r + 14, y, ["(KE + SE(EFD))", "·EFD"])
        return s, te

    def ac_exc(c, a, y, sig="EFE"):
        """EFE (from node a) to EFD through the ac rotating exciter and its
        rectifier, with the exciter field current VFE fed back below."""
        s, te, fx = c.row(a.r + 46, y, [S({"l": "+", "b": M}),
                                         fr("1", "sTE", lo="VEMIN", hi="VEMAX"),
                                         {"t": ["Rectifier", "EFD = VE·FEX(KC·IFD/VE)"], "sig": "VE"}])
        c.link(a, s, sig)
        c.out(fx, "EFD", 40)
        c.under(s, te.r + 14, y, ["(KE + SE(VE))·VE", "+ KD·IFD"], sig="VFE")
        return s, None

    def rate_fb(c, tap, ref, lane, lines, bx):
        c.feedback(tap, ref, lane, lines, sig="VF", bx=bx)

    # ---------------------------------------------------------------- DC
    def dc12(hi, lo):
        def f(t):
            c = D(600, 100, t)
            y1, y2 = 70, 290
            ref, vs, lim = c.front(14, y1)
            ll, hv, lv = c.row(lim.r + 36, y1, [fr("1 + sTC", "1 + sTB"), "HV", "LV"])
            c.link(lim, ll)
            c.top_in(lv, "VOEL, VSCL (b)", accent=True)
            c.bot_in(hv, "VUEL, VSCL (b)", accent=True)
            ka, = c.row(120, y2, [fr("KA", "1 + sTA", hi=hi, lo=lo)])
            c.wrap(lv, ka, 205)
            s, te = dc_exc(c, ka, y2)
            c.fbin(ref, 170, ["sKF", "1 + sTF"], 560, "EFD", sig="VF")
            return c
        return f

    def dc4c(t):
        c = D(600, 100, t)
        y1, y2 = 70, 290
        ref, vs, lim = c.front(14, y1)
        pid, hv, lv = c.row(lim.r + 36, y1, [{"t": PID, "hi": "VRMAX/KA", "lo": "VRMIN/KA"}, "HV", "LV"])
        c.link(lim, pid)
        c.top_in(lv, "VOEL, VSCL (b)", accent=True)
        c.bot_in(hv, "VUEL, VSCL (b)", accent=True)
        ka, x = c.row(110, y2, [fr("KA", "1 + sTA", hi="VRMAX", lo="VRMIN"),
                                {"t": "X", "sig": "VR", "gap": 50}])
        c.wrap(lv, ka, 205)
        c.bot_in(x, "VB", length=36)
        s, te = c.row(x.r + 46, y2, [S({"l": "+", "b": M}), fr("1", "sTE", lo="EFDMIN")])
        c.link(x, s, "EFE")
        c.out(te, "EFD", 90)
        c.under(s, te.r + 14, y2, ["(KE + SE(EFD))", "·EFD"], sig="VFE")
        c.fbin(ref, 170, ["sKF", "1 + sTF"], 560, "EFD", sig="VF")
        c.notes(14, 400, ["VB = min(VE·FEX(KC1·VFE/VE), VBMAX) is the source voltage after the rectifier.",
                          VE_SRC])
        return c

    # ---------------------------------------------------------------- AC
    def ac_tail(c, y2, items, after=None):
        """Row 2: the given items, then the ac exciter."""
        nodes = c.row(110, y2, items) if items else [D.N(110, y2 - 1, 0, 2)]
        return nodes, ac_exc(c, nodes[-1], y2)

    def ac1c(t):
        c = D(600, 100, t)
        y1, y2 = 70, 290
        ref, vs, lim = c.front(14, y1)
        ll, ka = c.row(lim.r + 36, y1, [fr("1 + sTC", "1 + sTB"),
                                        fr("KA", "1 + sTA", hi="VAMAX", lo="VAMIN")])
        c.link(lim, ll)
        (hv, lv, lm), (s, vfe) = ac_tail(c, y2, ["HV", "LV", {"t": ["Limit"], "hi": "EFEMAX", "lo": "EFEMIN"}])
        c.wrap(ka, hv, 205)
        c.bot_in(hv, "VUEL, VSCL (b)", accent=True)
        c.top_in(lv, "VOEL, VSCL (b)", accent=True)
        c.fbin(ref, 170, ["sKF", "1 + sTF"], 560, "VFE", sig="VF")
        c.notes(14, 425, [AC_VEMAX])
        return c

    def ac2c(t):
        c = D(600, 100, t)
        y1, y2 = 70, 290
        ref, vs, lim = c.front(14, y1)
        ll, ka = c.row(lim.r + 36, y1, [fr("1 + sTC", "1 + sTB"),
                                        fr("KA", "1 + sTA", hi="VAMAX", lo="VAMIN")])
        c.link(lim, ll)
        (sh, kb, hv, lv, lm), (s, vfe) = ac_tail(c, y2, [
            S({"l": "+", "b": M}), {"t": ["KB"]}, "HV", "LV",
            {"t": ["Limit"], "hi": "EFEMAX", "lo": "EFEMIN"}])
        c.wrap(ka, sh, 205)
        c.bot_in(hv, "VUEL, VSCL (b)", accent=True)
        c.top_in(lv, "VOEL, VSCL (b)", accent=True)
        c.bot_in(sh, "KH·VFE", length=40)
        c.fbin(ref, 170, ["sKF", "1 + sTF"], 560, "VFE", sig="VF")
        c.notes(14, 425, [AC_VEMAX])
        return c

    def ac3c(t):
        c = D(600, 100, t)
        y1, y2 = 70, 290
        ref, vs, lim = c.front(14, y1, fb=False)
        pid, ll, hv, lv = c.row(lim.r + 36, y1, [{"t": PID, "hi": "VPIDMAX", "lo": "VPIDMIN"},
                                                 fr("1 + sTC", "1 + sTB"), "HV", "LV"])
        c.link(lim, pid)
        c.bot_in(hv, "VUEL, VSCL (b)", accent=True)
        c.top_in(lv, "VOEL, VSCL (b)", accent=True)
        (sf, ka, x), (s, vfe) = ac_tail(c, y2, [
            S({"l": "+", "b": M}), fr("KA", "1 + sTA", hi="VAMAX", lo="VAMIN"),
            {"t": "X", "sig": "VA", "gap": 50}])
        c.wrap(lv, sf, 205)
        c.bot_in(sf, "VFB", length=40)
        c.top_in(x, "KR·EFD", length=34)
        c.notes(14, 425, ["VFB = s·VN / (1 + sTF), with VN = KF·EFD up to EFD = EFDN. Above EFDN, VN rises with slope KN.",
                          AC_VEMAX])
        return c

    def ac4c(t):
        c = D(600, 100, t)
        y1, y2 = 70, 270
        ref, vs, lim = c.front(14, y1, fb=False)
        lm, ll, hv, lv = c.row(lim.r + 36, y1, [{"t": ["Limit"], "hi": "VIMAX", "lo": "VIMIN"},
                                                fr("1 + sTC", "1 + sTB"), "HV", "LV"])
        c.link(lim, lm)
        c.bot_in(hv, "VUEL, VSCL (b)", accent=True)
        c.top_in(lv, "VOEL, VSCL (b)", accent=True)
        ka, = c.row(110, y2, [fr("KA", "1 + sTA", hi="VRMAX − KC·IFD", lo="VRMIN")])
        c.wrap(lv, ka, 195)
        c.out(ka, "EFD", 60)
        return c

    def ac5c(t):
        c = D(600, 100, t)
        y1, y2 = 70, 290
        ref, vs, lim = c.front(14, y1)
        ka, hv, lv = c.row(lim.r + 36, y1, [fr("KA", "1 + sTA", hi="VAMAX", lo="VAMIN"), {"t": "HV", "gap": 60}, "LV"])
        c.link(lim, ka)
        c.bot_in(hv, "VUEL, VSCL (b)", accent=True)
        c.top_in(lv, "VOEL, VSCL (b)", accent=True)
        (st,), (s, vfe) = ac_tail(c, y2, [])
        c.wrap(lv, st, 205)
        c.feedback((ka.r + 10, y1), ref, 170, ["sKF·(1 + sTF3)", "(1 + sTF1)(1 + sTF2)"], sig="VF", bx=560)
        c.notes(14, 425, [AC_VEMAX])
        return c

    def ac6c(t):
        c = D(600, 100, t)
        y1, y2 = 70, 290
        ref, vs, lim = c.front(14, y1, fb=False)
        ka, ll, hv, lv = c.row(lim.r + 36, y1, [fr("KA·(1 + sTK)", "1 + sTA"),
                                                fr("1 + sTC", "1 + sTB", hi="VAMAX", lo="VAMIN"), "HV", "LV"])
        c.link(lim, ka)
        c.bot_in(hv, "VUEL, VSCL (b)", accent=True)
        c.top_in(lv, "VOEL, VSCL (b)", accent=True)
        (sh, lm), (s, vfe) = ac_tail(c, y2, [S({"l": "+", "b": M}),
                                             {"t": ["Limit"], "hi": "VT·EFEMAX", "lo": "VT·EFEMIN"}])
        c.wrap(lv, sh, 205)
        c.bot_in(sh, "VH", length=40)
        c.notes(14, 425, ["VH = KH·(VFE − VFELIM)·(1 + sTJ) / (1 + sTH), limited to [0, VHMAX].",
                          AC_VEMAX])
        return c

    def ac78(seven):
        def f(t):
            c = D(600, 100, t)
            y1, y2, y3 = 70, 270, 440
            ref, vsa, lim = c.front(14, y1, vs="VS (a)", fb=seven)
            hvb, sb, lvb = c.row(lim.r + 36, y1, ["HV", S({"l": "+", "t": "+"}), "LV"])
            c.link(lim, hvb)
            c.bot_in(hvb, "VUEL, VSCL (b)", accent=True)
            c.top_in(sb, "VS (b)", accent=True)
            c.top_in(lvb, "VOEL, VSCL (b)", accent=True)
            pid, hvc, lvc = c.row(110, y2, [{"t": PID, "hi": "VRMAX" if seven else "VPIDMAX",
                                              "lo": "VRMIN" if seven else "VPIDMIN"}, "HV", "LV"])
            c.wrap(lvb, pid, 190)
            c.bot_in(hvc, "VUEL, VSCL (c)", accent=True)
            c.top_in(lvc, "VOEL, VSCL (c)", accent=True)
            if seven:
                sa, pa, lvd, x, mx = c.row(lvc.r + 46, y2, [
                    S({"l": "+", "b": M}), {"t": ["KPA + KIA/s"], "hi": "VAMAX", "lo": "VAMIN"},
                    "LV", {"t": "X", "sig": "VA"}, "HV"])
                c.link(lvc, sa)
                c.bot_in(sa, "KF1·EFD + KF2·VFE", length=40)
                c.top_in(lvd, "VOEL (d)", accent=True)
                c.bot_in(x, "VB or KR·EFD (SW2)", length=40)
                c.top_in(mx, "−KL·VFE", length=30)
                (st,), (s, vfe) = ac_tail(c, y3, [])
                c.wrap(mx, st, y3 - 75)
                c.fbin(ref, 170, ["sKF3", "1 + sTF"], 560, "VFE", sig="VF")
                notes = ["VB = min(VE1·FEX1(KC1·VFE/VE1), VBMAX) is the source voltage after the rectifier.",
                         VE_SRC.replace("VE =", "VE1 =").replace("VE = KP", "VE1 = KP"), AC_VEMAX]
            else:
                ka, x = c.row(lvc.r + 36, y2, [fr("KA", "1 + sTA", hi="VRMAX", lo="VRMIN"),
                                               {"t": "X", "sig": "VR", "gap": 50}])
                c.link(lvc, ka)
                c.bot_in(x, "VB", length=36)
                (st,), (s, vfe) = ac_tail(c, y3, [])
                c.wrap(x, st, y3 - 75)
                notes = ["VB = min(VE1·FEX1(KC1·VFE/VE1), VBMAX) is the source voltage after the rectifier.",
                         VE_SRC.replace("VE =", "VE1 =").replace("VE = KP", "VE1 = KP"), AC_VEMAX]
            c.notes(14, y3 + 135, notes)
            return c
        return f

    def ac9c(t):
        c = D(600, 100, t)
        y1, y2, y3 = 70, 270, 440
        ref, vs, lim = c.front(14, y1, fb=False)
        pid, sf, hv, lv = c.row(lim.r + 36, y1, [{"t": PID, "hi": "VPIDMAX", "lo": "VPIDMIN"},
                                                 S({"l": "+", "b": M}, sig="IFDREF", gap=60), "HV", "LV"])
        c.link(lim, pid)
        c.bot_in(sf, "VF", length=40)
        c.bot_in(hv, "VUEL, VSCL (b)", accent=True)
        c.top_in(lv, "VOEL, VSCL (b)", accent=True)
        pa, ka, x, ps, s2 = c.row(110, y2, [
            {"t": ["KPA + KIA/s"], "hi": "VAMAX", "lo": "VAMIN"},
            fr("KA", "1 + sTA", hi="VRMAX", lo="VRMIN", sig="VAVR", gap=50),
            {"t": "X", "gap": 46}, {"t": ["Power stage", "thyristor or chopper"], "sig": "VCT"},
            S({"l": "+", "t": "+"}, sig="VR")])
        c.wrap(lv, pa, 190)
        c.bot_in(x, "VB1", length=36)
        c.top_in(s2, "VB2")
        (st,), (s, vfe) = ac_tail(c, y3, [])
        c.wrap(s2, st, y3 - 75)
        c.notes(14, y3 + 135, [
            "VB1 = min(VE1·FEX1(KC1·VFE/VE1), VB1MAX). " + VE_SRC.replace("VE =", "VE1 =").replace("VE = KP", "VE1 = KP"),
            "VB2 = min(VI·FEX2(KC2·VFE/VI), VB2MAX), where VI = |KI2·IT| and is at least 0.001.",
            "VF = KF·VFE / (1 + sTF) is the exciter field current feedback.",
            AC_VEMAX])
        return c

    def sel_paths(c, x, cy, a, paths, sig=None):
        """Split a's output into stacked paths and recombine them in a selector."""
        dy = 64
        k = len(paths)
        xs = x + 30
        c.poly([(a.r, cy), (xs, cy)], arrow=False)
        if sig:
            c.sig(a.r + 5, cy - 7, sig, anchor="start", size=10)
        outs = []
        w = max(int(max(len(s) for p in paths for s in p[1]) * 7.2) + 22, 150)
        for i, (name, lines) in enumerate(paths):
            yy = cy + (i - (k - 1) / 2) * dy
            n = c.blk(xs + 40, yy, lines, w=w, frac=len(lines) == 2 and "PI" not in lines[0])
            c.poly([(xs, cy), (xs, yy), (n.l, yy)])
            c.label(n.r + 6, yy - 6, name, anchor="start", size=10, muted=True)
            outs.append(n)
        c.dot(xs, cy)
        sx = outs[0].r + 70
        sel = c.blk(sx, cy, ["Selector", "UEL path while the UEL acts at (b)",
                             "OEL path while the OEL acts at (b)"], h=(k - 1) * dy + 40, size=11)
        for n in outs:
            c.arrow(n.r, n.cy, sel.l, n.cy)
        return sel

    def swlim(c, y1, y2, y3, avr, uel, oel, tail, stab, pss3=True):
        """Front end, gates b, switch logic, three paths: AC10C, AC11C, ST5C, ST10C."""
        ref, lim = c.front(14, y1, vs=None, fb=False)
        hv, lv, sv = c.row(lim.r + 36, y1, ["HV", "LV", S({"l": "+", "t": "+", "b": "+"} if stab else {"l": "+", "t": "+"})])
        c.link(lim, hv)
        c.bot_in(hv, "VUEL, VSCL (b)", accent=True)
        c.top_in(lv, "VOEL, VSCL (b)", accent=True)
        if stab:
            c.top_in(sv, "VS (a)", accent=True)
            c.bot_in(sv, "VS (b) while no limiter acts", accent=True, anchor="end", length=52)
        else:
            c.top_in(sv, "VS")
        start = D.N(110, y2 - 1, 0, 2)
        c.wrap(sv, start, y2 - 138)
        sel = sel_paths(c, start.r, y2, start, [("AVR", avr), ("UEL", uel), ("OEL", oel)], sig="VSUM")
        return sel

    def acst10(kind):
        """AC10C, AC11C, ST10C, with the stabilizer path, and ST5C."""
        def f(t):
            st5 = kind == "ST5C"
            c = D(600, 100, t)
            y1, y2, y3 = 70, 300, 520
            if kind == "AC11C":
                avr = ["PID", "KPA, TIA, KB, TB"]
                uel = ["PID", "KPU, TIU, KB, TB"]
                oel = ["PI", "KPO, TIO"]
            else:
                avr = ["(1 + sTC1)(1 + sTC2)", "(1 + sTB1)(1 + sTB2)"]
                uel = ["(1 + sTUC1)(1 + sTUC2)", "(1 + sTUB1)(1 + sTUB2)"]
                oel = ["(1 + sTOC1)(1 + sTOC2)", "(1 + sTOB1)(1 + sTOB2)"]
            sel = swlim(c, y1, y2, y3, avr, uel, oel, None, stab=not st5)
            if kind == "AC11C":
                items = [{"t": "HV", "gap": 40}, "LV", S({"l": "+", "t": "+"}),
                         {"t": ["Limit"], "hi": "VAMAX", "lo": "VAMIN"}]
            else:
                items = [{"t": ["KR"], "hi": "VRMAX", "lo": "VRMIN", "gap": 40}]
                if not st5:
                    items += ["HV", "LV", S({"l": "+", "t": "+"})]
            nodes = c.row(sel.r, y2, items)
            c.link(sel, nodes[0])
            if not st5:
                c.bot_in(nodes[-3 if kind != "AC11C" else -4], "VUEL, VSCL (c)", accent=True)
                c.top_in(nodes[-2 if kind != "AC11C" else -3], "VOEL, VSCL (c)", accent=True)
                sk = nodes[-1] if kind != "AC11C" else nodes[-2]
                # stabilizer path on its own row above the junction
                if kind == "AC11C":
                    sp = ["PID", "KPA, TIA, KB, TB"]
                else:
                    sp = ["KR·(1 + sTC1)(1 + sTC2)", "(1 + sTB1)(1 + sTB2)"]
                n = c.blk(sk.cx - 260, y2 - 112, sp, frac=kind != "AC11C")
                c.lims(n, "VRSMAX", "VRSMIN")
                c.poly([(n.r, n.cy), (sk.cx, n.cy), (sk.cx, sk.t)])
                c.acc(n.l - 8, n.cy - 4, "VS (c),", anchor="end")
                c.acc(n.l - 8, n.cy + 11, "VS (b) while a limiter acts", anchor="end")
                c.arrow(n.l - 6, n.cy, n.l, n.cy)
            last = nodes[-1]
            if kind == "ST5C":
                sk2, br = c.row(110, y3, [S({"l": "+", "b": M}),
                                          fr("1", "1 + sT1", hi="VT·VRMAX", lo="VT·VRMIN")])
                c.wrap(last, sk2, y3 - 70)
                c.bot_in(sk2, "KC·IFD", length=40)
                c.out(br, "EFD", 60)
                notes = []
            elif kind == "ST10C":
                br, x = c.row(110, y3, [fr("1", "1 + sT1", hi="VRMAX", lo="VRMIN"),
                                        {"t": "X", "sig": "VR", "gap": 50}])
                c.wrap(last, br, y3 - 70)
                c.bot_in(x, "VB", length=36)
                c.out(x, "EFD", 60)
                notes = ["VB = min(VE·FEX(KC·IFD/VE), VBMAX). " + VE_SRC]
            else:
                if kind == "AC10C":
                    first = [{"t": ["Current control", "subsystem"], "hi": "VRMAX", "lo": "VRMIN"},
                             {"t": "X", "sig": "VR2", "gap": 50}]
                else:
                    first = [{"t": "X", "sig": "VA"}]
                nodes2 = c.row(110, y3, first + [S({"l": "+", "t": "+"})])
                c.wrap(last, nodes2[0], y3 - 70)
                c.bot_in(nodes2[-2], "VB1", length=36)
                c.top_in(nodes2[-1], "VB2")
                s, vfe = ac_exc(c, nodes2[-1], y3)
                vi = "|KI2·IT| + KBOOST" if kind == "AC11C" else "|KI2·IT|"
                notes = ["VB1 = min(VE1·FEX1(KC1·VFE/VE1), VB1MAX). " +
                         VE_SRC.replace("VE =", "VE1 =").replace("VE = KP", "VE1 = KP"),
                         f"VB2 = min(VI·FEX2(KC2·VFE/VI), VB2MAX), where VI = {vi} and is at least 0.001"
                         + (". VB2 is applied only while VT is below VBOOST." if kind == "AC11C" else "."),
                         AC_VEMAX]
            c.notes(14, (y3 + 135) if kind != "ST5C" else y3 + 60, notes)
            return c
        return f


    # ---------------------------------------------------------------- ST
    SRC = "VB = min(VE·FEX(KC·IFD/VE), VBMAX). " + VE_SRC

    def st1c(t):
        c = D(600, 100, t)
        y1, y2 = 70, 290
        ref, vs, lim = c.front(14, y1, vs="VS (a)")
        lm, hv, lv, l1 = c.row(lim.r + 36, y1, [{"t": ["Limit"], "hi": "VIMAX", "lo": "VIMIN"}, "HV", "LV",
                                               fr("1 + sTC", "1 + sTB")])
        c.link(lim, lm)
        c.bot_in(hv, "VUEL, VSCL (b)", accent=True)
        c.top_in(lv, "VOEL, VSCL (b)", accent=True)
        l2, ka, sb, hvc, lvc, ef = c.row(110, y2, [
            fr("1 + sTC1", "1 + sTB1"), fr("KA", "1 + sTA", hi="VAMAX", lo="VAMIN"),
            S({"l": "+", "t": "+", "b": M}, sig="VA", gap=50), "HV", "LV",
            {"t": ["Limit"], "hi": "VT·VRMAX − KC·IFD", "lo": "VT·VRMIN", "gap": 60}])
        c.wrap(l1, l2, 210)
        c.top_in(sb, "VS (b)", accent=True)
        c.bot_in(sb, "VLR", length=40)
        c.notes(14, 445, ["VLR = KLR·max(IFD − ILR, 0) is the output of the field current limiter."])
        c.bot_in(hvc, "VUEL, VSCL (c)", accent=True, length=60)
        c.top_in(lvc, "VOEL, VSCL (c)", accent=True)
        c.out(ef, "EFD", 40)
        c.fbin(ref, 170, ["sKF", "1 + sTF"], 560, "EFDU", sig="VF")
        c.sig(lvc.r + 8, y2 - 7, "EFDU", anchor="start", size=10)
        return c

    def st2c(t):
        c = D(600, 100, t)
        y1, y2 = 70, 290
        ref, vs, lim = c.front(14, y1)
        hv, lv, pi = c.row(lim.r + 36, y1, ["HV", "LV", {"t": ["KPR + KIR/s"], "hi": "VPIMAX", "lo": "VPIMIN"}])
        c.link(lim, hv)
        c.bot_in(hv, "VUEL, VSCL (b)", accent=True)
        c.top_in(lv, "VOEL, VSCL (b)", accent=True)
        ka, x, se, te = c.row(110, y2, [fr("KA", "1 + sTA", hi="VRMAX", lo="VRMIN"),
                                        {"t": "X", "sig": "VR", "gap": 50},
                                        S({"l": "+", "b": M}), fr("1", "sTE", hi="EFDMAX", lo="0")])
        c.wrap(pi, ka, 210)
        c.bot_in(x, "VB", length=36)
        c.bot_in(se, "KE·EFD", length=40)
        c.out(te, "EFD", 60)
        c.fbin(ref, 170, ["sKF", "1 + sTF"], 560, "EFD", sig="VF")
        c.notes(14, 425, ["VB = min(VE·FEX(KC·IFD/VE), VBMAX), where VE = |KP·VT + j(KI + KP·XL)·IT| and KP has the angle THETAP."])
        return c

    def st3c(t):
        c = D(600, 100, t)
        y1, y2 = 70, 290
        ref, vs, lim = c.front(14, y1, fb=False)
        lm, hv, lv = c.row(lim.r + 36, y1, [{"t": ["Limit"], "hi": "VIMAX", "lo": "VIMIN"}, "HV", "LV"])
        c.link(lim, lm)
        c.bot_in(hv, "VUEL, VSCL (b)", accent=True)
        c.top_in(lv, "VOEL, VSCL (b)", accent=True)
        pi, ll, ka, sg, km, x = c.row(110, y2, [
            {"t": ["KPR + KIR/s"], "hi": "VPIMAX", "lo": "VPIMIN"}, fr("1 + sTC", "1 + sTB"),
            {"t": ["KA"], "hi": "VRMAX", "lo": "VRMIN"}, S({"l": "+", "b": M}, sig="VR", gap=50),
            fr("KM", "1 + sTM", hi="VMMAX", lo="VMMIN"), {"t": "X", "sig": "VM", "gap": 50}])
        c.wrap(lv, pi, 190)
        c.bot_in(sg, "VG = min(KG·EFD, VGMAX)", length=40)
        c.bot_in(x, "VB", length=36)
        c.out(x, "EFD", 50)
        c.notes(14, 425, [SRC])
        return c

    def st4c(t):
        c = D(600, 100, t)
        y1, y2 = 70, 290
        ref, vsa, lim = c.front(14, y1, vs="VS (a)", fb=False)
        hv, sb, lv, pi = c.row(lim.r + 36, y1, ["HV", S({"l": "+", "t": "+"}), "LV",
                                               {"t": ["KPR + KIR/s"], "hi": "VRMAX", "lo": "VRMIN"}])
        c.link(lim, hv)
        c.bot_in(hv, "VUEL, VSCL (b)", accent=True)
        c.top_in(sb, "VS (b)", accent=True)
        c.top_in(lv, "VOEL, VSCL (b)", accent=True, length=48)
        sg, pm, hvc, lvc, ta, x = c.row(110, y2, [
            S({"l": "+", "b": M}), {"t": ["KPM + KIM/s"], "hi": "VMMAX", "lo": "VMMIN"}, "HV", "LV",
            fr("1", "1 + sTA", hi="VAMAX", lo="VAMIN"), {"t": "X", "sig": "VA", "gap": 50}])
        c.wrap(pi, sg, 190)
        c.bot_in(sg, "VG", length=40)
        c.bot_in(hvc, "VUEL, VSCL (c)", accent=True)
        c.top_in(lvc, "VOEL, VSCL (c)", accent=True)
        c.bot_in(x, "VB", length=36)
        c.out(x, "EFD", 50)
        c.notes(14, 425, ["VG = min(KG·EFD / (1 + sTG), VGMAX) is the field voltage feedback.", SRC])
        return c

    def st6c(t):
        c = D(600, 100, t)
        y1, y2 = 70, 290
        ref, lim = c.front(14, y1, vs=None, fb=False)
        hv, lv, sc, pi = c.row(lim.r + 36, y1, ["HV", "LV", S({"l": "+", "t": "+", "b": "+"}),
                                               {"t": ["KPA + KIA/s"], "hi": "min(VAMAX, VFCL)", "lo": "VAMIN"}])
        c.link(lim, hv)
        c.bot_in(hv, "VUEL, VSCL (b)", accent=True)
        c.top_in(lv, "VOEL, VSCL (b)", accent=True)
        c.top_in(sc, "VS")
        c.bot_in(sc, "VOEL, VUEL, VSCL (c)", accent=True)
        sg, km, sf, lm, hvd, lvd, lvf, ta, x = c.row(110, y2, [
            S({"l": "+", "b": M}, sig="VA"), {"t": ["KM"]}, S({"l": "+", "t": "+"}),
            {"t": ["Limit"], "hi": "VRMAX", "lo": "VRMIN"}, "HV", "LV", {"t": "LV", "sig": None},
            fr("1", "1 + sTA", hi="VMMAX", lo="VMMIN"), {"t": "X", "sig": "VM", "gap": 50}])
        c.wrap(pi, sg, 200)
        c.bot_in(sg, "VG", length=40)
        c.top_in(sf, "KFF·VA")
        c.bot_in(hvd, "VUEL, VSCL (d)", accent=True)
        c.top_in(lvd, "VOEL, VSCL (d)", accent=True)
        c.bot_in(lvf, "VFCL", length=36)
        c.bot_in(x, "VB", length=36)
        c.out(x, "EFD", 40)
        c.notes(14, 425, ["VG = KG·EFD / (1 + sTG) is the field voltage feedback.",
                          "VFCL = max(KLR·(KCI·ILR − IFD), VRMIN) is the output of the field current limiter.",
                          SRC])
        return c

    def st7c(t):
        c = D(600, 100, t)
        y1, y2 = 70, 290
        c.start(14, y1, "VREF")
        sa, hv, lv, lm = c.row(70, y1, [S({"l": "+", "t": "+"}), "HV", "LV",
                                        {"t": ["Limit"], "hi": "VMAX", "lo": "VMIN"}])
        c.arrow(54, y1, sa.l, y1)
        c.top_in(sa, "VOEL, VUEL, VSCL (a)", accent=True)
        c.bot_in(hv, "VUEL, VSCL (b)", accent=True)
        c.top_in(lv, "VOEL, VSCL (b)", accent=True, length=48)
        se, kp, hg, lg, ll = c.row(lm.r + 70, y1, [S({"l": "+", "t": "+", "b": M}), {"t": ["KPA"]},
                                              "HV", "LV", fr("1 + sTC", "1 + sTB")])
        c.link(lm, se, "VFB")
        c.top_in(se, "VS")
        c.top_in(hg, "VT·VRMIN − KH·FB", length=48)
        c.top_in(lg, "VT·VRMAX − KL·FB")
        c.bot_in(se, "VCF", length=40)
        sf, hvc, lvc, br = c.row(110, y2, [S({"l": "+", "b": M}), "HV", "LV",
                                           fr("1", "1 + sTA", hi="VT·VRMAX", lo="VT·VRMIN")])
        c.wrap(ll, sf, 200)
        c.bot_in(sf, "FB", length=40)
        c.bot_in(hvc, "VUEL, VSCL (c)", accent=True)
        c.top_in(lvc, "VOEL, VSCL (c)", accent=True)
        c.out(br, "EFD", 50)
        c.notes(14, 425, ["VCF = VC·(1 + sTG) / (1 + sTF), where VC is the terminal voltage after load compensation and the filter 1 / (1 + sTR).",
                          "FB = KIA·EFD / (1 + sTIA) is the field voltage feedback."])
        return c

    def st8c(t):
        c = D(600, 100, t)
        y1, y2 = 70, 290
        ref, vs, lim = c.front(14, y1, fb=False)
        pi, sf, hv, lv = c.row(lim.r + 36, y1, [{"t": ["KPR + KIR/s"], "hi": "VPIMAX", "lo": "VPIMIN"},
                                               S({"l": "+", "b": M}, sig="IFDREF", gap=60), "HV", "LV"])
        c.link(lim, pi)
        c.bot_in(sf, "IFDF", length=40)
        c.bot_in(hv, "VUEL, VSCL (b)", accent=True)
        c.top_in(lv, "VOEL, VSCL (b)", accent=True)
        pa, ka, x, s2 = c.row(110, y2, [{"t": ["KPA + KIA/s"], "hi": "VAMAX", "lo": "VAMIN"},
                                        fr("KA", "1 + sTA", hi="VRMAX", lo="VRMIN", sig="VA", gap=50),
                                        {"t": "X", "sig": "VR", "gap": 50}, S({"l": "+", "t": "+"})])
        c.wrap(lv, pa, 190)
        c.bot_in(x, "VB1", length=36)
        c.top_in(s2, "VB2")
        c.out(s2, "EFD", 50)
        c.notes(14, 425, ["IFDF = KF·IFD / (1 + sTF) is the field current feedback.",
                          "VB1 = min(VE·FEX(KC1·IFD/VE), VB1MAX). " + VE_SRC.replace("KI +", "KI1 +"),
                          "VB2 = min(VI·FEX(KC2·IFD/VI), VB2MAX), where VI = |KI2·IT| and is at least 0.001."])
        return c

    def st9c(t):
        c = D(600, 100, t)
        y1, y2 = 70, 300
        ref, vs, lim = c.front(14, y1)
        ka, hv, sz, lm, lv = c.row(lim.r + 36, y1, [{"t": ["KA"]}, "HV", S({"l": "+", "b": "+"}),
                                                   {"t": ["Limit"], "hi": "VRMAX", "lo": "VRMIN"}, "LV"])
        c.link(lim, ka)
        c.bot_in(hv, "VUEL, VSCL (b)", accent=True, length=60)
        c.top_in(lv, "VOEL, VSCL (b)", accent=True)
        c.bot_in(sz, "Z", length=40)
        c.bot_in(ref, "VD outside ±ZA", length=40)
        kas, x = c.row(110, y2, [fr("KAS", "1 + sTAS"), {"t": "X", "sig": "VA", "gap": 50}])
        c.wrap(lv, kas, 200)
        c.bot_in(x, "VB", length=36)
        c.out(x, "EFD", 50)
        c.notes(14, 425, [
            "VD = VC·sTCD / (1 + sTBD) is the output of the differential stage. Only its part outside the dead band ±ZA reaches the voltage error.",
            "The regulator output is the HV gate output plus Z. Z follows the LV gate output with time constant TA, or TAUEL while the UEL acts at the HV gate. The larger KU, the sharper the change between the two time constants.",
            SRC])
        return c

    return {
        "exc-st1c": st1c, "exc-st2c": st2c, "exc-st3c": st3c, "exc-st4c": st4c,
        "exc-st6c": st6c, "exc-st7c": st7c, "exc-st8c": st8c, "exc-st9c": st9c,
        "exc-dc1c": dc12("VRMAX", "VRMIN"),
        "exc-dc2c": dc12("VT·VRMAX", "VT·VRMIN"),
        "exc-dc4c": dc4c,
        "exc-ac1c": ac1c, "exc-ac2c": ac2c, "exc-ac3c": ac3c, "exc-ac4c": ac4c,
        "exc-ac5c": ac5c, "exc-ac6c": ac6c, "exc-ac7c": ac78(True), "exc-ac8c": ac78(False),
        "exc-ac9c": ac9c, "exc-ac10c": acst10("AC10C"), "exc-ac11c": acst10("AC11C"),
        "exc-st5c": acst10("ST5C"), "exc-st10c": acst10("ST10C"),
    }
